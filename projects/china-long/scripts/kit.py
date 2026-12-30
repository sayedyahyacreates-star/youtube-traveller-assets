#!/usr/bin/env python3
"""Shared helpers for storyboard shots: flashes, shakes, stamps, cards, trajectories."""
from __future__ import annotations

import math
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from geo import *  # noqa
from core import *  # noqa
from core import _font  # noqa
from layers import *  # noqa

TWO_PI = math.pi * 2


def flash(fr, t, at, strength=0.45, dur=0.16, color=(255, 255, 255)):
    u = (t - at) / dur
    if 0 <= u < 1:
        a = (1 - u) ** 2 * strength
        c = np.array(color, np.float32)
        fr[:] = np.clip(fr.astype(np.float32) * (1 - a) + c[None, None, :] * a, 0, 255).astype(np.uint8)


def shake_off(t, t0, amp=12.0, decay=8.0):
    if t < t0:
        return 0.0, 0.0
    e = amp * math.exp(-(t - t0) * decay)
    return e * math.sin((t - t0) * 95), e * math.cos((t - t0) * 74)


def draw_x(fr, x, y, r, color=RED, width=12, alpha=1.0, glow=16):
    glow_stroke(fr, [(x - r, y - r), (x + r, y + r)], color, width, alpha, glow, 0.7, core_color=(255, 225, 225))
    glow_stroke(fr, [(x - r, y + r), (x + r, y - r)], color, width, alpha, glow, 0.7, core_color=(255, 225, 225))


def sparks(fr, x, y, u, n=16, r0=40, r1=240, color=GOLD, seed=3, width=5.0):
    if not (0 <= u <= 1):
        return
    rng = np.random.default_rng(seed)
    for i in range(n):
        ang = rng.uniform(0, TWO_PI)
        sp = rng.uniform(0.5, 1.0)
        life = rng.uniform(0.55, 1.0)
        uu = clamp(u / life)
        if uu >= 1:
            continue
        rr0 = r0 + (r1 * sp - r0) * ease_out(uu, 2.2)
        rr1 = rr0 + 50 * (1 - uu)
        glow_stroke(fr, [(x + math.cos(ang) * rr0, y + math.sin(ang) * rr0),
                         (x + math.cos(ang) * rr1, y + math.sin(ang) * rr1)],
                    color, width, (1 - uu) ** 0.7, 8, 0.5, core_color=(255, 250, 220))


def screen_curve(cam, p0, p1, bend=0.2, n=48):
    ll = bezier_lonlat(p0, p1, bend, n)
    x, y = cam.project(ll[:, 0], ll[:, 1])
    return np.stack([x, y], 1).astype(np.float32)


def curve_at(xy, u):
    """Return (point, unit direction) on polyline at fraction u of its length."""
    p, d = point_on_curve(xy, u)
    n = float(np.hypot(d[0], d[1])) + 1e-9
    return p, np.array([d[0] / n, d[1] / n], np.float32)


def up_angle(d):
    """Icon angle (deg CCW) so an up-pointing sprite faces screen direction d."""
    return math.degrees(math.atan2(-float(d[0]), -float(d[1])))


def curve_slice(xy, u0, u1):
    """Sub-polyline between fractions u0..u1 by arc length."""
    xy = np.asarray(xy, np.float32)
    seg = np.hypot(*(xy[1:] - xy[:-1]).T)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    tot = max(cum[-1], 1e-6)
    a, b = clamp(u0) * tot, clamp(u1) * tot
    if b - a < 1.0:
        return xy[:0]
    ia = int(np.searchsorted(cum, a, side="right") - 1); ia = min(max(ia, 0), len(xy) - 2)
    ib = int(np.searchsorted(cum, b, side="right") - 1); ib = min(max(ib, 0), len(xy) - 2)
    pts = []
    if seg[ia] > 1e-6:
        pts.append(xy[ia] + (xy[ia + 1] - xy[ia]) * ((a - cum[ia]) / seg[ia]))
    for i in range(ia + 1, ib + 1):
        pts.append(xy[i])
    if seg[ib] > 1e-6:
        pts.append(xy[ib] + (xy[ib + 1] - xy[ib]) * ((b - cum[ib]) / seg[ib]))
    return np.asarray(pts, np.float32)


# ------------------------------------------------------------------ rubber stamp
@lru_cache(maxsize=16)
def stamp_sprite(text, size=140, color=RED, angle=-9.0, pad_x=40, pad_y=24):
    font = _font("cond", int(size), 900)
    dummy = ImageDraw.Draw(Image.new("L", (8, 8)))
    bb = dummy.textbbox((0, 0), text, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    m = 26
    w, h = tw + 2 * pad_x + 2 * m, th + 2 * pad_y + 2 * m
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = tuple(int(v) for v in color[:3])
    d.rounded_rectangle((m, m, w - m, h - m), radius=26, outline=col + (255,), width=10)
    d.rounded_rectangle((m + 15, m + 15, w - m - 15, h - m - 15), radius=16, outline=col + (200,), width=3)
    d.text((w / 2 - (bb[0] + bb[2]) / 2, h / 2 - (bb[1] + bb[3]) / 2), text, font=font, fill=col + (255,))
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    return np.ascontiguousarray(np.asarray(im))


def draw_stamp(fr, x, y, text, size=140, color=RED, angle=-9.0, alpha=1.0, scale=1.0):
    if alpha <= 0.003:
        return
    spr = stamp_sprite(text, int(size), tuple(color[:3]), float(angle))
    blit_scaled(fr, spr, x, y, scale=scale, alpha=alpha, anchor="mm")


# ------------------------------------------------------------------ proposal paper card
@lru_cache(maxsize=4)
def proposal_card(angle=-3.0, w=820, h=500):
    S = 2
    Wd, Hd = w * S, h * S
    P = 110
    cw, ch = Wd + 2 * P, Hd + 2 * P + 40
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((P, P + 34, P + Wd, P + Hd + 34), radius=34 * S // 2, fill=(0, 0, 0, 185))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(26)))
    d = ImageDraw.Draw(im)
    X = lambda u: P + u * S
    Y = lambda u: P + u * S
    d.rounded_rectangle((X(0), Y(0), X(w), Y(h)), radius=30 * S // 2, fill=(246, 242, 232, 255))
    d.rounded_rectangle((X(20), Y(20), X(w - 20), Y(h - 20)), radius=20, outline=(208, 201, 186, 255), width=3)
    # accent corner bar
    d.rectangle((X(64), Y(44), X(64 + 150), Y(44 + 10)), fill=(198, 40, 46, 255))
    f_small = _font("mono", 17 * S, 500)
    f_title = _font("archivo", 68 * S)
    f_foot = _font("mono", 20 * S, 500)
    d.text((X(w / 2), Y(66)), "UNITED STATES  ·  DIPLOMATIC CHANNEL", font=f_small, fill=(120, 114, 102, 255), anchor="mm")
    d.line((X(60), Y(94), X(w - 60), Y(94)), fill=(196, 190, 174, 255), width=3)
    d.text((X(w / 2), Y(186)), "TALK PROPOSALS", font=f_title, fill=(20, 24, 34, 255), anchor="mm")
    for k, wfrac in enumerate((0.76, 0.68, 0.56)):
        yy = Y(268 + 42 * k)
        ww = int(w * wfrac) * S
        d.rounded_rectangle((X(w / 2) - ww // 2, yy, X(w / 2) + ww // 2, yy + 13 * S), radius=7 * S,
                            fill=(200, 195, 184, 255))
    d.text((X(68), Y(h - 58)), "FROM: WASHINGTON", font=f_foot, fill=(92, 88, 80, 255), anchor="lm")
    # red seal
    sx, sy, sr = X(w - 120), Y(h - 86), 46 * S
    d.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), outline=(198, 40, 46, 255), width=7)
    d.ellipse((sx - sr + 14, sy - sr + 14, sx + sr - 14, sy + sr - 14), outline=(198, 40, 46, 230), width=3)
    d.text((sx, sy), "U.S.", font=_font("cond_h", 38 * S, 800), fill=(198, 40, 46, 255), anchor="mm")
    im = im.resize((cw // S, ch // S), Image.LANCZOS)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    return np.ascontiguousarray(np.asarray(im))


# ------------------------------------------------------------------ comment composer card
@lru_cache(maxsize=2)
def comment_card(w=780, h=176):
    S = 2
    Wd, Hd = w * S, h * S
    P = 44
    cw, ch = Wd + 2 * P, Hd + 2 * P
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((P, P + 18, P + Wd, P + Hd + 18), radius=44 * S // 2, fill=(0, 0, 0, 160))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((P, P, P + Wd, P + Hd), radius=44 * S // 2, fill=(17, 24, 40, 246),
                        outline=(255, 255, 255, 64), width=3)
    # avatar
    ax, ay, ar = P + 92 * S, P + Hd // 2, 44 * S
    d.ellipse((ax - ar, ay - ar, ax + ar, ay + ar), fill=(255, 216, 74, 255))
    d.text((ax, ay + 2), "YOU", font=_font("cond_h", 30 * S, 800), fill=(14, 18, 28, 255), anchor="mm")
    d.text((P + 164 * S, P + Hd // 2), "Add your take...", font=_font("inter", 30 * S, 600), fill=(196, 206, 224, 255),
           anchor="lm")
    # post button
    bx1, bx0 = P + Wd - 44 * S, P + Wd - 188 * S
    by0, by1 = P + Hd // 2 - 34 * S, P + Hd // 2 + 34 * S
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=34 * S, fill=(255, 216, 74, 255))
    d.text(((bx0 + bx1) / 2, (by0 + by1) / 2), "POST", font=_font("inter", 26 * S, 800), fill=(14, 18, 28, 255),
           anchor="mm")
    im = im.resize((cw // S, ch // S), Image.LANCZOS)
    return np.ascontiguousarray(np.asarray(im))


def collide_card(fr, cx, cy, title, icon, accent, alpha=1.0, icon_size=128, w=420, h=280, sub=None):
    if alpha <= 0.003:
        return
    dark = tuple(int(v * 0.20 + 8) for v in accent[:3])
    spr = panel_sprite(int(w), int(h), 38, dark, 0.93, accent, 0.95, 4, 0.55, True)
    blit(fr, spr, cx - spr.shape[1] / 2, cy - spr.shape[0] / 2, alpha)
    draw_icon(fr, icon, cx, cy - 44, icon_size, alpha=alpha, shadow=0.5, shadow_blur=10, glow=14, glow_color=accent,
              glow_alpha=0.35)
    draw_text(fr, title, cx, cy + 72, "inter", 34, 800, fill=WHITE, anchor="mm", alpha=alpha, shadow=0.8, sy=4,
              sblur=8)
    if sub:
        draw_text(fr, sub, cx, cy + 110, "inter", 24, 700, fill=accent, anchor="mm", alpha=alpha * 0.95, shadow=0.8,
                  sy=3, sblur=5)


def warm_grade(fr, amt=1.0):
    x = fr.astype(np.float32)
    x[..., 0] *= 1.0 + 0.10 * amt
    x[..., 1] *= 1.0 + 0.045 * amt
    x[..., 2] *= 1.0 - 0.06 * amt
    lum = x.max(axis=2, keepdims=True) / 255.0
    x += (lum ** 2.2) * np.array([46, 24, -6], np.float32)[None, None, :] * amt
    return np.clip(x, 0, 255).astype(np.uint8)


def side_wash(fr, color, mask_cols, strength=0.12):
    """Additive color wash on given column slice [a,b)."""
    a, b = mask_cols
    c = np.array(color, np.float32)
    reg = fr[:, a:b].astype(np.float32)
    lum = reg.max(axis=2, keepdims=True) / 255.0
    reg = reg + c[None, None, :] * (strength * (0.35 + 0.65 * lum))
    fr[:, a:b] = np.clip(reg, 0, 255).astype(np.uint8)


def globe_params(t, keys):
    """keys: [(t, lon0, lat0, R, cx, cy), ...] -> globe dict."""
    v = catmull(keys, t)
    return dict(lon0=float(v[0]), lat0=float(v[1]), R=float(v[2]), cx=float(v[3]), cy=float(v[4]))


def popwin(t, t0, t1, dur=0.32, s=2.0, fo=0.18):
    """Pop-in at t0, fade out ending at t1. Returns (alpha, scale)."""
    a, sc = pop(t, t0, dur, s)
    if a <= 0:
        return 0.0, sc
    return min(a, 1 - ramp(t, t1 - fo, t1)), sc


# ------------------------------------------------------------------ space zoom intro / outro
@lru_cache(maxsize=8)
def _bloom(sig, cx, cy, sy=1.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + ((yy - cy) * sy) ** 2)
    return np.exp(-(d / sig) ** 2).astype(np.float32)


def log_globe(t, keys):
    """globe_params with log-R interpolation (perceptually even zoom speed)."""
    ks = [(k[0], k[1], k[2], math.log(k[3]), k[4], k[5]) for k in keys]
    v = catmull(ks, t)
    return dict(lon0=float(v[0]), lat0=float(v[1]), R=float(math.exp(v[2])), cx=float(v[3]), cy=float(v[4]))


def globe_fly(t, keys, defocus_lo=1050.0, defocus_hi=4400.0, max_defocus=22.0, max_zoom=0.11,
              zoom_from=0.55, zoom_to=1.45, scale=1.0):
    """Blue Marble globe at time t with defocus + radial zoom blur that grow as R gets large.
    Returns (frame float32 HxWx3, blur u 0..1)."""
    g = log_globe(t, keys)
    gl = render_globe(g["lon0"], g["lat0"], g["R"], g["cx"], g["cy"], scale=scale).astype(np.float32)
    u = smooth(ramp(math.log(max(g["R"], 1.0)), math.log(defocus_lo), math.log(defocus_hi)))
    zf = smooth(ramp(t, zoom_from, zoom_to))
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
    return gl, u


def space_blend(fg_fr, gl, w_fg, bloom=None, bloom_strength=0.0):
    """fg_fr (uint8) weighted w_fg against globe frame gl (float32); warm bloom peaks at w_fg=0.5."""
    out = fg_fr.astype(np.float32) * w_fg + gl * (1.0 - w_fg)
    if bloom is not None and bloom_strength > 0:
        pk = math.sin(math.pi * ramp(w_fg, 0.03, 0.97)) ** 2 * bloom_strength
        if pk > 0.004:
            out += bloom[..., None] * np.array([255.0, 214.0, 168.0], np.float32)[None, None, :] * pk
    return np.clip(out, 0, 255).astype(np.uint8)


# opening: Earth in space -> rotate + dive onto Afghanistan -> crossfade to the afg7 satellite map
INTRO_KEYS = [(0.00, 24.0, 19.0, 300.0, 540.0, 890.0),
              (0.36, 33.0, 23.0, 322.0, 540.0, 890.0),
              (0.74, 49.0, 28.5, 560.0, 540.0, 895.0),
              (1.03, 60.5, 32.6, 1180.0, 540.0, 915.0),
              (1.29, 65.2, 33.9, 2500.0, 540.0, 950.0),
              (1.58, 66.5, 34.2, 5600.0, 540.0, 985.0)]
INTRO_T0, INTRO_T1 = 1.06, 1.46


def space_intro(map_fr, t):
    if t >= INTRO_T1:
        return map_fr
    gl, _ = globe_fly(t, INTRO_KEYS, defocus_lo=1050.0, defocus_hi=4400.0, max_defocus=13.0, max_zoom=0.095,
                      zoom_from=0.62, zoom_to=1.42)
    a_map = smooth(ramp(t, INTRO_T0, INTRO_T1))
    if a_map >= 0.999:
        return map_fr
    return space_blend(map_fr, gl, a_map, bloom=_bloom(500.0, 540.0, 945.0, 1.0), bloom_strength=0.20)


# ending: map pulls back into the globe -> full Earth in space (fade to black happens in render.py)
OUTRO_KEYS = [(177.95, 66.6, 33.9, 5600.0, 540.0, 965.0),
              (178.50, 63.8, 32.2, 1950.0, 540.0, 945.0),
              (178.95, 58.5, 28.5, 740.0, 540.0, 915.0),
              (179.35, 52.5, 24.0, 305.0, 540.0, 885.0),
              (179.90, 50.0, 22.5, 294.0, 540.0, 878.0)]
OUTRO_T0, OUTRO_T1 = 178.00, 178.84


def space_outro(map_fr, t):
    if t <= OUTRO_T0 + 0.005:
        return map_fr
    gl, _ = globe_fly(t, OUTRO_KEYS, defocus_lo=850.0, defocus_hi=4200.0, max_defocus=14.0, max_zoom=0.095,
                      zoom_from=178.00, zoom_to=178.55)
    w_map = 1.0 - smooth(ramp(t, OUTRO_T0, OUTRO_T1))
    if w_map <= 0.001:
        return np.clip(gl, 0, 255).astype(np.uint8)
    return space_blend(map_fr, gl, w_map, bloom=_bloom(500.0, 540.0, 930.0, 1.0), bloom_strength=0.17)
