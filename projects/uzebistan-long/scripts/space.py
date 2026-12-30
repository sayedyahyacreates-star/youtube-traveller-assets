#!/usr/bin/env python3
"""Space sequences for the Uzbekistan long-form film.

Realistic Earth (NASA Blue Marble texture, real cloud layer, city lights on the night side, ocean
sun-glint, atmosphere rim) + procedural satellites in orbit + space-to-tilted-map opening and
Earth -> Milky Way ending with satellites.
"""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from geo import *  # noqa
from core import *  # noqa

SPACE_ASSETS = ROOT / "assets" / "space"


# ------------------------------------------------------------------ starfield
@lru_cache(maxsize=2)
def space_frame(seed=5, variant=0):
    """1920x1080 deep-space background with stars + faint nebula (float32 RGB 0..255)."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = (yy / H)[..., None]
    bg = np.zeros((H, W, 3), np.float32)
    bg[:] = np.array([2.0, 3.0, 6.0], np.float32)
    bg += (1 - g) * np.array([1.5, 2.5, 6.0], np.float32)
    n = rng.normal(0, 1, (6, 10)).astype(np.float32)
    n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC)
    n = cv2.GaussianBlur(n, (0, 0), 120)
    n = (n - n.mean()) / (n.std() + 1e-6)
    n = np.clip(n * 0.7 + 0.15, 0, 1.3)
    for (sx, sy, col, sig) in ((520, 760, (4, 7, 16), 360), (1420, 250, (9, 5, 13), 300), (1080, 760, (2, 8, 11), 260)):
        cloud = np.exp(-(((xx - sx) ** 2 + (yy - sy) ** 2) / (2 * sig * sig)))
        bg += (cloud * n * 0.34)[..., None] * np.array(col, np.float32)[None, None, :]
    nstars = 1400
    sx = rng.integers(0, W, nstars)
    sy = rng.integers(0, H, nstars)
    sb = rng.uniform(0.05, 1.0, nstars) ** 2.6
    tint = np.stack([0.82 + 0.18 * rng.random(nstars), 0.88 + 0.12 * rng.random(nstars), 0.94 + 0.06 * rng.random(nstars)], axis=1)
    buf = np.zeros((H, W, 3), np.float32)
    for c in range(3):
        np.add.at(buf[..., c], (sy, sx), (sb * tint[:, c] * 235.0).astype(np.float32))
    bg += cv2.GaussianBlur(buf, (0, 0), 0.55) * 2.3
    return np.clip(bg, 0, 255)


# ------------------------------------------------------------------ textures
_EARTH = None
_CLOUD = None
_LIGHTS = None


def _earth():
    global _EARTH
    if _EARTH is None:
        img = cv2.imread(str(SPACE_ASSETS / "world_blue_marble_4k.jpg"), cv2.IMREAD_COLOR)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        # gentle contrast / saturation lift for a vivid but natural Blue Marble
        x = img.astype(np.float32) / 255.0
        lum = (0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2])[..., None]
        x = np.clip(lum + (x - lum) * 1.14, 0, 1)
        x = np.clip((x - 0.5) * 1.06 + 0.5, 0, 1)
        _EARTH = (x * 255.0).astype(np.uint8)
    return _EARTH


def _clouds():
    global _CLOUD
    if _CLOUD is None:
        from PIL import Image
        im = Image.open(SPACE_ASSETS / "fair_clouds_4k.png").convert("RGBA")
        _CLOUD = np.asarray(im)[..., 3].astype(np.float32) / 255.0
        _CLOUD = np.ascontiguousarray(_CLOUD)
    return _CLOUD


def _lights():
    global _LIGHTS
    if _LIGHTS is None:
        img = cv2.imread(str(SPACE_ASSETS / "earth_lights_2048.png"), cv2.IMREAD_COLOR)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
        # warm sodium-vapour tint, slightly blurred so individual pixels read as city clusters
        img = cv2.GaussianBlur(img, (0, 0), 0.6) * np.array([1.06, 0.86, 0.56], np.float32)
        _LIGHTS = img
    return _LIGHTS


def _space_bg_small():
    return None


# ------------------------------------------------------------------ globe render
def render_globe(lon0, lat0, R, cx, cy, scale=0.56, cloud_rot=0.0, sun=(-0.42, 0.52, 0.74), clouds=0.94,
                 night=1.0, glint=0.55, atmo=1.0, cloud_gain=1.0):
    """Realistic lit Earth. lon0/lat0 centre (deg), R radius (full-res px), cx/cy centre (full-res px).
    Returns 1920x1080 uint8 RGB."""
    earth = _earth()
    cld = _clouds()
    lts = _lights()
    eh, ew = earth.shape[:2]
    ch, cw = cld.shape[:2]
    lh, lw = lts.shape[:2]
    sw, sh = max(2, int(round(W * scale))), max(2, int(round(H * scale)))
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
        lam = np.arctan2(x * sin_c, rho * math.cos(phi0) * cos_c - y_up * math.sin(phi0) * sin_c)
    lat = np.where(rho < 1e-6, phi0, lat).astype(np.float32)
    lam = np.where(rho < 1e-6, 0.0, lam).astype(np.float32)
    lon_d = np.degrees(lam)
    lat_d = np.degrees(lat)
    # equirect sampling
    u_e = (((lon_d + lon0 + 180.0) / 360.0 * ew) % ew).astype(np.float32)
    v_e = np.clip(((90.0 - lat_d) / 180.0 * eh), 0, eh - 1).astype(np.float32)
    sample = cv2.remap(earth, u_e, v_e, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)

    nz = np.sqrt(np.clip(1.0 - rho2, 0, 1)).astype(np.float32)
    L = np.array(sun, np.float32)
    L /= np.linalg.norm(L)
    lambert = np.clip(x * L[0] + y_up * L[1] + nz * L[2], 0.0, 1.0)
    day = np.clip(lambert / 0.20, 0.0, 1.0)
    day = day * day * (3 - 2 * day)
    # warm twilight band
    tw = np.exp(-((lambert - 0.11) / 0.09) ** 2).astype(np.float32)
    diffuse = 0.035 + 0.985 * (lambert ** 0.80)
    warm = np.stack([1.0 + 0.24 * tw, 1.0 - 0.16 * tw, 1.0 - 0.38 * tw], axis=-1).astype(np.float32)
    globe = sample * diffuse[..., None] * warm

    # cloud layer
    if clouds > 0.001:
        u_c = (((lon_d + lon0 + cloud_rot + 180.0) / 360.0 * cw) % cw).astype(np.float32)
        v_c = np.clip(((90.0 - lat_d) / 180.0 * ch), 0, ch - 1).astype(np.float32)
        ca = cv2.remap(cld, u_c, v_c, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        ca = np.clip((ca - 0.04) * 1.35, 0.0, 1.0) * clouds * cloud_gain
        cshade = (0.025 + 1.02 * (lambert ** 0.74))[..., None]
        ccol = np.array([247, 250, 255], np.float32) * cshade * (0.86 + 0.14 * np.minimum(1.0, tw + 0.6))[..., None]
        ccol = ccol * np.stack([1.0 + 0.16 * tw, 1.0 - 0.10 * tw, 1.0 - 0.22 * tw], axis=-1).astype(np.float32)
        globe = globe * (1.0 - ca[..., None]) + ccol * ca[..., None]
    else:
        ca = np.zeros_like(rho)

    # city lights on the night side
    if night > 0.001:
        nf = np.clip((0.135 - lambert) / 0.135, 0.0, 1.0)
        nf = nf * nf * (3 - 2 * nf)
        if nf.max() > 0.004:
            u_l = (((lon_d + lon0 + 180.0) / 360.0 * lw) % lw).astype(np.float32)
            v_l = np.clip(((90.0 - lat_d) / 180.0 * lh), 0, lh - 1).astype(np.float32)
            ls = cv2.remap(lts, u_l, v_l, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            ls = np.clip(ls * 2.6, 0, 1.6)
            occ = (1.0 - 0.62 * ca)
            globe += ls * (nf * occ * night)[..., None] * 1.35
            # faint blue airglow on the night hemisphere so it is not dead black
            globe += (nf * (1 - day))[..., None] * np.array([5, 9, 20], np.float32)

    # ocean sun glint
    if glint > 0.001:
        Hv = L + np.array([0, 0, 1], np.float32)
        Hv /= np.linalg.norm(Hv)
        ndh = np.clip(x * Hv[0] + y_up * Hv[1] + nz * Hv[2], 0, 1)
        spec = ndh ** 90 * 1.2 + ndh ** 14 * 0.10
        ocean = np.clip((sample[..., 2] - sample[..., 0] * 1.03 - 6.0) / 34.0, 0.0, 1.0) * (0.35 + 0.65 * (1 - ca))
        globe += (spec * ocean * (0.25 + 0.75 * day) * glint)[..., None] * np.array([255, 238, 205], np.float32)

    # atmosphere limb glow inside the disc
    limb = ((1.0 - nz) ** 2.7) * (0.30 + 0.70 * np.clip(lambert * 3.0 + 0.35, 0, 1))
    globe += limb[..., None] * np.array([40, 96, 196], np.float32) * (0.95 * atmo)

    # outer halo
    halo = np.exp(-((rho - 1.0) / 0.016) ** 2) * (rho > 1.0)
    halo = halo + 0.34 * np.exp(-((rho - 1.0) / 0.060) ** 2) * (rho > 1.0)
    halo_layer = halo[..., None] * np.array([46, 116, 228], np.float32) * (1.18 * atmo)
    low = np.where(inside[..., None], globe, halo_layer)
    low = np.clip(low, 0, 255).astype(np.uint8)
    rgb = cv2.resize(low, (W, H), interpolation=cv2.INTER_CUBIC if R * scale > 30 else cv2.INTER_LINEAR).astype(np.float32)
    bg = space_frame()
    lum = rgb.max(axis=2, keepdims=True)
    k = np.clip(lum / 12.0, 0, 1)
    out = rgb + (1 - k) * bg
    out *= (0.62 + 0.38 * vignette(1.0))[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ satellites
def _rot(px, py, cx, cy, ang):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return int(round(cx + px * ca - py * sa)), int(round(cy + px * sa + py * ca))


def draw_sat(fr, x, y, s=1.0, ang=-24.0, alpha=1.0, beacon=0.0, kind=0):
    """Procedural ISS-like satellite (truss + 8 solar wings + modules) composited over fr (RGB uint8)."""
    if s <= 0.02 or alpha <= 0.004:
        return
    if not (-260 * s < x < W + 260 * s and -200 * s < y < H + 200 * s):
        return
    pad = int(max(24, 170 * s))
    x0, y0 = int(max(0, x - pad)), int(max(0, y - pad))
    x1, y1 = int(min(W, x + pad)), int(min(H, y + pad))
    if x1 <= x0 or y1 <= y0:
        return
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    ox, oy = x - x0, y - y0

    def poly(pts, col, a=1.0, outline=None, ow=1):
        p = np.array([_rot(px * s, py * s, ox, oy, ang) for px, py in pts], np.int32)
        overlay = np.zeros_like(reg)
        if outline is not None:
            cv2.fillPoly(overlay, [p], outline, lineType=cv2.LINE_AA)
            p2 = np.array([_rot((px + (0.9 if px > 0 else -0.9)) * s, py * s, ox, oy, ang) for px, py in pts], np.int32)
            cv2.fillPoly(overlay, [p2], col, lineType=cv2.LINE_AA)
        else:
            cv2.fillPoly(overlay, [p], col, lineType=cv2.LINE_AA)
        np.maximum(overlay, 0, out=overlay)
        return overlay, a

    def line(pts, col, w, a=1.0):
        p = np.array([_rot(px * s, py * s, ox, oy, ang) for px, py in pts], np.int32)
        overlay = np.zeros_like(reg)
        cv2.polylines(overlay, [p], False, col, max(1, int(round(w * s))), lineType=cv2.LINE_AA)
        return overlay, a

    # soft additive glow behind the craft
    yy, xx = np.mgrid[0:reg.shape[0], 0:reg.shape[1]].astype(np.float32)
    d2 = (xx - ox) ** 2 + (yy - oy) ** 2
    glow = np.exp(-d2 / (2 * (74 * s) ** 2)) * 0.16 + np.exp(-d2 / (2 * (22 * s) ** 2)) * 0.10
    reg += glow[..., None] * np.array([150, 190, 255], np.float32)

    layers = []
    # truss
    layers.append(line([(-150, 0), (150, 0)], (196, 204, 216), 5.0, 0.95))
    layers.append(line([(-150, -2), (150, -2)], (240, 244, 250), 1.6, 0.8))
    # solar array wings (4 pairs) — photovoltaics have a blue sheen
    for k in range(4):
        for side in (-1, 1):
            u0 = side * (52 + k * 24.5)
            u1 = u0 + side * 20.0
            ua, ub = min(u0, u1), max(u0, u1)
            # panel back / edge
            layers.append(poly([(ua, -58), (ub, -58), (ub, 58), (ua, 58)], (14, 24, 58), 0.96))
            for j in range(6):
                va = -56 + j * 19.0
                layers.append(poly([(ua + 1.5, va + 1.3), (ub - 1.5, va + 1.3), (ub - 1.5, va + 17.0), (ua + 1.5, va + 17.0)],
                                   (24 + 5 * (j % 2), 48 + 8 * (j % 2), 116 + 14 * (j % 3)), 0.96))
                layers.append(line([(ua + 2, va + 8.5), (ub - 2, va + 8.5)], (74, 108, 196), 1.2, 0.55))
            layers.append(line([(ua + 0.8, -58), (ua + 0.8, 58)], (130, 160, 215), 1.6, 0.75))
            layers.append(line([(ub - 0.8, -58), (ub - 0.8, 58)], (130, 160, 215), 1.6, 0.75))
            # bright glint line across panels
            layers.append(line([(ua + 1, -42), (ub - 1, -42)], (150, 188, 245), 2.0, 0.55))
    # radiator panels near centre
    for side in (-1, 1):
        layers.append(poly([(side * 34, -26), (side * 46, -26), (side * 46, 26), (side * 34, 26)], (222, 226, 232), 0.95))
        for j in range(4):
            layers.append(line([(side * 36, -22 + j * 15), (side * 44, -22 + j * 15)], (150, 158, 170), 1.2, 0.7))
    # central modules / pressurised cylinders
    layers.append(poly([(-24, -10), (24, -10), (24, 10), (-24, 10)], (206, 212, 222), 0.98))
    layers.append(poly([(-24, -10), (24, -10), (24, -4), (-24, -4)], (246, 248, 252), 0.9))
    layers.append(poly([(-24, 5), (24, 5), (24, 10), (-24, 10)], (128, 138, 154), 0.9))
    layers.append(poly([(-7, -28), (7, -28), (7, 28), (-7, 28)], (214, 219, 228), 0.98))
    layers.append(poly([(-7, -28), (7, -28), (7, -22), (-7, -22)], (246, 248, 252), 0.9))
    layers.append(line([(-24, -10), (-24, 10)], (90, 98, 112), 2.0, 0.8))
    layers.append(line([(24, -10), (24, 10)], (90, 98, 112), 2.0, 0.8))
    # small docked capsule at the bottom of the vertical module
    layers.append(poly([(-4.5, 28), (4.5, 28), (6, 36), (-6, 36)], (196, 186, 168), 0.96))
    # dish antenna
    layers.append(line([(0, -10), (0, -18)], (180, 186, 196), 1.6, 0.9))
    layers.append(poly([(-5, -22), (5, -22), (3, -18), (-3, -18)], (236, 236, 240), 0.95))

    for overlay, a in layers:
        m = overlay.max(axis=2) > 0
        reg[m] = reg[m] * (1 - a * alpha) + overlay[m] * (a * alpha)

    # navigation beacon blink
    if beacon > 0.02:
        bx, by = _rot(0, -22 * s, ox, oy, ang)
        yy2, xx2 = np.mgrid[0:reg.shape[0], 0:reg.shape[1]].astype(np.float32)
        g = np.exp(-(((xx2 - bx) ** 2 + (yy2 - by) ** 2) / (2 * (7 * s) ** 2)))
        reg += g[..., None] * np.array([255, 70, 50], np.float32) * (1.6 * beacon * alpha)
        bx2, by2 = _rot(150 * s, 0, ox, oy, ang)
        g2 = np.exp(-(((xx2 - bx2) ** 2 + (yy2 - by2) ** 2) / (2 * (5 * s) ** 2)))
        reg += g2[..., None] * np.array([120, 255, 170], np.float32) * (1.3 * (1 - beacon) * alpha)

    fr[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)


def orbit_sats(fr, t, cx, cy, R, phase=0.0, alpha=1.0, n=2, s=1.0, front=None, only_k=None, r_orb=(1.16, 1.32),
               incl=(0.34, -0.42), speed=(0.42, -0.55), beacon_t=0.0):
    """Satellites on tilted circular orbits around a globe at (cx,cy,R). front=True draws only the ones
    passing in front of the planet, False only those behind. Returns list of (x,y,front)."""
    out = []
    for k in range(n):
        if only_k is not None and k != only_k:
            continue
        a = phase + t * speed[k % len(speed)] + k * 2.15
        ro = r_orb[k % len(r_orb)]
        el = cx + R * ro * math.cos(a)
        ey = cy + R * ro * math.sin(a) * incl[k % len(incl)]
        depth = math.sin(a)  # >0 nearer the viewer
        infront = depth > 0
        if front is not None and infront != front:
            continue
        # occluded by the planet when behind and inside the disc
        if not infront and (el - cx) ** 2 + (ey - cy) ** 2 < (R * 0.985) ** 2:
            continue
        sc = s * (0.62 + 0.30 * (depth * 0.5 + 0.5)) * max(0.35, min(1.6, R / 520.0))
        ang = -30.0 + 16.0 * k + 8.0 * math.sin(a * 0.6 + k)
        beacon = 0.5 + 0.5 * math.sin(2 * math.pi * 1.35 * (t + beacon_t) + k * 1.7)
        beacon = max(0.0, beacon - 0.55) / 0.45
        draw_sat(fr, el, ey, s=sc, ang=ang, alpha=alpha, beacon=beacon, kind=k)
        out.append((el, ey, infront, sc))
    return out


# ------------------------------------------------------------------ globe fly (bell-shaped zoom blur)
def log_globe(t, keys):
    ks = [(k[0], k[1], k[2], math.log(k[3]), k[4], k[5], (k[6] if len(k) > 6 else 0.0)) for k in keys]
    v = catmull(ks, t)
    return dict(lon0=float(v[0]), lat0=float(v[1]), R=float(math.exp(v[2])), cx=float(v[3]), cy=float(v[4]),
                crot=float(v[5]))


def globe_fly(t, keys, defocus_lo=1050.0, defocus_hi=4400.0, max_defocus=22.0, max_zoom=0.11,
              zoom_in=None, zoom_out=None, scale=1.0, cloud_rot=0.0, **gl_kw):
    """Blue Marble globe with defocus + radial zoom blur. zoom_in=(a,b) ramps blur in, zoom_out=(a,b) ramps it out."""
    g = log_globe(t, keys)
    sc = scale * (0.56 if g["R"] < 700 else 0.56)
    gl = render_globe(g["lon0"], g["lat0"], g["R"], g["cx"], g["cy"], scale=sc, cloud_rot=g["crot"] + cloud_rot,
                      **gl_kw).astype(np.float32)
    u = smooth(ramp(math.log(max(g["R"], 1.0)), math.log(defocus_lo), math.log(defocus_hi)))
    zf = 0.0
    if zoom_in is not None:
        zf = max(zf, smooth(ramp(t, zoom_in[0], zoom_in[1])))
    if zoom_out is not None:
        zf = max(zf, smooth(ramp(t, zoom_out[0], zoom_out[1])))
        zf *= 1.0 - smooth(ramp(t, zoom_out[1], zoom_out[1] + (zoom_out[1] - zoom_out[0]) * 0.9))
    zamt = max(u, zf * 0.55)
    if zamt > 0.004:
        zb = max_zoom * zamt
        n = 7
        acc = np.zeros_like(gl)
        fx, fy = g["cx"], g["cy"]
        for i in range(n):
            s = 1.0 + zb * (i / (n - 1) - 0.5)
            M = np.array([[1 / s, 0, fx * (1 - 1 / s)], [0, 1 / s, fy * (1 - 1 / s)]], np.float32)
            acc += cv2.warpAffine(gl, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        gl = acc / n
    if u > 0.004:
        gl = cv2.GaussianBlur(gl, (0, 0), float(max_defocus * u))
    return gl, u, g


def space_blend(fg_fr, gl, w_fg, bloom=None, bloom_strength=0.0):
    out = fg_fr.astype(np.float32) * w_fg + gl * (1.0 - w_fg)
    if bloom is not None and bloom_strength > 0:
        pk = math.sin(math.pi * ramp(w_fg, 0.03, 0.97)) ** 2 * bloom_strength
        if pk > 0.004:
            out += bloom[..., None] * np.array([255.0, 214.0, 168.0], np.float32)[None, None, :] * pk
    return np.clip(out, 0, 255).astype(np.uint8)


@lru_cache(maxsize=6)
def bloom_mask(sig, cx=W / 2, cy=H / 2, sy=1.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + ((yy - cy) * sy) ** 2)
    return np.exp(-(d / sig) ** 2).astype(np.float32)


# ------------------------------------------------------------------ opening: Earth (clouds + satellites) -> tilted 3D map -> India
INTRO_GLOBE = [(0.00, 30.0, 12.0, 300.0, 960.0, 556.0, 0.0),
               (0.30, 44.0, 22.0, 318.0, 962.0, 552.0, 1.4),
               (0.56, 56.0, 32.0, 430.0, 955.0, 545.0, 3.4),
               (0.78, 62.0, 37.0, 760.0, 960.0, 540.0, 5.2),
               (0.96, 64.0, 40.0, 1500.0, 960.0, 540.0, 6.4),
               (1.14, 64.6, 41.4, 3100.0, 960.0, 540.0, 7.0),
               (1.34, 64.6, 41.8, 6400.0, 960.0, 540.0, 7.4)]

# map fly-around keys: (t, lon, lat, z, rot, tilt_x, tilt_y)
INTRO_MAP = [(0.52, 48.0, 36.0, 4.66, -0.045, 1.00, -0.30),
             (0.90, 54.0, 38.0, 4.82, -0.028, 0.72, 0.20),
             (1.30, 60.0, 40.2, 5.06, 0.020, 0.42, 0.08),
             (1.70, 63.6, 41.5, 5.25, 0.028, 0.18, 0.02),
             (2.08, 64.6, 41.8, 5.30, 0.0, 0.03, 0.0),
             (2.42, 64.6, 41.8, 5.30, 0.0, 0.0, 0.0),
             (5.80, 64.6, 41.8, 5.30, 0.0, 0.0, 0.0)]
INTRO_XF0, INTRO_XF1 = 0.80, 1.12      # globe -> tilted map crossfade
INTRO_TILT_END = 2.08
_MAP_XF0, _MAP_XF1 = 1.04, 1.22        # level crossfade (unused: intro stays on uzb5)


def _intro_map_raw(level, cam, tx, ty):
    if abs(tx) < 0.012 and abs(ty) < 0.012:
        return warp_map(level, cam)
    zoom = 1.0 + 1.10 * math.sin(abs(tx)) ** 1.12 + 0.50 * abs(ty)
    P = persp_matrix(tx, ty, f=1650.0, cx=W / 2, cy=H / 2, zoom=zoom)
    rgb, m = warp_map_persp(level, cam, P, mask=True)
    mm = cv2.GaussianBlur(m, (0, 0), 2.0).astype(np.float32) / 255.0
    dil = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    rim = cv2.GaussianBlur(((dil.astype(np.float32) - m.astype(np.float32)) / 255.0), (0, 0), 7.0)
    space = space_frame()
    out = rgb.astype(np.float32) * mm[..., None] + space * (1 - mm[..., None])
    out += rim[..., None] * np.array([64.0, 124.0, 232.0], np.float32) * 1.0
    return np.clip(out, 0, 255).astype(np.uint8)


def intro_aerial(t):
    """Tilted satellite-map fly-around that settles over Uzbekistan. Returns RGB uint8 (no captions/HUD)."""
    v = catmull(INTRO_MAP, t)
    lon, lat, z, rot, tx, ty = [float(x) for x in v]
    cam = Cam(lon=lon, lat=lat, z=z, rot=rot)
    return _intro_map_raw("uzb5", cam, tx, ty)


def intro_globe(t, sats=True):
    gl, u, g = globe_fly(t, INTRO_GLOBE, defocus_lo=760.0, defocus_hi=3200.0, max_defocus=14.0, max_zoom=0.10,
                         zoom_in=(0.50, 1.10), cloud_rot=0.0)
    if u > 0.01:
        gl = gl + bloom_mask(360.0 + 300.0 * u, g["cx"], g["cy"])[..., None] * np.array([15, 29, 56], np.float32) * (0.4 + u)
    fr = np.clip(gl, 0, 255).astype(np.uint8)
    if sats:
        # earth orbiters: behind the planet first, then in front
        orbit_sats(fr, t, g["cx"], g["cy"], g["R"], phase=0.6, alpha=1.0, n=2, s=1.0, front=False,
                   r_orb=(1.22, 1.36), incl=(0.36, -0.30), speed=(0.50, -0.42), beacon_t=0.0)
        # hero foreground satellite drifting across frame (in front of everything)
        if 0.02 < t < 1.30:
            sx = 250 + 2300 * (t - 0.02) / 1.28
            sy = 800 - 470 * (t - 0.02) / 1.28 + 40 * math.sin(t * 3.0)
            sc = 1.05 + 0.22 * math.sin(min(1.0, max(0.0, (t - 0.02) / 1.28)) * math.pi)
            a = smooth(ramp(t, 0.02, 0.16)) * (1.0 - smooth(ramp(t, 1.05, 1.30)))
            draw_sat(fr, sx, sy, s=sc, ang=-16.0 - 60 * t, alpha=a, beacon=1.0 if (int(t * 2.4) % 2 == 0) else 0.25)
        orbit_sats(fr, t, g["cx"], g["cy"], g["R"], phase=0.6, alpha=1.0, n=2, s=1.0, front=True,
                   r_orb=(1.22, 1.36), incl=(0.36, -0.30), speed=(0.50, -0.42), beacon_t=0.0)
    return fr


def space_intro(t, map_only_fn=None):
    """Frame for the opening. Before INTRO_XF0 only the globe; 0.80..1.12 blend globe into tilted map."""
    if t < 0.0:
        t = 0.0
    if t < INTRO_XF0:
        return intro_globe(t)
    air = intro_aerial(t)
    if t >= INTRO_XF1:
        return air
    gl = intro_globe(t).astype(np.float32)
    w_map = smooth(ramp(t, INTRO_XF0, INTRO_XF1))
    return space_blend(air, gl, w_map, bloom=bloom_mask(540.0, 960.0, 540.0), bloom_strength=0.24)


# ------------------------------------------------------------------ ending: CTA map -> Earth (satellites) -> Milky Way -> fade
OUT_START = 652.00
DURATION = 661.00
OUT_GLOBE = [(652.00, 64.6, 41.8, 2500.0, 960.0, 540.0, 8.0),
             (652.40, 62.0, 38.0, 1220.0, 960.0, 540.0, 9.0),
             (652.90, 56.0, 33.0, 700.0, 960.0, 540.0, 10.5),
             (653.60, 44.0, 24.0, 470.0, 960.0, 540.0, 12.5),
             (654.60, 28.0, 12.0, 315.0, 960.0, 540.0, 15.0),
             (655.80, 10.0, 2.0, 190.0, 960.0, 540.0, 17.5),
             (657.20, -8.0, -8.0, 108.0, 960.0, 540.0, 20.0),
             (658.60, -18.0, -12.0, 58.0, 960.0, 540.0, 22.0),
             (660.00, -22.0, -14.0, 30.0, 960.0, 540.0, 23.0),
             (661.00, -23.0, -15.0, 22.0, 960.0, 540.0, 23.5)]
OUT_XF0, OUT_XF1 = 652.00, 652.66       # map -> space/globe crossfade
MILKY = None
MILKY_S = 0.6667     # 5760x3240 plate -> a=0.72 at s=1.08 covers the 1920x1080 frame


@lru_cache(maxsize=2)
def _milky():
    global MILKY
    if MILKY is None:
        img = cv2.imread(str(SPACE_ASSETS / "milkyway.jpg"), cv2.IMREAD_COLOR)
        MILKY = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32)
    return MILKY


_GRID = None


def _grid():
    global _GRID
    if _GRID is None:
        _GRID = np.mgrid[0:H, 0:W].astype(np.float32)
    return _GRID


def milky_view(s, gcx, gcy):
    """Sample the Milky Way plate scaled by s with plate center at (gcx, gcy)."""
    img = _milky()
    a = s * MILKY_S
    M = np.array([[a, 0, gcx - a * img.shape[1] / 2.0], [0, a, gcy - a * img.shape[0] / 2.0]], np.float32)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    if s > 1.10:
        out = cv2.GaussianBlur(out, (0, 0), float((s - 1.08) * 5.2))
    return out


def outro_map():
    """Hero satellite-map frame used under the CTA and for the map -> Earth lift-off."""
    from lkit import mapshot
    from scenekit import CHN_GOLD
    cam = Cam(lon=63.2, lat=42.4, z=5.32)
    fr = mapshot("uzb5", cam, dict(CHN_GOLD, outline_glow=12.0), dark=0.10, border_alpha=0.24,
                 clouds=1.0, cloud_t=0.0, cloud_amt=0.16, cloud_zoom=2.9, cloud_lon=64.0, cloud_lat=42.0)
    return fr


def space_outro(t, map_fr=None):
    """From OUT_START: CTA map pulls back into Earth (clouds + satellites), Earth shrinks to a point on a
    spiral arm, Milky Way emerges, satellites drift past, fade to black."""
    if t < OUT_START:
        return map_fr
    gl, u, g = globe_fly(min(t, OUT_START + 8.0), OUT_GLOBE, defocus_lo=760.0, defocus_hi=4600.0, max_defocus=13.0, max_zoom=0.085,
                         zoom_in=(OUT_XF0, OUT_XF0 + 0.28), zoom_out=(OUT_XF0 + 0.80, OUT_XF0 + 1.55),
                         cloud_rot=0.0)
    gl = gl.astype(np.float32)
    # satellites orbiting the receding Earth (behind, then in front)
    tmp = np.clip(gl, 0, 255).astype(np.uint8)
    sat_a = smooth(ramp(t, OUT_START + 0.25, OUT_START + 0.7)) * (1.0 - smooth(ramp(t, OUT_START + 3.6, OUT_START + 4.4)))
    if sat_a > 0.004:
        orbit_sats(tmp, t, g["cx"], g["cy"], g["R"], phase=1.1, alpha=sat_a, n=2, s=1.0, front=False,
                   r_orb=(1.24, 1.40), incl=(0.34, -0.30), speed=(0.46, -0.40))
        orbit_sats(tmp, t, g["cx"], g["cy"], g["R"], phase=1.1, alpha=sat_a, n=2, s=1.0, front=True,
                   r_orb=(1.24, 1.40), incl=(0.34, -0.30), speed=(0.46, -0.40))
    gl = tmp.astype(np.float32)

    # galaxy grows around Earth's position on an arm
    # plate (5760x3240) is built around the Earth point on an outer arm of M101: at s=1.08 (a=0.72) the
    # Earth point (plate 3430,1150) sits at screen centre and the nucleus (plate 2841,1647) lower-left
    e = ease_io(ramp(t, OUT_START + 3.15, OUT_START + 6.05))
    s = 4.9 + (1.08 - 4.9) * e
    s *= 1.0 + 0.045 * ramp(t, OUT_START + 6.05, DURATION)
    gcx = 960.0 + (564.0 - 960.0) * s / 1.08
    gcy = 540.0 + (878.0 - 540.0) * s / 1.08
    milky = milky_view(s, gcx, gcy)
    ga = smooth(ramp(t, OUT_START + 3.00, OUT_START + 4.70))
    space = space_frame()
    out = space * (1.0 - ga) + (space * 0.15 + milky * 1.0) * ga

    # Earth disc (geometric mask so the globe frame's own dark background never leaks into the galaxy)
    yy, xx = _grid()
    rr_ = np.sqrt((xx - g["cx"]) ** 2 + (yy - g["cy"]) ** 2)
    _u = np.clip((rr_ - g["R"] * 0.985) / max(1.0, g["R"] * 0.06), 0, 1)
    kg = (1.0 - _u * _u * (3.0 - 2.0 * _u))[..., None]
    ea = 1.0 - smooth(ramp(t, OUT_START + 4.15, OUT_START + 5.35))
    out = out * (1 - ea * kg) + gl * ea * kg

    # foreground hero satellite drifting across the galaxy
    if OUT_START + 2.8 < t < OUT_START + 7.0:
        fr = np.clip(out, 0, 255).astype(np.uint8)
        uu = (t - (OUT_START + 2.8)) / 4.2
        sx = 1720 - 1250 * ease_io(uu) + 60
        sy = 190 + 300 * ease_io(uu)
        a = smooth(ramp(uu, 0.0, 0.14)) * (1.0 - smooth(ramp(uu, 0.82, 1.0)))
        draw_sat(fr, sx, sy, s=0.62 + 0.34 * math.sin(uu * math.pi), ang=-22.0 + 26.0 * uu, alpha=a * 0.92,
                 beacon=1.0 if (int(t * 2.2) % 2 == 0) else 0.2)
        out = fr.astype(np.float32)

    # bright point + lens bloom once Earth has shrunk to a dot
    if t > OUT_START + 1.8:
        pr = max(1.6, min(9.0, g["R"] * 0.14))
        yy, xx = _grid()
        d2 = (xx - 960.0) ** 2 + (yy - 540.0) ** 2
        dot = (np.exp(-d2 / (2 * pr * pr)) * 1.25 + np.exp(-d2 / (2 * (pr * 4.6) ** 2)) * 0.30)
        dot = dot * smooth(ramp(t, OUT_START + 1.8, OUT_START + 3.0)) * (1.0 - 0.80 * smooth(ramp(t, OUT_START + 5.4, OUT_START + 7.2)))
        out = out + dot[..., None] * np.array([170, 210, 255], np.float32)

    # map -> space crossfade
    if t < OUT_XF1 and map_fr is not None:
        wm = smooth(ramp(t, OUT_XF0, OUT_XF1))
        out = map_fr.astype(np.float32) * (1 - wm) + out * wm
        pk = math.sin(math.pi * wm) ** 2 * 0.22
        if pk > 0.004:
            out = out + bloom_mask(520.0, 960.0, 540.0)[..., None] * np.array([255.0, 214.0, 168.0], np.float32) * pk
    # final fade to black
    fa = 1.0 - smooth(ramp(t, DURATION - 1.25, DURATION - 0.08))
    return np.clip(out * fa, 0, 255).astype(np.uint8)
