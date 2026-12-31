#!/usr/bin/env python3
"""Drawing primitives: typography, glow strokes, shapes, icons, flags, cards."""
from __future__ import annotations

import math
import os
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from geo import W, H, vignette  # noqa

ICONS = ROOT / "assets" / "icons"
FONT_DIR = ROOT / "assets" / "fonts"
FONTS_SKILL = ROOT.parent / ".opencode" / "skills" / "motion-vox" / "fontes"

# ------------------------------------------------------------------ palette (RGB)
WHITE = (255, 255, 255)
INK = (9, 13, 22)
RED = (255, 58, 62)
RED_DEEP = (200, 24, 34)
ORANGE = (255, 132, 44)
GOLD = (255, 216, 74)
YELLOW = (255, 226, 96)
GREEN = (68, 232, 138)
MINT = (118, 255, 190)
BLUE = (76, 164, 255)
SKY = (130, 210, 255)
VIOLET = (150, 110, 255)
DIM = (170, 182, 200)


# ------------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ramp(t, a, b):
    if b <= a:
        return 1.0 if t >= a else 0.0
    return clamp((t - a) / (b - a))


def smooth(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def ease_out(u, p=3.0):
    return 1 - (1 - clamp(u)) ** p


def ease_in(u, p=3.0):
    return clamp(u) ** p


def ease_io(u):
    u = clamp(u)
    return 0.5 - 0.5 * math.cos(math.pi * u)


def ease_back(u, s=1.9):
    u = clamp(u) - 1
    return 1 + u * u * ((s + 1) * u + s)


def window(t, t0, t1, fi=0.2, fo=0.2):
    """Fade-in / hold / fade-out window."""
    return min(ramp(t, t0, t0 + fi), 1 - ramp(t, t1 - fo, t1))


def pop(t, t0, dur=0.30, s=2.0):
    """Returns (alpha, scale) with overshoot."""
    u = clamp((t - t0) / dur)
    if u <= 0:
        return 0.0, 0.8
    return min(1.0, u * 3.0), 0.6 + 0.4 * ease_back(u, s)


def mix(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))


# ------------------------------------------------------------------ fonts & text
@lru_cache(maxsize=512)
def _font(face, size, weight=800):
    size = int(round(size))
    if face == "inter":
        f = ImageFont.truetype(str(FONT_DIR / "Inter[opsz,wght].ttf"), size)
        try:
            f.set_variation_by_axes([32, weight])
        except Exception:
            pass
        return f
    # Avenir Next / Avenir Next Condensed are macOS system fonts (not redistributable).
    # On a machine without them (Linux cloud runner), or with CHINA_FONTS_OPEN=1, the
    # open-licensed Barlow Condensed (SIL OFL 1.1) + Inter stand in with the same
    # weights; the local macOS master keeps Avenir Next.
    apple = Path("/System/Library/Fonts")
    open_cond = os.environ.get("CHINA_FONTS_OPEN") == "1" or not (apple / "Avenir Next Condensed.ttc").exists()
    if face in ("cond", "cond_h", "cond_bi", "cond_b", "cond_demi"):
        if open_cond:
            fmap = {"cond": "BarlowCondensed-BlackItalic.ttf", "cond_h": "BarlowCondensed-Black.ttf",
                    "cond_bi": "BarlowCondensed-BoldItalic.ttf", "cond_b": "BarlowCondensed-Bold.ttf",
                    "cond_demi": "BarlowCondensed-SemiBold.ttf"}
            return ImageFont.truetype(str(FONT_DIR / fmap[face]), size)
        idx = {"cond": 9, "cond_h": 8, "cond_bi": 1, "cond_b": 0, "cond_demi": 2}[face]
        return ImageFont.truetype(str(apple / "Avenir Next Condensed.ttc"), size, index=idx)
    if face == "archivo":
        return ImageFont.truetype(str(FONT_DIR / "ArchivoBlack-Regular.ttf"), size)
    if face == "mono":
        return ImageFont.truetype(str(FONT_DIR / "IBMPlexMono-Medium.ttf"), size)
    if face in ("av", "av_demi", "av_med", "av_bi"):
        if open_cond or not (apple / "Avenir Next.ttc").exists():
            f = ImageFont.truetype(str(FONT_DIR / "Inter[opsz,wght].ttf"), size)
            try:
                f.set_variation_by_axes([32, {"av": 700, "av_demi": 600, "av_med": 500, "av_bi": 600}[face]])
            except Exception:
                pass
            return f
        idx = {"av": 0, "av_demi": 2, "av_med": 5, "av_bi": 3}[face]
        return ImageFont.truetype(str(apple / "Avenir Next.ttc"), size, index=idx)
    raise KeyError(face)


ANCH_X = {"l": 0.0, "m": 0.5, "r": 1.0, "c": 0.5}
ANCH_Y = {"t": 0.0, "m": 0.5, "b": 1.0, "c": 0.5}


@lru_cache(maxsize=384)
def text_sprite(text, face="cond", size=120, weight=800, fill=WHITE, stroke=0, stroke_fill=(0, 0, 0),
                shadow=0.0, sx=0, sy=6, sblur=10, glow=0.0, glow_color=WHITE, spacing=1.0,
                angle=0.0, opacity=1.0, align="center"):
    """Render multiline text to RGBA sprite with shadow/glow/stroke. Returns (sprite, margin, ink_w, ink_h)."""
    size = int(round(size))
    font = _font(face, size, weight)
    dummy = Image.new("L", (8, 8))
    dd = ImageDraw.Draw(dummy)
    bbox = dd.multiline_textbbox((0, 0), text, font=font, spacing=int(size * (spacing - 1.0)), align=align,
                                 stroke_width=stroke)
    l, t, r, b = bbox
    ink_w, ink_h = int(math.ceil(r - l)), int(math.ceil(b - t))
    margin = int(max(6, stroke + 2, abs(sx) + sblur * 2.5 * (1 if shadow > 0 else 0), glow * 2.8 if glow > 0 else 0)) + 4
    cw, ch = ink_w + 2 * margin, ink_h + 2 * margin
    origin = (margin - l, margin - t)
    spacing_px = int(round(size * (spacing - 1.0)))

    def mask_of(stroke_w):
        im = Image.new("L", (cw, ch), 0)
        d = ImageDraw.Draw(im)
        d.multiline_text(origin, text, font=font, fill=255, spacing=spacing_px, align=align,
                         stroke_width=stroke_w, stroke_fill=255)
        return np.asarray(im, np.float32) / 255.0

    m_stroke = mask_of(stroke)
    m_fill = mask_of(0) if stroke > 0 else m_stroke

    acc = np.zeros((ch, cw, 3), np.float32)
    aa = np.zeros((ch, cw), np.float32)

    def over(mask, color, op):
        nonlocal acc, aa
        a = np.clip(mask * op, 0, 1)
        c = np.array(color[:3], np.float32)
        acc = c[None, None, :] * a[..., None] + acc * (1 - a[..., None])
        aa = a + aa * (1 - a)

    if glow > 0:
        gm = cv2.GaussianBlur(m_stroke, (0, 0), max(0.8, glow * 0.42))
        gm2 = cv2.GaussianBlur(m_stroke, (0, 0), max(0.6, glow * 0.16))
        over(np.clip(gm * 0.85 + gm2 * 0.5, 0, 1), glow_color, 0.85)
    if shadow > 0:
        sm = np.float32(0)
        im = Image.new("L", (cw, ch), 0)
        im.paste(Image.fromarray((m_stroke * 255).astype(np.uint8)), (int(sx), int(sy)))
        sm = np.asarray(im.filter(ImageFilter.GaussianBlur(max(0.5, sblur))), np.float32) / 255.0
        over(sm, (0, 0, 0), shadow)
    if stroke > 0:
        over(m_stroke, stroke_fill, 1.0)
    fill_rgb = fill[:3]
    fill_op = 1.0 if len(fill) < 4 else fill[3] / 255.0
    over(m_fill, fill_rgb, fill_op)

    a_out = np.clip(aa, 0, 1)
    rgb = np.where(a_out[..., None] > 1e-4, acc / np.maximum(a_out[..., None], 1e-4), 0.0)
    rgba = np.dstack([np.clip(rgb, 0, 255), a_out * 255.0]).astype(np.uint8)
    if angle:
        pim = Image.fromarray(rgba, "RGBA").rotate(angle, resample=Image.BICUBIC, expand=True)
        rgba = np.asarray(pim)
        return np.ascontiguousarray(rgba), margin, ink_w, ink_h  # rotated: anchor by sprite center
    return np.ascontiguousarray(rgba), margin, ink_w, ink_h


def blit(dst, spr, x, y, alpha=1.0):
    """Alpha-composite RGBA sprite onto RGB dst at top-left (x,y) (float accepted)."""
    if alpha <= 0.003:
        return
    ix, iy = int(round(x)), int(round(y))
    h, w = spr.shape[:2]
    x0, y0 = max(0, ix), max(0, iy)
    x1, y1 = min(W, ix + w), min(H, iy + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = spr[y0 - iy:y1 - iy, x0 - ix:x1 - ix]
    a = s[..., 3:4].astype(np.float32) * (min(alpha, 1.0) / 255.0)
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = np.clip(reg * (1 - a) + s[..., :3].astype(np.float32) * a + 0.5, 0, 255).astype(np.uint8)


def blit_scaled(dst, spr, x, y, scale=1.0, alpha=1.0, anchor="mm"):
    """Blit with scaling. anchor is relative to the sprite's center for scaled sprites (mm recommended)."""
    if alpha <= 0.003 or scale <= 0.01:
        return
    h, w = spr.shape[:2]
    if abs(scale - 1.0) > 0.004:
        nw, nh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
        spr = cv2.resize(spr, (nw, nh), interpolation=cv2.INTER_LINEAR)
        h, w = spr.shape[:2]
    ax, ay = ANCH_X[anchor[0]], ANCH_Y[anchor[1]]
    blit(dst, spr, x - ax * w, y - ay * h, alpha)


def draw_text(dst, text, x, y, face="cond", size=120, weight=800, fill=WHITE, anchor="mm", alpha=1.0,
              stroke=0, stroke_fill=(0, 0, 0), shadow=0.0, sx=0, sy=6, sblur=10, glow=0.0,
              glow_color=WHITE, spacing=1.0, angle=0.0, scale=1.0, align="center"):
    """Draw text; anchor string like 'mm','tm','lm','rm','bm'. Returns ink box (x0,y0,x1,y1) on screen or None."""
    if alpha <= 0.003:
        return None
    spr, margin, ink_w, ink_h = text_sprite(text, face, int(round(size)), weight, tuple(fill), int(stroke),
                                            tuple(stroke_fill), float(shadow), int(sx), int(sy), float(sblur),
                                            float(glow), tuple(glow_color), float(spacing), float(angle),
                                            1.0, align)
    if angle:
        h, w = spr.shape[:2]
        blit_scaled(dst, spr, x, y, scale=scale, alpha=alpha, anchor=anchor)
        return (x - w * scale / 2, y - h * scale / 2, x + w * scale / 2, y + h * scale / 2)
    ax, ay = ANCH_X[anchor[0]], ANCH_Y[anchor[1]]
    # point on ink box; sprite top-left:
    if abs(scale - 1.0) > 0.004:
        nw, nh = int(round(spr.shape[1] * scale)), int(round(spr.shape[0] * scale))
        s2 = cv2.resize(spr, (nw, nh), interpolation=cv2.INTER_LINEAR)
        blit(dst, s2, x - ax * ink_w * scale - margin * scale, y - ay * ink_h * scale - margin * scale, alpha)
    else:
        blit(dst, spr, x - ax * ink_w - margin, y - ay * ink_h - margin, alpha)
    return (x - ax * ink_w * scale, y - ay * ink_h * scale, x + (1 - ax) * ink_w * scale, y + (1 - ay) * ink_h * scale)


def text_width(text, face="cond", size=120, weight=800, stroke=0, spacing=1.0):
    font = _font(face, int(round(size)), weight)
    dd = ImageDraw.Draw(Image.new("L", (8, 8)))
    bbox = dd.multiline_textbbox((0, 0), text, font=font, spacing=int(size * (spacing - 1)), stroke_width=stroke)
    return bbox[2] - bbox[0], bbox[3] - bbox[1]


def draw_text_block(dst, lines, x, y, gap=6, anchor="mm", alpha=1.0, **kw):
    """Draw multiple separately-styled lines stacked vertically. lines = [(text, overrides_dict), ...]."""
    # measure heights using text_sprite on each line
    dims = []
    for txt, ov in lines:
        kw2 = dict(kw); kw2.update(ov)
        _, _, iw, ih = text_sprite(txt, kw2.get("face", "cond"), int(round(kw2.get("size", 120))),
                                   kw2.get("weight", 800), tuple(kw2.get("fill", WHITE)), int(kw2.get("stroke", 0)),
                                   tuple(kw2.get("stroke_fill", (0, 0, 0))), float(kw2.get("shadow", 0.0)),
                                   int(kw2.get("sx", 0)), int(kw2.get("sy", 6)), float(kw2.get("sblur", 10)),
                                   float(kw2.get("glow", 0.0)), tuple(kw2.get("glow_color", WHITE)),
                                   float(kw2.get("spacing", 1.0)), float(kw2.get("angle", 0.0)), 1.0,
                                   kw2.get("align", "center"))
        dims.append((txt, kw2, iw, ih))
    total = sum(d[3] for d in dims) + gap * (len(dims) - 1)
    ax = ANCH_X[anchor[0]]; ay = ANCH_Y[anchor[1]]
    cur = y - ay * total
    for txt, kw2, iw, ih in dims:
        alp = kw2.pop("alpha", 1.0) * alpha
        if alp > 0.003:
            draw_text(dst, txt, x, cur + ih / 2, anchor="m" + anchor[1] if anchor[0] == "m" else anchor, alpha=alp, **kw2)
        cur += ih + gap
    return total


# ------------------------------------------------------------------ masks / gradients
@lru_cache(maxsize=8)
def _grad_top(strength=0.55, height=380):
    g = np.zeros((H, W), np.float32)
    y = np.arange(height, dtype=np.float32) / height
    g[:height, :] = ((1 - y) ** 1.6 * strength)[:, None]
    return g


@lru_cache(maxsize=8)
def _grad_bot(strength=0.72, y0=740):
    g = np.zeros((H, W), np.float32)
    y = np.arange(y0, H, dtype=np.float32)
    u = (y - y0) / (H - y0)
    g[y0:, :] = np.clip(u ** 1.35, 0, 1)[:, None] * strength
    return g


def darkness(dst, top=0.45, bottom=0.78):
    """Multiply top and bottom gradients for text legibility."""
    if top > 0:
        g = _grad_top(top)
        dst[:] = (dst.astype(np.float32) * (1 - g[..., None]) + 0.5).astype(np.uint8)
    if bottom > 0:
        g = _grad_bot(bottom)
        dst[:] = (dst.astype(np.float32) * (1 - g[..., None]) + 0.5).astype(np.uint8)


def finish(dst, vig=0.55, grain=0.0):
    if vig > 0:
        v = 1.0 - (1.0 - vignette(1.0)) * vig / 0.5
        dst[:] = np.clip(dst.astype(np.float32) * v[..., None], 0, 255).astype(np.uint8)


def colorize(dst, color, alpha, mode="tint"):
    """Tint/multiply the whole frame or add color wash."""
    a = alpha
    c = np.array(color, np.float32)
    if mode == "add":
        dst[:] = np.clip(dst.astype(np.float32) + c * a, 0, 255).astype(np.uint8)
    elif mode == "multiply":
        m = np.array([1 - a * (1 - color[i] / 255.0) for i in range(3)], np.float32)
        dst[:] = np.clip(dst.astype(np.float32) * m, 0, 255).astype(np.uint8)
    else:
        dst[:] = np.clip(dst.astype(np.float32) * (1 - a) + c * a, 0, 255).astype(np.uint8)


def dim_frame(dst, amount=0.5, color=(5, 9, 16), blur=0.0):
    if blur > 0:
        b = cv2.GaussianBlur(dst, (0, 0), blur)
        dst[:] = b
    dst[:] = np.clip(dst.astype(np.float32) * (1 - amount) + np.array(color, np.float32) * amount, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ strokes & fills
def _trim_polyline(pts, progress):
    if progress >= 0.999:
        return pts
    if progress <= 0.001:
        return np.zeros((0, 2), np.float32)
    pts = np.asarray(pts, np.float32)
    seg = np.hypot(*(pts[1:] - pts[:-1]).T)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    target = cum[-1] * progress
    k = int(np.searchsorted(cum, target))
    k = min(max(k, 1), len(pts) - 1)
    if cum[k] <= 1e-6:
        return pts[:1]
    u = (target - cum[k - 1]) / max(seg[k - 1], 1e-6)
    last = pts[k - 1] + (pts[k] - pts[k - 1]) * u
    return np.vstack([pts[:k], last[None]]).astype(np.float32)


def _segments(pts, closed=False, dash=None, gap=None, phase=0.0):
    pts = np.asarray(pts, np.float32)
    if closed:
        pts = np.vstack([pts, pts[:1]])
    if dash is None:
        return [pts]
    gap = gap or dash
    d = np.hypot(*(pts[1:] - pts[:-1]).T)
    cum = np.concatenate([[0.0], np.cumsum(d)])
    total = cum[-1]
    period = dash + gap
    segs = []
    s = -(phase % period)
    while s < total:
        a, b = max(0.0, s), min(total, s + dash)
        if b > a + 0.5:
            i0 = int(np.searchsorted(cum, a, side="right") - 1); i0 = min(max(i0, 0), len(pts) - 2)
            i1 = int(np.searchsorted(cum, b, side="right") - 1); i1 = min(max(i1, 0), len(pts) - 2)
            out = []
            if d[i0] > 1e-6:
                out.append(pts[i0] + (pts[i0 + 1] - pts[i0]) * ((a - cum[i0]) / d[i0]))
            else:
                out.append(pts[i0])
            for i in range(i0 + 1, i1 + 1):
                out.append(pts[i])
            if d[i1] > 1e-6:
                out.append(pts[i1] + (pts[i1 + 1] - pts[i1]) * ((b - cum[i1]) / d[i1]))
            else:
                out.append(pts[i1])
            if len(out) >= 2:
                segs.append(np.asarray(out, np.float32))
        s += period
    return segs


def glow_stroke(dst, pts, color=GOLD, width=5.0, alpha=1.0, glow=16.0, glow_alpha=0.65, closed=False,
                progress=1.0, dash=None, gap=None, phase=0.0, core_color=None, core_alpha=None, glow_color=None):
    """Draw an anti-aliased glowing polyline."""
    if alpha <= 0.003:
        return
    pts = np.asarray(pts, np.float32)
    if len(pts) < 2:
        return
    if progress < 0.999:
        pts_trim = _trim_polyline(np.vstack([pts, pts[:1]]) if closed else pts, progress)
        if len(pts_trim) < 2:
            return
        segs = _segments(pts_trim, closed=False, dash=dash, gap=gap, phase=phase)
    else:
        segs = _segments(pts, closed=closed, dash=dash, gap=gap, phase=phase)
    if not segs:
        return
    allp = np.vstack(segs)
    pad = int(glow * 2.6 + width * 2 + 6)
    x0 = max(0, int(math.floor(allp[:, 0].min())) - pad)
    y0 = max(0, int(math.floor(allp[:, 1].min())) - pad)
    x1 = min(W, int(math.ceil(allp[:, 0].max())) + pad)
    y1 = min(H, int(math.ceil(allp[:, 1].max())) + pad)
    if x1 <= x0 or y1 <= y0:
        return
    rw, rh = x1 - x0, y1 - y0
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    # glow mask (thicker, blurred)
    if glow > 0 and glow_alpha > 0:
        gm = np.zeros((rh, rw), np.uint8)
        shift = np.array([x0, y0], np.float32)
        for s in segs:
            p = np.round((s - shift) * 16).astype(np.int32).reshape(-1, 1, 2)
            cv2.polylines(gm, [p], False, 255, max(1, int(round(width * 1.35))), cv2.LINE_AA, 4)
        gb = cv2.GaussianBlur(gm.astype(np.float32) / 255.0, (0, 0), max(0.8, glow * 0.38))
        gb = np.clip(gb * 1.25, 0, 1)
        gc = np.array((glow_color or color)[:3], np.float32)
        reg = reg + gc[None, None, :] * (gb * glow_alpha * alpha)[..., None]
    # core mask
    cm = np.zeros((rh, rw), np.uint8)
    shift = np.array([x0, y0], np.float32)
    for s in segs:
        p = np.round((s - shift) * 16).astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(cm, [p], False, 255, max(1, int(round(width))), cv2.LINE_AA, 4)
    ca = cv2.GaussianBlur(cm.astype(np.float32) / 255.0, (0, 0), 0.55) * alpha * (1.0 if core_alpha is None else core_alpha)
    c = np.array((core_color or color)[:3], np.float32)
    reg = reg * (1 - ca[..., None]) + c[None, None, :] * ca[..., None]
    dst[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)


def arrowhead(dst, tip, direction, color=GOLD, size=26, alpha=1.0, glow=10.0, glow_alpha=0.6):
    """Filled triangular arrowhead at tip with angle from direction vector (dx,dy)."""
    if alpha <= 0.003:
        return
    dx, dy = direction
    n = math.hypot(dx, dy) + 1e-9
    ux, uy = dx / n, dy / n
    px, py = -uy, ux
    p0 = (tip[0] + ux * size * 0.25, tip[1] + uy * size * 0.25)
    p1 = (tip[0] - ux * size * 0.95 + px * size * 0.62, tip[1] - uy * size * 0.95 + py * size * 0.62)
    p2 = (tip[0] - ux * size * 0.65, tip[1] - uy * size * 0.65)
    p3 = (tip[0] - ux * size * 0.95 - px * size * 0.62, tip[1] - uy * size * 0.95 - py * size * 0.62)
    pts = np.array([p0, p1, p2, p3], np.float32)
    pad = int(size * 2 + glow * 2.2 + 6)
    x0 = max(0, int(tip[0]) - pad); y0 = max(0, int(tip[1]) - pad)
    x1 = min(W, int(tip[0]) + pad); y1 = min(H, int(tip[1]) + pad)
    if x1 <= x0 or y1 <= y0:
        return
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    rw, rh = x1 - x0, y1 - y0
    local = np.round((pts - np.array([x0, y0], np.float32)) * 16).astype(np.int32).reshape(-1, 1, 2)
    if glow > 0 and glow_alpha > 0:
        gm = np.zeros((rh, rw), np.uint8); cv2.fillPoly(gm, [local], 255, cv2.LINE_AA, 4)
        gb = cv2.GaussianBlur(gm.astype(np.float32) / 255.0, (0, 0), max(0.8, glow * 0.36))
        reg += np.array(color, np.float32)[None, None, :] * (np.clip(gb * 1.3, 0, 1) * glow_alpha * alpha)[..., None]
    cm = np.zeros((rh, rw), np.uint8); cv2.fillPoly(cm, [local], 255, cv2.LINE_AA, 4)
    ca = cv2.GaussianBlur(cm.astype(np.float32) / 255.0, (0, 0), 0.5) * alpha
    reg = reg * (1 - ca[..., None]) + np.array(color, np.float32)[None, None, :] * ca[..., None]
    dst[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)


def stroke_arrow(dst, pts, color=GOLD, width=6.0, alpha=1.0, glow=16.0, glow_alpha=0.65, progress=1.0,
                 dash=None, gap=None, phase=0.0, head=26, core_color=None, head_color=None):
    pts = np.asarray(pts, np.float32)
    if len(pts) < 2 or alpha <= 0.003:
        return
    full = _trim_polyline(pts, ease_io(progress) if progress < 1 else 1.0)
    if len(full) < 2:
        return
    glow_stroke(dst, pts, color, width, alpha, glow, glow_alpha, progress=ease_io(progress) if progress < 1 else 1.0,
                dash=dash, gap=gap, phase=phase, core_color=core_color)
    d = full[-1] - full[-2]
    if np.hypot(*d) > 1e-3:
        arrowhead(dst, full[-1], d, head_color or core_color or color, head, alpha, glow=max(2, glow * 0.5), glow_alpha=glow_alpha)


def fill_poly(dst, pts, color, alpha=1.0, hatch_color=None, hatch_alpha=0.6, hatch_spacing=20.0, hatch_width=5.0,
              hatch_slope=1.0, hatch_phase=0.0, hatch_progress=None):
    """Fill polygon (screen coords) with optional diagonal hatch."""
    if alpha <= 0.003 and (hatch_color is None or hatch_alpha <= 0.003):
        return
    pts = np.asarray(pts, np.float32)
    if len(pts) < 3:
        return
    pad = 4
    x0 = max(0, int(math.floor(pts[:, 0].min())) - pad); y0 = max(0, int(math.floor(pts[:, 1].min())) - pad)
    x1 = min(W, int(math.ceil(pts[:, 0].max())) + pad); y1 = min(H, int(math.ceil(pts[:, 1].max())) + pad)
    if x1 <= x0 or y1 <= y0:
        return
    rw, rh = x1 - x0, y1 - y0
    local = np.round((pts - np.array([x0, y0], np.float32)) * 16).astype(np.int32).reshape(-1, 1, 2)
    m = np.zeros((rh, rw), np.uint8)
    cv2.fillPoly(m, [local], 255, cv2.LINE_AA, 4)
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    ma = cv2.GaussianBlur(m.astype(np.float32) / 255.0, (0, 0), 0.5)
    if alpha > 0.003:
        a = (ma * alpha)[..., None]
        reg = reg * (1 - a) + np.array(color[:3], np.float32)[None, None, :] * a
    if hatch_color is not None and hatch_alpha > 0.003:
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        period = hatch_spacing
        phase = (xx + yy * hatch_slope + hatch_phase) % period
        h = np.clip((hatch_width * 0.5 + 0.6 - np.abs(phase - hatch_width * 0.5)) / 1.2, 0, 1)
        if hatch_progress is not None:
            # sweep hatch in from left/bottom
            maskg = np.clip((hatch_progress * 1.15 - (xx - x0) / max(1, rw)) * 6, 0, 1)
            h = h * maskg
        ha = (ma * h * hatch_alpha)[..., None]
        reg = reg * (1 - ha) + np.array(hatch_color[:3], np.float32)[None, None, :] * ha
    dst[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)


def fill_circle(dst, x, y, r, color, alpha=1.0, glow=0.0, glow_alpha=0.6):
    if alpha <= 0.003 and glow <= 0:
        return
    pad = int(max(r * 1.4, r + glow * 2.5) + 8)
    x0 = max(0, int(x) - pad); y0 = max(0, int(y) - pad); x1 = min(W, int(x) + pad); y1 = min(H, int(y) + pad)
    if x1 <= x0 or y1 <= y0:
        return
    rw, rh = x1 - x0, y1 - y0
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    cx, cy = x - x0, y - y0
    if glow > 0:
        gm = np.zeros((rh, rw), np.uint8); cv2.circle(gm, (int(round(cx * 16)), int(round(cy * 16))), int(r * 16), 255, -1, cv2.LINE_AA, 4)
        gb = cv2.GaussianBlur(gm.astype(np.float32) / 255.0, (0, 0), max(1.0, glow * 0.45))
        reg += np.array(color[:3], np.float32)[None, None, :] * (np.clip(gb * 1.2, 0, 1) * glow_alpha)[..., None]
    if alpha > 0.003:
        cm = np.zeros((rh, rw), np.uint8); cv2.circle(cm, (int(round(cx * 16)), int(round(cy * 16))), int(r * 16), 255, -1, cv2.LINE_AA, 4)
        ca = (cm.astype(np.float32) / 255.0 * alpha)[..., None]
        reg = reg * (1 - ca) + np.array(color[:3], np.float32)[None, None, :] * ca
    dst[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)


def ring(dst, x, y, r, color=GOLD, width=4.0, alpha=1.0, glow=8.0, glow_alpha=0.5):
    if alpha <= 0.003 or r <= 0.5:
        return
    pad = int(r + width + glow * 2.4 + 6)
    x0 = max(0, int(x) - pad); y0 = max(0, int(y) - pad); x1 = min(W, int(x) + pad); y1 = min(H, int(y) + pad)
    if x1 <= x0 or y1 <= y0:
        return
    rw, rh = x1 - x0, y1 - y0
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    c = (int(round((x - x0) * 16)), int(round((y - y0) * 16)))
    rr = int(r * 16); th = max(1, int(round(width)))
    if glow > 0 and glow_alpha > 0:
        gm = np.zeros((rh, rw), np.uint8); cv2.circle(gm, c, rr, 255, th, cv2.LINE_AA, 4)
        gb = cv2.GaussianBlur(gm.astype(np.float32) / 255.0, (0, 0), max(0.8, glow * 0.4))
        reg += np.array(color[:3], np.float32)[None, None, :] * (np.clip(gb * 1.25, 0, 1) * glow_alpha * alpha)[..., None]
    cm = np.zeros((rh, rw), np.uint8); cv2.circle(cm, c, rr, 255, th, cv2.LINE_AA, 4)
    ca = (cm.astype(np.float32) / 255.0 * alpha)[..., None]
    reg = reg * (1 - ca) + np.array(color[:3], np.float32)[None, None, :] * ca
    dst[y0:y1, x0:x1] = np.clip(reg, 0, 255).astype(np.uint8)


def pulse_marker(dst, x, y, r0=16, color=GOLD, t=0.0, period=1.3, alpha=1.0, core=True, width=4.0, ringmax=46):
    """Pulsing target rings around a point."""
    for k in range(2):
        ph = ((t / period + k * 0.5) % 1.0)
        rr = r0 + (ringmax - r0) * ph
        aa = (1 - ph) ** 1.5 * 0.85 * alpha
        ring(dst, x, y, rr, color, width=max(2.0, width * (1 - ph * 0.5)), alpha=aa, glow=6, glow_alpha=0.4 * aa)
    if core:
        fill_circle(dst, x, y, max(6, r0 * 0.52), color, alpha=alpha, glow=10, glow_alpha=0.55 * alpha)
        fill_circle(dst, x, y, max(3, r0 * 0.24), (255, 255, 255), alpha=alpha)


# ------------------------------------------------------------------ icons
_ICON_CACHE = {}


@lru_cache(maxsize=128)
def icon_sprite(name, size, tint=None):
    """Load icon PNG as RGBA resized to max dimension=size. Optional RGB tint multiplies it."""
    key = (name, size, tint)
    if key in _ICON_CACHE:
        return _ICON_CACHE[key]
    p = ICONS / f"{name}.png"
    im = Image.open(p).convert("RGBA")
    w, h = im.size
    sc = size / max(w, h)
    im = im.resize((max(1, int(round(w * sc))), max(1, int(round(h * sc)))), Image.LANCZOS)
    arr = np.asarray(im).copy()
    if tint is not None:
        arr[..., :3] = (arr[..., :3].astype(np.float32) * np.array(tint, np.float32)[None, None, :] / 255.0).astype(np.uint8)
    _ICON_CACHE[key] = np.ascontiguousarray(arr)
    return _ICON_CACHE[key]


def draw_icon(dst, name, x, y, size, alpha=1.0, angle=0.0, anchor="mm", tint=None, shadow=0.0, shadow_off=(0, 8),
              shadow_blur=12, glow=0.0, glow_color=None, glow_alpha=0.5):
    """Draw a PNG icon centered at x,y (anchor mm). angle in degrees CCW."""
    if alpha <= 0.003:
        return
    spr = icon_sprite(name, int(size), tint)
    h, w = spr.shape[:2]
    if abs(angle) > 0.2:
        key = (name, int(size), tint, round(angle * 2) / 2)
        if key in _ICON_CACHE:
            spr = _ICON_CACHE[key]
        else:
            # rotate around center with expand
            diag = int(math.ceil(math.hypot(w, h) + 4))
            pad = (diag - w) // 2, (diag - h) // 2
            canvas = np.zeros((diag, diag, 4), np.uint8)
            canvas[pad[1]:pad[1] + h, pad[0]:pad[0] + w] = spr
            M = cv2.getRotationMatrix2D((diag / 2, diag / 2), angle, 1.0)
            spr = cv2.warpAffine(canvas, M, (diag, diag), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
            if len(_ICON_CACHE) < 600:
                _ICON_CACHE[key] = spr
        h, w = spr.shape[:2]
    ax, ay = ANCH_X[anchor[0]], ANCH_Y[anchor[1]]
    left, top = x - ax * w, y - ay * h
    if shadow > 0 or (glow > 0 and glow_color is not None):
        pad = int(max(shadow_blur * 2.6 + abs(shadow_off[0]) + abs(shadow_off[1]), glow * 2.8) + 6)
        big = np.zeros((h + 2 * pad, w + 2 * pad, 4), np.uint8)
        big[pad:pad + h, pad:pad + w] = spr
        am = big[..., 3].astype(np.float32) / 255.0
        bx, by = int(round(left)) - pad, int(round(top)) - pad
        if glow > 0 and glow_color is not None:
            gm = cv2.GaussianBlur(am, (0, 0), max(1.0, glow * 0.42))
            gl = np.zeros_like(big)
            gl[..., :3] = np.array(glow_color, np.float32)
            gl[..., 3] = np.clip(gm * 1.5 * glow_alpha * alpha, 0, 1) * 255.0
            gl[..., 3] = np.minimum(gl[..., 3].astype(np.float32) * 1.0, 150)
            blit(dst, gl, bx, by, alpha)
        if shadow > 0:
            sm = cv2.GaussianBlur(am, (0, 0), max(0.6, shadow_blur * 0.45))
            sh = np.zeros_like(big)
            sh[..., 3] = np.clip(sm * shadow * alpha, 0, 1) * 255.0
            blit(dst, sh, bx + shadow_off[0], by + shadow_off[1], alpha)
    blit(dst, spr, left, top, alpha)


@lru_cache(maxsize=64)
def badge_sprite(icon, size=110, bg=RED, fg=WHITE, border=6, icon_scale=0.56, shadow=0.55, base=True):
    """Circular red/blue pin with white icon, white border and soft drop shadow."""
    size = int(size)
    pad = 22
    D = size + 2 * pad
    canvas = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    # shadow
    sh = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.ellipse((pad, pad + 6, pad + size, pad + size + 6), fill=(0, 0, 0, int(255 * shadow)))
    sh = sh.filter(ImageFilter.GaussianBlur(9))
    canvas = Image.alpha_composite(canvas, sh)
    d = ImageDraw.Draw(canvas)
    if base:
        d.ellipse((pad - 3, pad + 10, pad + size + 3, pad + size + 10), fill=tuple(int(v) for v in mix(bg, (0, 0, 0), 0.35)) + (170,))
        d.ellipse((pad, pad, pad + size, pad + size), fill=tuple(bg[:3]) + (255,))
    # inner highlight ring
    d.ellipse((pad, pad, pad + size, pad + size), outline=tuple(fg[:3]) + (255,), width=border)
    # icon
    ip = ICONS / f"{icon}.png"
    im = Image.open(ip).convert("RGBA")
    isz = int(size * icon_scale * 1.22)
    w, h = im.size
    sc = isz / max(w, h)
    im = im.resize((int(w * sc), int(h * sc)), Image.LANCZOS)
    if fg != WHITE and icon.startswith("tab_"):
        a = np.asarray(im).copy()
        a[..., :3] = (a[..., :3].astype(np.float32) * np.array(fg, np.float32)[None, None, :] / 255.0).astype(np.uint8)
        im = Image.fromarray(a, "RGBA")
    canvas.alpha_composite(im, (pad + (size - im.size[0]) // 2, pad + (size - im.size[1]) // 2))
    return np.ascontiguousarray(np.asarray(canvas))


def draw_badge(dst, x, y, icon, size=104, bg=RED, fg=WHITE, alpha=1.0, scale=1.0, icon_scale=0.56,
               ring=True, t=None, ring_color=None, ring_r=None, border=6, anchor="mm"):
    if alpha <= 0.003:
        return
    if ring and t is not None:
        rr = ring_r if ring_r is not None else size * 0.62
        pulse_marker(dst, x, y, r0=rr, color=ring_color or bg, t=t, period=1.4, alpha=alpha * 0.9, core=False,
                     width=max(3.0, size * 0.04), ringmax=rr + size * 0.55)
    spr = badge_sprite(icon, int(size), tuple(bg[:3]), tuple(fg[:3]), int(border), float(icon_scale), 0.55, True)
    if abs(scale - 1.0) > 0.004:
        blit_scaled(dst, spr, x, y, alpha=alpha, scale=scale, anchor=anchor)
    else:
        ax, ay = ANCH_X[anchor[0]], ANCH_Y[anchor[1]]
        blit(dst, spr, x - ax * spr.shape[1], y - ay * spr.shape[0], alpha)


# ------------------------------------------------------------------ flags (drawn)
FLAG_TW = {"afghanistan": "tw_1f1e6-1f1eb", "pakistan": "tw_1f1f5-1f1f0", "iran": "tw_1f1ee-1f1f7",
           "tajikistan": "tw_1f1f9-1f1ef", "turkmenistan": "tw_1f1f9-1f1f2", "uzbekistan": "tw_1f1fa-1f1ff",
           "china": "tw_1f1e8-1f1f3", "kazakhstan": "tw_1f1f0-1f1ff", "kyrgyzstan": "tw_1f1f0-1f1ec",
           "bangladesh": "tw_1f1e7-1f1e9", "singapore": "tw_1f1f8-1f1ec", "japan": "tw_1f1ef-1f1f5",
           "germany": "tw_1f1e9-1f1ea", "canada": "tw_1f1e8-1f1e6", "eu": "tw_1f1ea-1f1fa",
           "saudi": "tw_1f1f8-1f1e6", "thailand": "tw_1f1f9-1f1ed", "vietnam": "tw_1f1fb-1f1f3",
           "turkey": "tw_1f1f9-1f1f7", "nepal": "tw_1f1f3-1f1f5", "france": "tw_1f1eb-1f1f7",
           "uae": "tw_1f1e6-1f1ea", "india": "tw_1f1ee-1f1f3", "south_korea": "tw_1f1f0-1f1f7",
           "north_korea": "tw_1f1f0-1f1f5", "russia": "tw_1f1f7-1f1fa", "malaysia": "tw_1f1f2-1f1fe"}


@lru_cache(maxsize=32)
def flag_sprite(kind="iran", d=96, shape="circle"):
    """Circular / rounded flag sprite (Twemoji flags for project countries). Returns RGBA with thin white border."""
    S = 4
    D = d * S
    if kind in FLAG_TW and (ICONS / f"{FLAG_TW[kind]}.png").exists():
        src = Image.open(ICONS / f"{FLAG_TW[kind]}.png").convert("RGBA").resize((D, D), Image.LANCZOS)
        im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
        mask = Image.new("L", (D, D), 0)
        dm = ImageDraw.Draw(mask)
        if shape == "circle":
            dm.ellipse((0, 0, D - 1, D - 1), fill=255)
        else:
            dm.rounded_rectangle((0, 0, D - 1, D - 1), radius=D // 7, fill=255)
        im.paste(src, (0, 0), mask)
        bd = ImageDraw.Draw(im)
        if shape == "circle":
            bd.ellipse((2 * S, 2 * S, D - 2 * S, D - 2 * S), outline=(255, 255, 255, 245), width=4 * S)
        else:
            bd.rounded_rectangle((2 * S, 2 * S, D - 2 * S, D - 2 * S), radius=D // 8, outline=(255, 255, 255, 245),
                                 width=4 * S)
        sh = Image.new("RGBA", (D + 40, D + 44), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse((18, 24, D + 22, D + 28), fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(10))
        sm = im.resize((d, d), Image.LANCZOS)
        canvas = Image.new("RGBA", (d + 20, d + 22), (0, 0, 0, 0))
        canvas.alpha_composite(sh.resize((d + 20, d + 22), Image.LANCZOS), (0, 0))
        canvas.alpha_composite(sm, (10, 10))
        return np.ascontiguousarray(np.asarray(canvas))
    im = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    if kind == "turkey":
        dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, D, D), fill=(222, 44, 52, 255))
        cx0, cy0, r0 = int(D * 0.42), D // 2, int(D * 0.25)
        dr.ellipse((cx0 - r0, cy0 - r0, cx0 + r0, cy0 + r0), fill=(255, 255, 255, 255))
        r1, ox = int(r0 * 0.80), int(r0 * 0.27)
        dr.ellipse((cx0 - r1 + ox, cy0 - r1, cx0 + r1 + ox, cy0 + r1), fill=(222, 44, 52, 255))
        sx, sy, ro = cx0 + int(r0 * 0.92), cy0, int(r0 * 0.34)
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = ro if i % 2 == 0 else ro * 0.42
            pts.append((sx + rr * math.cos(a), sy + rr * math.sin(a)))
        dr.polygon(pts, fill=(255, 255, 255, 255))
    if kind == "usa":
        dr = ImageDraw.Draw(im)
        stripe = D / 13.0
        for i in range(13):
            c = (178, 34, 52, 255) if i % 2 == 0 else (255, 255, 255, 255)
            dr.rectangle((0, int(i * stripe), D, int((i + 1) * stripe) + 1), fill=c)
        cw, chh = int(D * 0.42), int(stripe * 7)
        dr.rectangle((0, 0, cw, chh), fill=(25, 55, 110, 255))
        # stars as small white dots in 5x4 grid
        for r in range(4):
            for c in range(5):
                x = int((c + 0.55) * cw / 5.4) + (r % 2) * 3
                y = int((r + 0.55) * chh / 4.3)
                rr = max(1, S * 1)
                dr.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255, 255))
    if kind == "russia":
        dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, D, D // 3), fill=(255, 255, 255, 255))
        dr.rectangle((0, D // 3, D, 2 * D // 3), fill=(0, 57, 166, 255))
        dr.rectangle((0, 2 * D // 3, D, D), fill=(213, 43, 30, 255))
    if kind == "britain":
        dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, D, D), fill=(1, 33, 105, 255))
        wd = int(D * 0.24)
        dr.line((0, 0, D, D), fill=(255, 255, 255, 255), width=wd)
        dr.line((0, D, D, 0), fill=(255, 255, 255, 255), width=wd)
        rd = int(D * 0.08)
        dr.line((0, 0, D, D), fill=(200, 16, 46, 255), width=rd)
        dr.line((0, D, D, 0), fill=(200, 16, 46, 255), width=rd)
        cw, cr = int(D * 0.36), int(D * 0.21)
        dr.rectangle((0, D // 2 - cw // 2, D, D // 2 + cw // 2), fill=(255, 255, 255, 255))
        dr.rectangle((D // 2 - cw // 2, 0, D // 2 + cw // 2, D), fill=(255, 255, 255, 255))
        dr.rectangle((0, D // 2 - cr // 2, D, D // 2 + cr // 2), fill=(200, 16, 46, 255))
        dr.rectangle((D // 2 - cr // 2, 0, D // 2 + cr // 2, D), fill=(200, 16, 46, 255))
    if kind == "india":
        dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, D, D // 3), fill=(255, 153, 51, 255))
        dr.rectangle((0, D // 3, D, 2 * D // 3), fill=(255, 255, 255, 255))
        dr.rectangle((0, 2 * D // 3, D, D), fill=(19, 136, 8, 255))
        cx0, cy0, r0 = D // 2, D // 2, int(D * 0.13)
        dr.ellipse((cx0 - r0, cy0 - r0, cx0 + r0, cy0 + r0), outline=(0, 0, 128, 255), width=max(2, S * 2))
        for k in range(24):
            aa = k * math.pi / 12.0
            dr.line((cx0, cy0, cx0 + r0 * 0.92 * math.cos(aa), cy0 + r0 * 0.92 * math.sin(aa)),
                    fill=(0, 0, 128, 255), width=max(1, S))
    if kind == "myanmar":
        dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, D, D // 3), fill=(254, 203, 0, 255))
        dr.rectangle((0, D // 3, D, 2 * D // 3), fill=(52, 178, 51, 255))
        dr.rectangle((0, 2 * D // 3, D, D), fill=(234, 40, 57, 255))
        cx0, cy0, ro = D // 2, D // 2, int(D * 0.24)
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = ro if i % 2 == 0 else ro * 0.42
            pts.append((cx0 + rr * math.cos(a), cy0 + rr * math.sin(a)))
        dr.polygon(pts, fill=(255, 255, 255, 255))
    if kind == "bhutan":
        dr = ImageDraw.Draw(im)
        dr.rectangle((0, 0, D, D), fill=(255, 204, 0, 255))
        dr.polygon([(0, D), (D, 0), (D, D)], fill=(255, 120, 20, 255))
        cx0, cy0, ro = D // 2, D // 2, int(D * 0.30)
        dr.line((cx0 - ro, cy0, cx0 + ro, cy0), fill=(255, 255, 255, 255), width=max(2, S * 3))
        dr.line((cx0, cy0 - ro, cx0, cy0 + ro), fill=(255, 255, 255, 255), width=max(2, S * 3))
        dr.ellipse((cx0 - ro * 0.45, cy0 - ro * 0.25, cx0 + ro * 0.25, cy0 + ro * 0.35), fill=(255, 255, 255, 255))
    # mask
    mask = Image.new("L", (D, D), 0)
    dm = ImageDraw.Draw(mask)
    if shape == "circle":
        dm.ellipse((0, 0, D - 1, D - 1), fill=255)
    else:
        dm.rounded_rectangle((0, 0, D - 1, D - 1), radius=D // 7, fill=255)
    im.putalpha(mask)
    # border
    bd = ImageDraw.Draw(im)
    if shape == "circle":
        bd.ellipse((2 * S, 2 * S, D - 2 * S, D - 2 * S), outline=(255, 255, 255, 240), width=2 * S)
    else:
        bd.rounded_rectangle((2 * S, 2 * S, D - 2 * S, D - 2 * S), radius=D // 8, outline=(255, 255, 255, 240), width=2 * S)
    # drop shadow
    sh = Image.new("RGBA", (D + 40, D + 44), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    ds.ellipse((18, 24, D + 22, D + 28), fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    sm = im.resize((d, d), Image.LANCZOS)
    canvas = Image.new("RGBA", (d + 20, d + 22), (0, 0, 0, 0))
    canvas.alpha_composite(sh.resize((d + 20, d + 22), Image.LANCZOS), (0, 0))
    canvas.alpha_composite(sm, (10, 10))
    return np.ascontiguousarray(np.asarray(canvas))


def draw_flag(dst, kind, x, y, size=96, alpha=1.0, scale=1.0, angle=0.0, anchor="mm", shadow=True):
    spr = flag_sprite(kind, 96, "circle")
    if abs(angle) > 0.2:
        pil = Image.fromarray(spr, "RGBA").rotate(angle, resample=Image.BICUBIC, expand=True)
        spr = np.asarray(pil)
    ax, ay = ANCH_X[anchor[0]], ANCH_Y[anchor[1]]
    h, w = spr.shape[:2]
    if abs(scale - 1.0) > 0.004:
        spr = cv2.resize(spr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_LINEAR)
        h, w = spr.shape[:2]
    blit(dst, spr, x - ax * w, y - ay * h, alpha)


# ------------------------------------------------------------------ panels / cards
@lru_cache(maxsize=128)
def panel_sprite(w, h, radius=36, fill=INK, alpha=0.78, outline=WHITE, outline_alpha=0.22, outline_w=2, shadow=0.55,
                 top_highlight=True):
    pad = 40 if shadow > 0 else 4
    Wc, Hc = int(w) + 2 * pad, int(h) + 2 * pad
    im = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    if shadow > 0:
        sh = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 12, pad + w, pad + h + 12), radius=radius, fill=(0, 0, 0, int(255 * shadow)))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), radius=radius, fill=tuple(fill[:3]) + (int(255 * alpha),),
                        outline=tuple(outline[:3]) + (int(255 * outline_alpha),), width=outline_w)
    if top_highlight:
        # subtle inner top highlight line
        d.line((pad + radius, pad + 1, pad + w - radius, pad + 1), fill=(255, 255, 255, 42), width=1)
    return np.ascontiguousarray(np.asarray(im))


def draw_panel(dst, x, y, w, h, alpha=1.0, scale=1.0, anchor="mm", **kw):
    spr = panel_sprite(int(round(w)), int(round(h)), **kw)
    if abs(scale - 1.0) > 0.004:
        blit_scaled(dst, spr, x, y, scale=scale, alpha=alpha, anchor="mm")
        return
    hh, ww = spr.shape[:2]
    ax, ay = ANCH_X[anchor[0]], ANCH_Y[anchor[1]]
    blit(dst, spr, x - ax * ww, y - ay * hh, alpha)


@lru_cache(maxsize=64)
def chip_sprite(text, size=30, fg=WHITE, bg=INK, bg_alpha=0.72, border=WHITE, border_alpha=0.28, face="inter",
                weight=800, pad_x=26, pad_y=14, radius=1000, icon=None):
    tw, th = text_width(text, face, size, weight)
    ic = int(size * 1.25) if icon else 0
    gap = 10 if icon else 0
    w = int(tw + 2 * pad_x + ic + gap)
    h = int(max(th, ic if icon else 0) + 2 * pad_y)
    spr = panel_sprite(w, h, radius=min(radius, h // 2), fill=bg, alpha=bg_alpha, outline=border, outline_alpha=border_alpha,
                       outline_w=2, shadow=0.35, top_highlight=False)
    arr = spr.copy()
    # composite text/icon manually on numpy
    pad = 40
    x = pad + pad_x
    tmp = np.zeros((h + 2 * pad, w + 2 * pad, 3), np.uint8)
    if icon:
        im = icon_sprite(icon, ic, tuple(fg[:3]))
        blit(tmp, im, x, pad + (h - im.shape[0]) // 2, 1.0)
        x += ic + gap
    draw_text(tmp, text, x, pad + h // 2, face=face, size=size, weight=weight, fill=fg, anchor="lm", stroke=0)
    # merge tmp over panel arr
    a = (tmp.max(axis=2) > 0)
    # We can't tell black text; text is light fg. fine
    arr[a, :3] = tmp[a]
    arr[a, 3] = 255
    return np.ascontiguousarray(arr), pad, w, h


def draw_chip(dst, text, x, y, size=30, anchor="mm", alpha=1.0, scale=1.0, **kw):
    spr, pad, w, h = chip_sprite(text, int(size), tuple(kw.get("fg", WHITE)), tuple(kw.get("bg", INK)),
                                 float(kw.get("bg_alpha", 0.72)), tuple(kw.get("border", WHITE)),
                                 float(kw.get("border_alpha", 0.28)), kw.get("face", "inter"), kw.get("weight", 800),
                                 kw.get("pad_x", 26), kw.get("pad_y", 14), kw.get("radius", 1000), kw.get("icon"))
    ax, ay = ANCH_X[anchor[0]], ANCH_Y[anchor[1]]
    if abs(scale - 1.0) > 0.004:
        blit_scaled(dst, spr, x, y + (ay - 0.5) * 0, scale=scale, alpha=alpha, anchor="mm")
        return (x - w * scale / 2, y - h * scale / 2, x + w * scale / 2, y + h * scale / 2)
    hh, ww = spr.shape[:2]
    blit(dst, spr, x - ax * ww, y - ay * hh, alpha)
    # screen box of visible panel
    px = x - ax * w; py = y - ay * h
    return (px, py, px + w, py + h)


# ------------------------------------------------------------------ custom mini icons
@lru_cache(maxsize=32)
def big_calendar(month="JAN", size=260, accent=RED, bg=(248, 248, 250), ink=INK):
    """Flip-calendar style page. Returns RGBA square-ish with shadow."""
    S = 2
    w, h = int(size * 0.86) * S, int(size) * S
    pad = 24 * S
    im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad + 10 * S), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad + 10 * S, pad + w, pad + h + 10 * S), radius=28 * S, fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12 * S)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), radius=28 * S, fill=tuple(bg) + (255,))
    d.rounded_rectangle((pad, pad, pad + w, pad + int(h * 0.30)), radius=28 * S, fill=tuple(accent) + (255,))
    d.rectangle((pad, pad + int(h * 0.18), pad + w, pad + int(h * 0.30)), fill=tuple(accent) + (255,))
    # rings
    for cx in (0.28, 0.72):
        x = pad + int(w * cx)
        d.rounded_rectangle((x - 9 * S, pad - 16 * S, x + 9 * S, pad + 32 * S), radius=9 * S, fill=(30, 34, 44, 255))
        d.rounded_rectangle((x - 4 * S, pad - 16 * S, x + 4 * S, pad + 10 * S), radius=4 * S, fill=(190, 196, 208, 255))
    fmonth = ImageFont.truetype(str(FONT_DIR / "ArchivoBlack-Regular.ttf"), int(size * 0.24 * S))
    fnum = _font("cond_h", int(size * 0.60 * S))
    tw = d.textbbox((0, 0), month, font=fmonth)
    d.text((pad + w // 2 - (tw[0] + tw[2]) // 2, pad + int(h * 0.045)), month, font=fmonth, fill=(255, 255, 255, 255))
    tn = d.textbbox((0, 0), "?", font=fnum)
    d.text((pad + w // 2 - (tn[0] + tn[2]) // 2, pad + int(h * 0.29)), "?", font=fnum, fill=tuple(ink) + (255,))
    im = im.resize((im.size[0] // S, im.size[1] // S), Image.LANCZOS)
    return np.ascontiguousarray(np.asarray(im))


def draw_big_calendar(dst, x, y, month="JAN", size=260, accent=RED, alpha=1.0, scale=1.0, angle=0.0):
    spr = big_calendar(month, int(size), tuple(accent[:3]))
    if abs(angle) > 0.2:
        spr = np.asarray(Image.fromarray(spr, "RGBA").rotate(angle, resample=Image.BICUBIC, expand=True))
    blit_scaled(dst, spr, x, y, scale=scale, alpha=alpha, anchor="mm")
