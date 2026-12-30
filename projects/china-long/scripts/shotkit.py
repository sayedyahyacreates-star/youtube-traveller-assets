#!/usr/bin/env python3
"""Reusable building blocks shared by the India shot modules (shots_a..e)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from gkit import *  # noqa
from gkit import ev  # noqa
import space as sp  # noqa

# ------------------------------------------------------------------ palette extras
CORAL = (255, 120, 96)
SKY = (120, 196, 255)
MINT = (110, 240, 185)
CREAM = (255, 236, 204)


def sm(t, a, b):
    return smooth(ramp(t, a, b))


WIDE_LEVEL = "chn5"
WIDE_CX, WIDE_CY = 960, 548


def wcam(lon=103.7, lat=35.6, z=4.86, rot=0.0, cx=WIDE_CX, cy=WIDE_CY, level=WIDE_LEVEL):
    """Whole-China framing on the wide mosaic (all of China inside the frame, text sits on scrims)."""
    return mcam(level, lon, lat, z, rot, cx=cx, cy=cy)


def wck(keys, t, level=WIDE_LEVEL, cx=WIDE_CX, cy=WIDE_CY):
    return ck(level, keys, t, cx=cx, cy=cy)


def wmap(level, cam, ind=GOLD_MAP, dark=0.12, **kw):
    """mapshot with China-wide cloud defaults."""
    kw.setdefault("clouds", 0.5)
    kw.setdefault("cloud_amt", 0.10)
    kw.setdefault("cloud_zoom", 1.5)
    kw.setdefault("cloud_lon", 104.0)
    kw.setdefault("cloud_lat", 35.0)
    return mapshot(level, cam, ind, dark=dark, **kw)


class FixedCam:
    """Pseudo camera projecting fixed local offsets (for anchored pops on non-map overlays)."""

    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)

    def project(self, u, v):
        return self.x + u, self.y + v


class BoxCam:
    """Pseudo camera mapping (u, v) in 0..1 to a rectangle (for anchored pops on cards/schematics)."""

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.x1, self.y1 = map(float, (x0, y0, x1, y1))

    def project(self, u, v):
        return self.x0 + (self.x1 - self.x0) * u, self.y0 + (self.y1 - self.y0) * v


# ------------------------------------------------------------------ Moon disc (illustrative, procedural)
_MOON_CRATERS = [(-0.02, 0.02, 0.24), (-0.36, -0.22, 0.13), (0.30, 0.26, 0.16), (-0.26, 0.40, 0.10), (0.44, -0.30, 0.09),
                 (0.10, -0.52, 0.075), (-0.56, 0.14, 0.085), (0.56, 0.06, 0.065), (-0.12, -0.30, 0.06),
                 (0.24, 0.55, 0.07), (-0.42, 0.05, 0.05)]


def moon_disc(fr, cx, cy, r, alpha=1.0, glow=0.6, light=(-0.46, -0.42)):
    """Shaded procedural full Moon (illustrative plate; not a photograph)."""
    if alpha <= 0.004 or r < 4:
        return
    if glow > 0.01:
        halo(fr, cx, cy, int(r * 1.9), (120, 160, 235), 0.085 * alpha * glow)
    x0, x1 = int(max(0, cx - r - 2)), int(min(W, cx + r + 3))
    y0, y1 = int(max(0, cy - r - 2)), int(min(H, cy + r + 3))
    if x1 <= x0 or y1 <= y0:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    u = (xx - cx) / r
    v = (yy - cy) / r
    d = np.sqrt(u * u + v * v)
    disc = np.clip((1.0 - d) * r / 1.6, 0, 1)
    nz = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
    l = np.clip(light[0] * u + light[1] * v + 0.80 * nz, 0, 1) ** 0.85
    base = 0.13 + 0.87 * l
    col = np.stack([base * 0.86, base * 0.90, base * 0.97], -1)
    for (cu, cv, cr) in ((-0.20, -0.26, 0.36), (0.26, -0.12, 0.27), (0.04, 0.30, 0.24), (-0.46, 0.30, 0.18)):
        col *= (1 - 0.24 * np.exp(-(((u - cu) ** 2 + (v - cv) ** 2) / (cr * cr)))[..., None])
    for (cu, cv, cr) in _MOON_CRATERS:
        dd = np.sqrt((u - cu) ** 2 + (v - cv) ** 2)
        m = np.clip((cr - dd) / (cr * 0.30 + 1e-3), 0, 1)
        rim = np.exp(-((dd - cr) / (cr * 0.20 + 1e-3)) ** 2)
        col *= (1 - 0.26 * m[..., None])
        col += (0.14 * rim * l)[..., None]
    col = np.clip(col, 0, 1.2)
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    aa = disc[..., None] * alpha
    reg = reg * (1 - aa) + col * 255.0 * aa
    fr[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ country silhouettes (cards)
def silhouette(fr, cx, cy, width, name, col=GOLD, fill_a=0.16, hatch_a=0.0, outline_a=0.95, lw=4.5, alpha=1.0,
               core=None, glow=12.0, hatch_spacing=16.0):
    """Draw a country polygon (Natural Earth) scaled to `width` px, centred at (cx, cy). Returns height."""
    if alpha <= 0.004:
        return 0.0
    rings_ = country_outer_rings(name)
    main = max(rings_, key=lambda rr: (rr[:, 0].max() - rr[:, 0].min()) * (rr[:, 1].max() - rr[:, 1].min()))
    lon0, lon1 = float(main[:, 0].min()), float(main[:, 0].max())
    lat0, lat1 = float(main[:, 1].min()), float(main[:, 1].max())
    latm = (lat0 + lat1) / 2.0
    kx = math.cos(math.radians(latm)) * (lon1 - lon0)
    ky = (lat1 - lat0)
    s = width / kx
    h = ky * s
    for ring in rings_:
        if ring[:, 0].max() < lon0 - 1.6 or ring[:, 0].min() > lon1 + 1.6 or ring[:, 1].max() < lat0 - 1.6 \
                or ring[:, 1].min() > lat1 + 1.6:
            continue
        # skip rings that are tiny blobs far from the main body (small islands)
        if (ring[:, 0].max() - ring[:, 0].min()) < 0.25 and (ring[:, 1].max() - ring[:, 1].min()) < 0.25:
            continue
        px = cx + (ring[:, 0] - (lon0 + lon1) / 2.0) * math.cos(math.radians(latm)) * s
        py = cy - (ring[:, 1] - latm) * s
        pts = np.stack([px, py], 1).astype(np.float32)
        if fill_a * alpha > 0.003 or hatch_a * alpha > 0.003:
            fill_poly(fr, pts, col, alpha=fill_a * alpha, hatch_color=col, hatch_alpha=hatch_a * alpha,
                      hatch_spacing=hatch_spacing, hatch_width=max(2.0, lw * 0.8))
        if outline_a * alpha > 0.003:
            glow_stroke(fr, pts, col, lw, outline_a * alpha, glow, 0.45 * outline_a * alpha, closed=True,
                        core_color=core or tuple(min(255, c + 70) for c in col))
    return h


# ------------------------------------------------------------------ misc visual helpers
def tile_note(fr, text, x, y, col=(226, 232, 244), size=19, alpha=0.72, anchor="mm"):
    if alpha <= 0.004:
        return
    draw_text(fr, text, x, y, "mono", size, 500, fill=col, anchor=anchor, alpha=alpha, shadow=0.85, sy=2, sblur=4)


def kn(n):
    """Indian-style short number formatting: 1400000000 -> '1.40 BILLION'."""
    if n >= 1e9:
        return f"{n / 1e9:.2f} BILLION"
    if n >= 1e6:
        return f"{n / 1e6:.1f} MILLION"
    if n >= 1e3:
        return f"{n / 1e3:.0f},000"
    return f"{n:.0f}"


def card_x(fr, x, y, w, h, p, pad=16, col=(255, 70, 64)):
    """Animated red X across a card (p in 0..1 for each stroke)."""
    if p <= 0.004:
        return
    p1 = clamp(p * 2.0)
    p2 = clamp(p * 2.0 - 1.0)
    x0, y0, x1, y1 = x - w / 2 + pad, y - h / 2 + pad, x + w / 2 - pad, y + h / 2 - pad
    glow_stroke(fr, [(x0, y0), (x1, y1)], col, 12.0, 0.95, 16.0, 0.55, progress=p1, core_color=(255, 200, 190))
    glow_stroke(fr, [(x1, y0), (x0, y1)], col, 12.0, 0.95, 16.0, 0.55, progress=p2, core_color=(255, 200, 190))


def arrow_ll(fr, cam, p0, p1, bend=0.0, col=GOLD, w=5.0, p=1.0, arrow=True, dash=None, gap=None, phase=0.0,
             glow=14.0, head=24, alpha=1.0, core=None):
    if p <= 0.004 or alpha <= 0.004:
        return None
    pts = bezier_lonlat(p0, p1, bend, 60)
    x, y = cam.project(pts[:, 0], pts[:, 1])
    xy = np.stack([x, y], 1).astype(np.float32)
    if arrow:
        stroke_arrow(fr, xy, col, w, alpha, glow, 0.6 * alpha, progress=p, dash=dash, gap=gap, phase=phase, head=head,
                     core_color=core)
    else:
        glow_stroke(fr, xy, col, w, alpha, glow, 0.6 * alpha, progress=p, dash=dash, gap=gap, phase=phase,
                    core_color=core)
    return xy


def poly_ll(fr, cam, pts, col=GOLD, w=5.0, p=1.0, closed=False, alpha=1.0, glow=14.0, dash=None, gap=None,
            phase=0.0, core=None):
    if p <= 0.004 or alpha <= 0.004:
        return
    pts = dense_path(pts, 0.08)
    x, y = cam.project(pts[:, 0], pts[:, 1])
    xy = np.stack([x, y], 1).astype(np.float32)
    glow_stroke(fr, xy, col, w, alpha, glow, 0.6 * alpha, closed=closed, progress=p, dash=dash, gap=gap, phase=phase,
                core_color=core)


def ill_tag(fr, text, x, y, t, t0, col=GOLD, size=19, alpha=0.86, anchor="mm"):
    a = sm(t, t0, t0 + 0.3) * alpha
    if a <= 0.004:
        return
    draw_text(fr, text, x, y, "mono", size, 500, fill=col, anchor=anchor, alpha=a, shadow=0.85, sy=2, sblur=4)
