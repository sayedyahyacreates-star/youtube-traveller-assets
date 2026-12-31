#!/usr/bin/env python3
"""Shared scene vocabulary for the Afghanistan short: grading, timers, cards, gauges, pins."""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kit import *  # noqa
from core import _font  # noqa

# ------------------------------------------------------------------ palette
MINT = (110, 240, 185)
CYAN = (90, 220, 255)
ICE = (150, 214, 255)
AMBER = (255, 182, 60)
EMBER = (255, 104, 48)

# hero map colour sets for draw_afg
AFG_GOLD = dict(fill=(255, 172, 46), fill_alpha=0.20, hatch=(255, 208, 96), hatch_alpha=0.34,
                outline=(255, 202, 88), core=(255, 240, 196), outline_width=5.0, outline_glow=18.0)
AFG_RED = dict(fill=(232, 52, 58), fill_alpha=0.24, hatch=(255, 96, 92), hatch_alpha=0.36,
               outline=(255, 86, 84), core=(255, 214, 210), outline_width=5.0, outline_glow=18.0)
AFG_GREEN = dict(fill=(36, 200, 128), fill_alpha=0.20, hatch=(110, 248, 176), hatch_alpha=0.34,
                 outline=(92, 244, 164), core=(222, 255, 240), outline_width=5.0, outline_glow=18.0)
AFG_COOL = dict(fill=(66, 140, 255), fill_alpha=0.22, hatch=(130, 190, 255), hatch_alpha=0.36,
                outline=(126, 188, 255), core=(228, 242, 255), outline_width=5.0, outline_glow=18.0)
AFG_ICE = dict(fill=(96, 176, 255), fill_alpha=0.22, hatch=(170, 220, 255), hatch_alpha=0.36,
               outline=(150, 210, 255), core=(234, 246, 255), outline_width=5.0, outline_glow=18.0)
AFG_HOT = dict(fill=(255, 110, 40), fill_alpha=0.20, hatch=(255, 170, 80), hatch_alpha=0.34,
               outline=(255, 150, 64), core=(255, 230, 190), outline_width=5.0, outline_glow=18.0)

IND_GOLD = dict(fill=(255, 172, 46), fill_alpha=0.20, hatch=(255, 208, 96), hatch_alpha=0.32,
                outline=(255, 196, 84), core=(255, 238, 200), outline_width=5.0, outline_glow=18.0)
IND_RED = dict(fill=(232, 52, 58), fill_alpha=0.22, hatch=(255, 96, 92), hatch_alpha=0.34,
               outline=(255, 102, 92), core=(255, 220, 214), outline_width=5.0, outline_glow=18.0)
IND_GREEN = dict(fill=(36, 200, 128), fill_alpha=0.18, hatch=(110, 248, 176), hatch_alpha=0.32,
                 outline=(96, 240, 172), core=(220, 255, 236), outline_width=5.0, outline_glow=18.0)
IND_COOL = dict(fill=(66, 140, 255), fill_alpha=0.20, hatch=(130, 190, 255), hatch_alpha=0.34,
                outline=(120, 186, 255), core=(226, 240, 255), outline_width=5.0, outline_glow=18.0)
IND_ICE = dict(fill=(96, 176, 255), fill_alpha=0.15, hatch=(170, 220, 255), hatch_alpha=0.24,
               outline=(140, 206, 255), core=(232, 244, 255), outline_width=5.0, outline_glow=18.0)
IND_HOT = dict(fill=(255, 110, 40), fill_alpha=0.18, hatch=(255, 170, 80), hatch_alpha=0.32,
               outline=(255, 150, 64), core=(255, 230, 190), outline_width=5.0, outline_glow=18.0)
IND_OFF = dict(fill=(120, 140, 170), fill_alpha=0.10, hatch=(170, 190, 220), hatch_alpha=0.18,
               outline=(190, 205, 228), core=(240, 246, 255), outline_width=3.5, outline_glow=12.0,
               outline_alpha=0.55)

CHN_GOLD = dict(fill=(255, 172, 46), fill_alpha=0.20, hatch=(255, 208, 96), hatch_alpha=0.30,
                outline=(255, 196, 84), core=(255, 238, 200), outline_width=5.0, outline_glow=18.0)
CHN_RED = dict(fill=(232, 52, 58), fill_alpha=0.22, hatch=(255, 96, 92), hatch_alpha=0.34,
               outline=(255, 102, 92), core=(255, 220, 214), outline_width=5.0, outline_glow=18.0)
CHN_GREEN = dict(fill=(36, 200, 128), fill_alpha=0.18, hatch=(110, 248, 176), hatch_alpha=0.32,
                 outline=(96, 240, 172), core=(220, 255, 236), outline_width=5.0, outline_glow=18.0)
CHN_COOL = dict(fill=(66, 140, 255), fill_alpha=0.20, hatch=(130, 190, 255), hatch_alpha=0.34,
                outline=(120, 186, 255), core=(226, 240, 255), outline_width=5.0, outline_glow=18.0)
CHN_ICE = dict(fill=(96, 176, 255), fill_alpha=0.15, hatch=(170, 220, 255), hatch_alpha=0.24,
               outline=(140, 206, 255), core=(232, 244, 255), outline_width=5.0, outline_glow=18.0)
CHN_HOT = dict(fill=(255, 110, 40), fill_alpha=0.18, hatch=(255, 170, 80), hatch_alpha=0.32,
               outline=(255, 150, 64), core=(255, 230, 190), outline_width=5.0, outline_glow=18.0)
CHN_OFF = dict(fill=(120, 140, 170), fill_alpha=0.10, hatch=(170, 190, 220), hatch_alpha=0.18,
               outline=(190, 205, 228), core=(240, 246, 255), outline_width=3.5, outline_glow=12.0,
               outline_alpha=0.55)

BGD_GOLD = dict(fill=(255, 172, 46), fill_alpha=0.20, hatch=(255, 208, 96), hatch_alpha=0.30,
                outline=(255, 196, 84), core=(255, 238, 200), outline_width=5.0, outline_glow=18.0)
BGD_RED = dict(fill=(232, 52, 58), fill_alpha=0.22, hatch=(255, 96, 92), hatch_alpha=0.34,
               outline=(255, 102, 92), core=(255, 220, 214), outline_width=5.0, outline_glow=18.0)
BGD_GREEN = dict(fill=(36, 200, 128), fill_alpha=0.18, hatch=(110, 248, 176), hatch_alpha=0.32,
                 outline=(96, 240, 172), core=(220, 255, 236), outline_width=5.0, outline_glow=18.0)
BGD_COOL = dict(fill=(66, 140, 255), fill_alpha=0.20, hatch=(130, 190, 255), hatch_alpha=0.34,
                outline=(120, 186, 255), core=(226, 240, 255), outline_width=5.0, outline_glow=18.0)
BGD_ICE = dict(fill=(96, 176, 255), fill_alpha=0.15, hatch=(170, 220, 255), hatch_alpha=0.24,
               outline=(140, 206, 255), core=(232, 244, 255), outline_width=5.0, outline_glow=18.0)
BGD_HOT = dict(fill=(255, 110, 40), fill_alpha=0.18, hatch=(255, 170, 80), hatch_alpha=0.32,
               outline=(255, 150, 64), core=(255, 230, 190), outline_width=5.0, outline_glow=18.0)
BGD_OFF = dict(fill=(120, 140, 170), fill_alpha=0.10, hatch=(170, 190, 220), hatch_alpha=0.18,
               outline=(190, 205, 228), core=(240, 246, 255), outline_width=3.5, outline_glow=12.0,
               outline_alpha=0.55)


NOTE_Y = 58


# ------------------------------------------------------------------ text timers
def fit_size(text, face, size, weight=900, max_w=980, stroke=0):
    w, _ = text_width(text, face, size, weight, stroke=stroke)
    return int(round(size * min(1.0, max_w / max(w, 1))))


def ptext(fr, text, x, y, t, t0, face="cond", size=160, weight=900, fill=WHITE, t1=None, dur=0.30, s=2.1,
          alpha=1.0, max_w=None, **kw):
    """Pop-in text (overshoot scale). Optional t1 fade-out. Returns alpha."""
    if t < t0:
        return 0.0
    if t1 is not None:
        a, sc = popwin(t, t0, t1, dur, s)
    else:
        a, sc = pop(t, t0, dur, s)
    a *= alpha
    if a <= 0.003:
        return 0.0
    if max_w:
        size = fit_size(text, face, size, weight, max_w, stroke=kw.get("stroke", 0))
    kw.setdefault("shadow", 0.65)
    kw.setdefault("sy", 10)
    kw.setdefault("sblur", 18)
    draw_text(fr, text, x, y, face, size, weight, fill=fill, anchor="mm", alpha=a, scale=sc, **kw)
    return a


def ftext(fr, text, x, y, t, t0, face="inter", size=38, weight=800, fill=GOLD, dur=0.25, alpha=1.0, max_w=None, **kw):
    """Fade/rise-in text (no pop). Returns alpha."""
    a = smooth(ramp(t, t0, t0 + dur)) * alpha
    if a <= 0.003:
        return 0.0
    if max_w:
        size = fit_size(text, face, size, weight, max_w, stroke=kw.get("stroke", 0))
    kw.setdefault("shadow", 0.9)
    kw.setdefault("sy", 4)
    kw.setdefault("sblur", 8)
    draw_text(fr, text, x, y, face, size, weight, fill=fill, anchor="mm", alpha=a, **kw)
    return a


def note(fr, text, y=NOTE_Y, alpha=0.62, t=None, t0=0.0):
    a = alpha * (smooth(ramp(t, t0, t0 + 0.3)) if t is not None else 1.0)
    if a <= 0.003:
        return
    draw_text(fr, text, W / 2, y, "mono", 19, 500, fill=(226, 232, 244), anchor="mm", alpha=a, shadow=0.85, sy=2, sblur=4)


# ------------------------------------------------------------------ colour grades
def cool_grade(fr, amt=1.0):
    x = fr.astype(np.float32)
    x[..., 0] *= 1.0 - 0.10 * amt
    x[..., 1] *= 1.0 + 0.02 * amt
    x[..., 2] *= 1.0 + 0.16 * amt
    lum = x.max(axis=2, keepdims=True) / 255.0
    x += (lum ** 2.0) * np.array([-8, 8, 34], np.float32)[None, None, :] * amt
    return np.clip(x, 0, 255).astype(np.uint8)


def hot_grade(fr, amt=1.0):
    x = fr.astype(np.float32)
    x[..., 0] *= 1.0 + 0.14 * amt
    x[..., 1] *= 1.0 + 0.05 * amt
    x[..., 2] *= 1.0 - 0.14 * amt
    lum = x.max(axis=2, keepdims=True) / 255.0
    x += (lum ** 2.2) * np.array([60, 24, -6], np.float32)[None, None, :] * amt
    return np.clip(x, 0, 255).astype(np.uint8)


def darken(fr, amt=0.4, color=(6, 10, 18)):
    fr[:] = (fr.astype(np.float32) * (1 - amt) + np.array(color, np.float32) * amt).astype(np.uint8)


@lru_cache(maxsize=24)
def radial(sig, cx=960, cy=540, sy=1.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + ((yy - cy) * sy) ** 2)
    return np.exp(-(d / sig) ** 2).astype(np.float32)


def glow_add(fr, sig, cx, cy, color, strength=1.0, sy=1.0):
    m = radial(int(sig), int(cx), int(cy), float(sy))
    reg = fr.astype(np.float32) + m[..., None] * np.array(color, np.float32)[None, None, :] * strength
    np.clip(reg, 0, 255, out=reg)
    fr[:] = reg.astype(np.uint8)


# ------------------------------------------------------------------ map base
def map_base(level, cam, ind=None, borders=True, border_alpha=0.22, names=None, prog=1.0, ind_progress=None):
    fr = warp_map(level, cam)
    if borders:
        draw_borders(fr, cam, names=names or NEIGHBORS_BGD, alpha=border_alpha, width=1.4)
    if ind is not False and ind is not None:
        kw = dict(BGD_GOLD if ind is None else ind)
        kw["progress"] = prog if ind_progress is None else ind_progress
        draw_bgd(fr, cam, **kw)
    return fr


def cam_xy(lon, lat, z, rot=0.0, cx=W / 2, cy=H / 2):
    return Cam(lon=lon, lat=lat, z=z, rot=rot, cx=cx, cy=cy)


def map_pin(fr, cam, lon, lat, kind=None, label=None, t=0.0, alpha=1.0, scale=1.0, col=GOLD, flag_size=76,
            label_size=25, flag_dy=-48, label_dy=58, label_bg=INK, label_fg=WHITE, label_border=None, px=None, py=None,
            sub=None, label_dx=0, sub_fill=None, pulse=True, dot_r=7.0):
    """Flag pin on a map: pulsing dot, optional flag above, label chip below. Returns (x, y)."""
    if alpha <= 0.003:
        return None
    if px is None or py is None:
        xx, yy = cam.project(lon, lat)
        px, py = float(xx), float(yy)
    if pulse:
        pulse_marker(fr, px, py, r0=13 * scale, color=col, t=t, alpha=alpha * 0.9, core=False, ringmax=42 * scale)
    fill_circle(fr, px, py, dot_r * scale, col, alpha=alpha, glow=9, glow_alpha=0.55)
    fill_circle(fr, px, py, 3.2 * scale, WHITE, alpha=alpha)
    if kind:
        draw_flag(fr, kind, px, py + flag_dy * scale, size=int(flag_size * scale), alpha=alpha)
    if label:
        box = draw_chip(fr, label, px + label_dx * scale, py + label_dy * scale, size=int(label_size * scale),
                        alpha=alpha, fg=label_fg, bg=label_bg, bg_alpha=0.90, border=label_border or col,
                        border_alpha=0.80, pad_x=18, pad_y=10)
        if sub:
            draw_text(fr, sub, px + label_dx * scale, py + (label_dy + 38) * scale, "inter", int(20 * scale), 800,
                      fill=sub_fill or col, anchor="mm", alpha=alpha, shadow=0.85, sy=3, sblur=5)
        return px, py, box
    return px, py


# ------------------------------------------------------------------ shapes / charts
def dot_grid(fr, cx, cy, cols, rows, pitch, r, fill_n, fill_col=RED, alpha=1.0, rest_col=WHITE, rest_alpha=0.16,
             glow=6.0, gap=0.0):
    """Grid of dots; first fill_n (float ok) dots are highlighted, progressively growing."""
    x0 = cx - (cols - 1) * pitch / 2.0
    y0 = cy - (rows - 1) * pitch / 2.0
    for i in range(cols * rows):
        r_, c_ = divmod(i, cols)
        x = x0 + c_ * pitch
        y = y0 + r_ * pitch
        f = clamp(fill_n - i, 0.0, 1.0)
        if f > 0.01:
            rr = r * (0.35 + 0.65 * f)
            fill_circle(fr, x, y, rr, fill_col, alpha=alpha * 0.95 * f, glow=glow, glow_alpha=0.35 * alpha * f)
        else:
            fill_circle(fr, x, y, r, rest_col, alpha=alpha * rest_alpha)


def gauge(fr, cx, cy, r, frac, color=RED, alpha=1.0, width=16.0, track=WHITE, track_alpha=0.14, glow=16.0,
          start=-90.0, n=180):
    """Circular arc gauge (clockwise from start, degrees, -90 = 12 o'clock)."""
    if alpha <= 0.003:
        return
    th = np.radians(np.linspace(0, 360, n + 1) + start)
    pts = np.stack([cx + r * np.cos(th), cy + r * np.sin(th)], 1).astype(np.float32)
    glow_stroke(fr, pts, color=track, width=width * 0.8, alpha=alpha * track_alpha, glow=5, glow_alpha=alpha * 0.2)
    f = clamp(frac)
    if f > 0.003:
        th2 = np.radians(np.linspace(0, 360 * f, max(3, int(round(n * f)) + 1)) + start)
        p2 = np.stack([cx + r * np.cos(th2), cy + r * np.sin(th2)], 1).astype(np.float32)
        core = tuple(min(255, int(c * 0.55 + 135)) for c in color[:3])
        glow_stroke(fr, p2, color=color, width=width, alpha=alpha, glow=glow, glow_alpha=0.6 * alpha, core_color=core)


def bar(fr, x0, x1, y, frac, color=GOLD, thick=18.0, alpha=1.0, glow=12.0, track_alpha=0.13):
    xm = (x0 + x1) / 2.0
    if track_alpha > 0:
        glow_stroke(fr, [(x0, y), (x1, y)], color=WHITE, width=thick, alpha=alpha * track_alpha, glow=4, glow_alpha=alpha * 0.15,
                    core_color=(210, 216, 228))
    f = clamp(frac)
    if f > 0.01:
        xe = x0 + (x1 - x0) * f
        core = tuple(min(255, int(c * 0.55 + 135)) for c in color[:3])
        glow_stroke(fr, [(x0, y), (xe, y)], color=color, width=thick, alpha=alpha, glow=glow, glow_alpha=0.55 * alpha, core_color=core)


def rect(fr, x0, y0, x1, y1, color, alpha=1.0):
    x0, y0, x1, y1 = int(max(0, x0)), int(max(0, y0)), int(min(W, x1)), int(min(H, y1))
    if x1 <= x0 or y1 <= y0 or alpha <= 0.003:
        return
    reg = fr[y0:y1, x0:x1].astype(np.float32)
    reg = reg * (1 - alpha) + np.array(color[:3], np.float32)[None, None, :] * alpha
    fr[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)


def fg_for(accent):
    lum = 0.299 * accent[0] + 0.587 * accent[1] + 0.114 * accent[2]
    return INK if lum > 150 else WHITE


# ------------------------------------------------------------------ cards
def card(fr, cx, cy, w, h, icon=None, title=None, sub=None, accent=GOLD, alpha=1.0, scale=1.0, icon_size=None,
         title_size=46, sub_size=22, fill=(10, 15, 26), fill_alpha=0.93, icon_fg=None, title_fill=WHITE,
         sub_fill=None, title_face="cond", radius=38, ban=0.0, shadow=0.5, icon_kind="badge", sub_face="inter"):
    """Vertical glass card: icon badge, title, optional sub. Scales/alpha as a unit."""
    if alpha <= 0.003:
        return
    aw, ah = w * scale, h * scale
    spr = panel_sprite(int(round(aw)), int(round(ah)), radius=int(round(min(radius * scale, ah / 2.2))), fill=fill,
                       alpha=fill_alpha, outline=accent, outline_alpha=0.82, outline_w=3, shadow=shadow, top_highlight=True)
    blit_scaled(fr, spr, cx, cy, scale=1.0, alpha=alpha, anchor="mm")
    fg = icon_fg or fg_for(accent)
    isz = int((icon_size or min(w * 0.34, h * 0.34)) * scale)
    iy = cy - ah * 0.17
    if icon:
        if icon_kind == "badge":
            draw_badge(fr, cx, iy, icon, isz, bg=accent, fg=fg, alpha=alpha, scale=1.0, icon_scale=0.56, ring=False,
                       border=6)
        else:
            draw_icon(fr, icon, cx, iy, int(isz * 0.86), alpha=alpha, shadow=0.55, shadow_blur=10)
        if ban > 0.003:
            br = isz * 0.58
            ring(fr, cx, iy, br, RED, width=max(5.0, isz * 0.055), alpha=alpha * min(1.0, ban * 3), glow=10, glow_alpha=0.5)
            a0, a1 = -0.78 * math.pi, -0.78 * math.pi + 1.42 * math.pi * clamp(ban)
            glow_stroke(fr, [(cx + br * math.cos(a0), iy + br * math.sin(a0)), (cx + br * math.cos(a1), iy + br * math.sin(a1))],
                        RED, width=max(6.0, isz * 0.065), alpha=alpha, glow=12, glow_alpha=0.55, core_color=(255, 205, 205))
            ring(fr, cx, iy, br * 1.08, RED, width=3.0, alpha=alpha * min(1.0, ban * 3) * 0.9, glow=6, glow_alpha=0.35)
    if title:
        ts = max(12, int(round(title_size * scale)))
        ty = cy + ah * (0.22 if sub else 0.25)
        draw_text(fr, title, cx, ty, title_face, ts, 900, fill=title_fill, anchor="mm", alpha=alpha, shadow=0.75, sy=5,
                  sblur=9, spacing=0.98)
    if sub:
        ss = max(10, int(round(sub_size * scale)))
        draw_text(fr, sub, cx, cy + ah * 0.395, sub_face, ss, 800, fill=sub_fill or accent, anchor="mm", alpha=alpha * 0.95,
                  shadow=0.85, sy=3, sblur=5)


def row_card(fr, cx, cy, w, h, icon, title, accent=GOLD, alpha=1.0, scale=1.0, num=None, sub=None, icon_fg=None,
             title_size=50, sub_size=22, fill=(10, 15, 26), fill_alpha=0.93, title_fill=WHITE, icon_kind="badge",
             radius=40, title_face="cond"):
    """Horizontal glass row: icon badge left, title, optional sub, optional number right."""
    if alpha <= 0.003:
        return
    aw, ah = w * scale, h * scale
    spr = panel_sprite(int(round(aw)), int(round(ah)), radius=int(round(min(radius * scale, ah / 2.2))), fill=fill,
                       alpha=fill_alpha, outline=accent, outline_alpha=0.82, outline_w=3, shadow=0.5, top_highlight=True)
    blit_scaled(fr, spr, cx, cy, scale=1.0, alpha=alpha, anchor="mm")
    left = cx - aw / 2.0
    fg = icon_fg or fg_for(accent)
    isz = int(ah * 0.62)
    icx = left + ah * 0.50
    if icon_kind == "badge":
        draw_badge(fr, icx, cy, icon, isz, bg=accent, fg=fg, alpha=alpha, scale=1.0, icon_scale=0.56, ring=False, border=6)
    else:
        draw_icon(fr, icon, icx, cy, int(isz * 0.86), alpha=alpha, shadow=0.55, shadow_blur=10)
    tx = left + ah * 0.52 + 24 * scale + isz / 2.0
    if sub:
        draw_text(fr, title, tx, cy - 16 * scale, title_face, int(round(title_size * scale)), 900, fill=title_fill,
                  anchor="lm", alpha=alpha, shadow=0.75, sy=5, sblur=9)
        draw_text(fr, sub, tx + 2, cy + 30 * scale, "inter", int(round(sub_size * scale)), 800, fill=accent,
                  anchor="lm", alpha=alpha * 0.95, shadow=0.85, sy=3, sblur=5)
    else:
        draw_text(fr, title, tx, cy, title_face, int(round(title_size * scale)), 900, fill=title_fill, anchor="lm",
                  alpha=alpha, shadow=0.75, sy=5, sblur=9)
    if num:
        draw_text(fr, num, cx + aw / 2.0 - 34 * scale, cy, "mono", int(28 * scale), 500, fill=(255, 255, 255),
                  anchor="rm", alpha=alpha * 0.55)


def pill(fr, text, x, y, size=30, t=None, t0=0.0, color=GOLD, fg=None, dur=0.3, alpha=1.0, icon=None, max_w=None,
         bg=INK, bg_alpha=0.88, pad_x=24, pad_y=12, border=None):
    """Pop-in chip label. Returns (alpha, box)."""
    if t is not None:
        a, sc = pop(t, t0, dur, 2.1)
    else:
        a, sc = 1.0, 1.0
    a *= alpha
    if a <= 0.003:
        return 0.0, None
    if max_w:
        size = fit_size(text, "inter", size, 800, max_w=max_w - 2 * pad_x)
    kw = dict(fg=fg if fg is not None else color, bg=bg, bg_alpha=bg_alpha, border=border or color, border_alpha=0.85,
              pad_x=pad_x, pad_y=pad_y)
    if icon:
        kw["icon"] = icon
    box = draw_chip(fr, text, x, y, size=size, alpha=a, scale=sc, **kw)
    return a, box


# ------------------------------------------------------------------ misc
def stamp(fr, t, at, x, y, text, size=150, color=RED, angle=-8.0, jolt=True, flash_s=0.42, alpha=1.0):
    """Rubber stamp slam: 2.5x scale down to 1 with ring burst, flash and frame jolt."""
    if t < at:
        return None
    us = clamp((t - at) / 0.14)
    a = smooth(us) * alpha
    sc = 2.5 - 1.5 * ease_out(us, 2.2)
    u2 = clamp((t - at - 0.14) / 0.45)
    if 0 < u2 < 1:
        ring(fr, x, y, size * 1.6 + 250 * ease_out(u2, 2.0), color, 7.0 * (1 - u2 * 0.6), alpha=(1 - u2) ** 1.2 * 0.85 * alpha,
             glow=14, glow_alpha=0.5 * alpha)
    draw_stamp(fr, x, y, text, size, color, angle, alpha=a, scale=sc)
    flash(fr, t, at + 0.14, flash_s, 0.18)
    if jolt and t >= at + 0.14:
        dx, dy = shake_off(t, at + 0.14, 12, 9.0)
        M = np.float32([[1, 0, dx], [0, 1, dy]])
        out = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        fr[:] = out
    return a


def snow(fr, t, n=70, alpha=0.75, seed=7):
    rng = np.random.default_rng(seed)
    xs = rng.uniform(0, W, n)
    ys = rng.uniform(0, H, n)
    sp = rng.uniform(70, 190, n)
    rr = rng.uniform(2.0, 5.5, n)
    ph = rng.uniform(0, 6.28, n)
    for i in range(n):
        y = (ys[i] + t * sp[i]) % H
        x = xs[i] + 26 * math.sin(t * 1.3 + ph[i])
        fill_circle(fr, float(x), float(y), float(rr[i]), (236, 246, 255), alpha=alpha * 0.8)
