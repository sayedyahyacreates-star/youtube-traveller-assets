#!/usr/bin/env python3
"""Map-space layers: country fills, borders, routes, flags and globe overlays."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from geo import W, H, Cam, country_outer_rings, dense_path, bezier_lonlat, globe_project, globe_path, render_globe, countries  # noqa
from core import *  # noqa

# key places (lon, lat)
TEHRAN = (51.39, 35.69)
WASHINGTON = (-77.04, 38.90)
KHARG = (50.32, 29.24)
HORMUZ = (56.35, 26.62)
BANDAR = (56.28, 27.18)
MUSANDAM = (56.25, 26.20)
AL_UDEID = (51.32, 25.12)
AL_DHAFRA = (54.55, 24.25)
ISA_AB = (50.59, 25.92)
ALI_SALEM = (47.52, 29.35)
CARRIER_GULF = (52.15, 26.55)
CARRIER_OMAN = (58.15, 24.35)
STRAIT_MID = (56.45, 26.55)

NEIGHBORS_IRAN = ["Iraq", "Turkey", "Armenia", "Azerbaijan", "Turkmenistan", "Afghanistan", "Pakistan",
                  "Saudi Arabia", "Kuwait", "Qatar", "United Arab Emirates", "Oman", "Bahrain", "Yemen",
                  "Syria", "Jordan", "Israel", "Egypt", "Uzbekistan", "Tajikistan"]
NEIGHBORS_US = ["Canada", "Mexico", "Cuba", "The Bahamas", "Russia"]

# ---- Afghanistan project additions
AFG_NAME = "Afghanistan"
NEIGHBORS_AFG = ["Iran", "Pakistan", "Turkmenistan", "Uzbekistan", "Tajikistan", "China", "India", "Kazakhstan",
                 "Kyrgyzstan"]
AFG_BORDER_NAMES = ["Iran", "Pakistan", "Turkmenistan", "Uzbekistan", "Tajikistan", "China"]
CENTRAL_ASIA = ["Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Uzbekistan", "Afghanistan"]
_AFG_RINGS = None


def afg_rings():
    global _AFG_RINGS
    if _AFG_RINGS is None:
        _AFG_RINGS = country_outer_rings(AFG_NAME)
    return _AFG_RINGS


def draw_afg(fr, cam, progress=1.0, fill_alpha=0.24, hatch_alpha=0.34, outline_alpha=0.95, fill=(232, 52, 58),
             hatch=(255, 96, 92), outline=(255, 82, 82), core=(255, 214, 210), outline_width=5.0, outline_glow=18.0,
             hatch_slope=1.0, hatch_spacing=23, hatch_phase=0.0, hatch_width=6, closed=True):
    draw_country(fr, cam, afg_rings(), fill=fill, fill_alpha=fill_alpha, hatch=hatch, hatch_alpha=hatch_alpha,
                 outline=outline, outline_width=outline_width, outline_alpha=outline_alpha, outline_glow=outline_glow,
                 core=core, progress=progress, hatch_slope=hatch_slope, hatch_spacing=hatch_spacing,
                 hatch_phase=hatch_phase, hatch_width=hatch_width, closed=closed)


def draw_country_named(fr, cam, name, fill=(80, 170, 255), fill_alpha=0.0, hatch=(130, 200, 255), hatch_alpha=0.0,
                       outline=(150, 205, 255), outline_width=3.0, outline_alpha=0.55, outline_glow=12.0,
                       outline_glow_alpha=0.35, core=(230, 245, 255), progress=1.0, hatch_slope=1.0,
                       hatch_spacing=22, hatch_width=5, ring_indices=None):
    """Generic country fill / hatch / outline by Natural Earth ADMIN name."""
    if progress <= 0.001:
        return
    rings_ = country_outer_rings(name)
    if ring_indices is not None:
        rings_ = [rings_[i] for i in ring_indices if i < len(rings_)]
    for ring in rings_:
        pts = _proj_ring(cam, ring)
        if not _visible(pts, 80):
            continue
        if fill_alpha > 0.002 or hatch_alpha > 0.002:
            fill_poly(fr, pts, fill, alpha=fill_alpha, hatch_color=hatch, hatch_alpha=hatch_alpha,
                      hatch_spacing=hatch_spacing, hatch_width=hatch_width, hatch_slope=hatch_slope)
        if outline_width > 0:
            glow_stroke(fr, pts, color=outline, width=outline_width, alpha=outline_alpha, glow=outline_glow,
                        glow_alpha=outline_glow_alpha, closed=True, progress=progress, core_color=core)


def ring_centroid_largest(name):
    """Centroid (lon, lat) of the largest outer ring of a country (plain vertex mean)."""
    rings_ = country_outer_rings(name)
    best = max(rings_, key=lambda r: len(r))
    return float(best[:, 0].mean()), float(best[:, 1].mean())

_IRAN_RINGS = None


def iran_rings():
    global _IRAN_RINGS
    if _IRAN_RINGS is None:
        _IRAN_RINGS = country_outer_rings("Iran")
    return _IRAN_RINGS


def _proj_ring(cam, ring):
    x, y = cam.project(ring[:, 0], ring[:, 1])
    return np.stack([x, y], 1).astype(np.float32)


def _visible(pts, margin=160):
    return not (pts[:, 0].max() < -margin or pts[:, 0].min() > W + margin or
                pts[:, 1].max() < -margin or pts[:, 1].min() > H + margin)


def draw_borders(fr, cam, names=NEIGHBORS_AFG, color=(232, 240, 252), alpha=0.26, width=1.5, scale=1.0):
    """Subtle country outlines drawn via a single mask pass."""
    mask = np.zeros((H, W), np.uint8)
    _have = countries()
    for nm in names:
        if nm not in _have:
            continue
        for ring in country_outer_rings(nm, min_pts=4):
            pts = _proj_ring(cam, ring)
            if not _visible(pts):
                continue
            # split long runs outside frame to avoid huge coords issues (cv2 handles but clip)
            p = np.clip(pts, -4000, 5000).astype(np.int32).reshape(-1, 1, 2)
            cv2.polylines(mask, [p], True, 255, max(1, int(round(width))), cv2.LINE_AA)
    if not mask.any():
        return
    a = (mask.astype(np.float32) / 255.0 * alpha)[..., None]
    fr[:] = np.clip(fr.astype(np.float32) * (1 - a) + np.array(color, np.float32)[None, None, :] * a, 0, 255).astype(np.uint8)


def draw_country(fr, cam, rings, fill=(235, 48, 54), fill_alpha=0.26, hatch=(255, 74, 78), hatch_alpha=0.38,
                 hatch_spacing=23, hatch_width=6, hatch_slope=1.0, hatch_phase=0.0,
                 outline=(255, 72, 72), outline_width=5.0, outline_alpha=0.95, outline_glow=18.0,
                 outline_glow_alpha=0.65, core=(255, 212, 212), closed=True, progress=1.0):
    if progress <= 0.001:
        return
    ip = None
    for ring in rings:
        pts = _proj_ring(cam, ring)
        if not _visible(pts, 80):
            continue
        if fill_alpha > 0 or hatch_alpha > 0:
            fill_poly(fr, pts, fill, alpha=fill_alpha, hatch_color=hatch, hatch_alpha=hatch_alpha,
                      hatch_spacing=hatch_spacing, hatch_width=hatch_width, hatch_slope=hatch_slope, hatch_phase=hatch_phase)
        if outline_width > 0:
            glow_stroke(fr, pts, color=outline, width=outline_width, alpha=outline_alpha, glow=outline_glow,
                        glow_alpha=outline_glow_alpha, closed=closed and progress >= 0.999, progress=progress,
                        core_color=core)


def draw_iran(fr, cam, progress=1.0, fill_alpha=0.27, hatch_alpha=0.38, outline_alpha=0.95, fill=(235, 48, 54),
              hatch=(255, 74, 78), outline=(255, 72, 72), core=(255, 212, 212), outline_width=5.0, outline_glow=18.0):
    draw_country(fr, cam, iran_rings(), fill=fill, fill_alpha=fill_alpha, hatch=hatch, hatch_alpha=hatch_alpha,
                 outline=outline, outline_width=outline_width, outline_alpha=outline_alpha, outline_glow=outline_glow,
                 core=core, progress=progress)


def draw_us_tint(fr, cam, color=(46, 118, 255), alpha=0.0):
    if alpha <= 0.003:
        return
    rings = country_outer_rings("United States of America")
    for ring in rings:
        pts = _proj_ring(cam, ring)
        if _visible(pts):
            fill_poly(fr, pts, color, alpha=alpha)


def ring_glow(fr, cam, ring, color, width=4, alpha=1.0, glow=16, glow_alpha=0.6, closed=True, progress=1.0,
              core=None, glow_color=None):
    pts = _proj_ring(cam, ring)
    if _visible(pts, 100):
        glow_stroke(fr, pts, color=color, width=width, alpha=alpha, glow=glow, glow_alpha=glow_alpha, closed=closed,
                    progress=progress, core_color=core, glow_color=glow_color)


def route_ll(pts, dense_step=0.04):
    return dense_path(np.asarray(pts, np.float64), step_deg=dense_step)


def draw_route(fr, cam, ll_pts, color=GOLD, width=5.0, alpha=1.0, glow=14.0, glow_alpha=0.6, progress=1.0,
               dash=None, gap=None, phase=0.0, core=None, arrow=False, head=24):
    pts = np.asarray(ll_pts, np.float64)
    x, y = cam.project(pts[:, 0], pts[:, 1])
    xy = np.stack([x, y], 1).astype(np.float32)
    if arrow:
        stroke_arrow(fr, xy, color, width, alpha, glow, glow_alpha, progress, dash, gap, phase, head, core_color=core)
    else:
        glow_stroke(fr, xy, color, width, alpha, glow, glow_alpha, progress=progress, dash=dash, gap=gap, phase=phase,
                    core_color=core)


def draw_arc_ll(fr, cam, p0, p1, bend=0.2, color=GOLD, width=5.0, alpha=1.0, glow=14.0, glow_alpha=0.6,
                progress=1.0, dash=None, gap=None, phase=0.0, arrow=True, head=26, core=None, n=90):
    pts = bezier_lonlat(p0, p1, bend, n)
    x, y = cam.project(pts[:, 0], pts[:, 1])
    xy = np.stack([x, y], 1).astype(np.float32)
    if arrow:
        stroke_arrow(fr, xy, color, width, alpha, glow, glow_alpha, progress, dash, gap, phase, head, core_color=core)
    else:
        glow_stroke(fr, xy, color, width, alpha, glow, glow_alpha, progress=progress, dash=dash, gap=gap, phase=phase,
                    core_color=core)
    return xy


def point_on_curve(xy, u):
    xy = np.asarray(xy, np.float32)
    d = np.hypot(*(xy[1:] - xy[:-1]).T)
    cum = np.concatenate([[0.0], np.cumsum(d)])
    if cum[-1] < 1e-6:
        return xy[0], xy[0] - xy[1]
    tgt = cum[-1] * clamp(u)
    k = int(np.searchsorted(cum, tgt))
    k = min(max(k, 1), len(xy) - 1)
    f = (tgt - cum[k - 1]) / max(d[k - 1], 1e-6)
    p = xy[k - 1] + (xy[k] - xy[k - 1]) * f
    return p, xy[k] - xy[k - 1]


def label_chip(fr, cam, lon, lat, text, size=27, dx=0, dy=-56, icon=None, fg=WHITE, bg=INK, alpha=1.0,
               anchor="mm", dot_color=GOLD, dot=True, scale=1.0, border=WHITE, bg_alpha=0.78, tracking=None):
    if alpha <= 0.003:
        return None
    x, y = cam.project(lon, lat)
    x, y = float(x) + dx, float(y) + dy
    box = draw_chip(fr, text, x, y, size=size, alpha=alpha, scale=scale, fg=fg, bg=bg, bg_alpha=bg_alpha, icon=icon,
                    anchor=anchor, border=border, pad_x=18, pad_y=11)
    if dot:
        px, py = cam.project(lon, lat)
        k = -dy / max(1.0, 66.0)
        ring(fr, float(px), float(py), 10 * (0.6 + 0.4 * alpha), dot_color, 3, alpha=alpha, glow=7, glow_alpha=0.5)
        fill_circle(fr, float(px), float(py), 4.5, WHITE, alpha=alpha)
    return box


def flag_label(fr, cam, lon, lat, kind, text, size=32, dx=0, dy=-72, alpha=1.0, sub=None, dot_color=GOLD,
               flag_size=80, anchor="mm", scale=1.0):
    """Marker with a round flag + label chip. dx,dy offset label from point; flag sits at the point (plus small shift)."""
    if alpha <= 0.003:
        return
    x, y = cam.project(lon, lat)
    x, y = float(x), float(y)
    pulse_marker(fr, x, y, r0=13, color=dot_color, t=float(cam.rot) * 0.1, alpha=alpha * 0.9, core=False, ringmax=36)
    fill_circle(fr, x, y, 7, dot_color, alpha=alpha, glow=8, glow_alpha=0.5)
    fs = int(flag_size * scale)
    # draw flag just above point
    draw_flag(fr, kind, x, y - 46 * scale, size=fs, alpha=alpha, scale=1.0)
    if text:
        ty = y - 46 * scale - fs * 0.50 - 34 * scale + dy * 0.0 + (-10 if sub is None else -14)
        # chip drawn with center anchor
        draw_chip(fr, text, x + dx, ty - (18 * scale if sub else 0) + 30 * scale, size=int(size * scale), alpha=alpha,
                  scale=1.0, fg=WHITE, bg=INK, bg_alpha=0.84, pad_x=22, pad_y=12)
        if sub:
            draw_text(fr, sub, x + dx, ty + 34 * scale, "inter", int(22 * scale), 800, fill=GOLD, anchor="mm",
                      shadow=0.8, sy=3, sblur=4, alpha=alpha)


def star_sprite(size, fill=GOLD, glow=10.0):
    """Return RGBA 4-point sparkle star."""
    from PIL import Image, ImageDraw, ImageFilter
    D = int(size * 2 + 20)
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    c = D / 2
    pts = []
    for i in range(8):
        ang = -math.pi / 2 + i * math.pi / 4
        rr = size if i % 2 == 0 else size * 0.24
        pts.append((c + rr * math.cos(ang) * (1.0 if i % 2 == 0 else 1.0), c + rr * math.sin(ang)))
    ImageDraw.Draw(im).polygon(pts, fill=tuple(fill) + (255,))
    gl = im.filter(ImageFilter.GaussianBlur(glow))
    return np.asarray(Image.alpha_composite(gl, im))


def draw_star(fr, x, y, size, fill=GOLD, alpha=1.0, scale=1.0, rot=0.0, glow=10):
    spr = star_sprite(int(size), tuple(fill[:3]), float(glow))
    if rot:
        from PIL import Image
        spr = np.asarray(Image.fromarray(spr, "RGBA").rotate(rot, resample=Image.BICUBIC, expand=True))
    blit_scaled(fr, spr, x, y, scale=scale, alpha=alpha, anchor="mm")


# ------------------------------------------------------------------ globe helpers
def globe_marker(fr, g, lon, lat, kind, flag_size=92, label=None, sub=None, alpha=1.0, scale=1.0, role="top",
                 t=0.0, ring_color=None):
    """Marker on a globe dict g={lat0,lon0,R,cx,cy}. role='top' places label/flag above, 'bottom' below."""
    if alpha <= 0.003:
        return None
    x, y, vis = globe_project(lon, lat, g["lat0"], g["lon0"], g["R"], g["cx"], g["cy"])
    x, y, vis = float(x), float(y), bool(vis)
    if not vis:
        return None
    col = ring_color or (RED if kind == "iran" else (BLUE if kind == "usa" else GOLD))
    pulse_marker(fr, x, y, r0=12, color=col, t=t, alpha=alpha * 0.95, core=True, ringmax=42, width=4.5)
    fill_circle(fr, x, y, 8, WHITE, alpha=alpha)
    sgn = -1 if role == "top" else 1
    fy = y + sgn * 70 * scale
    draw_flag(fr, kind, x, fy, size=int(flag_size * scale), alpha=alpha)
    if label:
        ly = fy + sgn * (flag_size * 0.58 * scale + 34 * scale)
        draw_chip(fr, label, x, ly, size=int(31 * scale), alpha=alpha, fg=WHITE, bg=INK, bg_alpha=0.85, pad_x=20,
                  pad_y=11, anchor="mm")
        if sub:
            draw_text(fr, sub, x, ly + sgn * 44 * scale, "inter", int(22 * scale), 800, fill=col, anchor="mm",
                      shadow=0.8, sy=3, sblur=5, alpha=alpha)
    return x, y


def globe_arc(fr, g, p0, p1, bend=0.18, color=GOLD, width=5.0, alpha=1.0, glow=14, glow_alpha=0.6, progress=1.0,
              dash=None, gap=None, phase=0.0, arrow=True, head=24, core=None, n=120):
    if progress <= 0.003:
        return []
    ll = bezier_lonlat(p0, p1, bend, n)
    parts = globe_path(ll, g["lat0"], g["lon0"], g["R"], g["cx"], g["cy"])
    if not parts:
        return []
    # Progress roughly by fraction of visible parts
    done = 0.0
    total_len = sum(len(p) for p in parts)
    for p in parts:
        seg_prog = clamp((progress * total_len - done) / max(1, len(p)), 0, 1)
        if seg_prog <= 0:
            break
        if arrow and seg_prog >= 0.999:
            stroke_arrow(fr, p, color, width, alpha, glow, glow_alpha, 1.0, dash, gap, phase, head, core_color=core)
        else:
            glow_stroke(fr, p, color, width, alpha, glow, glow_alpha, progress=seg_prog, dash=dash, gap=gap,
                        phase=phase, core_color=core)
        done += len(p)
    return parts


# ================================================================== India project additions
IND_NAME = "India"
NEIGHBORS_IND = ["Pakistan", "China", "Nepal", "Bhutan", "Bangladesh", "Myanmar", "Sri Lanka", "Afghanistan",
                 "Tajikistan", "Iran", "Oman", "United Arab Emirates", "Saudi Arabia", "Qatar", "Kuwait", "Iraq",
                 "Turkmenistan", "Uzbekistan", "Kazakhstan", "Kyrgyzstan", "Thailand", "Malaysia", "Indonesia",
                 "Yemen", "Somalia", "Ethiopia", "Turkey", "Azerbaijan", "Armenia", "Georgia", "Russia", "Mongolia",
                 "Laos", "Cambodia", "Vietnam", "Philippines", "Syria", "Jordan", "Israel", "Egypt", "Sudan",
                 "Eritrea", "Djibouti", "Kenya", "Maldives", "Singapore", "Brunei", "East Timor"]
SOUTH_ASIA = ["Pakistan", "Bangladesh", "Afghanistan", "Nepal", "Bhutan", "Sri Lanka", "Myanmar", "China"]
CENTRAL_ASIA_IND = ["Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Uzbekistan", "Afghanistan"]
_IND_RINGS = None


def ind_rings():
    global _IND_RINGS
    if _IND_RINGS is None:
        _IND_RINGS = country_outer_rings(IND_NAME)
    return _IND_RINGS


def draw_ind(fr, cam, progress=1.0, fill_alpha=0.20, hatch_alpha=0.30, outline_alpha=0.95, fill=(255, 172, 46),
             hatch=(255, 208, 96), outline=(255, 196, 84), core=(255, 238, 200), outline_width=5.0, outline_glow=18.0,
             hatch_slope=1.0, hatch_spacing=24, hatch_phase=0.0, hatch_width=6, closed=True):
    draw_country(fr, cam, ind_rings(), fill=fill, fill_alpha=fill_alpha, hatch=hatch, hatch_alpha=hatch_alpha,
                 outline=outline, outline_width=outline_width, outline_alpha=outline_alpha, outline_glow=outline_glow,
                 core=core, progress=progress, hatch_slope=hatch_slope, hatch_spacing=hatch_spacing,
                 hatch_phase=hatch_phase, hatch_width=hatch_width, closed=closed)


def country_ring_largest(name):
    rings_ = country_outer_rings(name)
    return max(rings_, key=lambda r: len(r))


def draw_hatch_region(fr, cam, name, lon0, lon1, lat0, lat1, color=RED, alpha=0.35, spacing=14, width=5, slope=1.0,
                      fill_alpha=0.16):
    """Hatched tint of one country clipped to a lon/lat window (illustrative labelling of a sub-region)."""
    if alpha <= 0.003 and fill_alpha <= 0.003:
        return
    rings_ = country_outer_rings(name)
    for ring in rings_:
        if ring[:, 0].max() < lon0 or ring[:, 0].min() > lon1 or ring[:, 1].max() < lat0 or ring[:, 1].min() > lat1:
            continue
        pts = _proj_ring(cam, ring)
        if not _visible(pts, 80):
            continue
        # clip to window rectangle in screen space (window corners projected)
        wx, wy = cam.project([lon0, lon1, lon1, lon0], [lat0, lat0, lat1, lat1])
        x0, x1 = float(min(wx)), float(max(wx))
        y0, y1 = float(min(wy)), float(max(wy))
        xi0, xi1 = int(max(0, math.floor(x0))), int(min(W, math.ceil(x1)))
        yi0, yi1 = int(max(0, math.floor(y0))), int(min(H, math.ceil(y1)))
        if xi1 - xi0 < 4 or yi1 - yi0 < 4:
            continue
        sub = fr[yi0:yi1, xi0:xi1]
        sh = np.zeros_like(sub)
        lp = pts - np.array([xi0, yi0], np.float32)
        if fill_alpha > 0.003:
            mask = np.zeros(sub.shape[:2], np.uint8)
            cv2.fillPoly(mask, [lp.astype(np.int32).reshape(-1, 1, 2)], 255)
            a = mask.astype(np.float32)[..., None] / 255.0 * fill_alpha
            sub[:] = np.clip(sub.astype(np.float32) * (1 - a) + np.array(color, np.float32) * a, 0, 255).astype(np.uint8)
        if alpha > 0.003:
            fill_poly(sh, lp, (0, 0, 0), alpha=1.0, hatch_color=color, hatch_alpha=alpha, hatch_spacing=spacing,
                      hatch_width=width, hatch_slope=slope)
            hm = (sh.max(axis=2) > 6)[..., None]
            sub[:] = np.where(hm, np.clip(sub.astype(np.float32) * 0.55 + sh.astype(np.float32) * 0.95, 0, 255), sub).astype(np.uint8)


# ================================================================== China project additions
CHN_NAME = "China"
NEIGHBORS_CHN = ["Mongolia", "Russia", "Kazakhstan", "Kyrgyzstan", "Tajikistan", "Afghanistan", "Pakistan", "India",
                 "Nepal", "Bhutan", "Myanmar", "Laos", "Vietnam", "North Korea", "South Korea", "Japan", "Philippines",
                 "Malaysia", "Indonesia", "Brunei", "Thailand", "Cambodia", "Bangladesh", "Uzbekistan", "Turkmenistan",
                 "Iran", "Sri Lanka"]
CHN_LAND_BORDERS = ["Mongolia", "Russia", "Kazakhstan", "Kyrgyzstan", "Tajikistan", "Afghanistan", "Pakistan", "India",
                    "Nepal", "Bhutan", "Myanmar", "Laos", "Vietnam", "North Korea"]
_IND_RINGS = None
_CHN_RINGS = None


def chn_rings():
    global _CHN_RINGS
    if _CHN_RINGS is None:
        _CHN_RINGS = country_outer_rings(CHN_NAME)
    return _CHN_RINGS


def draw_chn(fr, cam, progress=1.0, fill_alpha=0.20, hatch_alpha=0.30, outline_alpha=0.95, fill=(255, 172, 46),
             hatch=(255, 208, 96), outline=(255, 196, 84), core=(255, 238, 200), outline_width=5.0, outline_glow=18.0,
             hatch_slope=1.0, hatch_spacing=24, hatch_phase=0.0, hatch_width=6, closed=True):
    draw_country(fr, cam, chn_rings(), fill=fill, fill_alpha=fill_alpha, hatch=hatch, hatch_alpha=hatch_alpha,
                 outline=outline, outline_width=outline_width, outline_alpha=outline_alpha, outline_glow=outline_glow,
                 core=core, progress=progress, hatch_slope=hatch_slope, hatch_spacing=hatch_spacing,
                 hatch_phase=hatch_phase, hatch_width=hatch_width, closed=closed)


_ADM1 = None


def provinces():
    """Natural Earth admin-1 polygons for China -> {name_en: [outer rings...]}."""
    global _ADM1
    if _ADM1 is None:
        d = json.loads((ASSETS / "ne_50m_admin_1_states_provinces.geojson").read_text())
        out = {}
        for f in d["features"]:
            if f["properties"].get("admin") != "China":
                continue
            g = f["geometry"]
            if g is None:
                continue
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            nm = f["properties"].get("name_en") or f["properties"].get("name")
            out[nm] = [np.asarray(p[0], np.float64) for p in polys if len(p[0]) >= 4]
        _ADM1 = out
    return _ADM1


def draw_prov(fr, cam, name, fill=(255, 172, 46), fill_alpha=0.0, hatch=(255, 208, 96), hatch_alpha=0.0,
              outline=(255, 196, 84), outline_width=3.2, outline_alpha=0.88, outline_glow=14.0, core=(255, 238, 200),
              progress=1.0, hatch_spacing=22, hatch_width=5, hatch_slope=1.0, closed=True):
    """Highlight one Chinese province / region (illustrative labelling only)."""
    if progress <= 0.001:
        return
    rings_ = provinces().get(name)
    if not rings_:
        return
    draw_country(fr, cam, rings_, fill=fill, fill_alpha=fill_alpha, hatch=hatch, hatch_alpha=hatch_alpha,
                 outline=outline, outline_width=outline_width, outline_alpha=outline_alpha, outline_glow=outline_glow,
                 outline_glow_alpha=0.55, core=core, closed=closed and progress >= 0.999, progress=progress,
                 hatch_spacing=hatch_spacing, hatch_width=hatch_width, hatch_slope=hatch_slope)


def draw_river(fr, cam, pts, color=(120, 210, 255), width=5.0, alpha=0.95, progress=1.0, glow=14.0, core=None,
               dash=None, gap=None, phase=0.0):
    pp = dense_path(np.asarray(pts, np.float64), 0.05)
    x, y = cam.project(pp[:, 0], pp[:, 1])
    xy = np.stack([x, y], 1).astype(np.float32)
    glow_stroke(fr, xy, color, width, alpha, glow, 0.55 * alpha, progress=progress, dash=dash, gap=gap, phase=phase,
                core_color=core or (220, 246, 255))


# ================================================================== Uzbekistan project additions
UZB_NAME = "Uzbekistan"
UZB_CENTER = (64.6, 41.6)
NEIGHBORS_UZB = ["Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Afghanistan", "China", "Iran",
                 "Pakistan", "India", "Azerbaijan", "Armenia", "Georgia", "Turkey", "Iraq", "Syria", "Saudi Arabia",
                 "United Arab Emirates", "Oman", "Qatar", "Kuwait", "Russia", "Ukraine", "Belarus", "Moldova",
                 "Romania", "Bulgaria", "Greece", "Poland", "Slovakia", "Hungary", "Czechia", "Austria", "Germany",
                 "Switzerland", "Liechtenstein", "Italy", "France", "Spain", "Portugal", "Netherlands", "Belgium",
                 "Denmark", "Norway", "Sweden", "Finland", "Estonia", "Latvia", "Lithuania", "United Kingdom",
                 "Ireland", "Iceland", "Nepal", "Bhutan", "Bangladesh", "Sri Lanka", "Myanmar", "Thailand", "Laos",
                 "Cambodia", "Vietnam", "Malaysia", "Indonesia", "Philippines", "South Korea", "North Korea", "Japan",
                 "Mongolia", "Egypt", "Israel", "Jordan", "Lebanon", "Libya", "Tunisia", "Algeria", "Morocco",
                 "Sudan", "Ethiopia", "Eritrea", "Djibouti", "Somalia", "Yemen", "Cyprus", "Malta", "Albania",
                 "North Macedonia", "Republic of Serbia", "Croatia", "Slovenia", "Bosnia and Herzegovina", "Montenegro", "Kosovo",
                 "Luxembourg", "Libya", "Chad", "Niger", "Mali", "Mauritania"]
UZB_NEIGH5 = ["Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Afghanistan"]
UZB_NEIGH_BORDER = ["Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Afghanistan", "Iran", "China",
                    "Pakistan", "India", "Azerbaijan", "Armenia", "Georgia", "Turkey", "Iraq", "Saudi Arabia",
                    "Russia", "Turkmenistan", "United Arab Emirates", "Oman", "Qatar", "Kuwait", "Syria",
                    "Jordan", "Israel", "Lebanon", "Egypt", "Nepal", "Bhutan", "Bangladesh", "Myanmar", "Thailand",
                    "Ukraine", "Romania", "Bulgaria", "Greece"]
CENTRAL_ASIA_UZB = ["Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Uzbekistan"]
_UZB_RINGS = None


def uzb_rings():
    global _UZB_RINGS
    if _UZB_RINGS is None:
        _UZB_RINGS = country_outer_rings(UZB_NAME)
    return _UZB_RINGS


def draw_uzb(fr, cam, progress=1.0, fill_alpha=0.20, hatch_alpha=0.30, outline_alpha=0.95, fill=(255, 172, 46),
             hatch=(255, 208, 96), outline=(255, 196, 84), core=(255, 238, 200), outline_width=5.0, outline_glow=18.0,
             hatch_slope=1.0, hatch_spacing=23, hatch_phase=0.0, hatch_width=6, closed=True,
             hatch_opacity=None, outline_opacity=None, **kw):
    if hatch_opacity is not None:
        hatch_alpha = hatch_alpha * hatch_opacity
    if outline_opacity is not None:
        outline_alpha = outline_alpha * outline_opacity
    draw_country(fr, cam, uzb_rings(), fill=fill, fill_alpha=fill_alpha, hatch=hatch, hatch_alpha=hatch_alpha,
                 outline=outline, outline_width=outline_width, outline_alpha=outline_alpha, outline_glow=outline_glow,
                 core=core, progress=progress, hatch_slope=hatch_slope, hatch_spacing=hatch_spacing,
                 hatch_phase=hatch_phase, hatch_width=hatch_width, closed=closed)


def draw_river(fr, cam, pts, color=(120, 210, 255), width=5.0, alpha=0.95, progress=1.0, glow=14.0, core=None,
               dash=None, gap=None, phase=0.0):
    pp = dense_path(np.asarray(pts, np.float64), 0.05)
    x, y = cam.project(pp[:, 0], pp[:, 1])
    xy = np.stack([x, y], 1).astype(np.float32)
    glow_stroke(fr, xy, color, width, alpha, glow, 0.55 * alpha, progress=progress, dash=dash, gap=gap, phase=phase,
                core_color=core or (220, 246, 255))


# ================================================================== Bangladesh project additions
BGD_NAME = "Bangladesh"
BGD_CENTER = (90.3, 23.7)
NEIGHBORS_BGD = ["India", "Myanmar", "Nepal", "Bhutan", "China", "Bangladesh", "Sri Lanka", "Thailand", "Laos",
                 "Pakistan", "Malaysia", "Indonesia", "Vietnam", "Cambodia", "Singapore", "Afghanistan", "Iran",
                 "Maldives", "Kazakhstan", "Tajikistan", "Kyrgyzstan", "Oman", "Saudi Arabia", "United Arab Emirates"]
_BGD_RINGS = None


def bgd_rings():
    global _BGD_RINGS
    if _BGD_RINGS is None:
        _BGD_RINGS = country_outer_rings(BGD_NAME)
    return _BGD_RINGS


def draw_bgd(fr, cam, progress=1.0, fill_alpha=0.20, hatch_alpha=0.30, outline_alpha=0.95, fill=(255, 172, 46),
             hatch=(255, 208, 96), outline=(255, 196, 84), core=(255, 238, 200), outline_width=5.0, outline_glow=18.0,
             hatch_slope=1.0, hatch_spacing=23, hatch_phase=0.0, hatch_width=6, closed=True,
             hatch_opacity=None, outline_opacity=None, **kw):
    if hatch_opacity is not None:
        hatch_alpha = hatch_alpha * hatch_opacity
    if outline_opacity is not None:
        outline_alpha = outline_alpha * outline_opacity
    draw_country(fr, cam, bgd_rings(), fill=fill, fill_alpha=fill_alpha, hatch=hatch, hatch_alpha=hatch_alpha,
                 outline=outline, outline_width=outline_width, outline_alpha=outline_alpha, outline_glow=outline_glow,
                 core=core, progress=progress, hatch_slope=hatch_slope, hatch_spacing=hatch_spacing,
                 hatch_phase=hatch_phase, hatch_width=hatch_width, closed=closed)


def draw_named(fr, cam, name, fill=(96, 176, 255), fill_alpha=0.12, hatch=(170, 220, 255), hatch_alpha=0.20,
               outline=(140, 206, 255), outline_width=3.6, outline_alpha=0.90, outline_glow=14.0, core=(232, 244, 255),
               progress=1.0, hatch_spacing=23, hatch_width=5, hatch_slope=1.0, closed=True, **kw):
    """Highlight any Natural Earth country in the map frame (illustrative labelling)."""
    draw_country(fr, cam, country_outer_rings(name), fill=fill, fill_alpha=fill_alpha, hatch=hatch,
                 hatch_alpha=hatch_alpha, outline=outline, outline_width=outline_width, outline_alpha=outline_alpha,
                 outline_glow=outline_glow, core=core, progress=progress, hatch_spacing=hatch_spacing,
                 hatch_width=hatch_width, hatch_slope=hatch_slope, closed=closed, **kw)
