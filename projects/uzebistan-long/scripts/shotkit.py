#!/usr/bin/env python3
"""Reusable building blocks shared by the Uzbekistan shot modules (shots_a..e)."""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache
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


WIDE_LEVEL = "uzb5"
WIDE_CX, WIDE_CY = 960, 548


def wcam(lon=63.4, lat=42.6, z=5.30, rot=0.0, cx=1180, cy=560, level=WIDE_LEVEL):
    """Wide Eurasia framing on the uzb5 mosaic: Uzbekistan right of centre, text sits on the left scrim."""
    return mcam(level, lon, lat, z, rot, cx=cx, cy=cy)


def wck(keys, t, level=WIDE_LEVEL, cx=WIDE_CX, cy=WIDE_CY):
    return ck(level, keys, t, cx=cx, cy=cy)


def wmap(level, cam, ind=GOLD_MAP, dark=0.12, **kw):
    """mapshot with Uzbekistan-wide cloud defaults."""
    kw.setdefault("clouds", 0.5)
    kw.setdefault("cloud_amt", 0.10)
    kw.setdefault("cloud_zoom", 1.5)
    kw.setdefault("cloud_lon", 64.6)
    kw.setdefault("cloud_lat", 41.6)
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


# ================================================================== Uzbekistan project helpers
# key places (lon, lat)
TASHKENT = (69.24, 41.31)
SAMARKAND = (66.96, 39.65)
BUKHARA = (64.42, 39.77)
FERGANA = (71.50, 40.55)
NAMANGAN = (71.67, 40.99)
ANDIJAN = (72.34, 40.78)
NUKUS = (59.61, 42.46)
URGENCH = (60.63, 41.55)
KHIVA = (60.36, 41.38)
TERMEZ = (67.28, 37.22)
MURUNTAU = (64.58, 41.52)
ARAL_N = (61.0, 46.2)
MOYNAK = (59.03, 43.77)
KANTUBEK = (58.65, 45.05)
KYZYLKUM_C = (63.3, 42.3)
TIEN_SHAN = (71.6, 41.9)
GISSAR = (68.6, 38.9)
ZARAFSHAN = (66.0, 40.3)
LONDON = (-0.12, 51.5)
MOSCOW = (37.62, 55.75)
SEOUL = (126.98, 37.57)
BERLIN = (13.40, 52.52)
ISTANBUL = (28.98, 41.01)
XI_AN = (108.94, 34.34)
URUMQI = (87.62, 43.82)
BEIJING = (116.40, 39.90)
TEHRAN = (51.39, 35.69)
DELHI = (77.21, 28.61)
KARACHI = (67.01, 24.86)
DUBAI = (55.27, 25.20)
RIYADH = (46.72, 24.69)
BAGHDAD = (44.36, 33.31)
CAIRO = (31.24, 30.04)
NAIROBI = (36.82, -1.29)
CAPE_TOWN = (18.42, -33.92)
SINGAPORE = (103.82, 1.35)
SHANGHAI = (121.47, 31.23)
TOKYO = (139.69, 35.68)
LAGOS = (3.38, 6.52)
ROTTERDAM = (4.48, 51.92)
LISBON = (-9.14, 38.72)
VADUZ = (9.52, 47.14)
BANDAR_ABBAS = (56.28, 27.18)
BAKU = (49.87, 40.41)
ASTANA = (71.43, 51.13)
BISHKEK = (74.59, 42.87)
DUSHANBE = (68.78, 38.56)
ASHGABAT = (58.38, 37.95)
KABUL = (69.17, 34.53)
MOSUL = (43.13, 36.34)

GOLD_CORE = (255, 246, 210)
ICE_CORE = (226, 244, 255)
AMBER_CORE = (255, 236, 200)
CORAL_CORE = (255, 214, 200)
GREEN_CORE = (220, 255, 236)


def gshot(t, keys, sats=True, phase=0.5, s=1.0, scale=1.0, cloud_rot=0.0, speed=(0.42, -0.50), n_sats=2, **kw):
    """Blue Marble globe (clouds, night lights, curvature) along log-R keys (t, lon, lat, R, cx, cy, rot).

    Returns (rgb uint8 frame, GlobeCam). R should stay below ~900 for crisp stills; 1000+ engages defocus.
    """
    gl, u, g = sp.globe_fly(t, keys, defocus_lo=1050.0, defocus_hi=4400.0, max_defocus=16.0, max_zoom=0.09,
                            scale=scale, cloud_rot=cloud_rot, **kw)
    fr = np.clip(gl, 0, 255).astype(np.uint8)
    gc = GlobeCam(g["lon0"], g["lat0"], g["R"], g["cx"], g["cy"])
    if sats:
        for front in (False, True):
            sp.orbit_sats(fr, t, g["cx"], g["cy"], g["R"], phase=phase, n=n_sats, s=s, front=front,
                          r_orb=(1.14, 1.28), incl=(0.34, -0.40), speed=speed)
    return fr, gc


def _globe_runs(gc, ring):
    """Project a lon/lat ring on the globe, splitting into visible screen runs."""
    x, y, vis = globe_project(ring[:, 0], ring[:, 1], gc.lat0, gc.lon0, gc.R, gc.cx, gc.cy)
    runs, cur = [], []
    allvis = True
    for i in range(len(x)):
        if vis[i]:
            cur.append((float(x[i]), float(y[i])))
        else:
            allvis = False
            if len(cur) > 1:
                runs.append(np.asarray(cur, np.float32))
            cur = []
    if len(cur) > 1:
        runs.append(np.asarray(cur, np.float32))
    return runs, allvis


def globe_country(fr, gc, name, col=GOLD, fill_a=0.0, line_w=3.2, glow=10.0, alpha=1.0, progress=1.0,
                  core=None, dash=None, gap=None, phase=0.0, closed=True, fill_col=None):
    """Outline / fill a country on the globe (Natural Earth name)."""
    if alpha <= 0.004 or progress <= 0.004:
        return
    for ring in country_outer_rings(name):
        runs, allvis = _globe_runs(gc, ring)
        if not runs:
            continue
        if fill_a > 0.002 and allvis and len(runs) == 1:
            fill_poly(fr, runs[0], fill_col or col, alpha=fill_a * alpha)
        for k, xy in enumerate(runs):
            glow_stroke(fr, xy, col, line_w, 0.95 * alpha, glow, 0.55 * alpha, closed=closed and progress >= 0.999 and k == 0,
                        progress=progress, core_color=core, dash=dash, gap=gap, phase=phase)


def globe_ring(fr, gc, name, col=GOLD, **kw):
    globe_country(fr, gc, name, col=col, **kw)


@lru_cache(maxsize=8)
def _adm1_all():
    d = json.loads((ASSETS / "ne_50m_admin_1_states_provinces.geojson").read_text())
    out = {}
    for f in d["features"]:
        g = f["geometry"]
        if g is None:
            continue
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        nm = f["properties"].get("name_en") or f["properties"].get("name")
        out[(f["properties"].get("admin"), nm)] = [np.asarray(p[0], np.float64) for p in polys if len(p[0]) >= 4]
    return out


def adm1_rings(admin, name):
    return _adm1_all()[(admin, name)]


def sil_polys(fr, cx, cy, rings_, s, col=GOLD, fill_a=0.16, hatch_a=0.18, outline_a=0.95, lw=4.5, alpha=1.0, core=None,
              glow=12.0, hatch_spacing=16.0):
    """Draw arbitrary lon/lat rings centred at (cx, cy) at s px per degree latitude, same scale across shapes."""
    if alpha <= 0.004:
        return 0.0
    main = max(rings_, key=lambda r: (r[:, 0].max() - r[:, 0].min()) * (r[:, 1].max() - r[:, 1].min()))
    lon0, lon1 = float(main[:, 0].min()), float(main[:, 0].max())
    lat0, lat1 = float(main[:, 1].min()), float(main[:, 1].max())
    latm = (lat0 + lat1) / 2.0
    cxm, cym = (lon0 + lon1) / 2.0, (lat0 + lat1) / 2.0
    h = (lat1 - lat0) * s
    for ring in rings_:
        px = cx + (ring[:, 0] - cxm) * math.cos(math.radians(latm)) * s
        py = cy - (ring[:, 1] - cym) * s
        pts = np.stack([px, py], 1).astype(np.float32)
        if (pts[:, 0].max() < -200 or pts[:, 0].min() > W + 200 or pts[:, 1].max() < -200 or pts[:, 1].min() > H + 200):
            continue
        if fill_a * alpha > 0.003 or hatch_a * alpha > 0.003:
            fill_poly(fr, pts, col, alpha=fill_a * alpha, hatch_color=col, hatch_alpha=hatch_a * alpha,
                      hatch_spacing=hatch_spacing, hatch_width=max(2.0, lw * 0.8))
        if outline_a * alpha > 0.003:
            glow_stroke(fr, pts, col, lw, outline_a * alpha, glow, 0.45 * outline_a * alpha, closed=True,
                        core_color=core or tuple(min(255, c + 70) for c in col))
    return h


def sil_country(fr, cx, cy, s, name, **kw):
    return sil_polys(fr, cx, cy, country_outer_rings(name), s, **kw)


def sil_state(fr, cx, cy, s, state, **kw):
    return sil_polys(fr, cx, cy, adm1_rings("United States of America", state), s, **kw)


# ================================================================== small composite widgets
def chip(fr, text, x, y, t, t0, col=GOLD, t1=None, size=27, icon=None, anchor="mm", gain=-4.0, bg=INK, bg_alpha=0.88):
    return tag(fr, text, x, y, t, t0, col=col, size=size, icon=icon, anchor=anchor, gain=gain, t1=t1, bg=bg,
               bg_alpha=bg_alpha)


def row_list(fr, x, y0, rows, t, w=740, h=84, step=94, title_size=38, icon=None, t1=None, cols=None, gains=None):
    """Stack of lrow glass rows (top-to-bottom) centred at x; rows = [(t0, title, icon, col, sub?), ...]."""
    out = []
    for i, r in enumerate(rows):
        t0, label, ic, col = r[0], r[1], r[2], r[3]
        sub = r[4] if len(r) > 4 else None
        out.append(lrow(fr, x, y0 + i * step, w, h, ic, label, accent=col, t=t, t0=t0, sub=sub, t1=t1,
                        title_size=title_size, gain=-2.4))
    return out


def ring_gauge(fr, cx, cy, r, frac, label, col=GOLD, t=None, t0=0.0, alpha=1.0, size=120, sub=None, thick=22.0,
               sub_size=30):
    """Big donut gauge with centre text; pops at t0 if t is given."""
    a, sc = (pop(t, t0, 0.30, 2.0) if t is not None else (1.0, 1.0))
    if t is not None:
        ev(t0, "boom", -1.5)
    a *= alpha
    if a <= 0.004:
        return
    rr = r * sc
    ring(fr, cx, cy, rr, WHITE, width=thick * 0.8 * sc, alpha=0.12 * a, glow=4, glow_alpha=0.1)
    ring_count(fr, cx, cy, rr, frac, col, a, width=thick * sc, glow=16.0)
    draw_text(fr, label, cx, cy - 4, "cond", int(size * sc), 900, fill=WHITE, anchor="mm", alpha=a, shadow=0.7, sy=8,
              sblur=16)
    if sub:
        draw_text(fr, sub, cx, cy + size * 0.62 * sc, "inter", int(sub_size * sc), 800, fill=col, anchor="mm", alpha=a,
                  shadow=0.85, sy=3, sblur=6)


def draw_uzb_tags(fr, cam, items, t, col=GOLD, **kw):
    """Shorthand: several anchored apop chips [(lon, lat, t0, t1, text, dx, dy[, icon])]."""
    for it in items:
        lo, la, t0, t1, text, dx, dy = it[:7]
        ic = it[7] if len(it) > 7 else None
        c = it[8] if len(it) > 8 else col
        apop(fr, cam, lo, la, t, t0, t1, kind="chip", icon=ic, text=text, col=c, dx=dx, dy=dy, size=25, gain=-4.0,
             bg=(20, 15, 8))


def tcol(fr, x, y0, rows, t, w=780, h=92, step=108, size=38, sub_size=22, t1=None, dur=0.30, anchor_out=None):
    """Vertical stack of glass tiles on a left/right column; rows = [(t0, title, sub, icon, col), ...]."""
    out = []
    for i, r in enumerate(rows):
        t0, title, sub, icon, col = (list(r) + [None, None, None, GOLD])[:5]
        lines = [title] if not sub else [title, sub]
        out.append(tile(fr, x, y0 + i * step, w, h, icon, lines, col=col, t=t, t0=t0, size=size, sub_size=sub_size,
                        t1=t1, gain=-2.2, dur=dur))
    return out


def mapcam(level, lon, lat, z, cx=960.0, cy=540.0, rot=0.0):
    """mcam with a screen anchor (cx, cy) and automatic coverage clamp."""
    return mcam(level, lon, lat, z, rot, cx=cx, cy=cy)
