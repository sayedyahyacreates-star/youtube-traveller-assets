#!/usr/bin/env python3
"""Shots S01–S14 (0.00–133.89 s): the hook, doubly landlocked, Silk Road, today, the map, neighbours, land."""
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
CORAL = (255, 126, 110)
VIOLET = (196, 150, 255)
GOLD_CORE = (255, 246, 210)


# ================================================================== S01 0.00–7.98  space -> tilted wide map -> UZBEKISTAN
def s01_open(t, lt):
    if t < 2.08:
        return sp.space_intro(t)
    prog = sm(t, 2.08, 3.05)
    cam = Cam(lon=64.6, lat=41.8, z=5.30)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.10, l=0.86, lf=0.56, t=0.30, b=0.44, prog=prog,
                 border_alpha=0.24, clouds=0.85, cloud_t=t, cloud_amt=0.12, cloud_zoom=2.7,
                 cloud_lon=64.6, cloud_lat=41.8)
    if t < 2.38:
        a = sp.space_intro(t)
        w = sm(t, 2.08, 2.38)
        fr = (a.astype(np.float32) * (1 - w) + fr.astype(np.float32) * w).astype(np.uint8)
    kicker(fr, "A COUNTRY SITTING ON", 96, 162, t, 2.30, size=28)
    words(fr, "UZBEKISTAN", 90, 308, t, 2.52, stagger=0.07, size=172, col=WHITE)
    tag(fr, "GOLD RESERVES", 150, 470, t, 3.42, col=GOLD, size=36, icon="custom_goldbar", anchor="lm")
    tag(fr, "URANIUM", 150, 566, t, 6.35, col=MINT, size=36, icon="tab_atom", anchor="lm")
    return fr


# ================================================================== S02 7.98–11.54  natural gas
def s02_gas(t, lt):
    cam = wcam(lon=63.4, lat=42.6, z=5.30, cx=1180, cy=560)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.12, l=0.86, lf=0.56, t=0.25, b=0.44, border_alpha=0.24,
                 clouds=0.85, cloud_t=t, cloud_amt=0.12, cloud_zoom=2.7)
    kicker(fr, "AND HOLDING VAST STORES OF", 96, 300, t, 7.99, size=28)
    tag(fr, "NATURAL GAS", 150, 412, t, 8.02, col=ICE_C, size=48, icon="tab_flame", anchor="lm")
    line_in(fr, "PROVEN RESERVES IN THE GROUND", 152, 492, t, 8.55, size=27, col=(214, 232, 250), t1=11.4)
    return fr


# ================================================================== S03 11.54–20.73  crossroads on the globe
CROSS_KEYS = [(11.54, 50.0, 34.0, 392.0, 1210.0, 548.0, 0.0),
              (15.60, 62.0, 35.5, 418.0, 1210.0, 548.0, 0.0),
              (20.73, 66.0, 36.5, 446.0, 1210.0, 548.0, 0.0)]
NEIGH5 = ["Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Afghanistan"]


def s03_cross(t, lt):
    fr, gc = gshot(t, CROSS_KEYS, phase=0.3, s=0.9, scale=0.6)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.22, line_w=4.2, glow=12, core=GOLD_CORE)
    # surrounding landlocked neighbours
    pn = sm(t, 15.75, 16.75)
    if pn > 0.004:
        for nm in NEIGH5:
            globe_country(fr, gc, nm, col=ICE_C, fill_a=0.06, line_w=2.2, glow=6, progress=pn, core=(224, 242, 255))
    # three ancient axes converging on Samarkand
    for (src, t0, bend) in [((108.94, 34.34), 11.95, 0.16), ((44.36, 33.31), 12.30, -0.16), ((28.98, 41.01), 12.62, -0.20)]:
        garc(fr, gc, src, SAMARKAND, bend=bend, col=GOLD, t=t, t0=t0, dur=1.05, w=5.0, arrow=True, gain=-8.0,
             dash=18, gap=12)
    gpop(fr, gc, SAMARKAND[0], SAMARKAND[1], t, 13.55, 20.6, kind="chip", text="SAMARKAND", col=GOLD, dx=116, dy=-78,
         size=30, gain=-2.0)

    # left column copy
    kicker(fr, "THE EXACT GEOGRAPHIC", 96, 158, t, 11.72, size=28)
    head(fr, "CROSSROADS", 92, 286, t, 12.08, size=126, max_w=660)
    head(fr, "OF CIVILIZATIONS", 92, 404, t, 12.46, size=126, max_w=660)
    kicker(fr, "YET SURROUNDED ENTIRELY BY NATIONS", 96, 540, t, 15.72, col=CORAL, size=25, t1=20.5)
    tag(fr, "NO DIRECT ACCESS TO THE OPEN OCEAN", 150, 622, t, 18.34, col=CORAL, size=27, icon="tab_anchor", anchor="lm")
    return fr


# ================================================================== S04 20.73–30.81  doubly landlocked definition
DOUBLY_KEYS = [(20.73, 49.0, 38.5, 404.0, 1190.0, 552.0, 0.0),
               (30.81, 45.0, 39.5, 442.0, 1190.0, 552.0, 0.0)]


def s04_doubly(t, lt):
    fr, gc = gshot(t, DOUBLY_KEYS, phase=0.2, s=0.9, scale=0.6)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.22, line_w=4.0, glow=11, core=GOLD_CORE)
    # pulse rings on the only two doubly landlocked states
    for (lon, lat, col, t0) in [(64.6, 41.6, GOLD, 21.7), (9.52, 47.14, VIOLET, 22.2)]:
        if t >= t0:
            x, y = gc.project(lon, lat)
            g = smooth(ramp(t, t0, t0 + 0.5))
            a = 1 - smooth(ramp(t, 29.9, 30.8))
            ring(fr, x, y, 16 + 40 * ease_out(g, 2.0), col, 4.5, alpha=0.95 * a, glow=10, glow_alpha=0.5 * a)
            fill_circle(fr, x, y, 7.5, col, alpha=a, glow=10, glow_alpha=0.6 * a)
            fill_circle(fr, x, y, 3.0, WHITE, alpha=a)

    # left column copy
    kicker(fr, "IN FACT, ONLY TWO COUNTRIES ON EARTH", 96, 160, t, 20.95, size=25, t1=30.6)
    head(fr, "DOUBLY", 92, 286, t, 23.64, size=140, max_w=640)
    head(fr, "LANDLOCKED", 92, 416, t, 23.88, size=140, max_w=640)
    tag(fr, "YOU MUST CROSS AT LEAST", 150, 540, t, 26.85, col=ICE_C, size=30, icon="tab_route", anchor="lm", t1=30.6)
    tag(fr, "TWO INTERNATIONAL BORDERS", 150, 612, t, 27.35, col=GOLD, size=30, icon="tab_map-pin", anchor="lm", t1=30.6)
    line_in(fr, "JUST TO REACH A SEA", 152, 682, t, 28.25, size=34, col=WHITE, t1=30.6)
    return fr


# ================================================================== S05 30.81–33.65  Liechtenstein
LIECH_KEYS = [(30.81, 12.5, 47.2, 404.0, 1170.0, 552.0, 0.0),
              (33.65, 10.6, 47.2, 446.0, 1170.0, 552.0, 0.0)]


def s05_liech(t, lt):
    fr, gc = gshot(t, LIECH_KEYS, phase=0.6, s=0.9, scale=0.6, n_sats=1)
    for nm in ("Switzerland", "Austria"):
        globe_country(fr, gc, nm, col=ICE_C, line_w=2.0, glow=5, alpha=0.55, core=(230, 244, 255))
    x, y = gc.project(VADUZ[0], VADUZ[1])
    g = smooth(ramp(t, 30.85, 31.35))
    ring(fr, x, y, 14 + 46 * ease_out(g, 2.0), VIOLET, 5.0, alpha=0.95, glow=12, glow_alpha=0.6)
    fill_circle(fr, x, y, 8.0, VIOLET, alpha=1.0, glow=10, glow_alpha=0.6)
    fill_circle(fr, x, y, 3.2, WHITE, alpha=1.0)
    glabel(fr, gc, VADUZ[0], VADUZ[1], t, 30.85, 34.2, "LIECHTENSTEIN", col=VIOLET, size=32, dx=-70, dy=-152,
           sub="TINY · IN THE ALPS", sub_col=(240, 226, 255))
    kicker(fr, "ONE IS TINY", 96, 166, t, 30.86, col=VIOLET, size=28)
    head(fr, "LIECHTENSTEIN", 92, 296, t, 30.95, size=112, max_w=640, col=WHITE)
    line_in(fr, "EUROPE · A MICROSTATE IN THE ALPS", 96, 400, t, 31.5, size=31, col=VIOLET)
    tag(fr, "DOUBLY LANDLOCKED", 150, 490, t, 32.3, col=VIOLET, size=30, icon="tab_lock", anchor="lm")
    return fr


# ================================================================== S06 33.65–42.27  Uzbekistan
UZB_KEYS = [(33.65, 58.0, 37.5, 560.0, 1260.0, 552.0, 0.0),
            (36.30, 64.2, 41.2, 462.0, 1260.0, 552.0, 0.0),
            (42.27, 64.6, 41.6, 440.0, 1260.0, 552.0, 0.0)]


def s06_uzbek(t, lt):
    fr, gc = gshot(t, UZB_KEYS, phase=0.1, s=0.9, scale=0.6)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.24, line_w=4.4, glow=12, core=GOLD_CORE)
    for nm in NEIGH5:
        globe_country(fr, gc, nm, col=ICE_C, line_w=1.8, glow=4, alpha=0.45, core=(224, 242, 255))
    kicker(fr, "THE OTHER IS", 96, 160, t, 33.85, size=28)
    words(fr, "UZBEKISTAN", 92, 292, t, 34.05, stagger=0.06, size=150, max_w=680)
    tag(fr, "DOUBLY LANDLOCKED TOO", 150, 388, t, 35.0, col=GOLD, size=29, icon="tab_lock", anchor="lm")
    line_in(fr, "A NATION OF NEARLY", 96, 500, t, 36.0, size=31, col=(244, 236, 220))
    counter(fr, 92, 628, t, 36.33, 1.3, 39000000, fmt="{:,.0f}", size=138, anchor="lm", col=WHITE)
    line_in(fr, "PEOPLE", 100, 712, t, 37.55, size=36, col=GOLD)
    line_in(fr, "STRETCHED ACROSS THE HEART", 96, 788, t, 39.07, size=31, col=WHITE)
    line_in(fr, "OF CENTRAL ASIA", 96, 836, t, 39.95, size=31, col=GOLD)
    return fr


# ================================================================== S07 42.27–53.13  Silk Road hubs
SILK_KEYS = [(42.27, 62.0, 33.0, 372.0, 1130.0, 552.0, 0.0),
             (47.50, 70.0, 35.0, 414.0, 1130.0, 552.0, 0.0),
             (53.13, 68.0, 35.0, 432.0, 1130.0, 552.0, 0.0)]


def s07_silk(t, lt):
    fr, gc = gshot(t, SILK_KEYS, phase=0.45, s=0.9, scale=0.6)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.24, line_w=4.0, glow=11, core=GOLD_CORE)
    # hubs
    glabel(fr, gc, SAMARKAND[0], SAMARKAND[1], t, 44.75, 53.0, "SAMARKAND", col=GOLD, size=27, dx=54, dy=-112)
    glabel(fr, gc, BUKHARA[0], BUKHARA[1], t, 45.45, 53.0, "BUKHARA", col=GOLD, size=27, dx=-136, dy=52)
    # trade axes converging on the hubs
    garc(fr, gc, XI_AN, SAMARKAND, bend=0.20, col=GOLD, t=t, t0=49.73, dur=1.0, w=5.2, dash=20, gap=13, gain=-8.0)
    garc(fr, gc, BAGHDAD, BUKHARA, bend=-0.22, col=SAND, t=t, t0=50.85, dur=0.95, w=5.2, dash=20, gap=13, gain=-8.0)
    garc(fr, gc, ISTANBUL, BUKHARA, bend=-0.26, col=ICE_C, t=t, t0=51.55, dur=0.95, w=5.2, dash=20, gap=13, gain=-8.0)
    glabel(fr, gc, XI_AN[0], XI_AN[1], t, 49.85, 53.0, "CHINA", col=GOLD, size=26, dx=34, dy=58)
    glabel(fr, gc, BAGHDAD[0], BAGHDAD[1], t, 50.95, 53.0, "MIDDLE EAST", col=SAND, size=26, dx=-30, dy=62)
    glabel(fr, gc, 25.5, 43.3, t, 51.65, 53.0, "EUROPE", col=ICE_C, size=26, dx=-46, dy=-58)

    kicker(fr, "FOR CENTURIES, CITIES LIKE", 96, 158, t, 42.55, size=27, t1=47.0)
    words(fr, "SAMARKAND", 92, 286, t, 44.80, stagger=0.07, size=124, max_w=600, col=WHITE)
    words(fr, "BUKHARA", 92, 414, t, 45.50, stagger=0.07, size=124, max_w=600, col=WHITE)
    line_in(fr, "WEALTHIEST TRADING HUBS ON THE PLANET", 96, 496, t, 47.95, size=29, col=GOLD, max_w=620)
    line_in(fr, "LINKING CHINA · THE MIDDLE EAST · EUROPE", 96, 552, t, 50.0, size=24, col=(240, 230, 208), max_w=620)
    kicker(fr, "ALONG THE SILK ROAD", 96, 640, t, 52.25, col=GOLD, size=28)
    return fr


# ================================================================== S08 53.13–69.17  today, all at once
def s08_today(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.78, cx=1370.0, cy=560.0)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.14, l=0.88, lf=0.54, t=0.25, b=0.40, border_alpha=0.24,
                 clouds=0.75, cloud_t=t, cloud_amt=0.11, cloud_zoom=2.5, cloud_lon=64.6, cloud_lat=41.6)
    kicker(fr, "TODAY — ALL AT ONCE", 96, 160, t, 53.4, size=28)
    rows = [(55.49, "FAST-GROWING POPULATION", "One of Central Asia's fastest", "tab_users-plus", GOLD),
            (59.09, "A POWERHOUSE OF", "Mining & agriculture", "tab_building-factory-2", AMBER),
            (61.81, "EXTREME HEAT", "Summer bakes the plains", "tab_sun-high", HOT),
            (64.95, "DISAPPEARING WATER", "Rivers & the Aral Sea", "tab_droplet", ICE_C),
            (66.17, "STRICT BOUNDARIES", "On everyday life", "tab_lock", CORAL)]
    tcol(fr, 520, 250, rows, t, w=780, h=96, step=110, size=38, sub_size=22)
    return fr


# ================================================================== S09 69.17–78.57  look at the map: 448,978 km²
def s09_size(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.80, cx=1370.0, cy=560.0)
    prog = sm(t, 69.3, 70.25)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.14, l=0.88, lf=0.54, t=0.25, b=0.42, border_alpha=0.24, prog=prog,
                 clouds=0.75, cloud_t=t, cloud_amt=0.11, cloud_zoom=2.5, cloud_lon=64.6, cloud_lat=41.6)
    kicker(fr, "TO UNDERSTAND UZBEKISTAN, LOOK AT THE MAP", 96, 160, t, 69.4, size=24)
    line_in(fr, "IT COVERS ROUGHLY", 96, 290, t, 73.45, size=32, col=(244, 236, 220))
    counter(fr, 92, 432, t, 73.75, 2.5, 448978, fmt="{:,.0f}", size=196, anchor="lm", col=WHITE)
    line_in(fr, "SQUARE KILOMETERS", 96, 548, t, 75.55, size=44, col=GOLD)
    line_in(fr, "≈ THE SIZE OF CALIFORNIA", 96, 634, t, 78.57, size=33, col=ICE_C)
    return fr


# ================================================================== S10 78.57–83.13  same scale silhouettes
def _sil(fr, cx, cy, s, name, col, t, t0, state=False, label=None, lcol=None, hatch=0.16):
    if t < t0:
        return
    a = sm(t, t0, t0 + 0.34)
    ev(t0, "pop", -2.0)
    if state:
        sil_state(fr, cx, cy, s, name, col=col, fill_a=0.16, hatch_a=hatch, outline_a=0.95, lw=4.5, alpha=a, core=col)
    else:
        sil_country(fr, cx, cy, s, name, col=col, fill_a=0.16, hatch_a=hatch, outline_a=0.95, lw=4.5, alpha=a, core=col)
    if label:
        la = sm(t, t0 + 0.12, t0 + 0.5)
        draw_text(fr, label, cx, 828, "cond", 58, 900, fill=lcol or col, anchor="mm", alpha=la, shadow=0.8, sy=6, sblur=12)


def s10_compare(t, lt):
    cam = mcam("uzb5", 64.6, 41.4, 5.30)
    fr = mapshot("uzb5", cam, None, dark=0.84, border_alpha=0.06, clouds=0.5, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.3)
    kicker(fr, "448,978 km² — ABOUT THE SIZE OF", 96, 150, t, 78.65, size=28)
    _sil(fr, 300, 492, 38, "Uzbekistan", GOLD, t, 77.0, label="UZBEKISTAN")
    _sil(fr, 760, 492, 38, "California", ICE_C, t, 78.60, state=True, label="CALIFORNIA")
    _sil(fr, 1215, 492, 38, "Iraq", SAND, t, 80.50, label="IRAQ")
    _sil(fr, 1670, 492, 38, "Morocco", GREEN_ACC, t, 81.25, label="MOROCCO")
    line_in(fr, "SLIGHTLY LARGER THAN IRAQ AND MOROCCO", 960, 720, t, 80.55, size=30, col=WHITE, anchor="mm")
    return fr


# ================================================================== S11 83.13–100.47  the five neighbours
def s11_neighbours(t, lt):
    cam = mcam("uzb7", 64.4, 41.4, 6.40)
    prog = sm(t, 83.25, 84.2)
    fr = mapshot("uzb7", cam, GOLD_MAP, dark=0.16, l=0.80, lf=0.40, t=0.36, b=0.40, border_alpha=0.26, prog=prog,
                 clouds=0.45, cloud_t=t, cloud_amt=0.08, cloud_zoom=2.2, cloud_lon=64.4, cloud_lat=41.4)
    kicker(fr, "THE ONLY COUNTRY IN CENTRAL ASIA TO BORDER", 96, 152, t, 83.3, size=25)
    line_in(fr, "ALL FOUR OF ITS CENTRAL ASIAN NEIGHBOURS", 98, 202, t, 84.9, size=30, col=GOLD)
    t1 = 100.3
    # flags growing out of each neighbour
    apop(fr, cam, 67.5, 46.0, t, 88.87, t1, kind="flag", flag="kazakhstan", text="KAZAKHSTAN", sub="NORTH & WEST",
         col=ICE_C, dx=30, dy=-70, flag_size=66, size=27, gain=-2.0)
    apop(fr, cam, 74.1, 41.9, t, 91.23, t1, kind="flag", flag="kyrgyzstan", text="KYRGYZSTAN", sub="EAST",
         col=ICE_C, dx=6, dy=-60, flag_size=66, size=27, gain=-2.0)
    apop(fr, cam, 71.4, 38.35, t, 91.95, t1, kind="flag", flag="tajikistan", text="TAJIKISTAN", sub="EAST",
         col=ICE_C, dx=150, dy=40, flag_size=62, size=26, gain=-2.0)
    apop(fr, cam, 58.4, 39.4, t, 93.71, t1, kind="flag", flag="turkmenistan", text="TURKMENISTAN", sub="SOUTHWEST",
         col=ICE_C, dx=-40, dy=-40, flag_size=66, size=27, gain=-2.0)
    apop(fr, cam, 65.6, 36.3, t, 96.85, t1, kind="flag", flag="afghanistan", text="AFGHANISTAN", sub="144 KM BORDER · SOUTH",
         col=CORAL, dx=70, dy=-130, flag_size=66, size=27, gain=-2.0)
    # short southern border emphasis
    if t >= 96.61:
        pm = sm(t, 96.61, 97.5)
        bpts = [(66.6, 37.35), (67.2, 37.15), (67.78, 37.2), (68.0, 37.1)]
        poly_ll(fr, cam, bpts, col=CORAL, w=9.0, p=pm, alpha=0.95, glow=18, core=CORAL_CORE)
    return fr


# ================================================================== S12 100.47–108.13  80% desert
def s12_dry(t, lt):
    cam = mcam("kyzylkum8", 62.4, 42.7, 8.30)
    fr = mapshot("kyzylkum8", cam, None, dark=0.22, l=0.86, lf=0.52, t=0.24, b=0.46, border_alpha=0.22,
                 clouds=0.4, cloud_t=t, cloud_amt=0.08, cloud_zoom=2.3, cloud_lon=62.4, cloud_lat=42.7)
    # warm the desert a touch
    hot_grade(fr, 0.20)
    kicker(fr, "MOST OF THE COUNTRY'S LAND IS DRY", 96, 154, t, 100.6, size=26)
    ring_gauge(fr, 250, 430, 136, 0.80, "80%", col=AMBER, t=t, t0=102.75, size=118, thick=24.0)
    line_in(fr, "DESERT & SEMI-DESERT PLAINS", 96, 622, t, 103.3, size=34, col=AMBER, max_w=560)
    apop(fr, cam, 62.2, 42.55, t, 104.45, 108.0, kind="chip", text="KYZYLKUM DESERT", col=AMBER, dx=210, dy=-96,
         size=32, icon="tab_sun", gain=-2.0)
    apop(fr, cam, 65.4, 40.9, t, 106.2, 108.0, kind="chip", text="SEMI-DESERT PLAINS", col=SAND, dx=-20, dy=-124,
         size=28, icon="tab_sun", gain=-2.0)
    return fr


# ================================================================== S13 108.13–117.25  mountains > 4,600 m
def s13_mountains(t, lt):
    cam = mcam("tianshan8", 71.2, 40.9, 8.42)
    fr = mapshot("tianshan8", cam, None, dark=0.18, l=0.86, lf=0.50, t=0.24, b=0.44, border_alpha=0.20,
                 clouds=0.35, cloud_t=t, cloud_amt=0.07, cloud_zoom=2.3, cloud_lon=71.2, cloud_lat=40.9)
    kicker(fr, "THE EASTERN EDGES RISE SHARPLY INTO", 96, 154, t, 108.3, size=25)
    words(fr, "TIEN SHAN", 92, 290, t, 110.10, stagger=0.085, size=118, max_w=660)
    words(fr, "AND GISSARO-ALAI", 92, 408, t, 111.35, stagger=0.085, size=112, max_w=660)
    line_in(fr, "MOUNTAIN RANGES", 96, 488, t, 112.75, size=30, col=(214, 228, 246))
    line_in(fr, "REACHING PEAKS ABOVE", 96, 590, t, 113.75, size=30, col=GOLD)
    counter(fr, 92, 716, t, 113.85, 1.0, 4600, fmt="{:,.0f}", size=150, anchor="lm", col=WHITE, prefix="> ", suffix=" m")
    apop(fr, cam, 72.3, 41.95, t, 110.35, 117.0, kind="chip", text="TIEN SHAN", col=ICE_C, dx=30, dy=96, size=28,
         icon="tab_mountain", gain=-2.0)
    apop(fr, cam, 70.5, 40.02, t, 111.6, 117.0, kind="chip", text="GISSARO-ALAI", col=ICE_C, dx=90, dy=-116, size=28,
         icon="tab_mountain", gain=-2.0)
    return fr


# ================================================================== S14 117.25–133.89  <10% farmland, Fergana Valley
def s14_farmland(t, lt):
    cam = mcam("fergana9", 71.2, 40.8, 9.48)
    fr = mapshot("fergana9", cam, None, dark=0.22, l=0.88, lf=0.50, t=0.24, b=0.44, border_alpha=0.24,
                 clouds=0.30, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.2, cloud_lon=71.2, cloud_lat=40.8)
    kicker(fr, "ONLY A SMALL FRACTION IS FARMLAND", 96, 152, t, 117.35, size=26, t1=122.3)
    ring_gauge(fr, 236, 372, 122, 0.10, "<10%", col=GREEN_ACC, t=t, t0=117.4, size=102, thick=22.0)
    line_in(fr, "INTENSIVELY CULTIVATED", 96, 566, t, 118.2, size=32, col=WHITE, t1=122.3)
    line_in(fr, "FARMLAND", 96, 616, t, 118.9, size=32, col=GREEN_ACC, t1=122.3)
    kicker(fr, "ALMOST ALL OF THE POPULATION", 96, 690, t, 122.65, size=25)
    line_in(fr, "CROWDS INTO GREEN RIVER VALLEYS & OASES", 96, 744, t, 124.75, size=27, col=(226, 240, 222), max_w=640)
    apop(fr, cam, 71.6, 40.52, t, 127.35, 133.7, kind="chip", text="FERGANA VALLEY", col=GREEN_ACC, dx=-40, dy=-112,
         size=34, icon="tab_leaf", gain=-2.0)
    line_in(fr, "ONE OF CENTRAL ASIA'S MOST DENSELY POPULATED REGIONS", 960, 842, t, 129.9, size=26, col=GREEN_ACC,
            anchor="mm", max_w=1500)
    return fr


SHOTS_A = [
    (0.00, 7.98, s01_open),
    (7.98, 11.54, s02_gas),
    (11.54, 20.73, s03_cross),
    (20.73, 30.81, s04_doubly),
    (30.81, 33.65, s05_liech),
    (33.65, 42.27, s06_uzbek),
    (42.27, 53.13, s07_silk),
    (53.13, 69.17, s08_today),
    (69.17, 78.57, s09_size),
    (78.57, 83.13, s10_compare),
    (83.13, 100.47, s11_neighbours),
    (100.47, 108.13, s12_dry),
    (108.13, 117.25, s13_mountains),
    (117.25, 133.89, s14_farmland),
]
