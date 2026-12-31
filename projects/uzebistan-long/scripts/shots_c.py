#!/usr/bin/env python3
"""Shots S24–S34 (254.33–376.17 s): beneath the desert, cotton & the Aral Sea, the central question, how it operates."""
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
COPPER = (255, 168, 116)
LIME = (186, 240, 92)
GOLD_CORE = (255, 246, 210)
NEIGH5 = ["Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Afghanistan"]

AMU_DARYA = [(67.30, 37.25), (66.70, 37.45), (66.00, 37.70), (65.20, 38.00), (64.30, 38.35), (63.40, 38.85),
             (62.60, 39.50), (62.00, 40.20), (61.30, 40.90), (60.75, 41.45), (60.20, 42.00), (59.80, 42.60),
             (59.50, 43.20), (59.35, 43.75), (59.10, 44.30), (58.80, 44.80), (58.60, 45.10)]
SYR_DARYA = [(71.90, 40.35), (71.20, 40.45), (70.60, 40.55), (70.00, 40.45), (69.50, 40.30), (68.90, 40.25),
             (68.30, 40.45), (67.80, 40.80), (67.30, 41.20), (66.70, 41.75), (66.00, 42.20), (65.40, 42.75),
             (64.80, 43.20), (64.10, 43.55), (63.50, 43.90), (62.80, 44.30), (62.20, 44.75), (61.60, 45.30),
             (61.10, 45.90)]


# ================================================================== S24 254.33–260.92  beneath the desert floor
def s24_wealth(t, lt):
    cam = mcam("kyzylkum8", 62.5, 42.7, 8.30)
    fr = mapshot("kyzylkum8", cam, None, dark=0.34, l=0.88, lf=0.54, t=0.26, b=0.46, border_alpha=0.22,
                 clouds=0.3, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.2, cloud_lon=62.5, cloud_lat=42.7)
    hot_grade(fr, 0.22)
    # gold shimmer rising from beneath the sand
    rng = np.random.default_rng(5)
    for i in range(46):
        lon = 59.6 + rng.uniform(0, 5.4)
        lat = 40.9 + rng.uniform(0, 3.3)
        x, y = cam.project(lon, lat)
        ph = rng.uniform(0, 6.28)
        t0 = 255.2 + rng.uniform(0, 3.2)
        if t >= t0:
            a = sm(t, t0, t0 + 0.5) * (0.55 + 0.35 * math.sin((t - t0) * 2.6 + ph))
            yy = y - 46 * ease_out(ramp(t, t0, t0 + 2.4), 2.5)
            fill_circle(fr, float(x), float(yy), 4.6, (255, 226, 140), alpha=max(0.0, a) * 0.9, glow=10, glow_alpha=0.5)
    kicker(fr, "BENEATH THE DESERT FLOOR", 96, 160, t, 254.5, size=28)
    words(fr, "ASTONISHINGLY", 92, 300, t, 257.45, stagger=0.0, size=122, max_w=640)
    words(fr, "WEALTHY", 92, 424, t, 258.5, stagger=0.0, size=150, col=GOLD)
    line_in(fr, "UZBEKISTAN IS", 96, 368, t, 257.1, size=30, col=(244, 236, 220))
    return fr


# ================================================================== S25 260.92–273.71  Muruntau + uranium, copper, silver, gas
def s25_muruntau(t, lt):
    cam = mcam("muruntau12", 64.562, 41.532, 12.67)
    fr = mapshot("muruntau12", cam, None, dark=0.26, l=0.88, lf=0.54, t=0.24, b=0.46, borders=False,
                 clouds=0.0)
    # ring the open pit
    px, py = cam.project(64.557, 41.531)
    g = sm(t, 263.8, 264.4)
    a = g
    if a > 0.004:
        rr = 70 + 60 * ease_out(g, 2.0)
        ring(fr, px, py, rr, GOLD, 5.0, alpha=0.95 * a, glow=16, glow_alpha=0.6 * a)
        ring(fr, px, py, rr * 0.62, (255, 232, 180), 2.4, alpha=0.7 * a, glow=8, glow_alpha=0.35 * a)
    kicker(fr, "IT HOLDS SOME OF THE WORLD'S LARGEST GOLD DEPOSITS", 96, 156, t, 260.98, size=22)
    line_in(fr, "HOME TO THE FAMOUS", 96, 232, t, 262.98, size=30, col=(244, 236, 220))
    words(fr, "MURUNTAU", 92, 362, t, 264.35, stagger=0.06, size=128, max_w=640, col=GOLD)
    line_in(fr, "OPEN-PIT GOLD MINE", 96, 446, t, 266.35, size=38, col=WHITE)
    tag(fr, "URANIUM", 150, 548, t, 269.42, col=MINT, size=36, icon="tab_atom", anchor="lm")
    tag(fr, "COPPER", 150, 630, t, 270.85, col=COPPER, size=36, icon="custom_copper", anchor="lm")
    tag(fr, "SILVER", 424, 630, t, 271.2, col=ICE_C, size=36, icon="tab_diamond", anchor="lm")
    tag(fr, "NATURAL GAS", 150, 712, t, 272.3, col=SKY, size=36, icon="tab_flame", anchor="lm")
    line_in(fr, "ALONGSIDE MASSIVE RESERVES OF", 96, 500, t, 269.1, size=24, col=(230, 224, 210))
    return fr


# ================================================================== S26 273.71–287.09  gas reserves + backbone sectors
def s26_gas(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.80, cx=1370.0, cy=560.0)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.18, l=0.88, lf=0.54, t=0.26, b=0.44, border_alpha=0.24,
                 clouds=0.7, cloud_t=t, cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=64.6, cloud_lat=41.6)
    kicker(fr, "ESTIMATES PLACE ITS PROVEN NATURAL GAS RESERVES AROUND", 96, 158, t, 273.9, size=22, t1=280.0)
    counter(fr, 88, 356, t, 276.9, 1.3, 1.84, fmt="{:.2f}", size=224, anchor="lm", col=WHITE, t1=286.9)
    line_in(fr, "TRILLION CUBIC METERS", 96, 462, t, 278.55, size=42, col=SKY, t1=286.9)
    line_in(fr, "AND MINING, METALLURGY, TEXTILES & ENERGY FORM", 96, 524, t, 280.4, size=24, col=(240, 232, 216))
    for (t0, label, x, y, ic, col) in [(281.0, "MINING", 282, 596, "custom_goldbar", GOLD),
                                        (281.9, "METALLURGY", 668, 596, "tab_flame", HOT),
                                        (283.0, "TEXTILES", 282, 680, "tab_building-factory-2", LIME),
                                        (283.7, "ENERGY", 668, 680, "tab_bolt", SKY)]:
        tile(fr, x, y, 366, 76, ic, [label], col=col, t=t, t0=t0, size=36, gain=-2.6)
    line_in(fr, "THE BACKBONE OF ITS MODERN ECONOMY", 96, 766, t, 284.95, size=30, col=GOLD)
    apop(fr, cam, 58.3, 42.6, t, 276.95, 280.0, kind="chip", text="NATURAL GAS FIELDS", col=SKY, dx=-70, dy=-96,
         size=28, icon="tab_flame", gain=-2.2)
    return fr


# ================================================================== S27 287.09–301.37  white gold, irrigation, two rivers
def s27_cotton(t, lt):
    cam = mcam("uzb7", 63.2, 41.4, 6.42)
    fr = mapshot("uzb7", cam, GOLD_MAP, dark=0.24, l=0.88, lf=0.54, t=0.24, b=0.46, border_alpha=0.26,
                 clouds=0.35, cloud_t=t, cloud_amt=0.07, cloud_zoom=2.2, cloud_lon=63.2, cloud_lat=41.4)
    pa = sm(t, 295.35, 296.5)
    ps = sm(t, 295.8, 297.0)
    if pa > 0.004:
        ev(295.35, "riser", -9.0)
        draw_river(fr, cam, AMU_DARYA, color=(96, 198, 255), width=6.0, alpha=0.95, progress=pa, glow=16,
                   core=(226, 246, 255))
    if ps > 0.004:
        ev(295.8, "riser", -9.0)
        draw_river(fr, cam, SYR_DARYA, color=(120, 222, 255), width=6.0, alpha=0.95, progress=ps, glow=16,
                   core=(232, 248, 255))
    # cotton-field sparks along the irrigated belt
    rng = np.random.default_rng(11)
    if t >= 298.2:
        for i in range(28):
            lon = 60.2 + rng.uniform(0, 8.6)
            lat = 38.4 + rng.uniform(0, 3.4)
            t0 = 298.2 + rng.uniform(0, 1.5)
            if t >= t0:
                x, y = cam.project(lon, lat)
                a = sm(t, t0, t0 + 0.4)
                fill_circle(fr, float(x), float(y), 3.6, (220, 255, 190), alpha=0.75 * a, glow=7, glow_alpha=0.4 * a)
    kicker(fr, "ITS LAND IS ALSO FAMOUS FOR", 96, 158, t, 287.25, size=27)
    words(fr, "“WHITE GOLD”", 92, 300, t, 287.95, stagger=0.22, size=136, max_w=660, col=WHITE)
    tag(fr, "COTTON", 150, 392, t, 291.15, col=LIME, size=44, icon="tw_1f33e", anchor="lm")
    kicker(fr, "MASSIVE SOVIET-ERA IRRIGATION PROJECTS", 96, 486, t, 293.1, col=ICE_C, size=23)
    line_in(fr, "DIVERTED THE", 96, 548, t, 295.45, size=30, col=(240, 232, 216))
    tag(fr, "AMU DARYA", 150, 624, t, 295.75, col=SKY, size=34, icon="tab_droplet", anchor="lm")
    tag(fr, "SYR DARYA", 452, 624, t, 296.45, col=SKY, size=34, icon="tab_droplet", anchor="lm")
    line_in(fr, "TO TURN DESERT PLAINS INTO", 96, 710, t, 297.85, size=28, col=(240, 232, 216))
    tag(fr, "COTTON FIELDS", 150, 786, t, 299.5, col=LIME, size=34, icon="tab_plant-2", anchor="lm")
    apop(fr, cam, 60.9, 41.7, t, 295.9, 301.2, kind="chip", text="AMU DARYA", col=SKY, dx=-90, dy=86, size=26, gain=-2.4)
    apop(fr, cam, 65.3, 42.9, t, 296.6, 301.2, kind="chip", text="SYR DARYA", col=SKY, dx=96, dy=-90, size=26, gain=-2.4)
    return fr


# ================================================================== S28 301.37–311.55  the shrinking Aral Sea
def s28_aral(t, lt):
    cam = mcam("aral9", 59.35, 45.0, 8.75)
    fr = mapshot("aral9", cam, None, dark=0.24, l=0.88, lf=0.54, t=0.24, b=0.46, border_alpha=0.24,
                 clouds=0.25, cloud_t=t, cloud_amt=0.05, cloud_zoom=2.2, cloud_lon=59.35, cloud_lat=45.0)
    hot_grade(fr, 0.14)
    kicker(fr, "THAT CHOICE CREATED ONE OF THE PLANET'S", 96, 154, t, 301.55, size=24)
    words(fr, "MOST FAMOUS", 92, 270, t, 303.65, stagger=0.10, size=108, max_w=660)
    words(fr, "ENVIRONMENTAL", 92, 380, t, 304.05, stagger=0.0, size=104, max_w=660)
    words(fr, "DISASTERS", 92, 484, t, 305.15, stagger=0.0, size=108, max_w=660, col=(255, 214, 200))
    line_in(fr, "THE SHRINKING OF THE", 96, 566, t, 306.15, size=30, col=(240, 232, 216), t1=308.3)
    words(fr, "ARAL SEA", 92, 700, t, 306.75, stagger=0.10, size=142, col=SKY)
    tag(fr, "ONCE THE 4TH-LARGEST LAKE IN THE WORLD", 150, 576, t, 308.35, col=SKY, size=28, icon="tab_globe",
        anchor="lm", t1=311.45)
    apop(fr, cam, 58.95, 45.25, t, 306.3, 311.4, kind="chip", text="THE ARAL SEA", col=SKY, dx=100, dy=-90, size=30,
         gain=-2.2)
    return fr


# ================================================================== S29 311.55–320.29  Aralkum desert, ships, dust storms
def s29_aralkum(t, lt):
    cam = mcam("aral10", 59.15, 45.15, 9.70)
    fr = mapshot("aral10", cam, None, dark=0.22, l=0.88, lf=0.52, t=0.24, b=0.46, border_alpha=0.20,
                 clouds=0.25, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.3, cloud_lon=59.15, cloud_lat=45.15)
    hot_grade(fr, 0.16)
    # drifting dust streaks over the dry seabed
    if t >= 317.8:
        ad = sm(t, 317.8, 318.6)
        rng = np.random.default_rng(3)
        for i in range(22):
            yy = 150 + i * 36 + rng.uniform(-10, 10)
            x0 = (rng.uniform(0, 1) * 2300 + (t - 317.8) * 190) % 2300 - 200
            ln = rng.uniform(120, 300)
            glow_stroke(fr, [(x0, yy), (x0 + ln, yy - 8)], (255, 224, 190), 3.0, 0.34 * ad, 10, 0.22 * ad)
    kicker(fr, "IT DRIED INTO A", 96, 158, t, 311.7, size=27)
    words(fr, "TOXIC, SALTY", 92, 282, t, 311.95, stagger=0.18, size=124, max_w=660, col=(255, 226, 200))
    words(fr, "ARALKUM", 92, 400, t, 313.65, stagger=0.08, size=120, max_w=660, col=AMBER)
    line_in(fr, "DESERT", 96, 452, t, 314.5, size=40, col=AMBER)
    tag(fr, "RUSTED FISHING SHIPS ON DRY SAND", 150, 552, t, 315.65, col=AMBER, size=29, icon="tab_anchor", anchor="lm")
    tag(fr, "SEVERE DUST STORMS", 150, 634, t, 318.3, col=HOT, size=34, icon="tab_wind", anchor="lm")
    line_in(fr, "LEAVING BEHIND", 96, 500, t, 315.45, size=26, col=(240, 232, 216))
    apop(fr, cam, 59.75, 45.03, t, 318.35, 320.2, kind="chip", text="DUST STORMS", col=HOT, dx=100, dy=96, size=28,
         icon="tab_wind", gain=-2.2)
    return fr


# ================================================================== S30 320.29–326.73  Karakalpakstan
def s30_karakalpak(t, lt):
    cam = mcam("aral10", 59.05, 44.25, 9.18)
    fr = mapshot("aral10", cam, None, dark=0.28, l=0.88, lf=0.52, t=0.24, b=0.46, border_alpha=0.22,
                 clouds=0.2, cloud_t=t, cloud_amt=0.05, cloud_zoom=2.2, cloud_lon=59.05, cloud_lat=44.25)
    kicker(fr, "CHRONIC HEALTH & WATER CHALLENGES", 96, 158, t, 320.45, col=CORAL, size=25)
    line_in(fr, "FOR THE PEOPLE LIVING IN THE", 96, 258, t, 322.15, size=30, col=(240, 232, 216))
    words(fr, "KARAKALPAKSTAN", 92, 392, t, 323.15, stagger=0.05, size=114, max_w=660, col=WHITE)
    tag(fr, "AUTONOMOUS REGION", 150, 472, t, 323.95, col=GOLD, size=32, icon="tab_map-pin", anchor="lm")
    tag(fr, "MOYNAK · SHIP GRAVEYARD", 150, 560, t, 321.0, col=AMBER, size=27, icon="tab_anchor", anchor="lm", t1=326.4)
    apop(fr, cam, 59.03, 43.77, t, 320.55, 326.5, kind="chip", text="MOYNAK", col=AMBER, dx=120, dy=-90, size=30,
         icon="tab_anchor", gain=-2.2)
    return fr


# ================================================================== S31 326.73–342.87  the central question (globe)
CENTRAL_KEYS = [(326.73, 56.0, 36.0, 396.0, 1270.0, 552.0, 0.0),
                (332.9, 64.0, 41.0, 424.0, 1270.0, 552.0, 0.0),
                (342.87, 66.0, 42.0, 446.0, 1270.0, 552.0, 0.0)]


def s31_central(t, lt):
    fr, gc = gshot(t, CENTRAL_KEYS, phase=0.15, s=0.9, scale=1.0)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.26, line_w=4.4, glow=12, core=GOLD_CORE)
    for nm in NEIGH5:
        globe_country(fr, gc, nm, col=ICE_C, line_w=1.6, glow=3, alpha=0.35)
    kicker(fr, "AND THIS BRINGS US TO", 96, 158, t, 326.95, size=28)
    head(fr, "THE CENTRAL", 92, 284, t, 328.75, size=128, max_w=650)
    words(fr, "QUESTION", 92, 412, t, 329.55, stagger=0.0, size=140, max_w=650, col=GOLD)
    line_in(fr, "IN THE HEART OF UZBEKISTAN'S STORY", 96, 486, t, 330.4, size=27, col=(240, 232, 216), t1=331.3)
    line_in(fr, "IF A NATION SITS ON", 96, 540, t, 331.42, size=28, col=(240, 232, 216), t1=338.15)
    tag(fr, "BILLIONS IN GOLD", 150, 622, t, 333.05, col=GOLD, size=36, icon="custom_goldbar", anchor="lm", t1=338.15)
    tag(fr, "GAS", 150, 700, t, 335.95, col=SKY, size=36, icon="tab_flame", anchor="lm", t1=338.15)
    tag(fr, "ANCIENT CULTURAL WEALTH", 150, 778, t, 336.95, col=AMBER, size=36, icon="tab_building-arch", anchor="lm",
        t1=338.15)
    kicker(fr, "RIGHT IN THE MIDDLE OF EURASIA", 96, 640, t, 338.3, col=SKY, size=40, t1=342.6)
    return fr


# ================================================================== S32 342.87–351.21  the balancing act (two columns)
def s32_balance(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.35)
    fr = mapshot("uzb5", cam, None, dark=0.80, border_alpha=0.10, clouds=0.5, cloud_t=t, cloud_amt=0.07, cloud_zoom=2.3)
    kicker(fr, "SO WHY IS EVERYDAY LIFE STILL A", 96, 152, t, 342.95, size=27, bar=True)
    # centre the kicker manually (bar=False draws left-aligned at x)
    words(fr, "DELICATE BALANCING ACT", 960, 286, t, 343.75, stagger=0.16, size=126, anchor="mm", col=WHITE)
    # left: rapid modernization
    a, sc = panel(fr, 470, 610, 740, 420, t, 346.05, accent=GREEN_ACC, fill_alpha=0.92)
    if t >= 346.05:
        aa, ss = pop(t, 346.05, 0.30, 2.0)
        draw_badge(fr, 470, 512, "tab_trending-up", int(112 * ss), bg=GREEN_ACC, fg=INK, alpha=aa, border=6)
        draw_text(fr, "RAPID", 470, 648, "cond", 76, 900, fill=WHITE, anchor="mm", alpha=aa, shadow=0.7, sy=6, sblur=12)
        draw_text(fr, "MODERNIZATION", 470, 726, "cond", 72, 900, fill=GREEN_ACC, anchor="mm", alpha=aa, shadow=0.7, sy=6, sblur=12)
    # right: strict limits
    a2, sc2 = panel(fr, 1450, 610, 740, 420, t, 346.95, accent=CORAL, fill_alpha=0.92)
    if t >= 346.95:
        aa, ss = pop(t, 346.95, 0.30, 2.0)
        draw_text(fr, "STRICT LIMITS", 1450, 470, "cond", 76, 900, fill=WHITE, anchor="mm", alpha=aa, shadow=0.7, sy=6, sblur=12)
        for (t0, label, yy, col) in [(347.9, "SOCIAL", 560, CORAL), (349.0, "ENVIRONMENTAL", 648, AMBER),
                                      (350.05, "ECONOMIC", 736, GOLD)]:
            if t >= t0:
                ab, sb = pop(t, t0, 0.28, 2.0)
                ev(t0, "pop", -3.0)
                draw_chip(fr, label, 1450, yy, size=int(38 * sb), alpha=ab, scale=sb, fg=col, bg=(10, 15, 26),
                          bg_alpha=0.94, border=col, border_alpha=0.9, pad_x=26, pad_y=10, icon="tab_ban")
    return fr


# ================================================================== S33 351.21–362.49  how the country operates today
def s33_governance(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.80, cx=1370.0, cy=560.0)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.18, l=0.88, lf=0.54, t=0.26, b=0.44, border_alpha=0.24,
                 clouds=0.7, cloud_t=t, cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=64.6, cloud_lat=41.6)
    kicker(fr, "TO ANSWER THAT, LOOK AT HOW THE COUNTRY OPERATES TODAY", 96, 158, t, 351.42, size=22, t1=356.2)
    kicker(fr, "UZBEKISTAN IS A", 96, 158, t, 356.65, size=28)
    tcol(fr, 520, 268, [(356.95, "CONSTITUTIONAL REPUBLIC", "A constitutional order", "tab_scale-outline", GOLD),
                        (358.25, "STRONG PRESIDENTIAL SYSTEM", "A powerful executive", "tab_crown", AMBER),
                        (360.1, "TWO-CHAMBER PARLIAMENT", "A bicameral legislature", "tab_building-bank", ICE_C)],
         t, w=780, h=100, step=118, size=40, sub_size=23)
    return fr


# ================================================================== S34 362.49–376.17  opening: economy, Afrosiyob, tourists
def s34_opening(t, lt):
    cam = mcam("uzb7", 66.2, 40.6, 6.42)
    fr = mapshot("uzb7", cam, GOLD_MAP, dark=0.20, l=0.88, lf=0.54, t=0.24, b=0.46, border_alpha=0.26,
                 clouds=0.35, cloud_t=t, cloud_amt=0.07, cloud_zoom=2.2, cloud_lon=66.2, cloud_lat=40.6)
    # high-speed rail Tashkent -> Samarkand
    pr = sm(t, 369.45, 370.35)
    if pr > 0.004:
        ev(369.45, "riser", -8.0)
        arrow_ll(fr, cam, TASHKENT, SAMARKAND, bend=0.10, col=ICE_C, w=7.0, p=pr, arrow=True, glow=16, head=30,
                 core=(236, 248, 255))
    kicker(fr, "OVER THE PAST DECADE", 96, 158, t, 362.72, size=28)
    tcol(fr, 520, 262, [(364.15, "OPENING THE ECONOMY", "Foreign investment", "tab_briefcase", GOLD),
                        (366.85, "HIGH-SPEED RAIL", "Afrosiyob · Tashkent–Samarkand", "tab_train", ICE_C),
                        (372.85, "MILLIONS OF TOURISTS", "International arrivals", "tab_plane", MINT)],
         t, w=780, h=98, step=114, size=40, sub_size=23)
    apop(fr, cam, TASHKENT[0], TASHKENT[1], t, 368.95, 376.0, kind="chip", text="TASHKENT", col=ICE_C, dx=-120, dy=-106,
         size=30, gain=-2.4)
    apop(fr, cam, SAMARKAND[0], SAMARKAND[1], t, 370.3, 376.0, kind="chip", text="SAMARKAND", col=ICE_C, dx=-70, dy=110,
         size=30, gain=-2.4)
    apop(fr, cam, 67.95, 40.35, t, 370.05, 372.75, kind="chip", text="AFROSIYOB", col=ICE_C, dx=130, dy=-20, size=30,
         icon="tab_train", gain=-2.4)
    return fr


SHOTS_C = [
    (254.33, 260.92, s24_wealth),
    (260.92, 273.71, s25_muruntau),
    (273.71, 287.09, s26_gas),
    (287.09, 301.37, s27_cotton),
    (301.37, 311.55, s28_aral),
    (311.55, 320.29, s29_aralkum),
    (320.29, 326.73, s30_karakalpak),
    (326.73, 342.87, s31_central),
    (342.87, 351.21, s32_balance),
    (351.21, 362.49, s33_governance),
    (362.49, 376.17, s34_opening),
]
