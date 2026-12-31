#!/usr/bin/env python3
"""High-resolution, physically continuous 3D Earth camera for the satellite-map films.

A single perspective camera flies from deep space down to a tilted satellite view of the
target country — no cuts, no crossfades, no flattening to a 2D map. Surface sampling is
geographically registered across NASA Blue Marble, drifting clouds and the local Esri
World Imagery mosaic, so ground detail resolves naturally as the camera descends.
Satellites live in real 3D circular orbits around the planet and are projected with the
same camera (with true spherical occlusion and perspective scale).
"""
from __future__ import annotations

import math
from functools import lru_cache

import cv2
import numpy as np

from geo import W, H, ll2world, level

SPACE_ASSETS = None  # set by space.py


def _assets():
    global SPACE_ASSETS
    if SPACE_ASSETS is None:
        from pathlib import Path
        SPACE_ASSETS = Path(__file__).resolve().parent.parent / "assets" / "space"
    return SPACE_ASSETS


@lru_cache(maxsize=2)
def earth_texture():
    """Highest-resolution available NASA Blue Marble equirectangular texture (RGB uint8)."""
    p = _assets() / "world_blue_marble_hi.png"
    if not p.exists():
        p = _assets() / "world_blue_marble_4k.jpg"
    img = cv2.imread(str(p), cv2.IMREAD_COLOR)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    x = img.astype(np.float32) / 255.0
    lum = (0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2])[..., None]
    x = np.clip(lum + (x - lum) * 1.10, 0, 1)
    x = np.clip((x - 0.5) * 1.04 + 0.5, 0, 1)
    return np.ascontiguousarray((x * 255.0).astype(np.uint8))


@lru_cache(maxsize=2)
def cloud_alpha():
    from PIL import Image
    im = Image.open(_assets() / "fair_clouds_4k.png").convert("RGBA")
    return np.ascontiguousarray(np.asarray(im)[..., 3].astype(np.float32) / 255.0)


@lru_cache(maxsize=2)
def night_lights():
    img = cv2.imread(str(_assets() / "earth_lights_2048.png"), cv2.IMREAD_COLOR)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    return cv2.GaussianBlur(img, (0, 0), 0.6) * np.array([1.06, 0.86, 0.56], np.float32)


@lru_cache(maxsize=2)
def starfield():
    """Deep-space background shared with space.py (cached here for the Earth renderer)."""
    from space import space_frame
    return space_frame()


def unit_ll(lon_deg, lat_deg):
    lam, phi = math.radians(lon_deg), math.radians(lat_deg)
    return np.array([math.cos(phi) * math.cos(lam), math.cos(phi) * math.sin(lam), math.sin(phi)], np.float64)


SUN = unit_ll(68.0, 18.0)  # fixed ECEF sun direction: warm morning light from the Bay of Bengal side


class EarthCam:
    """Perspective camera flying above a unit-radius Earth.

    h     altitude above the surface point (Earth radii); h=3.2 -> whole planet, h=0.05 -> low orbit
    pitch angle from nadir (rad): 0 = straight down, ~1.0 = oblique tilted-3D with a horizon
    yaw   azimuth rotation of the camera plane (rad)
    fov   vertical field of view (deg)
    """

    def __init__(self, lon, lat, h, pitch=0.0, yaw=0.0, fov=48.0, cx=W / 2.0, cy=H / 2.0):
        self.lon, self.lat, self.h = float(lon), float(lat), max(0.004, float(h))
        self.pitch, self.yaw, self.fov = float(pitch), float(yaw), float(fov)
        self.cx, self.cy = float(cx), float(cy)
        self.focal = (H / 2.0) / math.tan(math.radians(fov) / 2.0)
        lam, phi = math.radians(self.lon), math.radians(self.lat)
        T = np.array([math.cos(phi) * math.cos(lam), math.cos(phi) * math.sin(lam), math.sin(phi)], np.float64)
        e = np.array([-math.sin(lam), math.cos(lam), 0.0], np.float64)
        n = np.array([-math.sin(phi) * math.cos(lam), -math.sin(phi) * math.sin(lam), math.cos(phi)], np.float64)
        cyaw, syaw = math.cos(self.yaw), math.sin(self.yaw)
        e2 = cyaw * e + syaw * n
        n2 = -syaw * e + cyaw * n
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        self.T, self.e, self.n = T, e2, n2
        self.C = (1.0 + self.h * cp) * T - self.h * sp * n2
        self.f = -cp * T + sp * n2           # forward (toward target)
        self.r = e2                           # screen right (east)
        self.u = np.cross(self.r, self.f)     # screen up (north)

    def project(self, P):
        """Project a 3D ECEF point -> (sx, sy, depth_z, pixels_per_unit)."""
        v = np.asarray(P, np.float64) - self.C
        z = float(np.dot(v, self.f))
        if z <= 1e-4:
            return None
        sc = self.focal / z
        sx = self.cx + float(np.dot(v, self.r)) * sc
        sy = self.cy - float(np.dot(v, self.u)) * sc
        return sx, sy, z, sc

    def occluded(self, P):
        """True when the segment camera -> P passes through the Earth before reaching P."""
        C = self.C
        d = np.asarray(P, np.float64) - C
        A = float(np.dot(d, d))
        B = 2.0 * float(np.dot(C, d))
        Cc = float(np.dot(C, C)) - 1.0
        disc = B * B - 4.0 * A * Cc
        if disc <= 0:
            return False
        t0 = (-B - math.sqrt(disc)) / (2.0 * A)
        return 0.0 < t0 < 1.0


@lru_cache(maxsize=8)
def _mosaic(name):
    lv = level(name)
    return lv.img, lv.ox, lv.oy, lv.z, lv.W, lv.H


def _sample_mosaic(lam_d, phi_d, name):
    """Sample an Esri mosaic at (lon,lat) arrays; returns RGB float and validity float."""
    lv = level(name)
    img, x0, y0, z, mw, mh = _mosaic(name)
    wx, wy = ll2world(lam_d, phi_d)
    n = float(2 ** z)
    u = (wx * n - x0).astype(np.float32)
    v = (wy * n - y0).astype(np.float32)
    valid = ((u >= 3) & (u < mw - 4) & (v >= 3) & (v < mh - 4)).astype(np.float32)
    rgb = cv2.remap(img, u, v, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    rgb = cv2.cvtColor(rgb, cv2.COLOR_BGR2RGB).astype(np.float32)
    return rgb, valid


def render_earth(cam: EarthCam, scale=1.0, clouds=0.85, cloud_rot=0.0, atmo=1.0, glint=0.5, night=1.0,
                 mosaic=None, mosaic_blend=None, supersample=1.0):
    """Render the Earth from cam. Returns 1920x1080 uint8 RGB (space background included).

    mosaic_blend: None -> automatic blend by altitude; 0..1 -> forced weight (for testing).
    """
    sw, sh = max(2, int(round(W * scale))), max(2, int(round(H * scale)))
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    fx = ((xx + 0.5) / scale - cam.cx) / cam.focal
    fy = (cam.cy - (yy + 0.5) / scale) / cam.focal
    d = (cam.f[None, None, :] + fx[..., None] * cam.r[None, None, :] + fy[..., None] * cam.u[None, None, :])
    d /= np.linalg.norm(d, axis=2, keepdims=True)
    C = cam.C
    b = d[..., 0] * C[0] + d[..., 1] * C[1] + d[..., 2] * C[2]
    c = float(np.dot(C, C)) - 1.0
    disc = b * b - c
    hit = disc > 0
    t = -b - np.sqrt(np.maximum(disc, 0))
    P = C[None, None, :] + t[..., None] * d
    P /= np.maximum(np.linalg.norm(P, axis=2, keepdims=True), 1e-9)

    # atmosphere halo for rays that miss the planet
    rho = np.sqrt(np.maximum(c, 0.0))
    halo = (np.exp(-((rho - 1.0) / 0.014) ** 2) + 0.30 * np.exp(-((rho - 1.0) / 0.062) ** 2)) * (~hit)
    # sun-side limb brightening (limb point closest to the ray)
    Plimb = C[None, None, :] - b[..., None] * d
    Plimb /= np.maximum(np.linalg.norm(Plimb, axis=2, keepdims=True), 1e-9)
    sun_limb = np.clip(Plimb[..., 0] * SUN[0] + Plimb[..., 1] * SUN[1] + Plimb[..., 2] * SUN[2], 0, 1)
    halo *= (0.22 + 0.78 * sun_limb)
    halo_layer = halo[..., None] * np.array([46.0, 116.0, 228.0], np.float32) * (1.15 * atmo)

    earth = earth_texture()
    cld = cloud_alpha()
    lts = night_lights()
    eh, ew = earth.shape[:2]
    ch, cw = cld.shape[:2]
    lh, lw = lts.shape[:2]

    lam = np.arctan2(P[..., 1], P[..., 0])
    phi = np.arcsin(np.clip(P[..., 2], -1, 1))
    lam_d, phi_d = np.degrees(lam), np.degrees(phi)
    u_e = ((lam_d + 180.0) / 360.0 * ew) % ew
    v_e = np.clip((90.0 - phi_d) / 180.0 * eh, 0, eh - 1)
    sample = cv2.remap(earth, u_e.astype(np.float32), v_e.astype(np.float32), cv2.INTER_LANCZOS4,
                       borderMode=cv2.BORDER_WRAP).astype(np.float32)

    # geographically registered high-resolution Esri satellite imagery resolves in on approach
    w_esri = np.zeros_like(rho)
    if mosaic is not None:
        if mosaic_blend is None:
            w0 = smooth01((-math.log(max(cam.h, 0.004)) - math.log(0.55)) / (math.log(4.2) - math.log(0.55)))
        else:
            w0 = float(mosaic_blend)
        if w0 > 0.002:
            esri_rgb, valid = _sample_mosaic(lam_d, phi_d, mosaic)
            # feather the edge of the mosaic so there is never a hard rectangular seam
            valid = cv2.GaussianBlur(valid, (0, 0), 3.0 / max(scale, 0.25))
            w_esri = np.clip(valid * w0, 0, 1)
            # Esri mosaic is already naturally graded; keep a light tone match with Blue Marble
            sample = sample * (1.0 - w_esri[..., None]) + esri_rgb * w_esri[..., None]

    ndotl = P[..., 0] * SUN[0] + P[..., 1] * SUN[1] + P[..., 2] * SUN[2]
    lambert = np.clip(ndotl, 0.0, 1.0)
    day = np.clip(lambert / 0.20, 0.0, 1.0)
    day = day * day * (3 - 2 * day)
    tw = np.exp(-((lambert - 0.11) / 0.09) ** 2)
    diffuse = 0.035 + 0.985 * (lambert ** 0.80)
    warm = np.stack([1.0 + 0.24 * tw, 1.0 - 0.16 * tw, 1.0 - 0.38 * tw], axis=-1)
    globe = sample * diffuse[..., None] * warm

    ca = np.zeros_like(rho)
    if clouds > 0.001:
        u_c = ((lam_d + cloud_rot + 180.0) / 360.0 * cw) % cw
        v_c = np.clip((90.0 - phi_d) / 180.0 * ch, 0, ch - 1)
        ca = cv2.remap(cld, u_c.astype(np.float32), v_c.astype(np.float32), cv2.INTER_LINEAR,
                       borderMode=cv2.BORDER_WRAP)
        ca = np.clip((ca - 0.04) * 1.30, 0, 1) * clouds * (1.0 - 0.55 * w_esri)
        cshade = (0.025 + 1.02 * (lambert ** 0.74))[..., None]
        ccol = np.array([247, 250, 255], np.float32) * cshade
        ccol *= np.stack([1.0 + 0.16 * tw, 1.0 - 0.10 * tw, 1.0 - 0.22 * tw], axis=-1)
        globe = globe * (1.0 - ca[..., None]) + ccol * ca[..., None]

    if night > 0.001:
        nf = np.clip((0.135 - lambert) / 0.135, 0, 1)
        nf = nf * nf * (3 - 2 * nf)
        if nf.max() > 0.004:
            u_l = ((lam_d + 180.0) / 360.0 * lw) % lw
            v_l = np.clip((90.0 - phi_d) / 180.0 * lh, 0, lh - 1)
            ls = cv2.remap(lts, u_l.astype(np.float32), v_l.astype(np.float32), cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_WRAP)
            ls = np.clip(ls * 2.5, 0, 1.5)
            globe += ls * (nf * (1 - 0.62 * ca) * night)[..., None] * 1.30
            globe += (nf * (1 - day))[..., None] * np.array([5, 9, 20], np.float32)

    if glint > 0.001:
        view = -d
        Hv = SUN[None, None, :] + view
        Hv /= np.maximum(np.linalg.norm(Hv, axis=2, keepdims=True), 1e-9)
        ndh = np.clip(P[..., 0] * Hv[..., 0] + P[..., 1] * Hv[..., 1] + P[..., 2] * Hv[..., 2], 0, 1)
        spec = ndh ** 90 * 1.2 + ndh ** 14 * 0.10
        ocean = np.clip((sample[..., 2] - sample[..., 0] * 1.03 - 6.0) / 34.0, 0, 1) * (0.35 + 0.65 * (1 - ca))
        globe += (spec * ocean * (0.25 + 0.75 * day) * glint)[..., None] * np.array([255, 238, 205], np.float32)

    # atmospheric scattering toward the horizon / limb of the planet
    ndotv = np.clip(-(P[..., 0] * d[..., 0] + P[..., 1] * d[..., 1] + P[..., 2] * d[..., 2]), 0, 1)
    limb = ((1.0 - ndotv) ** 3.2) * (0.30 + 0.70 * np.clip(lambert * 3.0 + 0.35, 0, 1))
    globe += limb[..., None] * np.array([40, 96, 196], np.float32) * (0.85 * atmo)

    # crisp but natural surface detail (mild clarity only where the surface is bright)
    globe = cv2.addWeighted(globe, 1.10, cv2.GaussianBlur(globe, (0, 0), 0.9), -0.10, 0)

    # antialiased horizon / limb: soft 1.2-px edge from the ray discriminant
    limb_px = 1.5 / max(scale, 0.25)
    edge = np.clip(disc / np.maximum(2.0 * math.sqrt(max(c, 1e-8)) * limb_px / cam.focal, 1e-8), 0, 1)
    edge = smooth01(edge) * hit
    low = globe * edge[..., None] + halo_layer * (1.0 - edge[..., None])
    low = np.clip(low, 0, 255).astype(np.uint8)
    if scale != 1.0:
        low = cv2.resize(low, (W, H), interpolation=cv2.INTER_CUBIC if scale > 0.6 else cv2.INTER_LINEAR)
    out = low.astype(np.float32)
    bg = starfield()
    lum = out.max(axis=2, keepdims=True)
    out += (1.0 - np.clip(lum / 10.0, 0, 1)) * bg
    from core import vignette
    out *= (0.72 + 0.28 * vignette(1.0))[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


def smooth01(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)
