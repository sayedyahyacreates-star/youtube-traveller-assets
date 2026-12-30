#!/usr/bin/env python3
"""Landscape scene vocabulary (1920x1080) for the India long-form film: scrims, map windows,
pop typography, anchored pop-ups that grow out of a map location and retract into it, cloud veils,
and the event registry used by the automatic SFX cue sheet."""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from geo import *  # noqa
from core import *  # noqa
from layers import *  # noqa
from kit import *  # noqa
from scenekit import *  # noqa

# ------------------------------------------------------------------ event registry (for cues.py)
RECORD = False
EVENTS: set = set()


def ev(t0, kind="pop", gain=0.0):
    if RECORD:
        EVENTS.add((round(float(t0), 2), kind, round(float(gain), 1)))


def _light(col, d=60):
    return tuple(min(255, int(c + d)) for c in col[:3])


# ------------------------------------------------------------------ scrims / grading
def scrim(fr, side="l", strength=0.85, frac=0.62, color=None):
    """Multiply gradient scrim from one side (no colour shift unless color given)."""
    if strength <= 0.003:
        return
    if side in ("l", "r"):
        n = int(W * frac)
        u = np.linspace(0, 1, n, dtype=np.float32)
        g = (strength * (1 - u) ** 1.55)[None, :, None]
        reg = fr[:, :n] if side == "l" else fr[:, W - n:]
        f = reg.astype(np.float32)
        if color is not None:
            c = np.array(color, np.float32)[None, None, :] * strength
            f = f * (1 - g) + c * (1 - u)[None, :, None] ** 1.2
        else:
            f = f * (1 - g)
        if side == "l":
            fr[:, :n] = np.clip(f, 0, 255).astype(np.uint8)
        else:
            fr[:, W - n:] = np.clip(f, 0, 255).astype(np.uint8)
    else:
        n = int(H * frac)
        u = np.linspace(0, 1, n, dtype=np.float32)
        g = (strength * (u ** 1.45))[:, None, None]
        if side == "b":
            reg = fr[H - n:, :]
        else:
            reg = fr[:n, :]
            g = g[::-1]
        fr[(H - n if side == "b" else 0):(H if side == "b" else n), :] = np.clip(
            reg.astype(np.float32) * (1 - g), 0, 255).astype(np.uint8)


def mapshot(level, cam, ind=None, dark=0.12, borders=True, names=None, prog=1.0, border_alpha=0.22,
            l=0.0, r=0.0, t=0.0, b=0.0, color=(7, 11, 19), lf=0.6, rf=0.5, tf=0.32, bf=0.42, lcol=None,
            clouds=0.0, cloud_t=0.0, cloud_amt=0.13, cloud_tint=(250, 252, 255), cloud_zoom=2.4,
            cloud_lon=104.0, cloud_lat=35.0):
    fr = map_base(level, cam, ind, borders=borders, border_alpha=border_alpha, names=names, prog=prog)
    if clouds > 0:
        cloud_veil(fr, cloud_t, cloud_amt * clouds, tint=cloud_tint, zoom=cloud_zoom, lon_c=cloud_lon, lat_c=cloud_lat)
    if dark > 0.003:
        darken(fr, dark, color)
    if l > 0:
        scrim(fr, "l", l, lf, lcol)
    if r > 0:
        scrim(fr, "r", r, rf)
    if t > 0:
        scrim(fr, "t", t, tf)
    if b > 0:
        scrim(fr, "b", b, bf)
    return fr


def backdrop(cam, level="chn7", dark=0.66, blur=4.0, tint=(6, 10, 20), b=0.0, ind=None, names=None):
    fr = warp_map(level, cam)
    if blur > 0.05:
        fr = cv2.GaussianBlur(fr, (0, 0), float(blur))
    if ind:
        kw = dict(ind)
        kw["progress"] = 1.0
        draw_chn(fr, cam, **kw)
    darken(fr, dark, tint)
    if b > 0:
        scrim(fr, "b", b, 0.45)
    return fr


# ------------------------------------------------------------------ cloud veil ("live satellite" feel on map shots)
_CLOUD = None


def _cloud_alpha():
    global _CLOUD
    if _CLOUD is None:
        im = Image.open(ROOT / "assets" / "space" / "fair_clouds_4k.png").convert("RGBA")
        _CLOUD = np.asarray(im)[..., 3].astype(np.float32) / 255.0
    return _CLOUD


@lru_cache(maxsize=16)
def _veil_base(lon_c=104.0, lat_c=35.0, zoom=2.4):
    aa = _cloud_alpha()
    th, tw = aa.shape
    nx, ny = int(W / zoom), int(H / zoom)
    u0 = int((lon_c + 180.0) / 360.0 * tw - nx / 2)
    v0 = int((90.0 - lat_c) / 180.0 * th - ny / 2)
    pad = 320
    us = (np.arange(nx + int(pad / zoom) + 2, dtype=np.int64) + u0) % tw
    vs = np.clip(np.arange(ny + int(200 / zoom) + 2, dtype=np.int64) + v0, 0, th - 1)
    crop = aa[np.ix_(vs, us)]
    out = cv2.resize(crop, (W + pad, H + 240), interpolation=cv2.INTER_CUBIC)
    return np.clip(out, 0, 1).astype(np.float32)


def cloud_veil(fr, t, amt=0.13, speed=9.0, tint=(250, 252, 255), thresh=0.20, gain=1.45, zoom=2.4,
               lon_c=104.0, lat_c=35.0):
    """Drifting real cloud-cover overlay (NASA-style cloud map) for wide 'live satellite' shots."""
    if amt <= 0.003:
        return
    base = _veil_base(float(lon_c), float(lat_c), float(zoom))
    dx = int(t * speed) % 320
    dy = int(t * speed * 0.35) % 240
    a = base[dy:dy + H, dx:dx + W]
    a = np.clip((a - thresh) * gain, 0.0, 1.0) * amt
    c = np.array(tint, np.float32)[None, None, :]
    fr[:] = np.clip(fr.astype(np.float32) * (1 - a[..., None]) + c * a[..., None], 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ rounded masks / windows
@lru_cache(maxsize=64)
def _rmask(w, h, r):
    m = np.zeros((h, w), np.float32)
    cv2.rectangle(m, (r, 0), (w - r, h), 1.0, -1)
    cv2.rectangle(m, (0, r), (w, h - r), 1.0, -1)
    for cx, cy in ((r, r), (w - r, r), (r, h - r), (w - r, h - r)):
        cv2.circle(m, (cx, cy), r, 1.0, -1, lineType=cv2.LINE_AA)
    return m


@lru_cache(maxsize=64)
def _rshadow(w, h, r, pad=36, dy=12, blur=14.0, alpha=0.55):
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    m[pad + dy:pad + dy + h, pad:pad + w] = _rmask(w, h, r)
    return np.clip(cv2.GaussianBlur(m, (0, 0), blur) * alpha, 0, 1)


def rrect_pts(x0, y0, x1, y1, r, n=10):
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts.append(pts[0])
    return pts


def shadow_rect(fr, x0, y0, x1, y1, r=28, alpha=0.55, dy=12, blur=14.0, pad=36):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    sh = _rshadow(x1 - x0, y1 - y0, r, pad, dy, blur, alpha)
    hh, ww = sh.shape
    ax0, ay0, ax1, ay1 = x0 - pad, y0 - pad, x0 - pad + ww, y0 - pad + hh
    cx0, cy0, cx1, cy1 = max(0, ax0), max(0, ay0), min(W, ax1), min(H, ay1)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    s = sh[cy0 - ay0:cy1 - ay0, cx0 - ax0:cx1 - ax0][..., None]
    fr[cy0:cy1, cx0:cx1] = np.clip(fr[cy0:cy1, cx0:cx1].astype(np.float32) * (1 - s), 0, 255).astype(np.uint8)


def mapwin(fr, level, cam, box, r=26, accent=GOLD, border_w=3.0, alpha=1.0, border_alpha=0.85, shadow=True, glow=14.0,
           ind=None, borders=True, names=None, dark=0.0, grade="none", prog=1.0, border_a=0.2, grade_amt=1.0,
           clouds=0.0, cloud_t=0.0, cloud_amt=0.12, cloud_zoom=2.4, cloud_lon=104.0, cloud_lat=35.0, fill_color=None):
    """Draw a rounded real-satellite window. `cam` should have cx,cy = centre of the window box."""
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    cam = cam.copy(cx=(x0 + x1) / 2.0, cy=(y0 + y1) / 2.0)
    tmp = warp_map(level, cam)
    if borders:
        draw_borders(tmp, cam, names=names or NEIGHBORS_CHN, alpha=border_a, width=1.2)
    if clouds > 0:
        cloud_veil(tmp, cloud_t, cloud_amt * clouds, zoom=cloud_zoom, lon_c=cloud_lon, lat_c=cloud_lat)
    if ind is not False and ind is not None:
        kw = dict(ind)
        kw["progress"] = prog
        draw_chn(tmp, cam, **kw)
    if dark > 0.003:
        darken(tmp, dark)
    if grade == "hot":
        tmp = hot_grade(tmp, grade_amt)
    elif grade == "cool":
        tmp = cool_grade(tmp, grade_amt)
    elif grade == "warm":
        tmp = warm_grade(tmp, grade_amt)
    if shadow:
        shadow_rect(fr, x0, y0, x1, y1, r, 0.62)
    m = _rmask(w, h, r)[..., None] * alpha
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    fr[y0:y1, x0:x1] = np.clip(reg * (1 - m) + tmp[y0:y1, x0:x1].astype(np.float32) * m, 0, 255).astype(np.uint8)
    if accent is not None:
        pts = rrect_pts(x0, y0, x1, y1, r)
        glow_stroke(fr, pts, accent, border_w, border_alpha * alpha, glow, 0.55 * alpha * border_alpha, closed=False)


# ------------------------------------------------------------------ typography with event registration
def kicker(fr, text, x, y, t, t0, col=GOLD, size=26, alpha=1.0, bar=True, weight=800, gain=-8.0, shadow=0.85, t1=None):
    ev(t0, "tick", gain)
    a = smooth(ramp(t, t0, t0 + 0.32)) * alpha
    if t1 is not None:
        a *= 1 - smooth(ramp(t, t1 - 0.2, t1))
    if a <= 0.003:
        return 0.0
    if bar:
        lw = 40 * smooth(ramp(t, t0, t0 + 0.4))
        glow_stroke(fr, [(x, y), (x + max(4.0, lw), y)], col, 4.0, a, 9, 0.5, core_color=tuple(min(255, c + 60) for c in col))
        tx = x + 56
    else:
        tx = x
    draw_text(fr, text, tx, y, "inter", size, weight, fill=col, anchor="lm", alpha=a, shadow=shadow, sy=3, sblur=6)
    return a


def head(fr, text, x, y, t, t0, size=130, col=WHITE, face="cond", weight=900, anchor="lm", max_w=None, kind="boom",
         gain=0.0, t1=None, dur=0.30, s=2.1, alpha=1.0, glow=0.0, glow_color=WHITE, shadow=0.62, sy=9, sblur=18,
         spacing=1.0, stroke=0, stroke_fill=(0, 0, 0)):
    """Pop-in hero text (left aligned by default). Registers a cue at t0."""
    ev(t0, kind, gain)
    if t < t0:
        return 0.0
    a, sc = pop(t, t0, dur, s)
    if t1 is not None:
        a = min(a, 1 - smooth(ramp(t, t1 - 0.16, t1)))
    a *= alpha
    if a <= 0.003:
        return 0.0
    if max_w:
        size = fit_size(text, face, size, weight, max_w, stroke=stroke)
    draw_text(fr, text, x, y, face, size, weight, fill=col, anchor=anchor, alpha=a, scale=sc, shadow=shadow, sy=sy,
              sblur=sblur, glow=glow, glow_color=glow_color, spacing=spacing, stroke=stroke, stroke_fill=stroke_fill)
    return a


def words(fr, text, x, y, t, t0, stagger=0.085, size=120, col=WHITE, face="cond", weight=900, anchor="lm", alpha=1.0,
          kind="boom", gain=0.0, gap=0.30, max_w=None, t1=None, **kw):
    """Staggered word pop line. Returns total width."""
    toks = text.split(" ")
    if max_w is not None:
        w0, _ = text_width(text, face, size, weight)
        if w0 > max_w:
            size = int(round(size * max_w / w0))
    widths = [text_width(tk, face, size, weight)[0] for tk in toks]
    g = text_width(" ", face, size, weight)[0] * gap
    tot = sum(widths) + g * (len(toks) - 1)
    xx = x if anchor[0] == "l" else (x - tot if anchor[0] == "r" else x - tot / 2.0)
    ev(t0, kind, gain)
    kw.setdefault("shadow", 0.62)
    kw.setdefault("sy", 9)
    kw.setdefault("sblur", 18)
    for i, (tk, wd) in enumerate(zip(toks, widths)):
        ti = t0 + i * stagger
        a, sc = pop(t, ti, 0.28, 2.0) if t >= ti else (0.0, 0.8)
        if t1 is not None:
            a = min(a, 1 - ramp(t, t1 - 0.16, t1))
        a *= alpha
        if a > 0.003:
            draw_text(fr, tk, xx, y, face, size, weight, fill=col, anchor="lm", alpha=a, scale=sc, **kw)
        xx += wd + g
        if i > 0 and i < 3:
            ev(ti, "tick", -9.0)
    return tot


def line_in(fr, text, x, y, t, t0, face="inter", size=34, weight=800, col=WHITE, dur=0.32, alpha=1.0, anchor="lm",
            max_w=None, t1=None, **kw):
    a = smooth(ramp(t, t0, t0 + dur)) * alpha
    if t1 is not None:
        a *= 1 - smooth(ramp(t, t1 - 0.2, t1))
    if a <= 0.003:
        return 0.0
    if max_w:
        size = fit_size(text, face, size, weight, max_w)
    kw.setdefault("shadow", 0.85)
    kw.setdefault("sy", 4)
    kw.setdefault("sblur", 8)
    draw_text(fr, text, x, y + (1 - smooth(ramp(t, t0, t0 + dur))) * 14, face, size, weight, fill=col, anchor=anchor,
              alpha=a, **kw)
    return a


def counter(fr, x, y, t, t0, dur, v1, fmt="{:,.0f}", v0=0.0, size=190, face="cond", weight=900, col=WHITE, anchor="mm",
            alpha=1.0, prefix="", suffix="", kind="boom", gain=0.0, shadow=0.6, sy=10, sblur=20, glow=0.0,
            glow_color=WHITE, suffix_size=None, suffix_col=None, t1=None, scale=1.0):
    """Count-up number with tick at landing. Returns (alpha, scale)."""
    ev(t0, kind, gain)
    ev(t0 + dur, "tick", -5.0)
    if t < t0:
        return 0.0, 1.0
    u = ease_out(ramp(t, t0, t0 + dur), 3.0)
    val = v0 + (v1 - v0) * u
    a, sc = pop(t, t0, 0.26, 1.8)
    if t1 is not None:
        a = min(a, 1 - smooth(ramp(t, t1 - 0.2, t1)))
    a *= alpha
    if a <= 0.003:
        return 0.0, sc
    txt = prefix + fmt.format(val) + suffix
    draw_text(fr, txt, x, y, face, int(size * scale), weight, fill=col, anchor=anchor, alpha=a, scale=sc, shadow=shadow,
              sy=sy, sblur=sblur, glow=glow, glow_color=glow_color)
    return a, sc


def tag(fr, text, x, y, t, t0, col=GOLD, size=28, icon=None, alpha=1.0, gain=-4.0, anchor="mm", bg=INK, bg_alpha=0.88,
        dur=0.28, kind="pop", face="inter", pad_x=22, pad_y=12, scale=1.0, border_alpha=0.85, t1=None):
    ev(t0, kind, gain)
    if t < t0:
        return 0.0, None
    a, sc = pop(t, t0, dur, 2.0)
    if t1 is not None:
        a = min(a, 1 - smooth(ramp(t, t1 - 0.18, t1)))
    a *= alpha
    if a <= 0.003:
        return 0.0, None
    box = draw_chip(fr, text, x, y, size=int(size), alpha=a, scale=sc * scale, fg=col, bg=bg,
                    bg_alpha=bg_alpha, border=col, border_alpha=border_alpha, pad_x=pad_x, pad_y=pad_y, icon=icon,
                    anchor=anchor, face=face)
    return a, box


def panel(fr, x, y, w, h, t, t0, accent=GOLD, alpha=1.0, fill=(10, 15, 26), fill_alpha=0.90, radius=26,
          shadow=0.55, gain=-3.0, kind="pop", dur=0.30, outline_w=3, scale=1.0, outline_alpha=0.80, t1=None):
    """Glass panel popping in (centre anchored). Returns (alpha, scale)."""
    ev(t0, kind, gain)
    if t < t0:
        return 0.0, 1.0
    a, sc = pop(t, t0, dur, 2.0)
    if t1 is not None:
        a = min(a, 1 - smooth(ramp(t, t1 - 0.2, t1)))
    a *= alpha
    if a <= 0.003:
        return 0.0, sc
    spr = panel_sprite(int(round(w * scale)), int(round(h * scale)), radius=radius, fill=fill, alpha=fill_alpha,
                       outline=accent, outline_alpha=outline_alpha, outline_w=outline_w, shadow=shadow,
                       top_highlight=True)
    blit_scaled(fr, spr, x, y, scale=sc, alpha=a, anchor="mm")
    return a, sc


def glass(fr, x, y, w, h, a=1.0, sc=1.0, accent=GOLD, fill_alpha=0.90, radius=26, outline_w=3, shadow=0.55,
          fill=(10, 15, 26), outline_alpha=0.80):
    """Blit a glass panel directly (a = overall alpha, sc = extra scale)."""
    if a <= 0.003 or sc <= 0.01:
        return
    spr = panel_sprite(int(round(w)), int(round(h)), radius=int(radius), fill=fill, alpha=fill_alpha, outline=accent,
                       outline_alpha=outline_alpha, outline_w=outline_w, shadow=shadow, top_highlight=True)
    blit_scaled(fr, spr, x, y, scale=sc, alpha=a, anchor="mm")


def ico(fr, name, x, y, size, t=None, t0=0.0, alpha=1.0, gain=-4.0, kind="pop", **kw):
    sc = 1.0
    if t is not None:
        ev(t0, kind, gain)
        if t < t0:
            return 0.0
        a, sc = pop(t, t0, 0.28, 2.2)
        alpha *= a
    if alpha <= 0.003:
        return 0.0
    kw.setdefault("shadow", 0.55)
    kw.setdefault("shadow_blur", 10)
    kw.setdefault("shadow_off", (0, 7))
    draw_icon(fr, name, x, y, int(round(size * sc)), alpha=alpha, **kw)
    return alpha


def badge(fr, x, y, icon, size, accent=GOLD, t=None, t0=0.0, alpha=1.0, gain=-3.0, kind="pop", fg=None, ring=False,
          t_pulse=None, **kw):
    sc = 1.0
    if t is not None:
        ev(t0, kind, gain)
        if t < t0:
            return 0.0
        a, sc = pop(t, t0, 0.30, 2.2)
        alpha *= a
    if alpha <= 0.003:
        return 0.0
    draw_badge(fr, x, y, icon, int(round(size * sc)), bg=accent, fg=fg or fg_for(accent), alpha=alpha, ring=ring,
               t=t_pulse, ring_color=accent, **kw)
    return alpha


def lrow(fr, x, y, w, h, icon, title, accent=GOLD, t=None, t0=0.0, alpha=1.0, sub=None, num=None, t_pulse=None,
         gain=-2.0, kind="pop", title_size=40, title_face="cond", icon_kind="badge", t1=None):
    sc = 1.0
    if t is not None:
        ev(t0, kind, gain)
        if t < t0:
            return 0.0
        a, sc = pop(t, t0, 0.30, 2.0)
        if t1 is not None:
            a *= 1 - smooth(ramp(t, t1 - 0.2, t1))
        alpha *= a
    if alpha <= 0.003:
        return 0.0
    row_card(fr, x, y, w * sc, h * sc, icon, title, accent=accent, alpha=alpha, scale=1.0, num=num, sub=sub,
             title_size=title_size, title_face=title_face, icon_kind=icon_kind, fill=(10, 15, 26), fill_alpha=0.92,
             radius=24, sub_size=21)
    return alpha


def stamp_at(fr, t, at, x, y, text, size=140, color=RED, angle=-8.0, jolt=True, gain=1.0, alpha=1.0):
    ev(at, "stamp", gain)
    if t < at:
        return 0.0
    return stamp(fr, t, at, x, y, text, size=size, color=color, angle=angle, jolt=jolt, alpha=alpha) or 0.0


def flag_dot(fr, cam, lon, lat, kind=None, label=None, t=0.0, alpha=1.0, col=GOLD, flag_size=72, label_size=25,
             label_dx=0, label_dy=58, pulse=True, sub=None):
    return map_pin(fr, cam, lon, lat, kind=kind, label=label, t=t, alpha=alpha, col=col, flag_size=flag_size,
                   label_size=label_size, label_dx=label_dx, label_dy=label_dy, pulse=pulse, sub=sub)


def halo(fr, x, y, r, color=GOLD, alpha=0.5, sy=1.0):
    """Soft additive radial glow using cached radial() at integer params."""
    m = radial(max(8, int(r)), int(x), int(y), float(sy))
    reg = fr.astype(np.float32) + m[..., None] * np.array(color, np.float32) * alpha
    fr[:] = np.clip(reg, 0, 255).astype(np.uint8)


def ring_count(fr, x, y, r, frac, color=GOLD, alpha=1.0, width=10.0, glow=14.0):
    if alpha <= 0.003:
        return
    th = np.linspace(-math.pi / 2, -math.pi / 2 + 2 * math.pi * clamp(frac), max(3, int(120 * clamp(frac)) + 2))
    pts = np.stack([x + r * np.cos(th), y + r * np.sin(th)], 1).astype(np.float32)
    ring(fr, x, y, r, WHITE, width=width * 0.7, alpha=alpha * 0.12, glow=3, glow_alpha=0.1)
    glow_stroke(fr, pts, color, width, alpha, glow, 0.55 * alpha, core_color=tuple(min(255, c + 70) for c in color))


def chevron(fr, x, y, size, color=GOLD, alpha=1.0, ang=0.0):
    """Small arrow marker."""
    if alpha <= 0.003:
        return
    a = math.radians(ang)
    pts = []
    for k, (dx, dy) in enumerate(((size, 0), (-size * 0.7, -size * 0.75), (-size * 0.35, 0), (-size * 0.7, size * 0.75))):
        pts.append((x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)))
    fill_poly(fr, pts, color, alpha=alpha)


def flagchip(fr, cam, lon, lat, kind, text, t=0.0, t0=0.0, col=GOLD, flag_size=76, size=27, alpha=1.0, gain=-3.0,
             dy=0.0, sub=None, label_dy=None, pulse=True):
    """Pulsing dot + round flag above + chip label below, popping at t0. Returns screen point."""
    ev(t0, "pop", gain)
    if t < t0:
        return None
    a, sc = pop(t, t0, 0.30, 2.0)
    px, py = cam.project(lon, lat)
    px, py = float(px), float(py) + dy
    if pulse:
        pulse_marker(fr, px, py, r0=12, color=col, t=t, alpha=a * alpha * 0.9, ringmax=38)
    fill_circle(fr, px, py, 7, col, alpha=a * alpha, glow=10, glow_alpha=0.55)
    fill_circle(fr, px, py, 3.2, WHITE, alpha=a * alpha)
    fy = py - 14 - flag_size * 0.5 * sc
    draw_flag(fr, kind, px, fy, size=int(flag_size * sc), alpha=a * alpha, scale=1.0)
    ly = py + (label_dy if label_dy is not None else 54)
    draw_chip(fr, text, px, ly, size=int(size), alpha=a * alpha, scale=sc, fg=WHITE, bg=INK, bg_alpha=0.90,
              border=col, border_alpha=0.85, pad_x=18, pad_y=10)
    if sub:
        draw_text(fr, sub, px, ly + size * 0.5 + 26, "inter", 21, 800, fill=col, anchor="mm", alpha=a * alpha,
                  shadow=0.85, sy=3, sblur=5)
    return px, py


def ripple(fr, x, y, t, t0, color=GOLD, n=3, gap=0.7, speed=420.0, alpha=0.6, width=4.0, sy=1.0):
    """Expanding echo rings starting at t0."""
    if t < t0:
        return
    for k in range(n):
        u = (t - t0 - k * gap) / 1.9
        if u <= 0 or u >= 1:
            continue
        r = 30 + speed * ease_out(u, 2.2)
        ring(fr, x, y, r, color, width * (1 - 0.5 * u), alpha=alpha * (1 - u) ** 1.4, glow=10, glow_alpha=0.4 * alpha * (1 - u))


def arc(fr, cam, p0, p1, bend=0.15, col=GOLD, t=0.0, t0=0.0, dur=0.85, w=5.5, dash=None, gap=None, arrow=True,
        gain=-8.0, phase=0.0, alpha=1.0, head=26):
    """Progress-drawn glowing arc between two lon/lat points, with riser/tick cues."""
    pr = smooth(ramp(t, t0, t0 + dur))
    ev(t0, "riser", gain)
    ev(t0 + dur, "tick", -6.0)
    if pr <= 0.004:
        return None
    return draw_arc_ll(fr, cam, p0, p1, bend=bend, color=col, width=w, alpha=alpha, glow=14, glow_alpha=0.6,
                       progress=pr, arrow=arrow, head=head, dash=dash, gap=gap, phase=phase, n=90)


def tile(fr, cx, cy, w, h, icon, lines, col=GOLD, t=0.0, t0=0.0, badge_size=None, size=48, sub_size=27, gain=-2.0,
         alpha=1.0, icon_kind="badge", fill_alpha=0.93, radius=26, fill=(10, 15, 26), lines_col=None, icon_fg=None,
         pulse=None, shadow=0.52, dur=0.30, t1=None, sc=1.0):
    """Horizontal info card: icon at left, first line big, further lines small. Pops at t0, registers cue."""
    ev(t0, "pop", gain)
    if t < t0:
        return 0.0
    a, sc0 = pop(t, t0, dur, 2.0)
    if t1 is not None:
        a = min(a, 1 - smooth(ramp(t, t1 - 0.2, t1)))
    a *= alpha
    if a <= 0.003:
        return 0.0
    sc0 *= sc
    glass(fr, cx, cy, w, h, a, sc0, accent=col, fill_alpha=fill_alpha, radius=radius, shadow=shadow, fill=fill)
    bs = (badge_size or int(h * 0.56)) * sc0
    bx = cx - w * sc0 / 2.0 + h * sc0 * 0.50
    tx = bx
    if icon:
        if icon_kind == "icon":
            draw_icon(fr, icon, bx, cy, int(bs * 1.05), alpha=a, shadow=0.55, shadow_blur=10)
        else:
            draw_badge(fr, bx, cy, icon, int(bs), bg=col, fg=icon_fg or fg_for(col), alpha=a, border=max(2, int(6 * sc0)))
        tx = bx + bs * 0.5 + 28 * sc0
    else:
        tx = cx - w * sc0 / 2.0 + 28 * sc0
    n = len(lines)
    if n == 1:
        draw_text(fr, lines[0], tx, cy, "cond", int(size * sc0), 900, fill=WHITE, anchor="lm", alpha=a, shadow=0.75, sy=4, sblur=8)
    else:
        step = (sub_size + 11) * sc0
        y0 = cy - step * (n - 1) / 2.0
        draw_text(fr, lines[0], tx, y0 - 3 * sc0, "cond", int(size * sc0), 900, fill=WHITE, anchor="lm", alpha=a,
                  shadow=0.75, sy=3, sblur=7)
        for i, ln in enumerate(lines[1:]):
            c = (lines_col[i] if lines_col and i < len(lines_col) and lines_col[i] else col)
            draw_text(fr, ln, tx + 1, y0 + step * (i + 1) + 2, "inter", int(sub_size * sc0), 800, fill=c, anchor="lm",
                      alpha=a * 0.97, shadow=0.85, sy=2, sblur=4)
    return a


# ------------------------------------------------------------------ anchored pop-ups (grow out of a place, retract into it)
def apop(fr, cam, lon, lat, t, t0, t1, kind="chip", text="", sub=None, icon=None, flag=None, col=GOLD, dx=0.0, dy=-96.0,
         size=30, alpha=1.0, gain=-2.0, stem=True, w=None, h=None, icon_size=None, flag_size=76, grow=0.30,
         retract=0.26, title_size=44, sub_size=23, lines=None, text_col=WHITE, border=None, bg=INK, sub_col=None,
         node=True, gain_out=-7.0, face="inter", fill_alpha=0.92, radius=24, weight=800, anchor_ring=True, title=None):
    """Location-bound pop-up: emerges from (lon,lat), unfolds along (dx,dy), and retracts back into (lon,lat) at t1.

    kind: chip | flag | icon | tile | text
    Registers a 'pop' cue at t0 and a soft 'swish' cue when it retracts.
    """
    ev(t0, "pop", gain)
    ev(t1 - retract * 0.45, "swish", gain_out)
    if t < t0 or t >= t1:
        return None
    px, py = cam.project(lon, lat)
    px, py = float(px), float(py)
    g = smooth(ramp(t, t0, t0 + grow))
    rr = ramp(t, t1 - retract, t1)
    rr_e = ease_in(rr, 1.9)
    pos = ease_out(g, 2.4) * (1.0 - rr_e)
    if g < 1.0:
        sc = 0.06 + 0.94 * ease_back(g, 1.7)
    else:
        sc = 1.0
    sc *= max(0.0, 1.0 - 0.93 * rr_e)
    a = min(1.0, g * 2.4) * (1.0 - smooth(rr)) * alpha
    if a <= 0.004:
        return None
    cx = px + dx * pos
    cy = py + dy * pos
    if stem and (abs(dx) + abs(dy)) > 8:
        glow_stroke(fr, [(px, py), (cx, cy)], col, 3.2, a * 0.88, 8, 0.42 * a, core_color=_light(col, 70))
    if node:
        if anchor_ring and g < 1.0:
            ring(fr, px, py, 12 + 44 * ease_out(g, 2.0), col, 3.5, alpha=a * 0.9, glow=8, glow_alpha=0.4 * a)
        if rr > 0:
            ring(fr, px, py, 12 + 40 * (1 - ease_out(rr, 2.0)), col, 3.5, alpha=smooth(rr) * 0.9, glow=8, glow_alpha=0.4)
        fill_circle(fr, px, py, 6.5, col, alpha=a, glow=9, glow_alpha=0.55)
        fill_circle(fr, px, py, 2.8, WHITE, alpha=a)
    if kind == "chip":
        draw_chip(fr, text, cx, cy, size=int(size), alpha=a, scale=sc, fg=text_col, bg=bg, bg_alpha=0.90,
                  border=border or col, border_alpha=0.9, pad_x=20, pad_y=11, icon=icon, face=face, weight=weight)
        if sub:
            draw_text(fr, sub, cx, cy + (size * 0.62 + 22 + 24) * sc, "inter", max(10, int(22 * min(1.0, sc + 0.1))), 800,
                      fill=sub_col or col, anchor="mm", alpha=a, shadow=0.85, sy=3, sblur=5)
    elif kind == "flag":
        fs = int(flag_size * sc)
        draw_flag(fr, flag, cx, cy, size=fs, alpha=a, scale=1.0)
        draw_chip(fr, text, cx, cy + (flag_size * 0.5 + size * 0.62 + 8) * sc, size=int(size), alpha=a, scale=sc,
                  fg=text_col, bg=bg, bg_alpha=0.90, border=border or col, border_alpha=0.9, pad_x=18, pad_y=10, icon=icon)
        if sub:
            draw_text(fr, sub, cx, cy + (flag_size * 0.5 + size * 1.30 + 44) * sc, "inter", max(10, int(22 * min(1.0, sc + 0.1))),
                      800, fill=sub_col or col, anchor="mm", alpha=a, shadow=0.85, sy=3, sblur=5)
    elif kind == "icon":
        bs = icon_size or 86
        draw_badge(fr, cx, cy, icon, int(round(bs * sc)), bg=col, fg=fg_for(col), alpha=a, border=max(2, int(6 * sc)))
        if text:
            draw_chip(fr, text, cx, cy + (bs * 0.5 + size * 0.62 + 10) * sc, size=int(size), alpha=a, scale=sc,
                      fg=text_col, bg=bg, bg_alpha=0.90, border=border or col, border_alpha=0.9, pad_x=18, pad_y=10)
        if sub:
            draw_text(fr, sub, cx, cy + (bs * 0.5 + size * 1.30 + 46) * sc, "inter", max(10, int(22 * min(1.0, sc + 0.1))),
                      800, fill=sub_col or col, anchor="mm", alpha=a, shadow=0.85, sy=3, sblur=5)
    elif kind == "tile":
        ls = lines if lines is not None else ([text] + ([sub] if sub else []))
        hh = h or 116
        if w is None:
            tw0 = max(text_width(l, "cond", title_size, 900)[0] for l in ls[:1])
            w = int(tw0 + hh * 0.62 + 74)
        glass(fr, cx, cy, w, hh, a, sc, accent=col, fill_alpha=fill_alpha, radius=radius, shadow=0.52)
        ww, hhh = w * sc, hh * sc
        bs = hhh * 0.56
        bx = cx - ww / 2.0 + hhh * 0.50
        if icon:
            draw_badge(fr, bx, cy, icon, int(max(4, bs)), bg=col, fg=fg_for(col), alpha=a, border=max(2, int(6 * sc)))
            tx = bx + bs * 0.5 + 26 * sc
        else:
            tx = cx - ww / 2.0 + 30 * sc
        n = len(ls)
        if n == 1:
            draw_text(fr, ls[0], tx, cy, "cond", max(8, int(title_size * sc)), 900, fill=text_col, anchor="lm", alpha=a,
                      shadow=0.75, sy=3, sblur=7)
        else:
            step = (sub_size + 10) * sc
            y0 = cy - step * (n - 1) / 2.0
            draw_text(fr, ls[0], tx, y0 - 2 * sc, "cond", max(8, int(title_size * sc)), 900, fill=text_col, anchor="lm",
                      alpha=a, shadow=0.75, sy=3, sblur=7)
            for i, ln in enumerate(ls[1:]):
                draw_text(fr, ln, tx + 1, y0 + step * (i + 1) + 2, "inter", max(7, int(sub_size * sc)), 800,
                          fill=sub_col or col, anchor="lm", alpha=a * 0.97, shadow=0.85, sy=2, sblur=4)
    elif kind == "text":
        draw_text(fr, text, cx, cy, "cond", max(8, int(size * sc)), 900, fill=text_col, anchor="mm", alpha=a,
                  shadow=0.72, sy=6, sblur=14)
        if sub:
            draw_text(fr, sub, cx, cy + (size * 0.70 + 26) * sc, "inter", max(10, int(24 * min(1.0, sc + 0.08))), 800,
                      fill=sub_col or col, anchor="mm", alpha=a, shadow=0.85, sy=3, sblur=5)
    return px, py
