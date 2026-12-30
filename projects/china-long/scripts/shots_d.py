#!/usr/bin/env python3
"""Shots S57–S67 (438.44–519.56 s): who wants to live here / who doesn't, map position, sea lanes, overland corridors, Wakhan."""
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
AMBER = (255, 196, 110)
BLUE_ACC = (140, 214, 255)
CORAL = (255, 150, 120)


# ================================================================== S57 438.44–444.30  who wants to live here?
def s57_who(t, lt):
    cam = wck([(438.3, 104.2, 35.4, 4.90, 0.0), (444.4, 104.0, 35.5, 4.86, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.42, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.10)
    T2 = 440.70
    kicker(fr, "WHO WANTS TO LIVE HERE?", 96, 180, t, 438.60, col=GOLD, size=30, t1=T2)
    head(fr, "WHO WANTS", 96, 320, t, 439.02, size=170, col=WHITE, max_w=1100, t1=T2)
    head(fr, "TO LIVE HERE?", 96, 500, t, 439.50, size=170, col=GOLD, max_w=1200, t1=T2, glow=8,
         glow_color=(110, 70, 10))
    rows = [("tab_rocket", "ENTREPRENEURS", 440.86, CORAL),
            ("tab_engine", "ENGINEERS", 441.70, BLUE_ACC),
            ("tab_device-mobile", "TECH WORKERS", 442.38, GOLD),
            ("tab_ship", "GLOBAL TRADERS", 443.26, GREEN_ACC)]
    for i, (ic, nm, t0, col) in enumerate(rows):
        lrow(fr, 96 + 340, 282 + i * 112, 680, 96, ic, nm, accent=col, t=t, t0=t0, title_size=52, gain=-2.4)
    # anchored echo on the map
    apop(fr, cam, 114.06, 22.54, t, 443.26, 444.30, kind="chip", icon="tab_ship", text="SHENZHEN · TRADE HUB",
         col=GREEN_ACC, dx=90, dy=-90, size=24, gain=-3.0, bg=(6, 22, 14))
    return fr


# ================================================================== S58 444.30–452.34  drawn to vibrant megacities...
def s58_drawn(t, lt):
    cam = wck([(444.2, 104.0, 35.5, 4.86, 0.0), (448.5, 104.3, 35.4, 4.92, 0.0), (452.5, 104.0, 35.5, 4.88, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.40, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.10)
    kicker(fr, "AND PEOPLE DRAWN TO", 96, 150, t, 444.42, col=GOLD, size=30)
    tile(fr, 96 + 380, 286, 760, 112, "tab_building-skyscraper", ["ULTRA-CONNECTED MEGACITIES"], col=BLUE_ACC, t=t,
         t0=446.12, size=46, gain=-2.4)
    tile(fr, 96 + 380, 408, 760, 104, "tab_book", ["RICH HISTORY"], col=AMBER, t=t, t0=447.72, size=50, gain=-2.4)
    tile(fr, 96 + 380, 520, 760, 104, "tab_rocket", ["FAST-PACED INNOVATION"], col=GREEN_ACC, t=t, t0=448.80,
         size=50, gain=-2.4)
    line_in(fr, "OFTEN FIND CHINA", 100, 654, t, 450.62, face="inter", size=40, weight=800, col=CREAM)
    head(fr, "MAGNETIC", 96, 780, t, 451.00, size=146, col=GOLD, max_w=900, glow=8, glow_color=(110, 70, 10))
    if t >= 451.0:
        a = sm(t, 451.0, 451.3)
        for (lo, la, r) in ((121.47, 31.23, 90), (114.06, 22.54, 74), (104.07, 30.67, 74)):
            x, y = cam.project(lo, la)
            ring(fr, float(x), float(y), r * (1.0 + 0.12 * math.sin((t - 451.0) * 5.0)), GOLD, 3.2, alpha=0.55 * a,
                 glow=8, glow_alpha=0.3 * a)
    return fr


# ================================================================== S59 452.34–458.10  who doesn't? unrestricted internet
def s59_who_not(t, lt):
    cam = wck([(452.2, 104.0, 35.5, 4.88, 0.0), (458.2, 104.2, 35.4, 4.66, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.50, l=0.82, lf=0.52, t=0.28, b=0.46, cloud_t=t, border_alpha=0.20,
              cloud_amt=0.09)
    head(fr, "WHO DOESN'T?", 96, 262, t, 452.42, size=124, col=CORAL, max_w=1000)
    line_in(fr, "PEOPLE WHO RELY ON AN", 104, 386, t, 453.58, face="inter", size=38, weight=800, col=CREAM)
    tile(fr, 96 + 400, 492, 800, 122, "tab_world", ["UNRESTRICTED GLOBAL INTERNET"], col=BLUE_ACC, t=t, t0=455.18,
         size=49, gain=-2.4)
    line_in(fr, "WITHOUT WORKAROUNDS", 104, 606, t, 456.58, face="inter", size=38, weight=800, col=CREAM)
    return fr


# ================================================================== S60 458.10–468.14  suburban living / competition / language / visas
def s60_friction(t, lt):
    cam = wck([(458.0, 104.2, 35.4, 4.90, 0.0), (463.0, 104.0, 35.5, 4.86, 0.0), (468.3, 104.2, 35.4, 4.90, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.48, l=0.82, lf=0.52, t=0.28, b=0.46, cloud_t=t, border_alpha=0.20,
              cloud_amt=0.09)
    kicker(fr, "AND OTHERS", 96, 150, t, 458.20, col=CORAL, size=30)
    tile(fr, 96 + 360, 284, 720, 116, "tab_home", ["WIDE-OPEN, LOW-DENSITY", "SUBURBAN LIVING"], col=GREEN_ACC, t=t,
         t0=458.62, size=44, sub_size=27, gain=-2.4)
    lrow(fr, 96 + 350, 414, 700, 100, "tab_briefcase", "PROFESSIONALS WHO STRUGGLE", sub="WITH INTENSE URBAN COMPETITION",
         accent=AMBER, t=t, t0=461.66, title_size=38, gain=-2.4)
    lrow(fr, 96 + 350, 534, 700, 100, "tab_message-dots", "LANGUAGE BARRIERS", accent=BLUE_ACC, t=t, t0=464.82,
         title_size=50, gain=-2.4)
    lrow(fr, 96 + 350, 654, 700, 100, "tab_file-text", "STRICT RESIDENCY OR VISA RULES", accent=CORAL, t=t, t0=465.94,
         title_size=36, gain=-2.4)
    return fr


# ================================================================== S61 468.14–476.16  zoom out: geography predicts the future
def s61_zoomout(t, lt):
    cam = wck([(468.0, 104.2, 35.4, 5.10, 0.0), (472.0, 104.2, 35.4, 4.94, 0.0), (476.4, 104.2, 35.4, 4.86, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.38, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.10)
    T2 = 471.95
    kicker(fr, "NOW, ZOOM OUT", 96, 180, t, 468.30, col=ICE_C, size=30, t1=T2)
    head(fr, "CHINA'S", 96, 316, t, 470.46, size=170, col=WHITE, max_w=900, t1=T2)
    head(fr, "POSITION", 96, 480, t, 470.84, size=170, col=GOLD, max_w=1000, t1=T2, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "ON THE MAP", 100, 626, t, 471.20, face="inter", size=44, weight=800, col=CREAM, t1=T2)
    kicker(fr, "BECAUSE", 96, 170, t, 472.00, col=TEAL, size=30)
    head(fr, "GEOGRAPHY", 96, 316, t, 472.68, size=214, col=GOLD, max_w=1200, glow=10, glow_color=(10, 70, 80))
    head(fr, "IS ONE OF THE BEST PREDICTORS", 96, 502, t, 473.20, size=82, col=WHITE, max_w=1300)
    head(fr, "OF A COUNTRY'S FUTURE", 96, 646, t, 474.98, size=108, col=TEAL, max_w=1250, glow=6,
         glow_color=(10, 70, 80))
    return fr


# ================================================================== S62 476.16–485.30  eastern coast: maritime powers, trade lanes
def s62_coast(t, lt):
    cam = ck("chn5", [(476.0, 115.0, 26.5, 4.80, 0.0), (485.5, 116.2, 27.6, 4.86, 0.0)], t, cx=1060, cy=548)
    fr = mapshot("chn5", cam, GOLD_MAP, dark=0.28, l=0.86, lf=0.54, t=0.30, b=0.44, clouds=0.4, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=1.8, cloud_lon=116.0, cloud_lat=27.0, border_alpha=0.20)
    T2 = 481.06
    kicker(fr, "ON ITS EASTERN COAST", 96, 150, t, 476.30, col=GOLD, size=30, t1=T2)
    head(fr, "CHINA SITS BESIDE", 96, 262, t, 477.96, size=86, col=WHITE, max_w=820, t1=T2)
    head(fr, "MARITIME POWERS", 96, 404, t, 479.34, size=118, col=GOLD, max_w=860, t1=T2, glow=8,
         glow_color=(110, 70, 10))
    head(fr, "& ISLAND CHAINS", 96, 574, t, 480.38, size=118, col=WHITE, max_w=860, t1=T2)
    # anchored neighbours
    end = 485.30
    apop(fr, cam, 139.70, 35.68, t, 479.74, end, kind="flag", flag="japan", text="JAPAN", col=(255, 170, 150),
         dx=-60, dy=-96, size=24, flag_size=70, gain=-3.0, bg=(26, 12, 10))
    apop(fr, cam, 127.70, 26.20, t, 480.38, end, kind="chip", icon="tab_anchor", text="OKINAWA", col=ICE_C, dx=130,
         dy=70, size=24, gain=-3.0, bg=(6, 14, 26))
    apop(fr, cam, 121.50, 25.02, t, 480.38, end, kind="chip", text="TAIPEI", col=(255, 214, 130), dx=-40, dy=120,
         size=24, gain=-3.0, bg=(24, 18, 8))
    apop(fr, cam, 120.98, 14.60, t, 480.62, end, kind="chip", icon="tab_anchor", text="MANILA", col=ICE_C, dx=140,
         dy=-120, size=24, gain=-3.0, bg=(6, 14, 26))
    # phase 2: trade lanes
    kicker(fr, "MEANING MOST OF ITS", 96, 150, t, 481.16, col=ICE_C, size=30)
    lrow(fr, 96 + 350, 292, 700, 100, "tab_flame", "IMPORTED OIL & GAS", accent=HOT, t=t, t0=482.18, title_size=50,
         gain=-2.4)
    lrow(fr, 96 + 350, 414, 700, 100, "tab_ship", "EXPORTED GOODS", accent=GOLD, t=t, t0=483.86, title_size=50,
         gain=-2.4)
    arc(fr, cam, (96.5, 16.5), (121.35, 31.05), bend=0.14, col=HOT, t=t, t0=482.18, dur=1.5, w=6.0, arrow=True,
        dash=18, gap=12, phase=t * 26.0, gain=-8.0)
    arc(fr, cam, (121.75, 31.10), (137.5, 17.0), bend=0.16, col=GOLD, t=t, t0=483.86, dur=1.4, w=6.0, arrow=True,
        dash=18, gap=12, phase=t * 26.0, gain=-8.0)
    return fr


# ================================================================== S63 485.30–488.50  Strait of Malacca
def s63_malacca(t, lt):
    cam = ck("malacca8", [(485.2, 102.10, 2.40, 7.4, 0.0), (488.7, 102.40, 2.25, 7.55, 0.0)], t, cx=1100, cy=470)
    fr = mapshot("malacca8", cam, GOLD_MAP, dark=0.26, l=0.86, lf=0.54, t=0.28, b=0.44, clouds=0.4, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=102.3, cloud_lat=2.3, border_alpha=0.18)
    kicker(fr, "NARROW SEA CHOKEPOINTS", 96, 150, t, 485.50, col=HOT, size=30)
    head(fr, "STRAIT OF", 96, 440, t, 487.36, size=150, col=WHITE, max_w=800)
    head(fr, "MALACCA", 96, 610, t, 487.80, size=170, col=GOLD, max_w=900, glow=8, glow_color=(110, 70, 10))
    # chokepoint highlight along the strait
    line = [(101.35, 3.30), (101.75, 2.88), (102.25, 2.35), (102.95, 1.88), (103.52, 1.50), (103.82, 1.35)]
    p = smooth(ramp(t, 485.50, 486.70))
    if p > 0.004:
        ev(485.50, "riser", -8.0)
        poly_ll(fr, cam, line, col=HOT, w=7.0, p=p, alpha=0.95, glow=16, core=(255, 220, 190))
        ev(486.70, "tick", -6.0)
    if t >= 486.0:
        pulse_pt(fr, cam, 103.82, 1.35, t, col=GOLD, alpha=sm(t, 486.0, 486.3) * 0.9, r0=9, ringmax=54)
    apop(fr, cam, 103.82, 1.35, t, 486.20, 488.50, kind="chip", icon="tab_anchor", text="SINGAPORE", col=GOLD,
         dx=-130, dy=-130, size=25, gain=-3.0, bg=(24, 18, 8))
    apop(fr, cam, 101.69, 3.14, t, 486.55, 488.50, kind="chip", text="KUALA LUMPUR", col=(255, 214, 130),
         dx=140, dy=-40, size=24, gain=-3.0, bg=(24, 18, 8))
    return fr


# ================================================================== S64a 488.50–493.30  ocean routes
def s64a_ocean(t, lt):
    cam = ck("asia4", [(488.3, 94.0, 23.0, 4.70, 0.0), (493.4, 94.6, 23.5, 4.80, 0.0)], t, cx=1000, cy=548)
    fr = mapshot("asia4", cam, GOLD_MAP, dark=0.34, l=0.84, lf=0.52, t=0.30, b=0.46, clouds=0.4, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=1.6, cloud_lon=95.0, cloud_lat=22.0, border_alpha=0.20)
    kicker(fr, "TO DIVERSIFY AWAY FROM RELYING SOLELY ON", 96, 150, t, 488.62, col=ICE_C, size=29)
    head(fr, "OCEAN", 96, 320, t, 492.00, size=190, col=WHITE, max_w=900)
    head(fr, "ROUTES", 96, 510, t, 492.42, size=190, col=ICE_C, max_w=900, glow=8, glow_color=(10, 50, 90))
    p = smooth(ramp(t, 488.90, 491.60))
    if p > 0.004:
        ev(488.90, "riser", -8.0)
        arrow_ll(fr, cam, (104.2, 6.8), (121.40, 31.05), bend=0.10, col=ICE_C, w=6.0, p=p, arrow=True, dash=16, gap=12,
                 phase=t * 24.0, glow=14.0, head=26, core=(220, 240, 255))
        ev(491.60, "tick", -6.0)
    if t >= 489.3:
        mx, my = cam.project(112.6, 19.6)
        tag(fr, "OCEAN ROUTES · ILLUSTRATIVE", float(mx) + 120, float(my) + 30, t, 489.30, col=ICE_C, size=24,
            icon="tab_ship", anchor="mm", bg=(6, 14, 26), bg_alpha=0.88)
    return fr


# ================================================================== S64b 493.30–502.60  overland rail, road, energy corridors
def s64b_overland(t, lt):
    cam = ck("asia4", [(493.1, 51.5, 40.5, 4.60, 0.0), (498.0, 51.0, 41.0, 4.65, 0.0), (502.8, 50.6, 41.2, 4.68, 0.0)],
             t, cx=1000, cy=548)
    fr = mapshot("asia4", cam, GOLD_MAP, dark=0.42, l=0.84, lf=0.52, t=0.28, b=0.46, clouds=0.35, cloud_t=t,
                 cloud_amt=0.08, cloud_zoom=1.6, cloud_lon=50.0, cloud_lat=41.0, border_alpha=0.20)
    # overland corridors
    arc(fr, cam, (87.60, 43.80), (6.76, 51.43), bend=-0.17, col=GOLD, t=t, t0=496.08, dur=1.7, w=6.5, arrow=True,
        gain=-8.0)
    arc(fr, cam, (75.99, 39.47), (62.33, 25.13), bend=0.26, col=AMBER, t=t, t0=497.50, dur=1.2, w=6.0, arrow=True,
        gain=-8.0)
    arc(fr, cam, (62.00, 39.50), (87.60, 43.80), bend=0.10, col=GREEN_ACC, t=t, t0=498.06, dur=1.2, w=6.0,
        arrow=True, gain=-8.0)
    # text block, bottom-left
    kicker(fr, "CHINA HAS SPENT OVER A DECADE BUILDING OVERLAND", 96, 628, t, 493.42, col=ICE_C, size=27)
    end = 502.60
    apop(fr, cam, 87.60, 43.80, t, 494.20, end, kind="chip", text="ÜRÜMQI · CHINA", col=GOLD, dx=-110, dy=-120,
         size=24, gain=-3.0, bg=(24, 18, 8))
    tag(fr, "RAIL", 186, 744, t, 496.84, col=GOLD, size=30, icon="tab_train", anchor="mm", bg=(24, 18, 8), bg_alpha=0.9)
    tag(fr, "ROAD", 426, 744, t, 497.50, col=AMBER, size=30, icon="tab_road", anchor="mm", bg=(24, 18, 8),
        bg_alpha=0.9)
    tag(fr, "ENERGY CORRIDORS", 780, 744, t, 498.06, col=GREEN_ACC, size=30, icon="tab_battery-charging", anchor="mm",
        bg=(6, 22, 14), bg_alpha=0.9)
    apop(fr, cam, 69.24, 41.30, t, 499.64, end, kind="chip", icon="tab_globe", text="CENTRAL ASIA", col=AMBER,
         dx=-40, dy=-135, size=26, gain=-3.0, bg=(24, 18, 8))
    apop(fr, cam, 73.05, 33.70, t, 500.90, end, kind="chip", icon="tab_globe", text="PAKISTAN", col=CORAL,
         dx=70, dy=100, size=26, gain=-3.0, bg=(26, 12, 8))
    apop(fr, cam, 6.76, 51.43, t, 501.50, end, kind="chip", icon="tab_building-bank", text="EUROPE", col=ICE_C,
         dx=170, dy=70, size=26, gain=-3.0, bg=(6, 14, 26))
    return fr


# ================================================================== S65a 502.60–509.90  far western corner: pan to the Wakhan
def s65a_west(t, lt):
    cam = ck("chn5", [(502.4, 104.0, 35.0, 4.86, 0.0), (506.0, 95.0, 36.5, 4.90, 0.0),
                      (510.3, 80.0, 37.2, 4.95, 0.0)], t, cx=1000, cy=548)
    fr = mapshot("chn5", cam, GOLD_MAP, dark=0.40, l=0.84, lf=0.52, t=0.28, b=0.46, clouds=0.35, cloud_t=t,
                 cloud_amt=0.08, cloud_zoom=1.8, cloud_lon=96.0, cloud_lat=36.0, border_alpha=0.20)
    kicker(fr, "RIGHT IN THE FAR WESTERN CORNER OF CHINA", 96, 128, t, 504.12, col=GOLD, size=28)
    head(fr, "ONE OF THE MOST", 96, 216, t, 506.48, size=74, col=WHITE, max_w=760)
    head(fr, "FASCINATING", 96, 324, t, 507.06, size=128, col=GOLD, max_w=900, glow=8, glow_color=(110, 70, 10))
    head(fr, "SLIVERS OF GEOGRAPHY", 96, 436, t, 507.86, size=78, col=WHITE, max_w=900)
    if t >= 504.3:
        px, py = cam.project(74.35, 37.05)
        col = AMBER
        halo(fr, float(px), float(py), 120, col, 0.10 * sm(t, 504.3, 504.7))
        pulse_pt(fr, cam, 74.35, 37.05, t, col=col, alpha=sm(t, 504.3, 504.6) * 0.95, r0=9, ringmax=64)
        if t >= 507.8:
            tag(fr, "WAKHAN", float(px) + 118, float(py) - 48, t, 507.80, col=AMBER, size=26, anchor="mm",
                bg=(24, 18, 8), bg_alpha=0.9)
    return fr


# ================================================================== S65b 509.90–519.56  Wakhan Corridor: narrow finger, ~90 km
def s65b_wakhan(t, lt):
    cam = ck("wakhan10", [(509.8, 73.40, 37.00, 9.30, 0.0), (515.0, 74.10, 37.02, 9.45, 0.0),
                          (519.8, 74.50, 37.03, 9.55, 0.0)], t, cx=1100, cy=548)
    fr = mapshot("wakhan10", cam, GOLD_MAP, dark=0.34, l=0.88, lf=0.54, t=0.28, b=0.44, clouds=0.4, cloud_t=t,
                 cloud_amt=0.08, cloud_zoom=3.0, cloud_lon=73.8, cloud_lat=37.0, border_alpha=0.16)
    # highlight the corridor along the Panj / Wakhan river
    corridor = [(71.80, 36.78), (72.25, 36.92), (72.75, 37.00), (73.30, 37.02), (73.95, 37.02), (74.45, 37.02),
                (74.90, 37.00)]
    p = smooth(ramp(t, 510.55, 512.30))
    if p > 0.004:
        ev(510.55, "riser", -8.0)
        poly_ll(fr, cam, corridor, col=AMBER, w=8.0, p=p, alpha=0.95, glow=18, core=(255, 232, 190))
        ev(512.30, "tick", -6.0)
    if t >= 510.7:
        pulse_pt(fr, cam, 74.90, 37.00, t, col=AMBER, alpha=sm(t, 510.7, 511.0) * 0.9, r0=8, ringmax=56)
    # headings
    head(fr, "WAKHAN CORRIDOR", 96, 214, t, 510.64, size=154, col=GOLD, max_w=1500, glow=8, glow_color=(110, 70, 10))
    head(fr, "A NARROW MOUNTAIN FINGER", 96, 352, t, 512.48, size=84, col=WHITE, max_w=1300)
    head(fr, "OF AFGHANISTAN", 96, 456, t, 513.96, size=104, col=ICE_C, max_w=1200, glow=6, glow_color=(10, 50, 90))
    line_in(fr, "THAT TOUCHES CHINA'S XINJIANG REGION", 100, 612, t, 515.40, face="inter", size=36, weight=800,
            col=CREAM, max_w=900)
    line_in(fr, "FOR ROUGHLY", 104, 690, t, 517.42, face="inter", size=26, weight=800, col=SAND)
    counter(fr, 92, 796, t, 517.92, 0.45, 90, fmt="{:.0f}", v0=0.0, size=146, anchor="lm", col=GOLD, prefix="~",
            suffix=" KILOMETERS", suffix_col=(255, 232, 176), suffix_size=62, kind="boom", gain=-1.0, glow=6,
            glow_color=(90, 60, 10))
    end = 519.56
    apop(fr, cam, 73.85, 37.02, t, 513.96, end, kind="flag", flag="afghanistan", text="AFGHANISTAN", col=ICE_C,
         dx=-30, dy=150, size=26, flag_size=78, gain=-3.0, bg=(10, 14, 22))
    apop(fr, cam, 74.93, 37.06, t, 515.40, end, kind="flag", flag="china", text="CHINA · XINJIANG", col=GOLD,
         dx=100, dy=-96, size=26, flag_size=78, gain=-3.0, bg=(24, 18, 8))
    return fr


SHOTS_D = [
    (438.44, 444.30, s57_who),
    (444.30, 452.34, s58_drawn),
    (452.34, 458.10, s59_who_not),
    (458.10, 468.14, s60_friction),
    (468.14, 476.16, s61_zoomout),
    (476.16, 485.30, s62_coast),
    (485.30, 488.50, s63_malacca),
    (488.50, 493.30, s64a_ocean),
    (493.30, 502.60, s64b_overland),
    (502.60, 509.90, s65a_west),
    (509.90, 519.56, s65b_wakhan),
]
