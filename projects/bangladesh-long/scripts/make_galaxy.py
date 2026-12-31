#!/usr/bin/env python3
"""Procedural Milky Way-style barred spiral galaxy (16:9 plate) for the ending zoom-out.
Writes assets/space/milkyway.jpg (2880x1620) and a small preview time/galaxy_preview.jpg."""
from __future__ import annotations

from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "space"
OUT.mkdir(parents=True, exist_ok=True)
GW, GH = 2880, 1620


def render():
    rng = np.random.default_rng(20261229)
    cx, cy = GW * 0.50, GH * 0.50
    S = 1.50
    yy, xx = np.mgrid[0:GH, 0:GW].astype(np.float32)
    dx = (xx - cx) / (GH * 0.5)
    dy = (yy - cy) / (GH * 0.5)

    # ---------------- deep space background
    bg = np.zeros((GH, GW, 3), np.float32)
    bg[..., 0] = 3.0
    bg[..., 1] = 3.6
    bg[..., 2] = 6.0
    # faint large-scale nebula clouds (blue / violet / a touch of teal)
    for sig, col, amp, ox, oy in ((0.50, (10, 20, 46), 0.85, -0.55, 0.28), (0.42, (26, 14, 40), 0.8, 0.56, -0.24),
                                  (0.36, (8, 28, 36), 0.6, 0.34, 0.44), (0.48, (20, 14, 28), 0.7, -0.58, -0.38)):
        n = rng.normal(0, 1, (7, 12)).astype(np.float32)
        n = cv2.resize(n, (GW, GH), interpolation=cv2.INTER_CUBIC)
        n = cv2.GaussianBlur(n, (0, 0), 70)
        n = (n - n.mean()) / (n.std() + 1e-6)
        n = np.clip(n * 0.8 + 0.25, 0, 1.6)
        cloud = np.exp(-(((dx - ox) ** 2 + ((dy - oy) * 1.25) ** 2) / (2 * sig * sig)))
        bg += (cloud * n * amp)[..., None] * np.array(col, np.float32)[None, None, :]

    # ---------------- galaxy accumulators
    acc = np.zeros((GH, GW, 3), np.float32)      # stars
    dust = np.zeros((GH, GW), np.float32)        # absorbing lanes
    halo = np.zeros((GH, GW, 3), np.float32)     # smooth glow

    def splat(px, py, col, w):
        xi = np.clip(np.round(px).astype(np.int32), 0, GW - 1)
        yi = np.clip(np.round(py).astype(np.int32), 0, GH - 1)
        for c in range(3):
            np.add.at(acc[..., c], (yi, xi), (w * col[:, c]).astype(np.float32))

    # geometry helper: slight inclination squash of the disk (face-on-ish, 0.86)
    sq = 0.86
    ang = np.radians(-24.0)
    ca, sa = np.cos(ang), np.sin(ang)

    def rot(x, y):
        return x * ca - y * sa, x * sa + y * ca

    # ---------------- bulge + bar
    n = 90000
    g = rng.normal(0, 1, n)
    r = np.abs(g) ** 1.35 * 46.0
    th = rng.uniform(0, 2 * np.pi, n)
    bx = r * np.cos(th) * 1.55
    by = r * np.sin(th) * 0.92
    # bar: elongated, slightly boxy/peanut
    nb = 70000
    u = rng.normal(0, 1, nb)
    t = np.clip(u * 0.42, -1, 1)
    bxx = t * 285.0 + rng.normal(0, 16, nb)
    byy = (rng.normal(0, 1, nb) * 34.0) * (1.0 - 0.45 * np.abs(t)) + 16.0 * np.sin(t * np.pi)
    rb = np.hypot(bxx / 1.0, byy)
    x0, y0 = rot(np.concatenate([bx, bxx]), np.concatenate([by, byy]) * sq)
    rr = np.hypot(x0, y0)
    warm = np.array([1.0, 0.86, 0.66], np.float32)
    corew = np.exp(-rr / 130.0)
    col = warm[None, :] * (0.72 + 0.28 * np.exp(-rr / 60.0))[:, None]
    w = (0.46 * np.exp(-rr / 150.0) + 0.16 * np.exp(-rr / 420.0)) * rng.uniform(0.55, 1.15, len(rr))
    splat(cx + x0 * S, cy + y0 * S, col, w)

    # ---------------- spiral arms (2 major + 2 minor)
    def arm(npts, phase, r0, b, thmax, bright, minor=False):
        th = rng.uniform(0.0, thmax, npts) ** 0.92
        rr = r0 * np.exp(b * th) * (1 + rng.normal(0, 0.035, npts))
        spread = (3.5 + rr * 0.052) * (0.72 if minor else 1.0)
        # split particles: along arm + perpendicular scatter
        ox = rng.normal(0, 1, npts) * spread
        oy = rng.normal(0, 1, npts) * spread * 0.85
        x = rr * np.cos(th + phase) + ox * np.cos(th + phase + np.pi / 2)
        y = rr * np.sin(th + phase) + oy * np.sin(th + phase + np.pi / 2)
        x, y = rot(x, y * sq)
        rloc = np.hypot(x, y)
        # colour: warm inside -> blue-white outside
        ucol = np.clip((rloc - 90.0) / 520.0, 0, 1)[:, None]
        c_in = np.array([1.0, 0.90, 0.74], np.float32)
        c_out = np.array([0.54, 0.72, 1.0], np.float32)
        col = c_in[None, :] * (1 - ucol) + c_out[None, :] * ucol
        base = bright * (0.55 if minor else 1.0)
        fade = np.exp(-np.clip((th - thmax * 0.72) / (thmax * 0.26), 0, None) ** 2)
        w = base * (0.45 + 0.55 * fade) * (0.55 + 0.75 * np.exp(-rloc / 700.0)) * rng.uniform(0.4, 1.25, len(rr))
        splat(cx + x * S, cy + y * S, col, w)
        # star-forming knots (pink HII) and young blue clusters along arm
        nk = int(npts * 0.05)
        tk = rng.uniform(0.25, thmax * 0.98, nk)
        rk = r0 * np.exp(b * tk)
        kx = rk * np.cos(tk + phase) + rng.normal(0, 1, nk) * (3 + rk * 0.02)
        ky = rk * np.sin(tk + phase) + rng.normal(0, 1, nk) * (3 + rk * 0.02)
        kx, ky = rot(kx, ky * sq)
        pink = rng.random(nk) < 0.45
        ck = np.where(pink[:, None], np.array([1.0, 0.42, 0.52], np.float32), np.array([0.55, 0.72, 1.0], np.float32))
        splat(cx + kx * S, cy + ky * S, ck, base * 0.34 * rng.uniform(0.5, 1.4, nk))
        # dust lane: inner edge of the arm, brown absorbing particles
        nd = int(npts * 0.30)
        td = rng.uniform(0.08, thmax * 0.95, nd)
        rd = r0 * np.exp(b * td) * (0.80 + rng.normal(0, 0.02, nd))
        sp = 2.0 + rd * 0.016
        dxp = rd * np.cos(td + phase) + rng.normal(0, 1, nd) * sp
        dyp = rd * np.sin(td + phase) + rng.normal(0, 1, nd) * sp * 0.8
        dxp, dyp = rot(dxp, dyp * sq)
        fade_d = np.exp(-np.clip((td - thmax * 0.72) / (thmax * 0.26), 0, None) ** 2)
        dd = (0.35 if minor else 1.0) * (0.5 + 0.5 * fade_d)
        di = np.clip(np.round(cy + dyp * S).astype(np.int32), 0, GH - 1)
        dj = np.clip(np.round(cx + dxp * S).astype(np.int32), 0, GW - 1)
        np.add.at(dust, (di, dj), (0.055 * dd).astype(np.float32))

    arm(300000, 0.00, 118.0, 0.255, 6.25, 0.23)
    arm(300000, np.pi, 118.0, 0.255, 6.25, 0.23)
    arm(150000, np.pi * 0.52, 150.0, 0.245, 5.6, 0.20, minor=True)
    arm(150000, np.pi * 1.52, 150.0, 0.245, 5.6, 0.20, minor=True)

    # ---------------- smooth glows (analytic)
    rg = np.hypot(dx, dy * 1.08) / S
    halo += (np.exp(-(rg / 0.050) ** 1.25) * 0.50)[..., None] * np.array([1.0, 0.88, 0.68], np.float32)
    halo += (np.exp(-(rg / 0.16) ** 1.1) * 0.12)[..., None] * np.array([1.0, 0.80, 0.60], np.float32)
    # slightly elongated bar glow
    ex = (dx * ca + dy * sa) / S
    ey = ((-dx * sa + dy * ca) / sq) / S
    bar_g = np.exp(-(((ex / 0.235) ** 2 + (ey / 0.070) ** 2) ** 0.62) * 2.6)
    halo += (bar_g * 0.20)[..., None] * np.array([1.0, 0.86, 0.66], np.float32)
    # overall cool disk glow
    halo += (np.exp(-(rg / 0.46) ** 1.6) * 0.028)[..., None] * np.array([0.55, 0.70, 1.0], np.float32)

    # ---------------- splat buffers -> smooth + sharp layers
    acc_soft = cv2.GaussianBlur(acc, (0, 0), 1.15)
    acc_wide = cv2.GaussianBlur(acc, (0, 0), 4.0)
    dust_b = cv2.GaussianBlur(dust, (0, 0), 5.0)
    dust_w = cv2.GaussianBlur(dust, (0, 0), 14.0)
    light = acc_soft * 1.0 + acc_wide * 1.15 + cv2.GaussianBlur(acc, (0, 0), 16.0) * 1.5 + halo
    # dust absorbs (darker + slightly reddened)
    absorb = 1.0 - np.clip(dust_b * 0.95 + dust_w * 0.55, 0, 0.84)
    tint = np.stack([0.82 + 0.18 * absorb, 0.66 + 0.34 * absorb, 0.50 + 0.50 * absorb], axis=-1)
    light = light * absorb[..., None]
    light = light * tint + light * (1 - tint) * 0.35

    # ---------------- background star field (over the whole plate)
    stars = np.zeros((GH, GW, 3), np.float32)
    ns = 5200
    sx = rng.uniform(0, GW, ns).astype(np.int32)
    sy = rng.uniform(0, GH, ns).astype(np.int32)
    sb = rng.uniform(0.05, 1.0, ns) ** 3.2 * 2.4
    st = np.stack([0.82 + 0.18 * rng.random(ns), 0.86 + 0.14 * rng.random(ns), np.ones(ns)], axis=1)
    for c in range(3):
        np.add.at(stars[..., c], (sy, sx), (sb * st[:, c]).astype(np.float32))
    stars = cv2.GaussianBlur(stars, (0, 0), 0.62) * 5.2
    # a few brighter stars with soft glow
    nbig = 70
    bx2 = rng.uniform(0, GW, nbig).astype(np.int32)
    by2 = rng.uniform(0, GH, nbig).astype(np.int32)
    bb = rng.uniform(0.5, 2.4, nbig)
    big = np.zeros((GH, GW, 3), np.float32)
    for c in range(3):
        np.add.at(big[..., c], (by2, bx2), (bb * (0.86 + 0.14 * rng.random(nbig))).astype(np.float32))
    big = cv2.GaussianBlur(big, (0, 0), 1.5) * 14.0 + cv2.GaussianBlur(big, (0, 0), 5.0) * 22.0

    # stars are dimmed behind the galaxy bulge
    occult = 1.0 - 0.86 * np.exp(-(rg / 0.30) ** 1.5)
    field = (stars + big) * occult[..., None]

    print("pctl light", np.percentile(light, [50, 90, 99, 99.9]), "dust", np.percentile(dust_b, [50, 90, 99]), "field", np.percentile(field, [50, 99]), flush=True)
    # ---------------- tone map & grade
    lin = (bg / 255.0) * 1.0 + (field + light) * 1.05
    m = np.maximum(lin.max(axis=-1, keepdims=True), 1e-5)
    x = lin * ((1.0 - np.exp(-m * 1.25)) / m)
    x = np.clip(x, 0, 1) ** 0.92
    # gentle warm core / cool outer tint
    x[..., 0] *= 1.0 + 0.05 * np.exp(-(rg / 0.20) ** 2)
    x[..., 2] *= 1.0 + 0.06 * np.clip((rg - 0.25) / 0.5, 0, 1)
    # gentle vignette so edges fall into space
    vg = 1.0 - 0.34 * np.clip((np.hypot(dx * 0.82, dy) - 0.55) / 0.75, 0, 1) ** 1.5
    x = x * vg[..., None]
    out = (np.clip(x, 0, 1) * 255.0 + 0.5).astype(np.uint8)
    return out


def _stats():
    return None


if __name__ == "__main__":
    img = render()
    cv2.imwrite(str(OUT / "milkyway.jpg"), cv2.cvtColor(img, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 94])
    prev = cv2.resize(cv2.cvtColor(img, cv2.COLOR_RGB2BGR), (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(ROOT / "time" / "galaxy_preview.jpg"), prev, [cv2.IMWRITE_JPEG_QUALITY, 90])
    print("galaxy done", img.shape, "mean", img.mean())
