#!/usr/bin/env python3
"""Bangladesh-project shot helpers: safe cameras (never leave mosaic coverage), palette maps, country
highlight, globe helpers (background, anchored pops, arcs), satellite fly-bys and small layout utils."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lkit import *  # noqa
from lkit import ev  # noqa
import space as sp  # noqa
from scenekit import (CHN_GOLD, CHN_RED, CHN_GREEN, CHN_COOL, CHN_ICE, CHN_HOT, CHN_OFF,  # noqa
                      cool_grade, hot_grade, warm_grade)

GOLD_MAP = dict(CHN_GOLD, outline_glow=11.0, outline_width=4.4)
RED_MAP = dict(CHN_RED, outline_glow=11.0, outline_width=4.4)
GREEN_MAP = dict(CHN_GREEN, outline_glow=11.0, outline_width=4.4)
COOL_MAP = dict(CHN_COOL, outline_glow=11.0, outline_width=4.4)
ICE_MAP = dict(CHN_ICE, outline_glow=11.0, outline_width=4.4)
HOT_MAP = dict(CHN_HOT, outline_glow=11.0, outline_width=4.4)
OFF_MAP = dict(CHN_OFF, outline_glow=8.0, outline_width=3.2)

TEAL = (64, 226, 214)
MAGENTA = (255, 104, 190)
PURPLE = (164, 128, 255)
LIME = (186, 240, 92)
SAND = (255, 206, 140)
ICE = (176, 224, 255)

# ================================================================== camera safety
_LLBOX = {}
_WARNED = set()
CLAMP_LOG = []


def llbox(name):
    if name not in _LLBOX:
        lv = level(name)
        z = lv.z
        lon0 = lv.x0 / 2 ** z * 360 - 180
        lon1 = (lv.x1 + 1) / 2 ** z * 360 - 180

        def laty(y):
            return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / 2 ** z))))

        _LLBOX[name] = (lon0, lon1, laty(lv.y1 + 1), laty(lv.y0))
    return _LLBOX[name]


def min_z(name, lon, lat, rot=0.0, cx=W / 2, cy=H / 2):
    lon0, lon1, latb, latt = llbox(name)
    if not (lon0 < lon < lon1 and latb < lat < latt):
        return 99.0
    corners = [(-cx, -cy), (W - cx, -cy), (W - cx, H - cy), (-cx, H - cy)]
    r = math.radians(rot)
    cs, sn = math.cos(r), math.sin(r)
    mdx = max(abs(sx * cs + sy * sn) for sx, sy in corners)
    mdy = max(abs(-sx * sn + sy * cs) for sx, sy in corners)
    wx = (lon + 180) / 360.0
    wy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0
    wxa = (lon0 + 180) / 360.0
    wxb = (lon1 + 180) / 360.0
    wya = (1 - math.asinh(math.tan(math.radians(latt))) / math.pi) / 2.0
    wyb = (1 - math.asinh(math.tan(math.radians(latb))) / math.pi) / 2.0
    # world normalised units -> pixels = 256 * 2^z
    kx = mdx / max(1e-9, min(wx - wxa, wxb - wx) * 256.0)
    ky = mdy / max(1e-9, min(wy - wya, wyb - wy) * 256.0)
    return math.log2(max(kx, ky)) + 0.015


def mcam(name, lon, lat, z, rot=0.0, cx=W / 2, cy=H / 2):
    zr = min_z(name, lon, lat, rot, cx, cy)
    if z < zr - 1e-4:
        key = (name, round(lon, 2), round(lat, 2), round(z, 2))
        if key not in _WARNED:
            _WARNED.add(key)
            CLAMP_LOG.append((name, round(lon, 2), round(lat, 2), round(z, 3), round(zr, 3)))
        z = zr
    return Cam(lon=lon, lat=lat, z=z, rot=rot, cx=cx, cy=cy)


def ck(name, keys, t, cx=W / 2, cy=H / 2):
    """Camera from keys [(t, lon, lat, z, rot), ...] clamped to mosaic coverage."""
    v = catmull(keys, t)
    return mcam(name, float(v[0]), float(v[1]), float(v[2]), float(v[3]), cx=cx, cy=cy)


# ================================================================== map helpers
def hl(fr, cam, name, col, t, t0, dur=0.6, fa=0.10, oa=0.65, w=2.6, p=None, ha=0.0):
    """Tint / outline a neighbour country with optional progress."""
    if p is None:
        if t < t0:
            return
        p = smooth(ramp(t, t0, t0 + dur))
    if p <= 0.003:
        return
    try:
        draw_country_named(fr, cam, name, fill=col, fill_alpha=fa * p, hatch=col, hatch_alpha=ha * p, outline=col,
                           outline_width=w, outline_alpha=oa * p, outline_glow=10, outline_glow_alpha=0.35 * p,
                           progress=p, core=tuple(min(255, c + 70) for c in col))
    except Exception:
        pass


def halo_pt(fr, cam, lon, lat, r, color=GOLD, alpha=0.2, sy=1.0, dy=0.0):
    x, y = cam.project(lon, lat)
    halo(fr, float(x), float(y) + dy, r, color, alpha, sy=sy)


def pulse_pt(fr, cam, lon, lat, t, col=GOLD, alpha=1.0, r0=10, ringmax=40):
    x, y = cam.project(lon, lat)
    pulse_marker(fr, float(x), float(y), r0=r0, color=col, t=t, alpha=alpha, core=True, ringmax=ringmax)


# ================================================================== satellite fly-bys
def sat_flyby(fr, t, t0, t1, x0, y0, x1, y1, s=0.72, ang0=-20.0, ang1=4.0, alpha=1.0, gain=-7.0, cue=True, beacon_phase=0.0):
    if cue:
        ev(t0, "chirp", gain)
        ev(t0 + 0.45 * (t1 - t0), "telemetry", gain - 4.0)
    if t < t0 or t > t1:
        return
    u = (t - t0) / (t1 - t0)
    ue = 0.07 + 0.86 * u
    x = x0 + (x1 - x0) * ue
    y = y0 + (y1 - y0) * ue
    a = smooth(ramp(u, 0.0, 0.10)) * (1 - smooth(ramp(u, 0.90, 1.0))) * alpha
    bc = 1.0 if (int((t + beacon_phase) * 1.9) % 2 == 0) else 0.2
    sp.draw_sat(fr, x, y, s=s, ang=ang0 + (ang1 - ang0) * ue, alpha=a, beacon=bc)


# ================================================================== globe helpers
class GlobeCam:
    def __init__(self, lon0, lat0, R, cx=960.0, cy=540.0):
        self.lon0, self.lat0, self.R, self.cx, self.cy = float(lon0), float(lat0), float(R), float(cx), float(cy)

    def g(self):
        return dict(lon0=self.lon0, lat0=self.lat0, R=self.R, cx=self.cx, cy=self.cy)

    def project(self, lon, lat, clamp=True):
        x, y, vis = globe_project(lon, lat, self.lat0, self.lon0, self.R, self.cx, self.cy)
        return float(x), float(y)

    def visible(self, lon, lat):
        x, y, vis = globe_project(lon, lat, self.lat0, self.lon0, self.R, self.cx, self.cy)
        return bool(vis)


def globe_shot(lon0, lat0, R, cx=960.0, cy=540.0, cloud_rot=0.0, **kw):
    return sp.render_globe(lon0, lat0, R, cx, cy, cloud_rot=cloud_rot, **kw)


def globe_sats(fr, t, lon0, lat0, R, cx=960.0, cy=540.0, n=2, phase=0.0, s=1.0, front=None, speed=(0.42, -0.55)):
    sp.orbit_sats(fr, t, cx, cy, R, phase=phase, n=n, s=s, front=front, speed=speed)


def gpop(fr, gc, lon, lat, t, t0, t1, gain=-2.0, retract=0.26, gain_out=-7.0, **kw):
    """Anchored pop on the globe (invisible anchor -> no pop). Always registers cues."""
    ev(t0, "pop", gain)
    ev(t1 - retract * 0.45, "swish", gain_out)
    if not gc.visible(lon, lat):
        return None
    return apop(fr, gc, lon, lat, t, t0, t1, gain=gain, retract=retract, gain_out=gain_out, **kw)


def garc(fr, gc, p0, p1, bend=0.2, col=GOLD, t=0.0, t0=0.0, dur=0.85, w=5.0, arrow=True, gain=-8.0, dash=None, gap=None,
         phase=0.0, head=24, alpha=1.0, n=120, core=None):
    pr = smooth(ramp(t, t0, t0 + dur))
    ev(t0, "riser", gain)
    ev(t0 + dur, "tick", -6.0)
    if pr <= 0.004:
        return []
    return globe_arc(fr, gc.g(), p0, p1, bend=bend, color=col, width=w, alpha=alpha, glow=14, glow_alpha=0.6, progress=pr,
                     dash=dash, gap=gap, phase=phase, arrow=arrow, head=head, core=core, n=n)


def gflag(fr, gc, lon, lat, kind, label=None, sub=None, t=0.0, t0=0.0, t1=None, col=GOLD, flag_size=80, size=28,
          alpha=1.0, role="top", pulse=True, dy=0.0, gain=-3.0):
    """Flag + label popping from a globe location and retracting at t1."""
    ev(t0, "pop", gain)
    if t1 is not None:
        ev(t1 - 0.14, "swish", -7.0)
    if t < t0 or (t1 is not None and t >= t1):
        return None
    if not gc.visible(lon, lat):
        return None
    x, y = gc.project(lon, lat)
    x, y = x + dy[0] if isinstance(dy, tuple) else x, (y + dy[1] if isinstance(dy, tuple) else y + dy)
    g = smooth(ramp(t, t0, t0 + 0.32))
    rr = 0.0 if t1 is None else ease_in(ramp(t, t1 - 0.24, t1), 1.8)
    pos = ease_out(g, 2.4) * (1 - rr)
    sc = (0.06 + 0.94 * ease_back(g, 1.7) if g < 1 else 1.0) * max(0.0, 1 - 0.93 * rr)
    a = min(1.0, g * 2.4) * (1 - smooth(ramp(t, t1 - 0.24, t1) if t1 is not None else 0.0)) * alpha
    if a <= 0.004:
        return None
    if pulse:
        pulse_marker(fr, x, y, r0=11, color=col, t=t, alpha=a * 0.9, core=False, ringmax=36 * max(0.3, sc), width=3.6)
    fill_circle(fr, x, y, 7, col, alpha=a, glow=9, glow_alpha=0.55)
    fill_circle(fr, x, y, 3.0, WHITE, alpha=a)
    sgn = -1 if role == "top" else 1
    fy = y + sgn * (14 + 40 * sc) * pos
    draw_flag(fr, kind, x, fy, size=max(6, int(flag_size * sc)), alpha=a)
    if label:
        ly = fy + sgn * (flag_size * 0.56 * sc + 30 * sc + 8 * pos)
        draw_chip(fr, label, x, ly, size=max(8, int(size * sc)), alpha=a, fg=WHITE, bg=INK, bg_alpha=0.88,
                  border=col, border_alpha=0.85, pad_x=18, pad_y=10)
        if sub:
            draw_text(fr, sub, x, ly + sgn * (size * 0.62 + 26) * sc, "inter", max(8, int(22 * sc)), 800, fill=col,
                      anchor="mm", alpha=a, shadow=0.85, sy=3, sblur=5)
    return x, y


def glabel(fr, gc, lon, lat, t, t0, t1, text, col=WHITE, size=26, dx=0.0, dy=0.0, sub=None, sub_col=None, icon=None,
           gain=-4.0, stem=True, dot=True):
    """Small anchored label on the globe (dot + label) that retracts."""
    ev(t0, "pop", gain)
    ev(t1 - 0.12, "swish", -8.0)
    if t < t0 or t >= t1 or not gc.visible(lon, lat):
        return
    x, y = gc.project(lon, lat)
    g = smooth(ramp(t, t0, t0 + 0.28))
    rr = ease_in(ramp(t, t1 - 0.22, t1), 1.8)
    pos = ease_out(g, 2.2) * (1 - rr)
    sc = (0.1 + 0.9 * ease_back(g, 1.8) if g < 1 else 1.0) * max(0.0, 1 - 0.9 * rr)
    a = min(1.0, g * 2.5) * (1 - smooth(ramp(t, t1 - 0.22, t1)))
    if a <= 0.004:
        return
    cx_, cy_ = x + dx * pos, y + dy * pos
    if stem and (abs(dx) + abs(dy)) > 6:
        glow_stroke(fr, [(x, y), (cx_, cy_)], col, 2.8, a * 0.85, 7, 0.4 * a)
    if dot:
        fill_circle(fr, x, y, 5.5, col, alpha=a, glow=7, glow_alpha=0.5)
        fill_circle(fr, x, y, 2.4, WHITE, alpha=a)
    draw_text(fr, text, cx_, cy_, "inter", max(8, int(size * sc)), 800, fill=col, anchor="mm", alpha=a, shadow=0.9,
              sy=3, sblur=7)
    if sub:
        draw_text(fr, sub, cx_, cy_ + (size * 0.68 + 22) * sc, "inter", max(8, int(21 * sc)), 700, fill=sub_col or col,
                  anchor="mm", alpha=a * 0.92, shadow=0.9, sy=2, sblur=5)


# ================================================================== little layout utils
def ring_marker(fr, x, y, r, frac=1.0, col=GOLD, alpha=1.0, width=8.0):
    ring_count(fr, x, y, r, frac, col, alpha, width=width, glow=12.0)


def vsplit(fr, y=None):
    """Subtle centre divider hairline (for vs cards)."""
    y = H / 2 if y is None else y
    glow_stroke(fr, [(960, 150), (960, H - 150)], (230, 238, 252), 2.0, 0.22, 6, 0.15, core_color=(255, 255, 255))


def banner(fr, text, x, y, t, t0, col=GOLD, size=32, bg=INK, bg_alpha=0.88, gain=-4.0, t1=None, icon=None):
    return tag(fr, text, x, y, t, t0, col=col, size=size, icon=icon, bg=bg, bg_alpha=bg_alpha, gain=gain, t1=t1)


def brand_line(fr, t, t0, alpha=1.0, y=1010, size=26):
    """'Brought to you by YouTube Traveller' organic lower-third brand line."""
    ev(t0, "chime", -6.0)
    if t < t0:
        return
    a = smooth(ramp(t, t0, t0 + 0.45)) * alpha
    if a <= 0.003:
        return
    txt = "BROUGHT TO YOU BY  YOUTUBE TRAVELLER"
    sp = 1.12
    spr_t, _, ink_w, ink_h = text_sprite(txt, "inter", int(size), 800, (255, 255, 255), 0, (0, 0, 0), 0.9, 0, 4, 9, 0.0,
                                         WHITE, sp, 0.0, 1.0, "center")
    u = smooth(ramp(t, t0 + 0.05, t0 + 0.60))
    dy = (1.0 - ease_out(ramp(t, t0, t0 + 0.45), 3.0)) * 14
    draw_text(fr, txt, W / 2, y + dy, "inter", size, 800, fill=(255, 255, 255), anchor="mm", alpha=a * 0.94, shadow=0.9,
              sy=4, sblur=9, spacing=sp)
    # thin gold rule growing outward under the lockup
    half = (ink_w / 2 + 60) * u
    if half > 4:
        glow_stroke(fr, [(W / 2 - half, y + 24), (W / 2 + half, y + 24)], GOLD, 2.4, a * 0.9, 8, 0.45,
                    core_color=(255, 246, 200))
    # small circular flags flanking the text, sliding out from the wording
    fs = int(round(size * 1.34))
    spr = flag_sprite("bangladesh", fs, "circle")
    h, w = spr.shape[:2]
    off = ink_w / 2 + 4 + (w / 2 + 8) * ease_out(ramp(t, t0 + 0.04, t0 + 0.40), 3.0)
    for sx in (-1, 1):
        blit(fr, spr, W / 2 + sx * off - w / 2, y + dy - h / 2, a)
