#!/usr/bin/env python3
"""Shots S13–S23 (130.25–255.82 s): 1971, Land of the Bengals, neighbours, the delta,
the hill tracts, the Sundarbans, St. Martin's, climate and the crowded delta."""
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
AMBER = (255, 196, 110)
VIOLET = (196, 150, 255)
SKYB = (120, 200, 255)
GOLD_CORE = (255, 246, 210)
REDL = (255, 86, 78)

OUTLINE = dict(fill=(255, 172, 46), fill_alpha=0.05, hatch=(255, 208, 96), hatch_alpha=0.0,
               outline=(255, 196, 84), core=(255, 238, 200), outline_width=5.0, outline_glow=18.0)


def fmap(t, level, lon, lat, z, ind=None, dark=0.16, cx=960.0, cy=540.0, tt=0.30, tf=0.58, b=0.22, bf=0.42,
         l=0.0, lf=0.5, clouds=0.35, cloud_amt=0.07, border_alpha=0.24, borders=True, cloud_zoom=2.4):
    """Full-frame satellite map (default: scrim on top and bottom, centre map)."""
    cam = mcam(level, lon, lat, z, cx=cx, cy=cy)
    fr = mapshot(level, cam, ind, dark=dark, l=l, lf=lf, t=tt, tf=tf, b=b, bf=bf, borders=borders,
                 border_alpha=border_alpha, names=NEIGHBORS_BGD, clouds=clouds, cloud_t=t, cloud_amt=cloud_amt,
                 cloud_zoom=cloud_zoom, cloud_lon=lon, cloud_lat=lat)
    return fr, cam


# ================================================================== S13 130.25–141.92  1971, liberation war
WAR_KEYS = [(130.25, 78.0, 25.0, 432.0, 1250.0, 548.0, 0.0),
            (134.20, 81.0, 24.2, 452.0, 1250.0, 548.0, 0.0),
            (138.40, 84.5, 23.2, 472.0, 1250.0, 548.0, 0.0),
            (141.92, 86.5, 23.0, 478.0, 1250.0, 548.0, 0.0)]


def s13_1971(t, lt):
    fr, gc = gshot(t, WAR_KEYS, phase=0.3, s=0.9, scale=1.0)
    globe_country(fr, gc, "India", col=(190, 200, 220), line_w=1.6, glow=3, alpha=0.40, core=(236, 240, 250))
    pa = 1.0 - 0.8 * sm(t, 136.8, 137.8)
    globe_country(fr, gc, "Pakistan", col=ICE_C, fill_a=0.16 * pa, line_w=3.0, glow=8, alpha=pa, core=(226, 242, 255))
    globe_country(fr, gc, "Bangladesh", col=GOLD, fill_a=0.34, line_w=4.2, glow=12, core=GOLD_CORE)
    gflag(fr, gc, 67.01, 24.86, "pakistan", "WEST PAKISTAN", t=t, t0=130.85, t1=141.7, col=ICE_C, dy=-104,
          flag_size=60, size=24)
    gflag(fr, gc, 90.41, 23.81, "bangladesh", "EAST PAKISTAN", t=t, t0=131.2, t1=136.5, col=GOLD, role="bottom",
          dy=6, flag_size=60, size=24)
    gflag(fr, gc, 90.41, 23.81, "bangladesh", "BANGLADESH", t=t, t0=137.3, t1=141.75,
          col=GOLD, role="bottom", dy=6, flag_size=66, size=27)
    if 135.6 <= t < 141.75:
        x, y = gc.project(90.41, 23.81)
        g = ramp(t, 135.7, 137.2)
        if 0 < g < 1:
            ring(fr, x, y, 14 + 80 * ease_out(g, 2.0), CORAL, 4.0, alpha=0.8 * (1 - g), glow=10, glow_alpha=0.4)
    kicker(fr, "IN 1971 — FOLLOWING THE", 96, 150, t, 130.55, size=27, t1=134.95)
    head(fr, "BANGLADESH", 92, 268, t, 131.10, size=110, max_w=690, t1=134.80)
    head(fr, "LIBERATION WAR", 92, 392, t, 132.35, size=110, max_w=690, col=GOLD, t1=134.80)
    kicker(fr, "THE EASTERN HALF BROKE AWAY", 96, 150, t, 135.10, size=27, col=ICE_C, t1=137.05)
    line_in(fr, "TO BECOME THE INDEPENDENT NATION OF", 96, 216, t, 137.20, size=29, col=(244, 236, 220), max_w=700)
    words(fr, "BANGLADESH", 92, 360, t, 139.05, stagger=0.06, size=138, col=GOLD, max_w=720)
    tag(fr, "1971 · INDEPENDENT", 150, 462, t, 140.0, col=GOLD, size=30, icon="tab_flag", anchor="lm")
    return fr


# ================================================================== S14 141.92–146.60  Land of the Bengals
def s14_bengals(t, lt):
    fr, cam = wbg(t, "bgd8", 90.35, 23.55, 7.86, ind=GOLD_MAP, dark=0.20, l=0.86, lf=0.54)
    kicker(fr, "BANGLADESH — LITERALLY", 96, 150, t, 142.15, size=27)
    words(fr, "BANGLA", 92, 268, t, 142.35, stagger=0.07, size=150, col=WHITE, max_w=540)
    tag(fr, "BENGAL · BENGALI", 120, 362, t, 143.05, col=ICE_C, size=27, icon="tab_book", anchor="lm")
    words(fr, "DESH", 92, 516, t, 143.75, stagger=0.08, size=150, col=GOLD, max_w=430)
    tag(fr, "LAND", 120, 610, t, 144.35, col=GOLD, size=27, icon="tab_map-pin", anchor="lm")
    line_in(fr, "LITERALLY —", 96, 704, t, 144.85, size=26, col=(244, 236, 220))
    words(fr, "LAND OF THE BENGALS", 92, 782, t, 145.05, stagger=0.05, size=78, col=GOLD, max_w=800)
    return fr


# ================================================================== S15 146.60–156.32  fifty years vs thousands
def s15_years(t, lt):
    fr, cam = wbg(t, "bgd8", 90.30, 23.50, 7.82, ind=GOLD_MAP, dark=0.20, l=0.87, lf=0.55)
    kicker(fr, "AS A SOVEREIGN COUNTRY", 96, 148, t, 146.80, size=27)
    counter(fr, 92, 286, t, 147.15, 0.9, 50, fmt="{:,.0f}", size=178, anchor="lm", col=WHITE, suffix="+",
            suffix_size=110, suffix_col=GOLD)
    line_in(fr, "YEARS OLD", 96, 392, t, 147.95, size=34, col=GOLD)
    line_in(fr, "THOUGH THE BENGALI CULTURE", 96, 472, t, 149.95, size=27, col=(244, 236, 220), max_w=700)
    line_in(fr, "& SETTLEMENTS BENEATH ITS FEET", 96, 514, t, 151.05, size=27, col=(244, 236, 220), max_w=700)
    line_in(fr, "STRETCH BACK", 96, 580, t, 152.60, size=27, col=(244, 236, 220))
    words(fr, "THOUSANDS", 92, 696, t, 154.45, stagger=0.07, size=124, col=GOLD, max_w=800)
    line_in(fr, "OF YEARS", 96, 800, t, 155.25, size=38, col=GOLD)
    return fr


# ================================================================== S16 156.32–159.14  look at the map today
LOOK_KEYS = [(156.32, 90.30, 23.55, 6.96, 0.0), (159.14, 90.30, 23.75, 7.06, 0.0)]


def s16_look(t, lt):
    cam = wck(LOOK_KEYS, t)
    fr = wmap("bgd7", cam, GOLD_MAP, dark=0.20, l=0.76, lf=0.50, t=0.28, b=0.44, border_alpha=0.26,
              clouds=0.5, cloud_t=t, cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=90.30, cloud_lat=23.75)
    kicker(fr, "LOOK AT WHERE IT SITS", 96, 150, t, 156.45, size=27)
    head(fr, "ON THE MAP", 92, 290, t, 157.00, size=136, max_w=740)
    head(fr, "TODAY", 92, 430, t, 157.90, size=136, col=GOLD, max_w=500)
    return fr


# ================================================================== S17 159.14–176.08  neighbours
NEI = [("West Bengal", "WEST BENGAL", KOLKATA, SKYB, -10, 58, 163.55),
       ("Assam", "ASSAM", GUWAHATI, ICE_C, 60, -86, 164.55),
       ("Meghalaya", "MEGHALAYA", SHILLONG, ICE_C, 236, -6, 166.15),
       ("Tripura", "TRIPURA", AGARTALA, SKYB, 122, 96, 167.25),
       ("Mizoram", "MIZORAM", AIZAWL, ICE_C, 190, 22, 168.20)]


def s17_neighbours(t, lt):
    fr, cam = fmap(t, "bgd7", 90.0, 23.95, 7.45, ind=GOLD_MAP, dark=0.18, cx=960, cy=540, tt=0.64, tf=0.30,
                   b=0.30, bf=0.34, clouds=0.45, cloud_amt=0.09)
    kicker(fr, "SURROUNDED ON THREE SIDES BY INDIA", 96, 122, t, 159.30, size=30, t1=170.55)
    flagchip(fr, cam, 84.6, 26.2, "india", "INDIA", t=t, t0=159.95, col=ICE_C, flag_size=62, size=28, gain=-2.5)
    for (st, label, pt, col, dx, dy, t0) in NEI:
        pg = sm(t, t0, t0 + 0.5)
        if pg > 0.004:
            ev(t0, "pop", -4.0)
            state_ring(fr, cam, st, col=col, fill_a=0.17, outline_a=0.92, lw=3.0, progress=pg)
        apop(fr, cam, pt[0], pt[1], t, t0 + 0.05, 176.0, kind="chip", text=label, col=col, dx=dx, dy=dy, size=23,
             icon="tab_map-pin", gain=-2.5)
    kicker(fr, "SHORT BORDER WITH MYANMAR — SOUTHEAST", 96, 122, t, 170.70, col=AMBER, size=30, t1=172.42)
    hl(fr, cam, "Myanmar", AMBER, t, 170.70, dur=0.5, fa=0.07, oa=0.55, w=2.4)
    flagchip(fr, cam, 95.0, 22.45, "myanmar", "MYANMAR", t=t, t0=170.95, col=AMBER, flag_size=56, size=24, dy=-8)
    kicker(fr, "OPENS OUT ONTO THE BAY OF BENGAL IN THE SOUTH", 96, 122, t, 172.58, col=SKYB, size=30, t1=176.0)
    apop(fr, cam, 90.5, 21.55, t, 172.75, 176.0, kind="chip", text="BAY OF BENGAL", col=SKYB, dx=-150, dy=0, size=26,
         icon="tab_anchor", gain=-2.0)
    return fr


# ================================================================== S18 176.08–188.92  the delta and its rivers
JAMUNA_VIS = [(90.24, 24.98), (89.95, 24.55), (89.78, 24.22), (89.68, 23.96), (89.62, 23.80), (89.64, 23.60),
              (89.80, 23.44)]


def s18_delta(t, lt):
    fr, cam = wbg(t, "bgd9", 89.90, 23.30, 8.80, cx=1280, cy=540, ind=OUTLINE, dark=0.18, l=0.86, lf=0.54,
                  clouds=0.35, cloud_amt=0.05, border_alpha=0.26)
    pp = sm(t, 177.9, 180.4)
    pj = sm(t, 182.4, 184.1)
    pm = sm(t, 184.2, 185.7)
    if pp > 0.004:
        ev(177.9, "riser", -9.0)
        draw_river(fr, cam, PADMA_GANGES, color=(96, 198, 255), width=6.5, alpha=0.95, progress=pp, glow=16,
                   core=(226, 246, 255))
    if pj > 0.004:
        ev(182.4, "riser", -9.0)
        draw_river(fr, cam, JAMUNA_VIS, color=(120, 222, 255), width=6.5, alpha=0.95, progress=pj, glow=16,
                   core=(232, 248, 255))
    if pm > 0.004:
        draw_river(fr, cam, MEGHNA, color=(96, 198, 255), width=6.0, alpha=0.9, progress=pm, glow=14,
                   core=(226, 246, 255))
    kicker(fr, "IT OCCUPIES THE DELTA WHERE", 96, 150, t, 176.25, size=26, t1=184.42)
    tag(fr, "PADMA", 140, 286, t, 178.05, col=SKYB, size=42, icon="tab_droplet", anchor="lm", t1=184.42)
    line_in(fr, "KNOWN ELSEWHERE AS THE GANGES", 96, 356, t, 180.35, size=26, col=(224, 240, 255), max_w=680,
            t1=184.42)
    tag(fr, "JAMUNA", 140, 456, t, 182.45, col=SKYB, size=42, icon="tab_droplet", anchor="lm", t1=184.42)
    line_in(fr, "THE BRAHMAPUTRA", 96, 526, t, 183.85, size=26, col=(224, 240, 255), max_w=680, t1=184.42)
    apop(fr, cam, 88.75, 24.02, t, 178.5, 184.42, kind="chip", text="PADMA · GANGES", col=SKYB, dx=-60, dy=-84,
         size=24, icon="tab_droplet", gain=-2.4)
    apop(fr, cam, 89.95, 24.28, t, 182.9, 184.42, kind="chip", text="JAMUNA · BRAHMAPUTRA", col=SKYB, dx=70, dy=-104,
         size=24, icon="tab_droplet", gain=-2.4)
    kicker(fr, "ITS GEOGRAPHY IS", 96, 150, t, 184.55, size=27, col=WHITE)
    tcol(fr, 430, 300, [(184.90, "FLAT", "A VAST LOW-LYING DELTA", "tab_arrow-big-down", GOLD),
                        (185.95, "FERTILE", "SILT-RICH FLOODPLAINS", "tab_plant-2", GREEN_ACC),
                        (187.30, "CONSTANTLY MOVING", "RIVERS SHIFT AND REDRAW THE LAND", "tab_arrows-exchange", SKYB)],
         t, w=760, h=92, step=112, size=38, sub_size=21)
    return fr


# ================================================================== S19 188.92–196.72  Chittagong Hill Tracts
def s19_cht(t, lt):
    fr, cam = fmap(t, "cht10", 92.08, 22.60, 9.95, ind=None, dark=0.16, cx=960, cy=540, tt=0.66, tf=0.32,
                   b=0.30, bf=0.34, l=0.55, lf=0.52, clouds=0.25, cloud_amt=0.04)
    kicker(fr, "IN THE FAR SOUTHEAST", 96, 120, t, 189.15, size=26, col=(244, 236, 220), t1=196.6)
    head(fr, "CHITTAGONG", 92, 200, t, 189.60, size=88, max_w=860)
    head(fr, "HILL TRACTS", 92, 292, t, 190.90, size=88, max_w=860, col=GOLD)
    line_in(fr, "RISE INTO LOW HILLS —", 96, 380, t, 191.3, size=30, col=(244, 236, 220), max_w=760)
    words(fr, "BELOW 600 m", 92, 508, t, 194.0, stagger=0.12, size=126, col=GOLD, max_w=800)
    apop(fr, cam, RANGAMATI[0], RANGAMATI[1], t, 191.35, 196.6, kind="chip", text="RANGAMATI", col=GOLD, dx=-140,
         dy=64, size=25, icon="tab_map-pin", gain=-2.5)
    apop(fr, cam, 92.42, 22.95, t, 193.95, 196.6, kind="chip", text="LOW HILLS · GENERALLY BELOW 600 m", col=GOLD,
         dx=120, dy=-20, size=24, icon="tab_mountain", gain=-2.5)
    return fr


# ================================================================== S20 196.72–207.02  the Sundarbans
def s20_sundarbans(t, lt):
    fr, cam = wbg(t, "sundarbans10", 89.30, 22.20, 10.05, cx=1280, cy=560, ind=None, dark=0.22, l=0.88, lf=0.54,
                  clouds=0.25, cloud_amt=0.03)
    kicker(fr, "IN THE SOUTHWEST SITS THE", 96, 150, t, 196.90, size=26)
    words(fr, "SUNDARBANS", 92, 286, t, 197.25, stagger=0.06, size=132, col=GREEN_ACC, max_w=760)
    line_in(fr, "THE LARGEST MANGROVE", 96, 386, t, 199.90, size=30, col=WHITE, max_w=720)
    line_in(fr, "FOREST ON EARTH", 96, 434, t, 201.25, size=30, col=GREEN_ACC)
    kicker(fr, "HOME TO THE", 96, 500, t, 202.85, col=(244, 236, 220), size=25)
    tag(fr, "ROYAL BENGAL TIGER", 140, 556, t, 203.05, col=AMBER, size=34, icon="tab_eye", anchor="lm")
    tag(fr, "GANGETIC DOLPHIN", 140, 640, t, 204.55, col=SKYB, size=34, icon="tab_eye", anchor="lm")
    apop(fr, cam, 89.42, 22.10, t, 198.3, 206.9, kind="chip", text="SUNDARBANS · LARGEST MANGROVE FOREST",
         col=GREEN_ACC, dx=150, dy=-70, size=23, icon="tab_leaf", gain=-2.4)
    return fr


# ================================================================== S21 207.02–212.30  St. Martin's Island
def s21_stmartin(t, lt):
    if t < 209.42:
        fr, cam = wbg(t, "bgd7", 90.35, 23.65, 7.08, cx=1280, cy=555, ind=GOLD_MAP, dark=0.20, l=0.86, lf=0.54,
                      clouds=0.45, cloud_amt=0.07)
        kicker(fr, "OFF THE SOUTHERN COAST LIES", 96, 150, t, 207.20, size=26, t1=209.42)
        words(fr, "ST. MARTIN'S", 92, 286, t, 207.55, stagger=0.07, size=120, col=WHITE, max_w=740, t1=209.42)
        words(fr, "ISLAND", 92, 420, t, 208.55, stagger=0.08, size=120, col=GOLD, max_w=600, t1=209.42)
        tag(fr, "OFF THE COAST OF COX'S BAZAR", 120, 520, t, 207.9, col=SKYB, size=28, icon="tab_map-pin",
            anchor="lm", t1=209.42)
        pp = sm(t, 207.5, 208.1)
        if pp > 0.004:
            x, y = cam.project(ST_MARTIN[0], ST_MARTIN[1])
            ring(fr, x, y, 12 + 30 * pp, SKYB, 4.0, alpha=0.9, glow=10, glow_alpha=0.5)
            fill_circle(fr, x, y, 6, SKYB, alpha=1.0, glow=8, glow_alpha=0.5)
            apop(fr, cam, ST_MARTIN[0], ST_MARTIN[1], t, 207.7, 209.42, kind="chip", text="ST. MARTIN'S ISLAND",
                 col=SKYB, dx=60, dy=-58, size=23, icon="tab_map-pin", gain=-2.2)
        return fr
    fr, cam = fmap(t, "stmartin12", 92.329, 20.615, 12.0, ind=None, dark=0.08, cx=960, cy=540, tt=0.0, b=0.26,
                   bf=0.34, clouds=0.0, borders=False, border_alpha=0.0)
    pr = sm(t, 209.75, 210.5)
    if pr > 0.004:
        x, y = cam.project(92.325, 20.632)
        ring(fr, x, y, 150 + 10 * pr, SKYB, 3.0, alpha=0.60 * pr, glow=14, glow_alpha=0.30 * pr)
    kicker(fr, "ST. MARTIN'S ISLAND", 1064, 316, t, 209.52, size=28, col=GOLD)
    line_in(fr, "THE COUNTRY'S ONLY", 1064, 404, t, 210.35, size=28, col=(244, 236, 220))
    words(fr, "CORAL REEF", 1060, 496, t, 210.52, stagger=0.07, size=104, col=SKYB, max_w=760)
    return fr


# ================================================================== S22 212.30–242.82  subtropical monsoon climate
CLIM_KEYS = [(212.30, 90.42, 23.52, 7.84, 0.0), (242.82, 90.12, 23.68, 7.96, 0.0)]


def temp_scale(fr, x0, x1, y, t, frac, t26, t15, t35, alpha=1.0):
    if alpha <= 0.004:
        return
    glow_stroke(fr, [(x0, y), (x1, y)], WHITE, 18.0, alpha=0.14 * alpha, glow=4, glow_alpha=0.05 * alpha,
                core_color=(210, 216, 228))
    for v in (0, 10, 20, 30, 40):
        xx = x0 + (x1 - x0) * v / 40.0
        glow_stroke(fr, [(xx, y - 14), (xx, y + 14)], WHITE, 2.0, alpha=0.42 * alpha, glow=0.0, glow_alpha=0.0)
        draw_text(fr, f"{v}°", xx, y + 38, "mono", 19, 500, fill=(226, 232, 244), anchor="mm", alpha=0.70 * alpha)
    if frac > 0.004:
        xe = x0 + (x1 - x0) * frac
        glow_stroke(fr, [(x0, y), (xe, y)], AMBER, 18.0, alpha=0.95 * alpha, glow=12, glow_alpha=0.5 * alpha,
                    core_color=(255, 236, 190))
    for (v, tc, col, label) in ((26.0, t26, GOLD, "26°"), (15.0, t15, ICE_C, "15°"), (34.5, t35, HOT, "34–35°")):
        k = sm(t, tc, tc + 0.35) * alpha
        if k > 0.004:
            xx = x0 + (x1 - x0) * v / 40.0
            glow_stroke(fr, [(xx, y - 28), (xx, y - 9)], col, 4.0, alpha=0.95 * k, glow=8, glow_alpha=0.4 * k)
            fill_circle(fr, xx, y, 7.0, col, alpha=0.95 * k, glow=8, glow_alpha=0.5 * k)
            draw_text(fr, label, xx, y - 50, "inter", 22, 800, fill=col, anchor="mm", alpha=k, shadow=0.8, sy=2,
                      sblur=4)


def month_strip(fr, x, y, cw, ch, t, k_apr, k_mon):
    months = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
    base_a = sm(t, 229.85, 230.25) * (1 - sm(t, 236.16, 236.44))
    if base_a <= 0.004:
        return
    for i, m in enumerate(months):
        x0 = x + i * cw
        cx = x0 + cw / 2
        col, hi, fa = (226, 232, 244), 0.0, 0.05
        if i == 3:
            hi = k_apr
            col = AMBER
        if 5 <= i <= 9:
            hi = max(hi, k_mon)
            col = SKYB if i == 5 or hi > 0 else col
        pts = rrect_pts(x0 + 3, y, x0 + cw - 3, y + ch, 10)
        fill_poly(fr, pts, col if hi > 0.05 else (226, 232, 244), alpha=(0.05 + 0.34 * hi) * base_a)
        glow_stroke(fr, pts, col, 2.2, alpha=(0.28 + 0.66 * hi) * base_a, closed=True, glow=10 * hi,
                    glow_alpha=0.5 * hi, core_color=(255, 250, 235) if hi > 0.5 else None)
        draw_text(fr, m, cx, y + ch / 2, "inter", 24, 800, fill=WHITE if hi > 0.4 else (226, 232, 244),
                  anchor="mm", alpha=(0.55 + 0.45 * hi) * base_a)


def s22_climate(t, lt):
    cam = wck(CLIM_KEYS, t, level="bgd8", cx=1280, cy=555)
    fr = mapshot("bgd8", cam, GOLD_MAP, dark=0.20, l=0.87, lf=0.55, t=0.24, b=0.42, border_alpha=0.24,
                 names=NEIGHBORS_BGD, clouds=0.75, cloud_t=t,
                 cloud_amt=0.16 + 0.12 * sm(t, 236.0, 240.0), cloud_zoom=2.4, cloud_lon=90.3, cloud_lat=23.6)
    ra = 0.16 + 0.08 * sm(t, 212.5, 216) + 0.30 * sm(t, 236.2, 239.5)
    rain(fr, t, n=150, alpha=ra)
    # ---- phase 1: subtropical monsoon rhythm
    kicker(fr, "ITS CLIMATE FOLLOWS A SHARP", 96, 150, t, 212.50, size=26, t1=216.40)
    head(fr, "SUBTROPICAL", 92, 278, t, 212.95, size=128, max_w=700, t1=216.40)
    head(fr, "MONSOON RHYTHM", 92, 404, t, 214.55, size=104, max_w=700, col=GOLD, t1=216.40)
    # ---- phase 2: temperatures
    kicker(fr, "AVERAGE TEMPERATURES SIT AROUND", 96, 146, t, 216.55, size=26, t1=229.55)
    counter(fr, 92, 286, t, 216.85, 0.8, 26, fmt="{:,.0f}", size=172, anchor="lm", col=WHITE, suffix="°C",
            suffix_size=104, suffix_col=GOLD, t1=229.55)
    temp_scale(fr, 96, 700, 468, t, 0.65 * sm(t, 217.1, 217.9), 217.1, 222.3, 225.35,
               alpha=1 - sm(t, 229.30, 229.58))
    tag(fr, "COOL WINTERS · AROUND 15°C", 130, 578, t, 222.35, col=ICE_C, size=27, icon="tab_snowflake",
        anchor="lm", t1=229.55)
    tag(fr, "HOT, HUMID SUMMERS · 34–35°C+", 130, 654, t, 225.40, col=HOT, size=27, icon="tab_temperature-sun",
        anchor="lm", t1=229.55)
    # ---- phase 3: April + monsoon months
    kicker(fr, "APRIL IS USUALLY THE", 96, 146, t, 229.70, size=26, t1=236.30)
    head(fr, "WARMEST MONTH", 92, 262, t, 230.05, size=108, max_w=700, col=GOLD, t1=236.30)
    month_strip(fr, 96, 368, 56, 54, t, sm(t, 230.10, 230.60), sm(t, 232.30, 234.20))
    tag(fr, "MONSOON RAINS · JUNE → OCTOBER", 130, 508, t, 232.85, col=SKYB, size=29, icon="tab_cloud-rain",
        anchor="lm", t1=236.30)
    # ---- phase 4: rainfall
    kicker(fr, "DUMPING BETWEEN", 96, 146, t, 236.50, size=26)
    counter(fr, 92, 270, t, 236.75, 0.9, 1000, fmt="{:,.0f}", size=146, anchor="lm", col=WHITE)
    line_in(fr, "TO", 96, 356, t, 237.80, size=26, col=(244, 236, 220))
    counter(fr, 92, 442, t, 238.00, 1.1, 2800, fmt="{:,.0f}", size=146, anchor="lm", col=SKYB, suffix=" mm",
            suffix_size=64, suffix_col=WHITE)
    line_in(fr, "OF RAIN", 96, 540, t, 239.80, size=30, col=(244, 236, 220))
    tag(fr, "DEPENDING ON THE REGION", 130, 624, t, 240.60, col=(244, 236, 220), size=27, icon="tab_map-pin",
        anchor="lm")
    return fr


# ================================================================== S23 242.82–255.82  wet, warm, crowded — 177 million
def s23_how(t, lt):
    fr, cam = wbg(t, "bgd8", 90.28, 23.55, 7.88, ind=GOLD_MAP, dark=0.22, l=0.87, lf=0.55, clouds=0.85,
                  cloud_amt=0.24, cloud_zoom=2.4)
    rain(fr, t, n=150, alpha=0.30)
    kicker(fr, "SO HOW CAN A COUNTRY THIS", 96, 146, t, 243.05, size=26, t1=250.85)
    tag(fr, "WET", 150, 252, t, 244.45, col=SKYB, size=38, icon="tab_cloud-rain", anchor="lm", t1=250.85)
    tag(fr, "WARM", 150, 338, t, 246.62, col=HOT, size=38, icon="tab_temperature-sun", anchor="lm", t1=250.85)
    tag(fr, "CROWDED", 150, 424, t, 247.75, col=GOLD, size=38, icon="tab_users", anchor="lm", t1=250.85)
    kicker(fr, "STILL SUSTAIN", 96, 146, t, 250.95, size=26)
    counter(fr, 92, 300, t, 251.05, 0.8, 177, fmt="{:,.0f}", size=176, anchor="lm", col=WHITE)
    line_in(fr, "MILLION PEOPLE", 96, 398, t, 251.95, size=36, col=GOLD)
    words(fr, "8TH MOST", 92, 520, t, 252.85, stagger=0.08, size=96, col=GOLD, max_w=660)
    line_in(fr, "POPULOUS COUNTRY IN THE WORLD", 96, 606, t, 254.0, size=30, col=(244, 236, 220), max_w=700)
    apop(fr, cam, 90.41, 23.81, t, 251.3, 255.7, kind="chip", text="177 MILLION · 8TH MOST POPULOUS", col=GOLD,
         dx=140, dy=-120, size=24, icon="tab_users", gain=-2.2)
    return fr


SHOTS_B = [
    (130.25, 141.92, s13_1971),
    (141.92, 146.60, s14_bengals),
    (146.60, 156.32, s15_years),
    (156.32, 159.14, s16_look),
    (159.14, 176.08, s17_neighbours),
    (176.08, 188.92, s18_delta),
    (188.92, 196.72, s19_cht),
    (196.72, 207.02, s20_sundarbans),
    (207.02, 212.30, s21_stmartin),
    (212.30, 242.82, s22_climate),
    (242.82, 255.82, s23_how),
]
