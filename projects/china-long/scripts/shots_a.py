#!/usr/bin/env python3
"""Shots S01–S20 (0.00–151.28 s): two centuries, size, the Heihe–Tengchong line, the fortress of extremes, climate."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shotkit import *  # noqa
from shotkit import ev, sp  # noqa

HOT = (255, 150, 80)
ICE_C = (150, 208, 255)
GREEN_ACC = (140, 240, 170)


# ================================================================== S01 0.00–7.48  space -> tilted map -> CHINA
def s01_open(t, lt):
    if t < 2.08:
        return sp.space_intro(t)
    prog = sm(t, 2.10, 2.95)
    fr = mapshot("chn5", Cam(lon=104.0, lat=35.5, z=4.88), GOLD_MAP, dark=0.10, l=0.74, lf=0.54, t=0.28, b=0.42,
                 bf=0.50, prog=prog, border_alpha=0.24, clouds=0.8, cloud_t=t, cloud_amt=0.13, cloud_zoom=2.9,
                 cloud_lon=104.0, cloud_lat=35.5)
    if t < 2.36:
        a = sp.space_intro(t)
        w = sm(t, 2.08, 2.36)
        fr = (a.astype(np.float32) * (1 - w) + fr.astype(np.float32) * w).astype(np.uint8)
    kicker(fr, "A COUNTRY LIVING IN TWO CENTURIES", 96, 150, t, 0.55, size=28)
    words(fr, "CHINA", 92, 330, t, 2.15, stagger=0.11, size=236, col=WHITE, gap=0.22)
    u = sm(t, 2.95, 3.35)
    if u > 0.004:
        glow_stroke(fr, [(102, 476), (102 + 900 * u, 476)], GOLD, 7, u, 16, 0.6, core_color=(255, 246, 196))
    tag(fr, "TWO COMPLETELY DIFFERENT CENTURIES · AT ONCE", 96, 572, t, 3.60, col=GOLD, size=36, anchor="lm",
        bg=(20, 14, 8), bg_alpha=0.86, gain=-2.0)
    return fr


# ================================================================== S02 7.48–14.26  HSR network + cashless megacities
_Rail = [
    [(116.4, 39.9), (117.2, 39.1), (118.5, 37.6), (119.2, 36.4), (120.3, 34.3), (121.2, 32.5), (121.47, 31.23)],
    [(121.47, 31.23), (120.6, 30.6), (120.15, 30.27), (119.6, 29.4), (118.4, 28.3), (117.3, 26.6), (116.0, 24.6), (114.3, 23.2), (113.26, 23.13)],
    [(116.4, 39.9), (115.4, 37.6), (114.5, 35.0), (114.3, 30.6), (113.4, 28.2), (113.26, 23.13)],
    [(121.47, 31.23), (120.0, 31.6), (118.8, 32.0), (117.3, 31.8), (115.9, 30.9), (114.3, 30.6), (112.9, 30.3), (111.3, 30.7), (109.5, 30.4), (107.4, 29.6), (105.5, 29.4), (104.07, 30.67)],
    [(116.4, 39.9), (114.5, 38.0), (112.5, 37.2), (110.5, 35.4), (108.94, 34.34), (107.1, 34.3), (105.7, 33.4), (104.07, 30.67)],
    [(113.26, 23.13), (111.8, 23.0), (110.3, 22.7), (108.3, 22.8), (106.6, 23.4), (105.0, 24.3), (102.7, 25.0)],
    [(116.4, 39.9), (118.2, 39.6), (119.9, 40.0), (121.6, 41.1), (123.4, 41.8), (124.9, 43.3), (126.6, 45.8)],
    [(117.3, 31.8), (118.8, 32.0), (120.0, 31.9), (121.3, 31.4), (121.47, 31.23)],
]


def s02_rail(t, lt):
    cam = ck("east8", [(7.4, 118.2, 33.2, 5.82, 0.0), (12.2, 119.2, 32.2, 5.98, 0.0), (14.3, 120.2, 31.2, 6.12, 0.0)],
             t, cx=1190, cy=520)
    fr = mapshot("east8", cam, GOLD_MAP, dark=0.22, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.55, cloud_t=t,
                 cloud_amt=0.12, cloud_zoom=2.4, cloud_lon=118.0, cloud_lat=32.0, border_alpha=0.18)
    for i, ln in enumerate(_Rail):
        t0 = 8.46 + i * 0.14
        p = sm(t, t0, t0 + 0.85)
        ev(t0, "riser", -9.5)
        if p > 0.004:
            pts = dense_path(ln, 0.12)
            x, y = cam.project(pts[:, 0], pts[:, 1])
            glow_stroke(fr, np.stack([x, y], 1).astype(np.float32), GOLD, 4.6, 0.95, 12, 0.5, progress=p,
                        core_color=(255, 244, 200))
        if p >= 0.999:
            for (lo, la) in (ln[0], ln[-1]):
                px, py = cam.project(lo, la)
                fill_circle(fr, float(px), float(py), 4.6, (255, 240, 190), alpha=0.95, glow=8, glow_alpha=0.5)
    # text phase A
    T_B = 11.22
    kicker(fr, "IT HAS THE", 96, 150, t, 7.62, col=GOLD, size=30)
    head(fr, "LARGEST", 96, 262, t, 8.42, size=176, col=WHITE, t1=T_B)
    head(fr, "HIGH-SPEED RAIL", 96, 424, t, 8.98, size=142, col=GOLD, max_w=940, t1=T_B, glow=8, glow_color=(110, 70, 10))
    head(fr, "NETWORK ON EARTH", 96, 566, t, 9.66, size=102, col=WHITE, max_w=920, t1=T_B)
    # text phase B
    kicker(fr, "AND", 96, 150, t, 11.22, col=GOLD, size=30)
    head(fr, "CASHLESS", 96, 262, t, 11.24, size=172, col=WHITE, max_w=900)
    head(fr, "MEGACITIES", 96, 420, t, 11.86, size=162, col=TEAL, max_w=920, glow=8, glow_color=(10, 70, 80))
    # phone / palm-pay panel
    px, py = 1520.0, 480.0
    pa, psc = panel(fr, px, py, 420, 590, t, 12.45, accent=TEAL, fill=(8, 14, 24), fill_alpha=0.93, radius=44, gain=-3.0)
    if pa > 0.004:
        draw_text(fr, "PALM PAY", px, py - 232, "inter", 25, 800, fill=SAND, anchor="mm", alpha=pa * sm(t, 12.6, 12.9),
                  shadow=0.8, sy=2, sblur=4)
        ap2 = sm(t, 12.85, 13.15) * pa
        if ap2 > 0.004:
            ico(fr, "tw_1f35c", px, py - 110, 104, alpha=ap2)
            draw_text(fr, "NOODLES", px, py - 26, "cond", 40, 900, fill=WHITE, anchor="mm", alpha=ap2, shadow=0.8, sy=3,
                      sblur=6)
            u = (t - 12.9) % 1.6 / 1.6
            rr = 118 + 44 * u
            ring(fr, px, py + 116, rr, TEAL, 4.0, alpha=ap2 * (1 - u) * 0.9, glow=12, glow_alpha=0.5 * ap2 * (1 - u))
            draw_badge(fr, px, py + 116, "tab_hand-click", 112, bg=TEAL, fg=(6, 24, 28), alpha=ap2, border=6)
            draw_text(fr, "PAY WITH YOUR PALM", px, py + 244, "inter", 24, 800, fill=TEAL, anchor="mm", alpha=ap2,
                      shadow=0.85, sy=2, sblur=5)
    line_in(fr, "PAY FOR NOODLES WITH YOUR PALM", 100, 706, t, 12.92, face="inter", size=36, weight=800, col=CREAM,
            max_w=900)
    return fr


# ================================================================== S03 14.26–19.88  $20.85 trillion economy
def s03_economy(t, lt):
    cam = wck([(14.1, 104.2, 35.4, 4.88, 0.0), (19.95, 104.0, 35.6, 4.94, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.34, l=0.84, lf=0.54, t=0.28, b=0.44, cloud_t=t, border_alpha=0.22)
    gx, gy = cam.project(104.0, 35.4)
    halo(fr, float(gx), float(gy), 380, GOLD, 0.05 + 0.02 * sm(t, 16.4, 18.4))
    kicker(fr, "AND AN ECONOMY WORTH ROUGHLY", 96, 150, t, 14.34, col=GOLD, size=30)
    counter(fr, 92, 318, t, 16.60, 1.9, 20.85, fmt="${:.2f}", v0=0.0, size=212, anchor="lm", col=WHITE,
            suffix=" TRILLION", suffix_col=GOLD, suffix_size=118, kind="boom", gain=0.0, glow=6, glow_color=(90, 60, 10))
    line_in(fr, "NOMINAL GDP · ROUGHLY $20.85 TRILLION", 100, 436, t, 18.50, face="mono", size=22, weight=500,
            col=SAND, alpha=0.85)
    # illustrative: stack of 100-unit tiles = 20.85T visual (one row of 21 blocks)
    a_b = sm(t, 16.7, 17.0)
    if a_b > 0.004:
        draw_text(fr, "ECONOMY SIZE · ILLUSTRATIVE", 100, 520, "inter", 21, 800, fill=SAND, anchor="lm", alpha=a_b * 0.9,
                  shadow=0.85, sy=2, sblur=4)
        n = sm(t, 16.72, 18.45)
        for i in range(21):
            on = clamp(n * 21.0 - i)
            if on <= 0.004:
                continue
            x0 = 100 + i * 40
            rect(fr, x0, 556, x0 + 30, 640, GOLD, alpha=0.92 * on)
        rect(fr, 100 + 20 * 40, 556, 100 + 20 * 40 + 30 * 0.85, 640, (255, 236, 190), alpha=0.92 * clamp(n * 21.0 - 20))
    return fr


# ================================================================== S04 19.88–28.54  oldest continuous civilizations, 4,000+ years
def s04_old(t, lt):
    cam = ck("chn7", [(19.7, 103.8, 35.6, 5.00, 0.0), (26.0, 104.6, 35.4, 5.16, 0.0), (28.6, 105.2, 35.2, 5.24, 0.0)],
             t, cx=1160, cy=530)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.26, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.5, cloud_t=t,
                 cloud_amt=0.11, cloud_zoom=2.0, cloud_lon=105.0, cloud_lat=35.0, border_alpha=0.2)
    kicker(fr, "YET IT IS HOME TO ONE OF THE WORLD'S", 96, 150, t, 19.96, col=SAND, size=28)
    head(fr, "OLDEST CONTINUOUS", 96, 266, t, 23.18, size=148, col=WHITE, max_w=980)
    head(fr, "CIVILIZATIONS", 96, 426, t, 24.30, size=170, col=GOLD, max_w=980, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "STRETCHING BACK MORE THAN", 100, 562, t, 26.02, face="inter", size=38, weight=800, col=CREAM)
    counter(fr, 92, 700, t, 26.66, 1.3, 4000, fmt="{:,.0f}", v0=0.0, size=186, anchor="lm", col=GOLD,
            suffix="+ YEARS", suffix_col=(255, 236, 190), suffix_size=110, kind="boom", gain=-1.0)
    # anchored marker: cradle of Chinese civilisation (Yellow River valley, Henan)
    apop(fr, cam, 113.6, 34.7, t, 25.6, 28.48, kind="chip", icon="tab_history", text="YELLOW RIVER VALLEY",
         col=GOLD, dx=150, dy=-90, size=25, gain=-4.0, bg=(24, 16, 6))
    return fr


# ================================================================== S05 28.54–35.32  rural mountain villages, ancient dynasties
def s05_rural(t, lt):
    cam = ck("chn7", [(28.5, 108.0, 27.0, 6.20, 0.0), (32.0, 109.0, 27.6, 6.42, 0.0), (35.4, 109.6, 28.0, 6.30, 0.0)],
             t, cx=1180, cy=540)
    fr = mapshot("chn7", cam, GREEN_MAP, dark=0.22, l=0.84, lf=0.54, t=0.28, b=0.42, clouds=0.9, cloud_t=t * 1.1,
                 cloud_amt=0.18, cloud_zoom=2.8, cloud_lon=110.0, cloud_lat=27.5, border_alpha=0.18)
    kicker(fr, "WHERE", 96, 150, t, 28.62, col=GREEN_ACC, size=30)
    head(fr, "RURAL MOUNTAIN", 96, 262, t, 29.14, size=140, col=WHITE, max_w=940)
    head(fr, "VILLAGES", 96, 410, t, 29.92, size=170, col=GREEN_ACC, max_w=860, glow=6, glow_color=(10, 70, 30))
    line_in(fr, "STILL FOLLOW AGRICULTURAL RHYTHMS", 100, 540, t, 31.84, face="inter", size=38, weight=800, col=CREAM,
            max_w=900)
    line_in(fr, "SHAPED BY", 100, 640, t, 33.2, face="inter", size=32, weight=800, col=SAND)
    head(fr, "ANCIENT DYNASTIES", 96, 722, t, 33.62, size=106, col=GOLD, max_w=900, glow=6, glow_color=(90, 60, 10))
    # anchored pops: Longji rice terraces + Forbidden City (imperial dynasties)
    apop(fr, cam, 110.13, 25.90, t, 29.25, 35.24, kind="chip", icon="tab_plant-2", text="RICE TERRACES · GUILIN",
         col=GREEN_ACC, dx=-150, dy=120, size=25, gain=-4.0, bg=(6, 20, 12))
    apop(fr, cam, 116.40, 39.92, t, 33.66, 35.24, kind="chip", icon="tab_building-arch", text="IMPERIAL PALACES · BEIJING",
         col=GOLD, dx=170, dy=-130, size=24, gain=-4.0, bg=(24, 16, 6))
    return fr


# ================================================================== S06 35.32–39.56  solar & wind
def s06_solar(t, lt):
    cam = ck("bayanobo10", [(35.2, 108.9, 41.9, 7.4, 0.0), (39.6, 109.4, 41.9, 8.1, 0.0)], t, cx=1180, cy=520)
    fr = mapshot("bayanobo10", cam, GREEN_MAP, dark=0.24, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.45, cloud_t=t,
                 cloud_amt=0.08, cloud_zoom=3.4, cloud_lon=109.6, cloud_lat=41.9, border_alpha=0.16)
    fr = cool_grade(fr, 0.12)
    kicker(fr, "IT GENERATES MORE", 96, 150, t, 35.40, col=GREEN_ACC, size=30)
    head(fr, "SOLAR & WIND", 96, 262, t, 36.50, size=150, col=WHITE, max_w=950)
    head(fr, "ELECTRICITY", 96, 410, t, 37.44, size=170, col=(255, 214, 110), max_w=900, glow=8, glow_color=(110, 80, 12))
    line_in(fr, "THAN ALMOST ANYWHERE ELSE ON EARTH", 100, 548, t, 38.10, face="inter", size=36, weight=800, col=CREAM,
            max_w=900)
    # anchored pop + illustrative icon strip (solar + wind)
    apop(fr, cam, 108.9, 42.0, t, 36.62, 39.52, kind="tile", icon="tab_solar-panel", col=GREEN_ACC,
         lines=["GOBI RENEWABLE BELT", "SOLAR FARMS · WIND FARMS"], w=560, h=116, title_size=44, sub_size=22,
         dx=40, dy=230, gain=-2.0, bg=(6, 20, 12))
    for i, (ic, t0) in enumerate((("tab_solar-panel", 36.66), ("tab_wind", 37.48))):
        if t >= t0:
            aa, sc = pop(t, t0, 0.3, 2.1)
            draw_badge(fr, 116 + i * 130, 704, ic, int(92 * sc), bg=(22, 30, 24) if i else GREEN_ACC,
                       fg=GREEN_ACC if i else (6, 30, 16), alpha=aa, border=5)
    return fr


# ================================================================== S07 39.56–45.80  burning 4.8 billion tons of coal
def s07_coal(t, lt):
    cam = ck("chn7", [(39.4, 110.0, 37.0, 5.45, 0.0), (43.0, 110.6, 36.6, 5.58, 0.0), (45.85, 111.2, 36.2, 5.62, 0.0)],
             t, cx=1180, cy=530)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.42, l=0.86, lf=0.54, t=0.28, b=0.44, clouds=0.5, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=2.2, cloud_lon=110.0, cloud_lat=37.0, border_alpha=0.18)
    # warm furnace glow bottom-right (the lights stay on)
    halo(fr, 1440, 720, 420, (255, 150, 60), 0.05 + 0.03 * sm(t, 42.0, 44.4) * (0.9 + 0.1 * math.sin(t * 3.0)), sy=0.7)
    kicker(fr, "WHILE STILL BURNING OVER", 96, 150, t, 39.64, col=(255, 178, 110), size=30)
    counter(fr, 92, 300, t, 41.12, 1.8, 4.8, fmt="{:.1f}", v0=0.0, size=224, anchor="lm", col=(255, 170, 96),
            suffix=" BILLION", suffix_col=(255, 224, 176), suffix_size=110, kind="boom", gain=0.0)
    line_in(fr, "TONS OF COAL A YEAR", 100, 416, t, 42.95, face="cond", size=84, weight=900, col=WHITE, max_w=920)
    line_in(fr, "TO KEEP THE LIGHTS ON", 100, 560, t, 44.10, face="inter", size=40, weight=800, col=(255, 220, 150),
            max_w=880)
    apop(fr, cam, 112.5, 37.8, t, 41.25, 45.74, kind="chip", icon="tab_flame", text="COAL BELT · SHANXI",
         col=(255, 160, 90), dx=150, dy=-120, size=26, gain=-3.0, bg=(28, 12, 6))
    apop(fr, cam, 106.2, 38.5, t, 44.2, 45.74, kind="chip", icon="tab_bolt", text="POWER FOR THE GRID",
         col=(255, 214, 120), dx=-180, dy=140, size=25, gain=-4.0, bg=(28, 18, 6))
    return fr


# ================================================================== S08 45.80–58.26  the central question
def s08_question(t, lt):
    cam = wck([(45.7, 104.0, 35.6, 4.86, 0.0), (52.6, 104.0, 35.6, 4.94, 0.0), (58.4, 100.5, 32.0, 4.74, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.36, l=0.86, lf=0.54, t=0.30, b=0.42, r=0.0, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.13)
    T2 = 52.94
    # ---- part 1: how did a single patch of land get here
    kicker(fr, "SO HOW DID A SINGLE PATCH OF LAND BECOME", 96, 150, t, 45.88, col=SAND, size=28, t1=T2)
    head(fr, "A PLACE OF SUCH", 96, 268, t, 49.02, size=110, col=WHITE, max_w=1000, t1=T2)
    head(fr, "EXTREME SCALE,", 96, 392, t, 49.94, size=142, col=GOLD, max_w=1020, t1=T2, glow=8, glow_color=(110, 70, 10))
    head(fr, "CONTRAST,", 96, 522, t, 50.98, size=142, col=TEAL, max_w=1020, t1=T2, glow=8, glow_color=(10, 70, 80))
    head(fr, "& CONTRADICTION?", 96, 656, t, 51.78, size=112, col=WHITE, max_w=1040, t1=T2)
    if t >= 49.6:
        pulse_pt(fr, cam, 104.0, 35.4, t, col=GOLD, alpha=sm(t, 49.6, 49.9) * (1 - sm(t, 52.6, 52.95)) * 0.95, r0=14,
                 ringmax=120)
    # ---- part 2: what happens to Asia's future if the map shifts?
    kicker(fr, "AND WHAT HAPPENS TO THE", 96, 150, t, 52.98, col=SAND, size=30)
    head(fr, "FUTURE OF ASIA", 96, 268, t, 54.40, size=158, col=WHITE, max_w=1000)
    line_in(fr, "IF THE MAP AROUND IT", 100, 392, t, 55.44, face="inter", size=40, weight=800, col=CREAM)
    head(fr, "SUDDENLY SHIFTS?", 96, 524, t, 55.62, size=132, col=GOLD, max_w=1040, glow=8, glow_color=(110, 70, 10))
    # shifting outline: dashed gold alternative contour drawn around the neighbours
    p_s = sm(t, 55.9, 57.6)
    ev(55.9, "riser", -7.0)
    ev(57.6, "tick", -5.0)
    if p_s > 0.004:
        _SHIFT = [(92.0, 21.0), (95.5, 25.5), (96.0, 31.0), (89.0, 35.5), (80.0, 40.0), (82.0, 47.0), (92.0, 51.0),
                  (108.0, 51.5), (120.0, 50.0), (128.0, 46.0), (132.0, 40.0), (131.0, 32.0), (126.0, 26.0),
                  (118.0, 21.0), (106.0, 19.5), (98.0, 19.5), (92.0, 21.0)]
        poly_ll(fr, cam, _SHIFT, col=(255, 200, 110), w=5.0, p=p_s, closed=True, alpha=0.9, glow=16, dash=20, gap=12,
                phase=-t * 40.0, core=(255, 244, 210))
        ill_tag(fr, "SHIFTING BOUNDARIES · ILLUSTRATIVE / HYPOTHETICAL", 1880, 92, t, 56.1, col=(255, 214, 150), size=17,
                alpha=0.7, anchor="rm")
    return fr


# ================================================================== S09 58.26–62.78  first, the sheer physical size
def s09_first(t, lt):
    cam = wck([(58.2, 104.0, 35.5, 4.88, 0.0), (62.85, 104.0, 35.5, 4.86, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.14, l=0.82, lf=0.52, t=0.28, b=0.44, cloud_t=t, border_alpha=0.24)
    kicker(fr, "FIRST, LET'S UNDERSTAND THE SHEER", 96, 150, t, 58.34, col=GOLD, size=30)
    head(fr, "PHYSICAL SIZE", 96, 290, t, 60.42, size=200, col=WHITE, max_w=1300)
    head(fr, "OF THIS PLACE", 96, 470, t, 61.52, size=140, col=GOLD, max_w=1200, glow=8, glow_color=(110, 70, 10))
    return fr


# ================================================================== S10 62.78–74.14  nine point six million km², 3rd/4th largest
def s10_size(t, lt):
    cam = wck([(62.7, 104.0, 35.5, 4.86, 0.0), (74.2, 104.0, 35.5, 4.94, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.22, l=0.84, lf=0.54, t=0.28, b=0.44, cloud_t=t, border_alpha=0.24)
    kicker(fr, "COVERING ROUGHLY", 96, 150, t, 62.86, col=GOLD, size=30)
    counter(fr, 92, 286, t, 63.74, 1.7, 9.6, fmt="{:.1f}", v0=0.0, size=200, anchor="lm", col=WHITE,
            suffix=" MILLION km²", suffix_col=SAND, suffix_size=76, kind="boom", gain=0.0)
    T_P = 69.8
    head(fr, "THIRD OR FOURTH", 96, 446, t, 67.06, size=140, col=GOLD, max_w=920, t1=T_P, glow=8, glow_color=(110, 70, 10))
    head(fr, "LARGEST ON EARTH", 96, 586, t, 67.94, size=108, col=WHITE, max_w=920, t1=T_P)
    # comparison panel: China vs USA silhouettes (illustrative, same scale)
    a_p, psc = panel(fr, 1450, 590, 720, 470, t, T_P, accent=GOLD, fill_alpha=0.88, fill=(10, 14, 24), gain=-2.0)
    if a_p > 0.004:
        for i, (nm, cx_, col, t0) in enumerate((("China", 1250, GOLD, T_P + 0.15), ("United States of America", 1650, SKY, 72.05))):
            if t < t0:
                continue
            aa, sc = pop(t, t0, 0.34, 2.0)
            if i:
                ev(t0, "pop", -4.0)
            silhouette(fr, cx_, 440, 300 * sc, nm, col=col, fill_a=0.20 * aa, hatch_a=0.22 * aa if i == 0 else 0.10 * aa,
                       outline_a=0.95 * aa, lw=4.5, alpha=1.0, glow=12.0)
        draw_text(fr, "CHINA", 1250, 546, "cond", 44, 900, fill=GOLD, anchor="mm", alpha=a_p, shadow=0.8, sy=3, sblur=6)
        draw_text(fr, "UNITED STATES", 1650, 546, "cond", 44, 900, fill=SKY, anchor="mm", alpha=a_p, shadow=0.8, sy=3, sblur=6)
        line_in(fr, "≈ SAME LANDMASS AS EUROPE OR THE U.S.", 1450, 628, t, T_P + 0.9, face="inter", size=25, weight=800,
                col=WHITE, anchor="mm", alpha=a_p)
        ill_tag(fr, "LAND AREA COMPARISON · ILLUSTRATIVE", 1450, 664, t, T_P + 1.0, col=SAND, size=18, alpha=0.72 * a_p)
    return fr


# ================================================================== S11 74.14–78.54  more than 1.4 billion people
def s11_pop(t, lt):
    cam = wck([(74.0, 104.0, 35.5, 4.92, 0.0), (78.6, 104.0, 35.5, 4.90, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.30, l=0.84, lf=0.54, t=0.28, b=0.44, cloud_t=t, border_alpha=0.24)
    kicker(fr, "INSIDE THOSE BORDERS LIVE MORE THAN", 96, 150, t, 74.22, col=GOLD, size=30)
    counter(fr, 92, 300, t, 76.22, 1.5, 1.4, fmt="{:.1f}", v0=1.0, size=228, anchor="lm", col=WHITE,
            suffix=" BILLION", suffix_col=GOLD, suffix_size=126, kind="boom", gain=0.0)
    line_in(fr, "PEOPLE · AND THEY ARE NOT SPREAD EVENLY", 100, 432, t, 77.9, face="inter", size=32, weight=800,
            col=CREAM, max_w=900)
    return fr


# ================================================================== S12 78.54–88.72  the Heihe–Tengchong Line, >90% east
_HEIHE = (127.53, 50.24)
_TENGCHONG = (98.49, 25.02)


def _east_of_line(lo, la):
    """True if (lo,la) is on the eastern (right) side of the Heihe->Tengchong line."""
    x1, y1 = _HEIHE
    x2, y2 = _TENGCHONG
    return ((x2 - x1) * (la - y1) - (y2 - y1) * (lo - x1)) < 0


def s12_line(t, lt):
    cam = ck("chn7", [(78.4, 104.0, 35.4, 5.06, 0.0), (88.8, 104.2, 35.6, 5.14, 0.0)], t, cx=1120, cy=540)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.26, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.4, cloud_t=t,
                 cloud_amt=0.09, cloud_zoom=2.0, cloud_lon=104.0, cloud_lat=35.5, border_alpha=0.2)
    # population dot grid (illustrative): dots east of the line lit gold, west dim
    a_d = sm(t, 79.6, 80.2)
    if a_d > 0.004:
        for iy in range(15):
            la = 21.5 + iy * 2.05
            for ix in range(23):
                lo = 78.5 + ix * 2.35
                if not (73.6 < lo < 134.7):
                    continue
                px, py = cam.project(lo, la)
                px, py = float(px), float(py)
                if px < 420 or px > 1890 or py < 90 or py > 890:
                    continue
                east = _east_of_line(lo, la)
                tw = 0.6 + 0.4 * math.sin(t * 2.2 + ix * 0.7 + iy * 0.5) ** 2
                if east:
                    fill_circle(fr, px, py, 5.2, (255, 206, 110), alpha=a_d * 0.78 * tw, glow=6, glow_alpha=0.30 * a_d)
                else:
                    fill_circle(fr, px, py, 4.0, (140, 170, 210), alpha=a_d * 0.34)
        ill_tag(fr, "POPULATION DISTRIBUTION · ILLUSTRATIVE DOT MAP", 1880, 92, t, 80.1, col=SAND, size=17, alpha=0.66,
                anchor="rm")
    # the imaginary diagonal line
    p_l = sm(t, 84.7, 86.2)
    ev(84.7, "riser", -7.0)
    ev(86.2, "tick", -4.5)
    if p_l > 0.004:
        ax, ay = cam.project(*_HEIHE)
        bx, by = cam.project(*_TENGCHONG)
        glow_stroke(fr, [(float(ax), float(ay)), (float(bx), float(by))], (255, 236, 180), 7.0, 0.96, 18, 0.6,
                    progress=p_l, dash=24, gap=12, phase=-t * 26.0, core_color=(255, 255, 240))
        if p_l > 0.03:
            fill_circle(fr, float(ax), float(ay), 9, GOLD, alpha=0.96, glow=14, glow_alpha=0.6)
            fill_circle(fr, float(ax), float(ay), 4, WHITE, alpha=0.95)
        if p_l > 0.97:
            fill_circle(fr, float(bx), float(by), 9, GOLD, alpha=0.96, glow=14, glow_alpha=0.6)
            fill_circle(fr, float(bx), float(by), 4, WHITE, alpha=0.95)
    apop(fr, cam, 127.53, 50.24, t, 86.0, 88.66, kind="chip", text="HEIHE", col=ICE_C, dx=120, dy=-46, size=25,
         gain=-4.0, bg=(6, 16, 30), stem=True)
    apop(fr, cam, 98.49, 25.02, t, 86.3, 88.66, kind="chip", text="TENGCHONG", col=ICE_C, dx=-170, dy=60, size=25,
         gain=-4.0, bg=(6, 16, 30), stem=True)
    if t >= 85.4:
        pulse_pt(fr, cam, 112.0, 38.0, t, col=GOLD, alpha=sm(t, 85.4, 85.7) * 0.85, r0=12, ringmax=90)
    # text column
    kicker(fr, "THOUGH AS POPULATION-DENSITY MAPS SHOW", 96, 150, t, 78.62, col=SAND, size=27)
    kicker(fr, "OVER", 96, 240, t, 81.86, col=GOLD, size=32)
    counter(fr, 92, 362, t, 81.92, 1.2, 90, fmt="{:.0f}", v0=0.0, size=196, anchor="lm", col=(255, 196, 96),
            prefix=">", suffix="%", suffix_col=GOLD, suffix_size=150, kind="boom", gain=0.0)
    line_in(fr, "LIVE ON THE EASTERN SIDE OF AN", 100, 486, t, 83.44, face="inter", size=34, weight=800, col=CREAM,
            max_w=920)
    line_in(fr, "IMAGINARY DIAGONAL LINE", 100, 568, t, 84.66, face="cond", size=72, weight=900, col=WHITE, max_w=930)
    head(fr, "HEIHE–TENGCHONG LINE", 96, 692, t, 87.04, size=92, col=GOLD, max_w=980, glow=6, glow_color=(90, 60, 10))
    return fr


# ================================================================== S13 88.72–91.52  why? because of geography
def s13_why(t, lt):
    cam = ck("chn7", [(88.6, 104.0, 35.5, 5.10, 0.0), (91.6, 104.0, 35.5, 5.06, 0.0)], t, cx=1180, cy=540)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.42, l=0.84, lf=0.52, t=0.28, b=0.44, clouds=0.55, cloud_t=t,
                 cloud_amt=0.13, cloud_zoom=2.2, cloud_lon=104.0, cloud_lat=35.5, border_alpha=0.18)
    head(fr, "WHY?", 92, 290, t, 88.74, size=230, col=WHITE, max_w=800, glow=8, glow_color=(60, 40, 10))
    head(fr, "BECAUSE OF", 96, 468, t, 89.68, size=110, col=SAND, max_w=900)
    head(fr, "GEOGRAPHY.", 92, 606, t, 90.06, size=196, col=GOLD, max_w=1020, glow=8, glow_color=(110, 70, 10))
    return fr


# ================================================================== S14 91.52–102.32  the western fortress: plateau, Himalayas, deserts
_HIM = [(73.8, 35.6), (75.6, 34.6), (77.4, 33.4), (79.4, 31.8), (81.4, 30.5), (83.6, 29.4), (85.8, 28.6),
        (87.6, 28.1), (89.6, 27.9), (91.8, 28.2), (94.0, 28.5), (95.8, 28.4)]
_TIBET = [(78.5, 35.6), (81.0, 36.4), (85.0, 36.6), (89.0, 36.2), (93.0, 35.6), (97.0, 35.0), (99.5, 32.5),
          (99.0, 29.5), (95.0, 29.0), (91.0, 28.4), (87.0, 28.6), (83.0, 29.6), (80.0, 31.0), (78.0, 33.0),
          (78.5, 35.6)]


def s14_fortress(t, lt):
    cam = ck("chn7", [(91.4, 89.0, 35.8, 5.18, 0.0), (97.0, 89.5, 35.8, 5.28, 0.0), (102.4, 90.0, 35.8, 5.30, 0.0)],
             t, cx=1230, cy=548)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.20, l=0.86, lf=0.56, t=0.28, b=0.40, clouds=0.5, cloud_t=t,
                 cloud_amt=0.12, cloud_zoom=2.2, cloud_lon=90.0, cloud_lat=36.0, border_alpha=0.18)
    # Tibetan Plateau highlight polygon
    p_tp = sm(t, 94.5, 95.8)
    ev(94.5, "riser", -8.0)
    ev(95.8, "tick", -5.0)
    if p_tp > 0.004:
        pts = dense_path(_TIBET, 0.2)
        xs, ys = cam.project(pts[:, 0], pts[:, 1])
        xy = np.stack([xs, ys], 1).astype(np.float32)
        fill_poly(fr, xy, (120, 170, 255), alpha=0.13 * p_tp, hatch_color=(170, 210, 255), hatch_alpha=0.16 * p_tp,
                  hatch_spacing=30, hatch_width=4)
        glow_stroke(fr, xy, (170, 214, 255), 5.0, 0.9 * p_tp, 14, 0.5, closed=True, core_color=(236, 246, 255))
    # Himalayas chain
    p_h = sm(t, 98.2, 99.3)
    ev(98.2, "riser", -7.5)
    ev(99.3, "tick", -5.0)
    if p_h > 0.004:
        poly_ll(fr, cam, _HIM, col=(226, 242, 255), w=8.0, p=p_h, alpha=0.96, glow=20, core=(255, 255, 255))
    # deserts: Gobi + Taklamakan (warm hatch overlays via hl-like polygons)
    for nm, t0, poly in (("GOBI DESERT", 100.34, [(92.0, 42.0), (98.0, 43.2), (104.0, 44.0), (110.0, 43.2), (113.0, 41.6),
                                                   (108.0, 40.4), (102.0, 40.6), (97.0, 40.4), (93.0, 40.8), (92.0, 42.0)]),
                         ("TAKLAMAKAN DESERT", 100.86, [(78.0, 40.6), (82.0, 41.2), (87.0, 40.6), (87.5, 38.6), (84.0, 37.4),
                                                         (80.0, 37.6), (77.6, 39.0), (78.0, 40.6)])):
        pp = sm(t, t0, t0 + 0.9)
        ev(t0, "pop", -4.5)
        if pp > 0.004:
            pts = dense_path(poly, 0.2)
            xs, ys = cam.project(pts[:, 0], pts[:, 1])
            xy = np.stack([xs, ys], 1).astype(np.float32)
            fill_poly(fr, xy, (255, 170, 90), alpha=0.15 * pp, hatch_color=(255, 196, 110), hatch_alpha=0.24 * pp,
                      hatch_spacing=24, hatch_width=4)
            glow_stroke(fr, xy, (255, 190, 110), 4.0, 0.85 * pp, 12, 0.45, closed=True, core_color=(255, 236, 200))
    # anchored pops
    apop(fr, cam, 88.0, 32.6, t, 94.74, 102.26, kind="tile", icon="tab_mountain", col=(150, 198, 255),
         lines=["TIBETAN PLATEAU", "ROOF OF THE WORLD"], w=600, h=116, title_size=46, sub_size=23, dx=60, dy=-170,
         gain=-2.0, bg=(6, 14, 30), sub_col=(190, 224, 255))
    apop(fr, cam, 86.9, 28.0, t, 98.3, 102.26, kind="chip", text="HIMALAYAS", col=(226, 242, 255), dx=-20, dy=130,
         size=27, gain=-3.0, bg=(6, 14, 30), stem=True)
    apop(fr, cam, 104.5, 42.6, t, 100.34, 102.26, kind="chip", text="GOBI DESERT", col=(255, 190, 110), dx=120, dy=-70,
         size=25, gain=-4.0, bg=(26, 14, 6))
    apop(fr, cam, 83.0, 39.4, t, 100.86, 102.26, kind="chip", text="TAKLAMAKAN", col=(255, 190, 110), dx=-40, dy=90,
         size=25, gain=-4.0, bg=(26, 14, 6))
    # text column
    kicker(fr, "CHINA'S WESTERN HALF IS A", 96, 150, t, 91.62, col=SAND, size=30)
    head(fr, "FORTRESS OF", 96, 266, t, 92.94, size=146, col=WHITE, max_w=920)
    head(fr, "EXTREMES", 96, 426, t, 93.62, size=190, col=GOLD, max_w=920, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "HIGH PLATEAUS · TOWERING RANGES · ARID DESERTS", 100, 566, t, 97.3, face="inter", size=27, weight=800,
            col=CREAM, max_w=900)
    line_in(fr, "A NATURAL WALL ON THE ROOF OF THE WORLD", 100, 676, t, 99.4, face="inter", size=28, weight=800,
            col=(255, 214, 150), max_w=900)
    return fr


# ================================================================== S15 102.32–113.40  two river systems: Yellow River & Yangtze, fertile plains
_YELLOW = [(96.0, 35.0), (99.5, 35.2), (102.5, 36.1), (104.6, 37.4), (106.6, 38.8), (109.0, 40.5), (111.2, 40.3),
           (110.7, 37.4), (110.5, 35.0), (112.6, 34.8), (114.6, 35.0), (116.6, 35.9), (118.6, 37.6), (119.2, 37.8)]
_YANGTZE = [(91.0, 33.4), (96.5, 32.0), (99.0, 28.6), (101.0, 26.8), (104.0, 28.5), (106.5, 29.6), (109.5, 30.5),
            (112.0, 30.3), (114.3, 30.6), (116.5, 30.0), (117.8, 30.9), (118.8, 32.0), (120.5, 32.0), (121.8, 31.7)]


def s15_rivers(t, lt):
    cam = ck("chn7", [(102.2, 111.5, 34.2, 6.12, 0.0), (108.5, 112.0, 33.6, 6.30, 0.0), (113.5, 112.5, 33.0, 6.38, 0.0)],
             t, cx=1080, cy=548)
    fr = mapshot("chn7", cam, GREEN_MAP, dark=0.18, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.55, cloud_t=t,
                 cloud_amt=0.11, cloud_zoom=2.4, cloud_lon=112.0, cloud_lat=33.0, border_alpha=0.18)
    # Yellow River
    p_y = sm(t, 107.62, 108.9)
    ev(107.62, "riser", -7.5)
    ev(108.9, "tick", -5.0)
    if p_y > 0.004:
        poly_ll(fr, cam, _YELLOW, col=(255, 206, 110), w=9.0, p=p_y, alpha=0.96, glow=18, core=(255, 248, 220))
    # Yangtze
    p_z = sm(t, 108.56, 109.9)
    ev(108.56, "riser", -7.5)
    ev(109.9, "tick", -5.0)
    if p_z > 0.004:
        poly_ll(fr, cam, _YANGTZE, col=(120, 214, 255), w=9.0, p=p_z, alpha=0.96, glow=18, core=(230, 248, 255))
    # fertile plains hatch (east China plain)
    p_f = sm(t, 109.84, 110.9)
    ev(109.84, "pop", -4.0)
    if p_f > 0.004:
        _PL = [(112.0, 36.5), (116.0, 38.0), (119.5, 37.0), (121.5, 33.5), (121.0, 30.8), (117.5, 29.8), (113.5, 30.6),
               (111.0, 33.0), (112.0, 36.5)]
        pts = dense_path(_PL, 0.2)
        xs, ys = cam.project(pts[:, 0], pts[:, 1])
        xy = np.stack([xs, ys], 1).astype(np.float32)
        fill_poly(fr, xy, (140, 240, 170), alpha=0.14 * p_f, hatch_color=(160, 250, 180), hatch_alpha=0.20 * p_f,
                  hatch_spacing=28, hatch_width=4)
    apop(fr, cam, 110.6, 37.6, t, 108.0, 113.34, kind="chip", text="YELLOW RIVER", col=(255, 206, 110), dx=300, dy=-30,
         size=26, gain=-3.0, bg=(26, 16, 6), stem=True)
    apop(fr, cam, 112.5, 30.4, t, 108.86, 113.34, kind="chip", text="YANGTZE", col=(120, 214, 255), dx=150, dy=90,
         size=26, gain=-3.0, bg=(6, 16, 30), stem=True)
    apop(fr, cam, 116.2, 34.6, t, 109.92, 113.34, kind="tile", icon="tab_leaf", col=GREEN_ACC,
         lines=["FERTILE PLAINS", "FED EMPIRES FOR MILLENNIA"], w=520, h=112, title_size=44, sub_size=22, dx=60,
         dy=150, gain=-2.0, bg=(6, 20, 12))
    kicker(fr, "MEANWHILE, ITS EASTERN HALF IS WATERED BY", 96, 150, t, 102.42, col=SAND, size=28)
    head(fr, "TWO MASSIVE", 96, 266, t, 105.30, size=146, col=WHITE, max_w=780)
    head(fr, "RIVER SYSTEMS", 96, 420, t, 105.94, size=160, col=GREEN_ACC, max_w=920, glow=6, glow_color=(10, 70, 30))
    line_in(fr, "YELLOW RIVER & YANGTZE", 100, 566, t, 107.2, face="cond", size=74, weight=900, col=GOLD, max_w=900)
    line_in(fr, "CREATING FERTILE PLAINS THAT HAVE", 100, 668, t, 110.9, face="inter", size=32, weight=800, col=CREAM,
            max_w=900)
    return fr


# ================================================================== S16 113.40–117.40  giant footprint -> wild climate extremes
def s16_climate(t, lt):
    cam = wck([(113.3, 104.0, 35.5, 4.90, 0.0), (117.5, 104.0, 35.4, 4.86, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.26, l=0.84, lf=0.54, t=0.28, b=0.44, cloud_t=t, border_alpha=0.24,
              cloud_amt=0.14)
    kicker(fr, "THIS GIANT FOOTPRINT PRODUCES", 96, 150, t, 113.50, col=SAND, size=30)
    head(fr, "WILD CLIMATE", 96, 276, t, 115.24, size=170, col=WHITE, max_w=1000)
    head(fr, "EXTREMES", 96, 448, t, 115.96, size=204, col=(255, 190, 110), max_w=1000, glow=8, glow_color=(110, 50, 10))
    apop(fr, cam, 122.5, 52.9, t, 115.7, 117.34, kind="chip", icon="tab_snowflake", text="MOHE · −40 °C", col=ICE_C,
         dx=70, dy=120, size=28, gain=-3.0, bg=(6, 16, 30))
    apop(fr, cam, 89.2, 42.9, t, 116.3, 117.34, kind="chip", icon="tab_sun-high", text="TURPAN · +40 °C", col=HOT,
         dx=540, dy=30, size=28, gain=-3.0, bg=(28, 12, 6))
    return fr


# ================================================================== S17 117.40–126.02  Mohe: −40 °C, boiling water freezes mid-air
def s17_mohe(t, lt):
    cam = ck("mohe9", [(117.3, 122.2, 52.6, 7.5, 0.0), (121.5, 122.7, 52.9, 8.25, 0.0), (126.1, 123.0, 53.0, 8.05, 0.0)],
             t, cx=1120, cy=528)
    fr = mapshot("mohe9", cam, ICE_MAP, dark=0.14, l=0.84, lf=0.54, t=0.28, b=0.42, clouds=0.55, cloud_t=t,
                 cloud_amt=0.16, cloud_tint=(236, 244, 255), cloud_zoom=3.4, cloud_lon=123.0, cloud_lat=53.0,
                 border_alpha=0.16)
    fr = cool_grade(fr, 0.34)
    snow(fr, t, n=110, alpha=0.5, seed=17)
    kicker(fr, "IN THE FAR NORTHEASTERN CITY OF", 96, 146, t, 117.52, col=ICE_C, size=29)
    head(fr, "MOHE", 92, 256, t, 118.06, size=212, col=(226, 242, 255), glow=8, glow_color=(20, 50, 100))
    line_in(fr, "WINTERS PLUNGE PAST", 100, 392, t, 120.4, face="inter", size=38, weight=800, col=WHITE, max_w=880)
    counter(fr, 92, 532, t, 121.02, 1.4, -40, fmt="{:.0f}", v0=0.0, size=212, anchor="lm", col=(150, 206, 255),
            suffix=" °C", suffix_col=(226, 242, 255), suffix_size=112, kind="boom", gain=-1.0)
    line_in(fr, "FREEZING BOILING WATER INTO SNOW", 100, 656, t, 123.16, face="inter", size=36, weight=800, col=CREAM,
            max_w=900)
    line_in(fr, "IN MID-AIR", 100, 712, t, 125.44, face="cond", size=66, weight=900, col=(190, 230, 255), max_w=700)
    # illustrative sequence: boiling water -> mid-air -> snow
    pa, psc = panel(fr, 1500, 470, 640, 300, t, 123.3, accent=ICE_C, fill=(6, 14, 28), fill_alpha=0.88, gain=-3.0)
    if pa > 0.004:
        ill_tag(fr, "BOILING WATER → SNOW · MID-AIR (ILLUSTRATIVE)", 1500, 348, t, 123.5, col=ICE_C, size=18, alpha=0.8 * pa)
        for i, (ic, t0, lab) in enumerate((("tab_cup", 123.38, "BOILING"), ("tw_2744", 124.05, "MID-AIR"), ("tab_snowflake", 124.72, "SNOW"))):
            if t < t0:
                continue
            aa, sc = pop(t, t0, 0.3, 2.1)
            cx_ = 1320 + i * 180
            draw_badge(fr, cx_, 458, ic, int(88 * sc), bg=(30, 60, 100), fg=(226, 242, 255), alpha=min(1.0, aa * pa * 1.2), border=5)
            draw_text(fr, lab, cx_, 540, "inter", 22, 800, fill=ICE_C, anchor="mm", alpha=aa * pa, shadow=0.85, sy=2, sblur=4)
            if i:
                for k in range(3):
                    chevron(fr, cx_ - 152 + k * 18, 458, 12, ICE_C, alpha=aa * pa * (0.4 + 0.3 * k), ang=0)
    # anchored marker on Mohe
    if t >= 118.3:
        pulse_pt(fr, cam, 122.54, 52.97, t, col=ICE_C, alpha=sm(t, 118.3, 118.6) * 0.9, r0=11, ringmax=70)
    return fr


# ================================================================== S18 126.02–135.02  summer: Xinjiang basins + eastern China past +40 °C
def s18_heat(t, lt):
    cam = ck("taklamakan9", [(126.0, 83.2, 39.4, 6.6, 0.0), (130.2, 84.2, 39.6, 7.3, 0.0), (135.1, 85.2, 39.6, 7.05, 0.0)],
             t, cx=1140, cy=520)
    fr = mapshot("taklamakan9", cam, HOT_MAP, dark=0.30, l=0.86, lf=0.56, t=0.28, b=0.42, clouds=0.4, cloud_t=t,
                 cloud_amt=0.08, cloud_tint=(255, 232, 200), cloud_zoom=3.4, cloud_lon=84.0, cloud_lat=39.5,
                 border_alpha=0.16)
    fr = hot_grade(fr, 0.36)
    halo(fr, 1420, 600, 420, (255, 130, 50), 0.04 + 0.015 * math.sin(t * 2.2), sy=0.78)
    apop(fr, cam, 83.6, 39.2, t, 128.74, 134.96, kind="chip", icon="tab_temperature-plus", text="XINJIANG DESERT BASINS",
         col=HOT, dx=120, dy=-130, size=26, gain=-3.0, bg=(28, 10, 4))
    apop(fr, cam, 87.6, 41.6, t, 131.1, 134.96, kind="chip", icon="tab_sun-high", text="EASTERN CHINA · HOT SUMMERS",
         col=(255, 178, 100), dx=-40, dy=150, size=25, gain=-4.0, bg=(28, 12, 6))
    kicker(fr, "YET IN THE SUMMER", 96, 146, t, 126.12, col=(255, 196, 130), size=29)
    line_in(fr, "DESERT BASINS OF XINJIANG & EASTERN CHINA", 100, 246, t, 128.62, face="inter", size=31, weight=800,
            col=CREAM, max_w=900)
    line_in(fr, "CAN CLIMB PAST", 100, 334, t, 131.7, face="inter", size=38, weight=800, col=WHITE)
    counter(fr, 92, 486, t, 132.0, 1.5, 40, fmt="{:.0f}", v0=20.0, size=228, anchor="lm", col=(255, 176, 100),
            prefix="+", suffix=" °C", suffix_col=(255, 224, 176), suffix_size=126, kind="boom", gain=0.0)
    line_in(fr, "SUMMER HIGHS · ILLUSTRATIVE RANGE", 100, 604, t, 133.4, face="mono", size=19, weight=500,
            col=(255, 206, 160), alpha=0.72)
    return fr


# ================================================================== S19 135.02–142.20  July +2 °C above historical baselines
def s19_july(t, lt):
    cam = ck("chn7", [(134.9, 104.5, 35.8, 5.14, 0.0), (142.3, 105.0, 35.6, 5.20, 0.0)], t, cx=980, cy=548)
    fr = mapshot("chn7", cam, HOT_MAP, dark=0.34, l=0.84, lf=0.54, t=0.28, b=0.44, clouds=0.5, cloud_t=t,
                 cloud_amt=0.10, cloud_tint=(255, 232, 200), cloud_zoom=2.2, cloud_lon=104.0, cloud_lat=35.0,
                 border_alpha=0.16)
    fr = hot_grade(fr, 0.26)
    kicker(fr, "WITH RECENT CLIMATE DATA SHOWING", 96, 150, t, 135.10, col=(255, 196, 130), size=29)
    line_in(fr, "JULY TEMPERATURES SITTING", 100, 262, t, 136.78, face="cond", size=74, weight=900, col=WHITE, max_w=920)
    head(fr, "A FULL", 96, 392, t, 137.84, size=96, col=SAND, max_w=600)
    counter(fr, 92, 552, t, 138.46, 1.4, 2, fmt="{:.0f}", v0=0.0, size=236, anchor="lm", col=(255, 150, 84),
            prefix="+", suffix=" °C", suffix_col=(255, 224, 176), suffix_size=130, kind="boom", gain=0.0)
    line_in(fr, "ABOVE HISTORICAL BASELINES", 100, 676, t, 140.06, face="inter", size=38, weight=800, col=CREAM, max_w=900)
    # side panel: illustrative bars (baseline vs recent July)
    pa, psc = panel(fr, 1470, 450, 760, 470, t, 136.5, accent=(255, 170, 100), fill=(22, 12, 8), fill_alpha=0.88, gain=-3.0)
    if pa > 0.004:
        ill_tag(fr, "JULY TEMPERATURE · ILLUSTRATIVE COMPARISON", 1470, 268, t, 136.7, col=(255, 214, 176), size=19, alpha=0.8 * pa)
        line_in(fr, "HISTORICAL JULY BASELINE", 1140, 366, t, 136.9, face="inter", size=27, weight=800, col=WHITE, alpha=pa)
        bar(fr, 1140, 1780, 420, sm(t, 136.95, 137.6) * 0.46, (170, 190, 220), 40, alpha=pa, track_alpha=0.14)
        line_in(fr, "RECENT JULY", 1140, 528, t, 138.5, face="inter", size=27, weight=800, col=(255, 190, 130), alpha=pa)
        bar(fr, 1140, 1780, 584, sm(t, 138.55, 139.4) * 0.96, (255, 150, 84), 40, alpha=pa, track_alpha=0.14)
        if t >= 139.5:
            aa, sc = pop(t, 139.5, 0.28, 2.1)
            draw_text(fr, "+2 °C", 1800, 502, "cond", int(70 * sc), 900, fill=(255, 186, 110), anchor="lm",
                      alpha=min(1.0, aa * pa * 1.2), shadow=0.75, sy=4, sblur=9)
            ev(139.5, "pop", -3.0)
        line_in(fr, "BASELINE ≈ 100% · RECENT ≈ +2 °C (NOT TO SCALE)", 1470, 664, t, 140.2, face="mono", size=17,
                weight=500, col=(255, 214, 176), anchor="mm", alpha=0.72 * pa)
    return fr


# ================================================================== S20 142.20–151.28  tropical Hainan: palms, breezes, monsoon rains
def s20_hainan(t, lt):
    cam = ck("hainan9", [(142.1, 109.5, 19.2, 7.35, 0.0), (146.4, 109.8, 19.0, 7.80, 0.0), (151.3, 110.1, 18.9, 7.95, 0.0)],
             t, cx=1150, cy=536)
    fr = mapshot("hainan9", cam, GREEN_MAP, dark=0.16, l=0.84, lf=0.54, t=0.28, b=0.42, clouds=0.85, cloud_t=t * 1.2,
                 cloud_amt=0.18, cloud_zoom=3.2, cloud_lon=110.0, cloud_lat=19.2, border_alpha=0.16)
    halo(fr, 1420, 640, 420, (255, 214, 130), 0.035 + 0.012 * math.sin(t * 1.8), sy=0.8)
    kicker(fr, "TRAVEL DOWN TO THE TROPICAL ISLAND OF", 96, 148, t, 142.30, col=(170, 244, 200), size=28)
    head(fr, "HAINAN", 92, 262, t, 143.50, size=214, col=(160, 244, 190), glow=8, glow_color=(10, 70, 40))
    line_in(fr, "IN THE FAR SOUTH", 100, 392, t, 144.9, face="inter", size=34, weight=800, col=CREAM)
    rows = [("tab_leaf", "PALM TREES", 146.32, (140, 240, 170)), ("tab_wind", "WARM OCEAN BREEZES", 147.36, (130, 214, 255)),
            ("tab_cloud-rain", "HUMID MONSOON RAINS", 148.96, (150, 200, 255))]
    for i, (ic, lab, t0, col) in enumerate(rows):
        ev(t0, "pop", -3.0)
        if t < t0:
            continue
        aa, sc = pop(t, t0, 0.3, 2.0)
        y = 508 + i * 112
        off = (1.0 - ease_out(ramp(t, t0, t0 + 0.26), 3.0)) * 34
        draw_badge(fr, 136 + off, y, ic, int(82 * sc), bg=col, fg=(6, 24, 18), alpha=min(1.0, aa * 1.15), border=5)
        draw_text(fr, lab, 202 + off, y, "cond", 72, 900, fill=WHITE, anchor="lm", alpha=aa, shadow=0.72, sy=5, sblur=12)
    apop(fr, cam, 109.8, 19.2, t, 146.42, 151.24, kind="chip", icon="tab_leaf", text="TROPICAL HAINAN", col=(140, 240, 170),
         dx=210, dy=-150, size=26, gain=-4.0, bg=(6, 20, 12))
    return fr


SHOTS_A = [
    (0.00, 7.48, s01_open),
    (7.48, 14.26, s02_rail),
    (14.26, 19.88, s03_economy),
    (19.88, 28.54, s04_old),
    (28.54, 35.32, s05_rural),
    (35.32, 39.56, s06_solar),
    (39.56, 45.80, s07_coal),
    (45.80, 58.26, s08_question),
    (58.26, 62.78, s09_first),
    (62.78, 74.14, s10_size),
    (74.14, 78.54, s11_pop),
    (78.54, 88.72, s12_line),
    (88.72, 91.52, s13_why),
    (91.52, 102.32, s14_fortress),
    (102.32, 113.40, s15_rivers),
    (113.40, 117.40, s16_climate),
    (117.40, 126.02, s17_mohe),
    (126.02, 135.02, s18_heat),
    (135.02, 142.20, s19_july),
    (142.20, 151.28, s20_hainan),
]
