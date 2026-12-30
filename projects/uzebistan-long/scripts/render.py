#!/usr/bin/env python3
"""Compositor for the Uzbekistan long-form film (1920x1080, 30 fps, ~661.0 s)."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from geo import *  # noqa
from core import *  # noqa
from captions import draw_captions  # noqa
from space import space_outro, outro_map, OUT_START, DURATION, OUT_XF1  # noqa

SHOTS = []
try:
    from shots_a import SHOTS_A
    SHOTS += SHOTS_A
except ImportError:
    pass
try:
    from shots_b import SHOTS_B
    SHOTS += SHOTS_B
except ImportError:
    pass
try:
    from shots_c import SHOTS_C
    SHOTS += SHOTS_C
except ImportError:
    pass
try:
    from shots_d import SHOTS_D
    SHOTS += SHOTS_D
except ImportError:
    pass
try:
    from shots_e import SHOTS_E
    SHOTS += SHOTS_E
except ImportError:
    pass
SHOTS.sort(key=lambda s: s[0])

FPS = 30
NFRAMES = int(round(DURATION * FPS))
OUT = ROOT / "out"
FRAMES_DIR = ROOT / "frames"

CHAPTERS = [
    (0.00, ""), (20.73, "DOUBLY LANDLOCKED"), (42.27, "SILK ROAD & TODAY"), (69.17, "LOOK AT THE MAP"),
    (133.89, "CLIMATE EXTREMES"), (180.39, "HOW OLD IS UZBEKISTAN?"), (209.83, "PEOPLE & LANGUAGE"),
    (254.33, "BENEATH THE DESERT"), (287.09, "COTTON & THE ARAL SEA"), (326.73, "THE CENTRAL QUESTION"),
    (351.21, "HOW THE COUNTRY OPERATES"), (376.17, "QUALITY OF LIFE"), (429.11, "BELIEFS & EXPRESSION"),
    (476.29, "WHAT PEOPLE LOVE"), (493.71, "WHAT PEOPLE STRUGGLE WITH"), (527.93, "WHO WANTS TO LIVE HERE?"),
    (541.99, "WHO LEAVES OR AVOIDS IT?"), (557.31, "THE MAP & THE BRIDGE"), (588.91, "THE YOUNG WORKFORCE"),
    (601.91, "THREE BALANCES"), (619.07, "THE FINAL QUESTION"), (637.71, ""),
]


def chapter_at(t):
    cur = CHAPTERS[0]
    for c in CHAPTERS:
        if t >= c[0]:
            cur = c
    return cur


def hud(fr, t, alpha=1.0):
    if alpha <= 0.003:
        return
    fill_circle(fr, 70, 52, 7, GOLD, alpha=0.95 * alpha, glow=10, glow_alpha=0.6 * alpha)
    draw_text(fr, "UZBEKISTAN", 90, 52, "inter", 23, 800, fill=WHITE, anchor="lm", alpha=0.90 * alpha, shadow=0.85, sy=3,
              sblur=5)
    ct, cl = chapter_at(t)
    if cl:
        a2 = smooth(ramp(t, ct + 0.12, ct + 0.55)) * alpha
        if a2 > 0.003:
            draw_text(fr, "·  " + cl, 318, 52, "mono", 18, 500, fill=(236, 226, 204), anchor="lm", alpha=0.78 * a2,
                      shadow=0.85, sy=2, sblur=4)
    draw_text(fr, "SATELLITE MAP · ESRI", W - 64, 52, "mono", 17, 500, fill=(235, 240, 250), anchor="rm", alpha=0.62 * alpha,
              shadow=0.8, sy=2, sblur=4)


def render_frame(t):
    fr = None
    for a, b, fn in SHOTS:
        if a <= t < b and fn is not None:
            fr = fn(t, t - a)
            break
    if fr is None:
        fr = np.zeros((H, W, 3), np.uint8)
    fr = np.ascontiguousarray(fr)
    if t >= OUT_START:
        # ending: the CTA map pulls back into Earth (clouds + satellites), then the Milky Way, then fade to black
        base = None
        if t < OUT_XF1 + 0.04:
            base = outro_map()
            finish(base, vig=0.46)
        return space_outro(t, base)
    fr = fr.copy()
    ha = smooth(ramp(t, 0.55, 1.05)) * (1.0 - smooth(ramp(t, OUT_START - 0.35, OUT_START - 0.02)))
    hud(fr, t, ha)
    draw_captions(fr, t)
    finish(fr, vig=0.46)
    return fr


def _worker(args):
    idx, out_pattern = args
    t = idx / FPS
    fr = render_frame(t)
    bgr = cv2.cvtColor(fr, cv2.COLOR_RGB2BGR)
    cv2.imwrite(out_pattern.format(idx), bgr, [cv2.IMWRITE_JPEG_QUALITY, 95])
    return idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", default="")
    ap.add_argument("--sheet", default="time/qa_sheet.jpg")
    ap.add_argument("--cols", type=int, default=3)
    ap.add_argument("--thumb", default="640x360")
    ap.add_argument("--workers", type=int, default=7)
    ap.add_argument("--range", default="")
    ap.add_argument("--from-shot", default="")
    ap.add_argument("--to-shot", default="")
    args = ap.parse_args()
    (ROOT / "frames").mkdir(exist_ok=True)
    if args.stills:
        ts = [float(x) for x in args.stills.split(",")]
        imgs = []
        for t in ts:
            t0 = time.time()
            fr = render_frame(t)
            print(f"still t={t:.2f}s render {time.time()-t0:.2f}s", flush=True)
            bgr = cv2.cvtColor(fr, cv2.COLOR_RGB2BGR)
            cv2.imwrite(str(ROOT / "frames" / f"still_{t:06.2f}.jpg"), bgr, [cv2.IMWRITE_JPEG_QUALITY, 92])
            imgs.append((t, cv2.resize(fr, tuple(int(v) for v in args.thumb.split("x")), interpolation=cv2.INTER_AREA)))
        if imgs:
            tw, th = imgs[0][1].shape[1], imgs[0][1].shape[0]
            cols = min(args.cols, len(imgs))
            rows = (len(imgs) + cols - 1) // cols
            sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
            for i, (t, im) in enumerate(imgs):
                r, c = divmod(i, cols)
                sheet[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = im
                cv2.putText(sheet, f"{t:.2f}s", (c * tw + 8, r * th + 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 0), 2)
            cv2.imwrite(str(ROOT / args.sheet), cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
        return
    from multiprocessing import Pool
    fdir = FRAMES_DIR / "video"
    fdir.mkdir(parents=True, exist_ok=True)
    if args.range:
        a, b = [float(x) for x in args.range.split(":")]
    else:
        a, b = 0.0, DURATION
    if args.from_shot:
        a = next(s[0] for s in SHOTS if s[2].__name__.startswith(args.from_shot))
    if args.to_shot:
        b = next(s[1] for s in SHOTS if s[2].__name__.startswith(args.to_shot))
    idxs = [i for i in range(int(round(a * FPS)), min(NFRAMES, int(round(b * FPS)))) if i / FPS < DURATION]
    t0 = time.time()
    with Pool(args.workers) as pool:
        for k, idx in enumerate(pool.imap_unordered(_worker, [(i, str(fdir / "f_{:05d}.jpg")) for i in idxs],
                                                    chunksize=6)):
            if k % 150 == 0:
                el = time.time() - t0
                print(f"[render] {k+1}/{len(idxs)} frames, {el:.0f}s elapsed, {(k+1)/max(el,1e-9):.1f} fps", flush=True)
    print(f"done {len(idxs)} frames in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
