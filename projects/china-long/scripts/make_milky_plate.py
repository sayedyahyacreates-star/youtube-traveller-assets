#!/usr/bin/env python3
"""Build the outro galaxy plate (assets/space/milkyway.jpg, 5760x3240) from the public-domain
Hubble image of the Pinwheel Galaxy M101 (NASA/ESA, STScI-PRC2006-10d / WikiSky).
The 16:9 crop is embedded in a padded deep-space field so the camera can zoom around the
'Earth point' on an outer arm while the plate always covers the 1920x1080 frame."""
from __future__ import annotations

import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
SP = ROOT / "assets" / "space"
PW, PH = 5760, 3240
PADX, PADY = (PW - 3840) // 2, (PH - 2160) // 2      # 960, 540
EARTH_PT = (2470, 610)                                # crop px: bright blue star-forming knot on the NE arm
CORE_PT = (1881, 1107)                                # crop px: galactic nucleus


def main():
    src = cv2.imread(str(SP / "m101_3840.jpg"), cv2.IMREAD_COLOR)
    assert src is not None and src.shape[:2] == (3002, 3840), src.shape if src is not None else None
    top = (3002 - 2160) // 2
    crop = src[top:top + 2160].copy()

    # gentle grade: +14% saturation, lift deepest shadows a touch toward navy, mild S-curve
    f = crop.astype(np.float32) / 255.0
    lum = f.mean(axis=2, keepdims=True)
    f = np.clip(lum + (f - lum) * 1.15, 0, 1)
    f = np.clip(f + np.array([0.004, 0.007, 0.018], np.float32) * (1 - f), 0, 1)
    crop = np.clip(f * 255.0, 0, 255).astype(np.uint8)

    # centre of plate = crop + mirrored padding (deep space fading out)
    plate = cv2.copyMakeBorder(crop, PADY, PADY, PADX, PADX, cv2.BORDER_REFLECT_101).astype(np.float32)

    yy, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    dx = np.maximum(np.maximum(PADX - xx, xx - (PADX + 3840 - 1)), 0)
    dy = np.maximum(np.maximum(PADY - yy, yy - (PADY + 2160 - 1)), 0)
    d = np.sqrt(dx * dx + dy * dy)
    fall = 1.0 - np.clip(d / 520.0, 0, 1) ** 1.4          # 1 inside crop, 0 beyond 520 px
    fall = 0.04 + 0.96 * fall
    # also fade the outermost 140 px inside the crop edge so the mirror seam never shows
    seam = np.minimum(np.minimum(xx - PADX, PADX + 3840 - 1 - xx), np.minimum(yy - PADY, PADY + 2160 - 1 - yy))
    seam_f = np.clip((seam + 150.0) / 150.0, 0, 1)
    keep = np.where(seam >= 0, 1.0 - (1.0 - seam_f) ** 2 * 0.95, 1.0)
    plate *= (fall * keep)[..., None]

    # procedural starfield over the whole plate (small, natural distribution)
    rng = np.random.default_rng(101)
    stars = np.zeros((PH, PW), np.float32)
    n = 26000
    xs = rng.integers(0, PW, n); ys = rng.integers(0, PH, n)
    br = rng.pareto(2.6, n).astype(np.float32) + 0.25
    br = np.clip(br * 18.0, 0, 190)
    tint = rng.uniform(0, 1, n).astype(np.float32)
    s_rgb = np.zeros((PH, PW, 3), np.float32)
    for i in range(n):
        s_rgb[ys[i], xs[i], 0] += br[i] * (0.80 + 0.35 * (1 - tint[i]))
        s_rgb[ys[i], xs[i], 1] += br[i] * (0.86 + 0.10 * tint[i])
        s_rgb[ys[i], xs[i], 2] += br[i] * (1.00 - 0.20 * tint[i])
    s_rgb = cv2.GaussianBlur(s_rgb, (0, 0), 0.72) * 2.1
    # a few brighter stars with tiny halos
    nb = 140
    xb = rng.integers(0, PW, nb); yb = rng.integers(0, PH, nb); bb = rng.uniform(70, 170, nb).astype(np.float32)
    glow = np.zeros((PH, PW, 3), np.float32)
    core = np.zeros((PH, PW, 3), np.float32)
    for i in range(nb):
        c = np.array([1.0, 0.92 + 0.08 * rng.uniform(), 0.82 + 0.18 * rng.uniform()], np.float32)
        core[yb[i], xb[i]] = c * bb[i] * 1.6
        glow[yb[i], xb[i]] = c * bb[i] * 0.85
    core = cv2.GaussianBlur(core, (0, 0), 1.05) * 3.2
    glow = cv2.GaussianBlur(glow, (0, 0), 5.5) * 2.0
    plate = np.clip(plate + s_rgb + core + glow, 0, 255).astype(np.uint8)
    cv2.imwrite(str(SP / "milkyway.jpg"), plate, [cv2.IMWRITE_JPEG_QUALITY, 94])

    # sidecar with layout constants used by space.py (plate px of Earth point and nucleus)
    earth = (EARTH_PT[0] + PADX, EARTH_PT[1] + PADY)
    core_p = (CORE_PT[0] + PADX, CORE_PT[1] + PADY)
    print("plate", plate.shape, "earth_pt", earth, "core", core_p)
    pv = cv2.resize(plate, (1280, 720), interpolation=cv2.INTER_AREA)
    cv2.circle(pv, (int(earth[0] / 4.5), int(earth[1] / 4.5)), 8, (0, 255, 255), 2)
    cv2.imwrite(str(ROOT / "time" / "_qa_milky_plate.jpg"), pv, [cv2.IMWRITE_JPEG_QUALITY, 86])


if __name__ == "__main__":
    main()
