#!/usr/bin/env python3
"""Landscape word-synced captions (1920x1080). Text is the authoritative script; timing from whisper alignment."""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from core import *  # noqa
from geo import W, H  # noqa

_W = None
_P = None


def words():
    global _W
    if _W is None:
        _W = json.loads((ROOT / "time" / "words_aligned.json").read_text())
    return _W


def phrases():
    global _P
    if _P is None:
        _P = json.loads((ROOT / "time" / "phrases.json").read_text())
    return _P


def phrase_times(p):
    w = words()
    t0 = min(w[a]["t"] for _, a, b in p)
    t1 = max(w[b]["e"] for _, a, b in p)
    return t0, t1


@lru_cache(maxsize=2)
def _scrim():
    """Bottom gradient for caption legibility (multiplier 0..1)."""
    g = np.ones((H, W), np.float32)
    y0 = H - 190
    yy = np.arange(y0, H, dtype=np.float32)
    u = (yy - y0) / (H - y0)
    g[y0:, :] = 1.0 - 0.62 * (u ** 1.25)[:, None]
    return g


def draw_captions(fr, t, size=52, y_bottom=1034, max_w=1780):
    w = words()
    t0_all = None
    chosen = None
    for p in phrases():
        t0, t1 = phrase_times(p)
        if t0 - 0.08 <= t <= t1 + 0.26:
            chosen = (p, t0, t1)
            break
    if chosen is None:
        return
    p, t0, t1 = chosen
    # only apply the scrim where the caption is actually visible (cheap cached multiply)
    sc = _scrim()
    fr[:] = (fr.astype(np.float32) * sc[..., None]).astype(np.uint8)
    alpha = min(ramp(t, t0 - 0.07, t0 + 0.05), 1 - ramp(t, t1 + 0.14, t1 + 0.26))
    if alpha <= 0.01:
        return
    toks = []
    for txt, a, b in p:
        tw, th = text_width(txt, "inter", size, 800, stroke=5)
        toks.append({"txt": txt, "w": tw, "ts": w[a]["t"], "te": w[b]["e"]})
    space_w = text_width(" ", "inter", size, 800, stroke=0)[0] + 11
    lines, cur, curw = [], [], 0.0
    for tk in toks:
        addw = tk["w"] if not cur else tk["w"] + space_w
        if cur and curw + addw > max_w:
            lines.append((cur, curw))
            cur, curw = [], 0.0
            addw = tk["w"]
        cur.append(tk)
        curw += addw
    if cur:
        lines.append((cur, curw))
    lh = int(size * 1.32)
    n = len(lines)
    for li, (line, lw) in enumerate(lines):
        x = W / 2 - lw / 2
        y = y_bottom - (n - 1 - li) * lh - lh * 0.5
        for tk in line:
            active = (tk["ts"] - 0.03) <= t <= (tk["te"] + 0.07)
            fill = GOLD if active else WHITE
            scale = 1.05 if active else 1.0
            draw_text(fr, tk["txt"], x, y, "inter", size, 800, fill=fill, anchor="lm", alpha=alpha, stroke=5,
                      stroke_fill=(6, 9, 15), shadow=0.85, sy=4, sblur=7, scale=scale)
            x += tk["w"] + space_w


if __name__ == "__main__":
    ws = words()
    ph = phrases()
    last = -1
    for p in ph:
        for txt, a, b in p:
            assert a == last + 1, (txt, a, last)
            assert b >= a
            last = b
    assert last == len(ws) - 1, (last, len(ws) - 1)
    print("captions OK:", len(ph), "phrases,", len(ws), "words; max phrase chars:",
          max(sum(len(x[0]) + 1 for x in p) for p in ph))
