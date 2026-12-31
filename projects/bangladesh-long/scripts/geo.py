#!/usr/bin/env python3
"""Geospatial rendering core: Web-Mercator satellite mosaics, camera, globe, vectors."""
from __future__ import annotations

import json
import math
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "assets"
GEO = ASSETS / "geo"
NE = ASSETS / "ne_50m_countries.geojson"
W, H, FPS = 1920, 1080, 30


# ------------------------------------------------------------------ math helpers
def ll2world(lon, lat):
    lon = np.asarray(lon, np.float64)
    lat = np.asarray(lat, np.float64)
    wx = (lon + 180.0) / 360.0 * 256.0
    wy = (1.0 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) * 0.5 * 256.0
    return wx, wy


def world2ll(wx, wy):
    lon = np.asarray(wx) / 256.0 * 360.0 - 180.0
    lat = np.degrees(np.arctan(np.sinh(math.pi * (1.0 - 2.0 * np.asarray(wy) / 256.0))))
    return lon, lat


# ------------------------------------------------------------------ grading
def grade_map(bgr: np.ndarray) -> np.ndarray:
    x = bgr.astype(np.float32) / 255.0
    # mild S-curve contrast
    x = np.clip((x - 0.5) * 1.13 + 0.5, 0, 1)
    x = x * x * (3 - 2 * x) * 0.35 + x * 0.65
    # saturation 1.2
    lum = (0.114 * x[..., 0] + 0.587 * x[..., 1] + 0.299 * x[..., 2])[..., None]
    x = np.clip(lum + (x - lum) * 1.22, 0, 1)
    # cool shadows / warm highlights in RGB terms (array is BGR)
    lum2 = lum[..., 0]
    sh = np.clip(1.0 - lum2 * 2.2, 0, 1)[..., None]
    hi = np.clip((lum2 - 0.55) * 2.0, 0, 1)[..., None]
    x[..., 0] += sh[..., 0] * 0.045   # more blue in shadows (B channel)
    x[..., 2] -= sh[..., 0] * 0.025   # less red in shadows
    x[..., 0] -= hi[..., 0] * 0.020   # warmer highlights
    x[..., 2] += hi[..., 0] * 0.025
    x = np.clip((x - 0.5) * 1.03 + 0.48, 0, 1)
    out = (x * 255.0 + 0.5).astype(np.uint8)
    # gentle local clarity
    blur = cv2.GaussianBlur(out, (0, 0), 1.1)
    out = cv2.addWeighted(out, 1.22, blur, -0.22, 0)
    return out


# ------------------------------------------------------------------ map levels
class MapLevel:
    def __init__(self, name):
        self.name = name
        meta = json.loads((GEO / f"esri_{name}.json").read_text())
        self.z = meta["z"]
        self.x0, self.x1, self.y0, self.y1 = meta["x0"], meta["x1"], meta["y0"], meta["y1"]
        self.W, self.H = meta["W"], meta["H"]
        gp = GEO / f"esri_{name}_grade.jpg"
        if gp.exists():
            img = cv2.imread(str(gp), cv2.IMREAD_COLOR)
        else:
            raw = cv2.imread(str(GEO / f"esri_{name}.jpg"), cv2.IMREAD_COLOR)
            g = grade_map(raw)
            cv2.imwrite(str(gp), g, [cv2.IMWRITE_JPEG_QUALITY, 93])
            img = g
        self.img = img
        self.ox = self.x0 * 256.0
        self.oy = self.y0 * 256.0
        self.native = float(2 ** self.z)

    def to_src(self, lon, lat):
        wx, wy = ll2world(lon, lat)
        return wx * self.native - self.ox, wy * self.native - self.oy


@dataclass
class Cam:
    lon: float
    lat: float
    z: float
    rot: float = 0.0
    cx: float = W / 2
    cy: float = H / 2
    roll: float = 0.0  # cosmetic extra roll for overlays, included in rot

    def copy(self, **kw):
        return replace(self, **kw)

    @property
    def k(self):
        return float(2 ** self.z)  # screen px per z0 world px

    def project(self, lon, lat, clamp=True):
        wx = (np.asarray(lon, np.float64) + 180.0) / 360.0 * 256.0
        lat = np.asarray(lat, np.float64)
        wy = (1.0 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) * 0.5 * 256.0
        cxw = (self.lon + 180.0) / 360.0 * 256.0
        cyw = (1.0 - math.asinh(math.tan(math.radians(self.lat))) / math.pi) * 0.5 * 256.0
        dx = (wx - cxw) * self.k
        dy = (wy - cyw) * self.k
        r = math.radians(self.rot)
        cs, sn = math.cos(r), math.sin(r)
        sx = self.cx + dx * cs - dy * sn
        sy = self.cy + dx * sn + dy * cs
        return sx, sy

    def scale_px_per_deg(self):
        return self.k * 256.0 / 360.0 * math.cos(math.radians(self.lat)) * 0.0 + self.k * 256.0 / 360.0

    def affine_to(self, level: MapLevel):
        """2x3 matrix mapping source pixels of level -> screen pixels."""
        wx = (self.lon + 180.0) / 360.0 * 256.0
        wy = (1.0 - math.asinh(math.tan(math.radians(self.lat))) / math.pi) * 0.5 * 256.0
        scx = wx * level.native - level.ox
        scy = wy * level.native - level.oy
        s = self.k / level.native
        r = math.radians(self.rot)
        a, b = math.cos(r) * s, -math.sin(r) * s
        c, d = math.sin(r) * s, math.cos(r) * s
        tx = self.cx - (a * scx + b * scy)
        ty = self.cy - (c * scx + d * scy)
        return np.array([[a, b, tx], [c, d, ty]], np.float64)

    def fingerprint(self):
        return (round(self.lon, 4), round(self.lat, 4), round(self.z, 4), round(self.rot, 3),
                round(self.cx, 2), round(self.cy, 2))


_LEVELS = {}


def level(name) -> MapLevel:
    if name not in _LEVELS:
        _LEVELS[name] = MapLevel(name)
    return _LEVELS[name]


def warp_map(name, cam: Cam, border=(8, 18, 28)) -> np.ndarray:
    """Warp a mosaic level to a WxH RGB frame for the camera."""
    lv = level(name)
    M = cam.affine_to(lv)
    # BORDER_CONSTANT with dark ocean tone (BGR)
    out = cv2.warpAffine(lv.img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                         borderValue=(border[2], border[1], border[0]))
    return cv2.cvtColor(out, cv2.COLOR_BGR2RGB)


def persp_matrix(tilt_x=0.0, tilt_y=0.0, f=1500.0, cx=W / 2, cy=H / 2, zoom=1.0):
    """3x3 homography that places a flat frame on a plane rotated about X (pitch) and Y (yaw) in 3D."""
    ca, sa = math.cos(tilt_x), math.sin(tilt_x)
    cb, sb = math.cos(tilt_y), math.sin(tilt_y)
    # R = Ry(b) @ Rx(a); columns r1, r2
    Rx = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]], np.float64)
    Ry = np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]], np.float64)
    R = Ry @ Rx
    r1, r2 = R[:, 0], R[:, 1]
    K = np.array([[f, 0, cx], [0, f, cy], [0, 0, 1]], np.float64)
    tcol = np.array([0.0, 0.0, 1.0]) - r1 * cx / f - r2 * cy / f
    B = np.stack([r1 / f, r2 / f, tcol], axis=1)
    M = K @ B
    if zoom != 1.0:
        S = np.array([[zoom, 0, cx * (1 - zoom)], [0, zoom, cy * (1 - zoom)], [0, 0, 1]], np.float64)
        M = S @ M
    return M


def warp_map_persp(name, cam: Cam, persp=None, border=(8, 18, 28), mask=False):
    """Warp a mosaic to WxH with an optional 3x3 perspective matrix applied after the camera affine.
    Returns RGB frame, and if mask=True also a uint8 mask (255 where the plane is visible)."""
    lv = level(name)
    A = cam.affine_to(lv)
    if persp is None:
        out = cv2.warpAffine(lv.img, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                             borderValue=(border[2], border[1], border[0]))
        rgb = cv2.cvtColor(out, cv2.COLOR_BGR2RGB)
        return (rgb, np.full((H, W), 255, np.uint8)) if mask else rgb
    M3 = np.asarray(persp, np.float64) @ np.vstack([A, [0.0, 0.0, 1.0]])
    out = cv2.warpPerspective(lv.img, M3, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT,
                              borderValue=(border[2], border[1], border[0]))
    rgb = cv2.cvtColor(out, cv2.COLOR_BGR2RGB)
    if not mask:
        return rgb
    src = np.full((lv.img.shape[0], lv.img.shape[1]), 255, np.uint8)
    m = cv2.warpPerspective(src, M3, (W, H), flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return rgb, m


# ------------------------------------------------------------------ vector geometry helpers
def catmull(keys, t):
    """Cubic Hermite interpolation. keys = [(t, v0, v1, ...), ...]. Extrapolates linearly."""
    ts = np.array([k[0] for k in keys], np.float64)
    vs = np.array([k[1:] for k in keys], np.float64)
    n = len(keys)
    if t <= ts[0]:
        if n < 2:
            return vs[0]
        slope = (vs[1] - vs[0]) / max(ts[1] - ts[0], 1e-6)
        return vs[0] + slope * (t - ts[0]) * 0.0  # clamp at ends
    if t >= ts[-1]:
        return vs[-1]
    i = int(np.searchsorted(ts, t, side="right") - 1)
    i = min(max(i, 0), n - 2)
    t0, t1 = ts[i], ts[i + 1]
    h = t1 - t0
    u = (t - t0) / h
    p0, p1 = vs[i], vs[i + 1]
    if n == 2:
        m0 = m1 = (p1 - p0) / h
    else:
        if i == 0:
            m0 = (p1 - p0) / h
        else:
            m0 = 0.5 * ((p1 - p0) / h + (p0 - vs[i - 1]) / (t0 - ts[i - 1]))
        if i + 2 >= n:
            m1 = (p1 - p0) / h
        else:
            m1 = 0.5 * ((vs[i + 2] - p1) / (ts[i + 2] - t1) + (p1 - p0) / h)
    h00 = 2 * u ** 3 - 3 * u ** 2 + 1
    h10 = u ** 3 - 2 * u ** 2 + u
    h01 = -2 * u ** 3 + 3 * u ** 2
    h11 = u ** 3 - u ** 2
    return h00 * p0 + h10 * h * m0 + h01 * p1 + h11 * h * m1


def cam_at(t, keys):
    """keys: [(t, lon, lat, z, rot), ...] -> Cam"""
    v = catmull(keys, t)
    return Cam(lon=float(v[0]), lat=float(v[1]), z=float(v[2]), rot=float(v[3]))


def cam_at5(t, keys):
    """keys: [(t, lon, lat, z, rot, cy), ...]"""
    v = catmull(keys, t)
    return Cam(lon=float(v[0]), lat=float(v[1]), z=float(v[2]), rot=float(v[3]), cy=float(v[4]))


# ------------------------------------------------------------------ Natural Earth
_COUNTRIES = None


def countries():
    global _COUNTRIES
    if _COUNTRIES is None:
        d = json.loads(NE.read_text())
        out = {}
        for f in d["features"]:
            nm = f["properties"].get("ADMIN") or f["properties"].get("NAME")
            g = f["geometry"]
            if g is None:
                continue
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            out[nm] = polys
        _COUNTRIES = out
    return _COUNTRIES


def country_rings(name):
    """List of (outer, [holes...]) in lon/lat."""
    return countries()[name]


def country_outer_rings(name, min_pts=4):
    return [np.asarray(poly[0], np.float64) for poly in countries()[name] if len(poly[0]) >= min_pts]


def dense_path(pts, step_deg=0.05):
    pts = np.asarray(pts, np.float64)
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(2, int(np.ceil(np.hypot(*(b - a)) / step_deg)))
        for u in np.linspace(0, 1, n, endpoint=False):
            out.append(a + (b - a) * u)
    out.append(pts[-1])
    return np.asarray(out)


def bezier_lonlat(p0, p1, bend=0.2, n=80):
    """Quadratic bezier in lon/lat with perpendicular bend as fraction of chord."""
    p0 = np.asarray(p0, np.float64); p1 = np.asarray(p1, np.float64)
    mid = (p0 + p1) / 2
    d = p1 - p0
    ctrl = mid + np.array([-d[1], d[0]]) * bend
    u = np.linspace(0, 1, n)[:, None]
    return (1 - u) ** 2 * p0 + 2 * (1 - u) * u * ctrl + u ** 2 * p1


# ------------------------------------------------------------------ globe
_TEX = None
_SPACE = None
_VIG = None
_GLOBE_CACHE = {}


def _load_texture():
    global _TEX
    if _TEX is None:
        p = ROOT.parent / "ukraine-war-short" / "assets" / "world_blue_marble.jpg"
        img = cv2.imread(str(p), cv2.IMREAD_COLOR)
        h, w = img.shape[:2]
        img = img[: int(h * 0.90), :]
        img = cv2.resize(img, (4096, 2048), interpolation=cv2.INTER_AREA)
        img = cv2.GaussianBlur(img, (0, 0), 0.5)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        _TEX = np.ascontiguousarray(img)
    return _TEX


def space_bg():
    global _SPACE
    if _SPACE is None:
        rng = np.random.default_rng(11)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        g = (yy / H)[..., None]
        bg = np.zeros((H, W, 3), np.float32)
        bg[:] = np.array([5, 7, 13], np.float32)
        bg += (1 - g) * np.array([4, 7, 14], np.float32)
        n = rng.normal(0, 1, (24, 14)).astype(np.float32)
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
        n = cv2.GaussianBlur(n, (0, 0), 40)
        n = np.clip(n * 1.4, -1, 1)
        bg += n[..., None] * np.array([7, 10, 20], np.float32)
        nstars = 600
        sx = rng.integers(0, W, nstars); sy = rng.integers(0, H, nstars)
        sb = rng.uniform(0.08, 0.9, nstars) ** 2.2
        tint = np.stack([0.85 + 0.15 * rng.random(nstars), 0.9 + 0.1 * rng.random(nstars), np.ones(nstars)], axis=1)
        for i in range(nstars):
            bg[sy[i], sx[i]] += sb[i] * tint[i] * 210
        _SPACE = np.clip(bg, 0, 255)
    return _SPACE


def vignette(strength=0.42):
    global _VIG
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        dx = (xx - W / 2) / (W / 2)
        dy = (yy - H / 2) / (H / 2)
        d = np.sqrt(dx * dx + dy * dy) / 1.414
        _VIG = (1.0 - 0.5 * np.clip((d - 0.32) / 0.68, 0, 1) ** 1.5).astype(np.float32)
    if strength == 1.0:
        return _VIG
    return 1.0 - (1.0 - _VIG) * strength / 0.5


def globe_project(lon, lat, lat0, lon0, R, cx, cy):
    lam = np.radians(np.asarray(lon, np.float64) - lon0)
    phi = np.radians(np.asarray(lat, np.float64))
    phi0 = math.radians(lat0)
    cosc = np.sin(phi0) * np.sin(phi) + np.cos(phi0) * np.cos(phi) * np.cos(lam)
    x = cx + R * np.cos(phi) * np.sin(lam)
    y = cy - R * (np.cos(phi0) * np.sin(phi) - np.sin(phi0) * np.cos(phi) * np.cos(lam))
    return x, y, cosc > 0.02


def render_globe(lon0, lat0, R, cx, cy, scale=1.0):
    tex = _load_texture()
    th, tw = tex.shape[:2]
    sw, sh = int(round(W * scale)), int(round(H * scale))
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    x = ((xx + 0.5) / scale - cx) / R
    y_up = (cy - (yy + 0.5) / scale) / R
    rho2 = x * x + y_up * y_up
    inside = rho2 <= 1.0
    rho = np.sqrt(np.clip(rho2, 0, 1))
    c = np.arcsin(np.clip(rho, 0, 1))
    phi0 = math.radians(lat0)
    sin_c, cos_c = np.sin(c), np.cos(c)
    with np.errstate(divide="ignore", invalid="ignore"):
        lat = np.arcsin(np.clip(cos_c * math.sin(phi0) + y_up * sin_c * math.cos(phi0) / np.maximum(rho, 1e-6), -1, 1))
        lon = math.radians(lon0) + np.arctan2(x * sin_c, rho * math.cos(phi0) * cos_c - y_up * math.sin(phi0) * sin_c)
    lat = np.where(rho < 1e-6, phi0, lat)
    lon = np.where(rho < 1e-6, math.radians(lon0), lon)
    v = ((90.0 - np.degrees(lat)) / 180.0 * th).astype(np.float32) % th
    u = (((np.degrees(lon) + 180.0) / 360.0 * tw) % tw).astype(np.float32)
    sample = cv2.remap(tex, u, v, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_WRAP)
    nz = np.sqrt(np.clip(1 - rho2, 0, 1))
    lx, ly, lz = -0.42, 0.55, 0.72
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    lambert = np.clip((x * lx + y_up * ly + nz * lz) / ln, 0, 1)
    shade = 0.36 + 0.86 * lambert ** 1.15
    globe = sample.astype(np.float32) * shade[..., None]
    limb = (1 - nz) ** 2.2
    globe += limb[..., None] * np.array([26, 62, 128], np.float32) * 0.55
    # warm highlight on the day side
    warm = np.clip(lambert - 0.55, 0, 1)[..., None]
    globe += warm * np.array([30, 18, 0], np.float32)
    halo = np.exp(-((rho - 1.0) / 0.030) ** 2) * (rho > 1.0)
    halo_layer = halo[..., None] * np.array([42, 110, 215], np.float32) * 1.05
    low = np.where(inside[..., None], globe, halo_layer)
    low = np.clip(low, 0, 255).astype(np.uint8)
    rgb = cv2.resize(low, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    lum = rgb.max(axis=2, keepdims=True)
    k = np.clip(lum / 10.0, 0, 1)
    out = rgb + (1 - k) * space_bg()
    out = out * np.array([0.98, 0.995, 1.025], np.float32)
    out *= (0.55 + 0.45 * vignette(1.0))[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


def globe_path(points_lonlat, lat0, lon0, R, cx, cy):
    """Project dense path, breaking at invisible parts. Returns list of Nx2 arrays and visible flags."""
    pts = np.asarray(points_lonlat, np.float64)
    x, y, vis = globe_project(pts[:, 0], pts[:, 1], lat0, lon0, R, cx, cy)
    out = []
    cur = []
    for i in range(len(x)):
        if vis[i]:
            cur.append((x[i], y[i]))
        else:
            if len(cur) > 1:
                out.append(np.asarray(cur, np.float32))
            cur = []
    if len(cur) > 1:
        out.append(np.asarray(cur, np.float32))
    return out
