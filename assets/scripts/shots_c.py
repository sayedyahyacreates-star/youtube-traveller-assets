#!/usr/bin/env python3
"""Shots S24–S36 (255.82–403.08 s): the central question, what lies underground,
soil and freshwater, silt and harvests, people and politics, culture and religion,
the cultural calendar, what people love, the global stage, and what people dislike."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shotkit import *  # noqa
from shots_b import OUTLINE  # noqa

HOT = (255, 150, 80)
ICE_C = (150, 208, 255)
GREEN_ACC = (140, 240, 170)
CORAL = (255, 126, 110)
AMBER = (255, 196, 110)
VIOLET = (196, 150, 255)
SKYB = (120, 200, 255)
GOLD_CORE = (255, 246, 210)
REDL = (255, 86, 78)


def _map(level, keys, t, cx, cy, ind=None, dark=0.20, l=0.87, lf=0.55, b=0.42, tt=0.26, clouds=0.5,
         cloud_amt=0.08, cloud_zoom=2.4):
    cam = wck(keys, t, level=level, cx=cx, cy=cy)
    fr = mapshot(level, cam, ind, dark=dark, l=l, lf=lf, t=tt, b=b, border_alpha=0.24, clouds=clouds, cloud_t=t,
                 cloud_amt=cloud_amt, cloud_zoom=cloud_zoom, cloud_lon=90.3, cloud_lat=23.6)
    return fr, cam


# ================================================================== S24 255.82–269.10  the central question
CAM24 = [(255.82, 90.32, 23.60, 7.86, 0.0), (269.10, 90.26, 23.64, 7.96, 0.0)]


def s24_question(t, lt):
    fr, cam = _map("bgd8", CAM24, t, 1280, 555, ind=GOLD_MAP, dark=0.26, l=0.84, lf=0.55, clouds=0.95,
                   cloud_amt=0.24)
    rain(fr, t, n=150, alpha=0.34)
    # ---- phase A: "central question of this video"
    kicker(fr, "THAT BRINGS US TO THE", 96, 150, t, 255.98, size=27, t1=259.12)
    words(fr, "CENTRAL", 92, 300, t, 256.50, stagger=0.07, size=150, col=WHITE, max_w=700, t1=259.12)
    words(fr, "QUESTION", 92, 450, t, 257.62, stagger=0.08, size=166, col=GOLD, max_w=760, t1=259.12)
    line_in(fr, "OF THIS VIDEO", 96, 560, t, 258.35, size=34, col=(244, 236, 220), t1=259.12)
    # ---- phase B: hazards and the two questions
    kicker(fr, "WHEN GEOGRAPHY DEALS A COUNTRY THIS MANY", 96, 150, t, 259.32, size=26)
    head(fr, "NATURAL HAZARDS", 92, 268, t, 262.05, size=112, col=CORAL, max_w=760)
    tag(fr, "CYCLONES", 1640, 286, t, 262.20, col=CORAL, size=25, icon="tab_cloud-storm", anchor="mm")
    tag(fr, "FLOODS", 1580, 376, t, 262.55, col=SKYB, size=25, icon="tab_cloud-rain", anchor="mm")
    tag(fr, "RIVER EROSION", 1680, 466, t, 262.85, col=AMBER, size=25, icon="tab_arrows-exchange",
        anchor="mm")
    tile(fr, 480, 470, 780, 108, "tab_trending-up", ["WHAT KEEPS IT GROWING?"], col=GOLD, t=t, t0=263.42,
         size=46)
    tile(fr, 480, 596, 780, 108, "tab_users", ["WHAT IS LIFE REALLY LIKE", "INSIDE ITS BORDERS?"], col=SKYB, t=t,
         t0=266.18, size=36, sub_size=25)
    return fr


# ================================================================== S25 269.10–275.80  underground and on top
CAM25 = [(269.10, 90.32, 23.60, 7.86, 0.0), (275.80, 90.30, 23.60, 7.92, 0.0)]


def s25_answer(t, lt):
    fr, cam = _map("bgd8", CAM25, t, 1280, 555, ind=GOLD_MAP, dark=0.24, l=0.86, lf=0.55, clouds=0.5,
                   cloud_amt=0.08)
    kicker(fr, "THE ANSWER STARTS WITH", 96, 150, t, 269.28, size=27)
    words(fr, "WHAT LIES", 92, 320, t, 269.95, stagger=0.08, size=138, col=WHITE, max_w=700)
    words(fr, "UNDERGROUND", 92, 465, t, 272.14, stagger=0.06, size=124, col=AMBER, max_w=780)
    line_in(fr, "AND WHAT FLOWS ON TOP", 96, 575, t, 273.70, size=36, col=SKYB, max_w=700)
    return fr


# ================================================================== S26 275.80–288.26  what lies underground
CAM26 = [(275.80, 90.30, 23.60, 7.88, 0.0), (288.26, 90.34, 23.62, 7.96, 0.0)]


def s26_resources(t, lt):
    fr, cam = _map("bgd8", CAM26, t, 1280, 555, ind=OUTLINE, dark=0.20, l=0.87, lf=0.55, clouds=0.45,
                   cloud_amt=0.07)
    # ---- phase A: what is NOT there
    kicker(fr, "BANGLADESH DOES NOT HAVE", 96, 150, t, 275.95, size=27, col=WHITE, t1=281.38)
    tile(fr, 480, 300, 800, 102, "tab_gas-station", ["NO VAST OIL FIELDS"], col=CORAL, t=t, t0=276.15, t1=281.38,
         size=46)
    tile(fr, 480, 424, 800, 102, "tab_pick", ["NO MASSIVE GOLD OR IRON MINES"], col=CORAL, t=t, t0=278.50,
         t1=281.38, size=42)
    # ---- phase B: gas and coal
    kicker(fr, "ITS MOST VALUABLE UNDERGROUND RESOURCES", 96, 150, t, 281.62, size=26)
    tile(fr, 480, 300, 800, 112, "tab_flame", ["NATURAL GAS"], col=AMBER, t=t, t0=283.74, size=52)
    tile(fr, 480, 434, 800, 112, "tab_pick", ["COAL"], col=GOLD, t=t, t0=284.78, size=52)
    return fr


# ================================================================== S27 288.26–296.58  alluvial soil & freshwater
CAM27 = [(288.26, 89.90, 23.30, 8.74, 0.0), (296.58, 89.86, 23.32, 8.84, 0.0)]


def s27_soil(t, lt):
    fr, cam = _map("bgd9", CAM27, t, 1280, 555, ind=OUTLINE, dark=0.20, l=0.87, lf=0.55, clouds=0.35,
                   cloud_amt=0.05)
    kicker(fr, "SOMETHING EVEN MORE FUNDAMENTAL", 96, 150, t, 288.42, size=27, col=WHITE)
    tile(fr, 480, 300, 800, 122, "tab_plant-2", ["ALLUVIAL SOIL", "EXTRAORDINARILY FERTILE"], col=GREEN_ACC,
         t=t, t0=290.50, size=52, sub_size=25)
    tile(fr, 480, 446, 800, 122, "tab_droplet", ["FRESHWATER", "ABUNDANT"], col=SKYB, t=t, t0=293.30, size=52,
         sub_size=25)
    return fr


# ================================================================== S28 296.58–306.32  silt, rice, jute, tea
CAM28 = [(296.58, 89.90, 23.30, 8.74, 0.0), (306.32, 89.86, 23.32, 8.84, 0.0)]


def s28_harvest(t, lt):
    fr, cam = _map("bgd9", CAM28, t, 1280, 555, ind=OUTLINE, dark=0.20, l=0.87, lf=0.55, clouds=0.35,
                   cloud_amt=0.05)
    # ---- phase A: silt across the floodplains
    kicker(fr, "THOSE RIVERS DEPOSIT NUTRIENT-RICH", 96, 150, t, 296.72, size=26, t1=300.72)
    words(fr, "SILT", 92, 340, t, 298.78, stagger=0.05, size=176, col=AMBER, max_w=520, t1=300.72)
    line_in(fr, "ACROSS THE FLOODPLAINS", 96, 468, t, 299.10, size=36, col=(244, 236, 220), t1=300.72)
    # ---- phase B: harvests
    kicker(fr, "ALLOWING FARMERS TO GROW MASSIVE", 96, 150, t, 300.90, size=26)
    words(fr, "HARVESTS OF", 92, 258, t, 301.60, stagger=0.07, size=100, col=WHITE, max_w=700)
    tile(fr, 480, 384, 760, 100, "tab_wheat", ["RICE"], col=GOLD, t=t, t0=302.88, size=48)
    tile(fr, 480, 496, 760, 100, "tab_plant-2", ["JUTE"], col=GREEN_ACC, t=t, t0=304.62, size=48)
    tile(fr, 480, 608, 760, 100, "tab_leaf", ["TEA"], col=(110, 240, 185), t=t, t0=305.10, size=48)
    return fr


# ================================================================== S29 306.32–318.32  people engine + republic
CAM29 = [(306.32, 90.30, 23.60, 7.88, 0.0), (318.32, 90.34, 23.62, 7.96, 0.0)]


def s29_people(t, lt):
    fr, cam = _map("bgd8", CAM29, t, 1280, 555, ind=GOLD_MAP, dark=0.22, l=0.86, lf=0.55, clouds=0.5,
                   cloud_amt=0.08)
    # ---- phase A: biggest engine
    kicker(fr, "ABOVE GROUND", 96, 150, t, 306.45, size=27, t1=311.10)
    words(fr, "THE BIGGEST ENGINE", 92, 320, t, 307.60, stagger=0.07, size=108, col=WHITE, max_w=780,
          t1=311.10)
    words(fr, "IS ITS PEOPLE", 92, 475, t, 309.35, stagger=0.08, size=132, col=GOLD, max_w=780, t1=311.10)
    # ---- phase B: structure of government
    kicker(fr, "BANGLADESH IS STRUCTURED AS A", 96, 146, t, 311.22, size=26)
    tcol(fr, 492, 246, [(311.95, "UNITARY", "ONE CENTRAL GOVERNMENT", "tab_building-bank", GOLD),
                        (313.35, "MULTIPARTY", "MANY POLITICAL PARTIES", "tab_flag", SKYB),
                        (315.12, "REPUBLIC", "AN ELECTED HEAD OF STATE", "tab_building-arch", ICE_C),
                        (315.95, "SINGLE-HOUSE PARLIAMENT", "ONE LEGISLATIVE CHAMBER", "tab_gavel", GREEN_ACC)],
         t, w=800, h=88, step=98, size=36, sub_size=22)
    return fr


# ================================================================== S30 318.32–329.70  Bengali & West Bengal
CAM30 = [(318.32, 88.90, 23.90, 7.30, 0.0), (329.70, 88.90, 23.90, 7.22, 0.0)]


def s30_bengali(t, lt):
    fr, cam = _map("bgd7", CAM30, t, 1170, 555, ind=GOLD_MAP, dark=0.20, l=0.86, lf=0.54, clouds=0.45,
                   cloud_amt=0.07)
    kicker(fr, "CULTURALLY & LINGUISTICALLY", 96, 146, t, 318.45, size=26, t1=329.56)
    line_in(fr, "THE VAST MAJORITY OF CITIZENS ARE", 96, 218, t, 320.30, size=27, col=(244, 236, 220),
            max_w=700, t1=329.56)
    words(fr, "BENGALI", 92, 356, t, 320.55, stagger=0.07, size=166, col=GOLD, max_w=760, t1=329.56)
    tag(fr, "SHARED HISTORY", 140, 482, t, 323.35, col=SKYB, size=31, icon="tab_history", anchor="lm",
        t1=329.56)
    tag(fr, "SHARED CUISINE", 140, 550, t, 324.65, col=AMBER, size=31, icon="tab_cup", anchor="lm", t1=329.56)
    tag(fr, "SHARED LANGUAGE", 140, 618, t, 325.40, col=ICE_C, size=31, icon="tab_book", anchor="lm",
        t1=329.56)
    line_in(fr, "CLOSE ROOTS WITH PEOPLE IN THE NEIGHBORING", 96, 690, t, 326.45, size=23,
            col=(244, 236, 220), max_w=700)
    line_in(fr, "INDIAN STATE OF", 96, 728, t, 328.55, size=23, col=(244, 236, 220))
    words(fr, "WEST BENGAL", 92, 800, t, 328.62, stagger=0.07, size=76, col=SKYB, max_w=640)
    # map highlight for West Bengal
    pw = sm(t, 326.30, 327.05)
    if pw > 0.004:
        state_ring(fr, cam, "West Bengal", col=SKYB, fill_a=0.16, outline_a=0.95, lw=3.2, progress=pw)
    apop(fr, cam, KOLKATA[0], KOLKATA[1], t, 326.55, 329.60, kind="chip", text="WEST BENGAL · INDIA", col=SKYB,
         dx=-160, dy=80, size=23, icon="tab_map-pin", gain=-2.6)
    return fr


# ================================================================== S31 329.70–343.04  religion & communities
CAM31 = [(329.70, 90.30, 23.62, 7.88, 0.0), (343.04, 90.38, 23.64, 7.96, 0.0)]


def s31_religion(t, lt):
    fr, cam = _map("bgd8", CAM31, t, 1280, 555, ind=GOLD_MAP, dark=0.22, l=0.86, lf=0.55, clouds=0.5,
                   cloud_amt=0.08)
    # ---- phase A: predominantly Muslim
    kicker(fr, "IN TERMS OF RELIGION", 96, 150, t, 329.85, size=27, t1=334.08)
    head(fr, "PREDOMINANTLY", 92, 292, t, 332.15, size=76, col=WHITE, max_w=700, t1=334.08)
    words(fr, "MUSLIM", 92, 446, t, 332.75, stagger=0.07, size=176, col=GOLD, max_w=760, t1=334.08)
    # ---- phase B: minorities and indigenous communities
    kicker(fr, "WITH SIGNIFICANT", 96, 146, t, 334.35, size=27, col=WHITE)
    tag(fr, "HINDU", 140, 250, t, 334.45, col=AMBER, size=38, icon="tw_1f6d5", anchor="lm")
    tag(fr, "BUDDHIST", 140, 330, t, 336.05, col=GOLD, size=38, icon="tw_2638", anchor="lm")
    tag(fr, "CHRISTIAN", 140, 410, t, 336.95, col=SKYB, size=38, icon="tw_1f54b", anchor="lm")
    tag(fr, "INDIGENOUS COMMUNITIES", 140, 504, t, 338.30, col=GREEN_ACC, size=32, icon="tab_users",
        anchor="lm")
    line_in(fr, "PARTICULARLY IN THE", 96, 594, t, 340.35, size=25, col=(244, 236, 220))
    words(fr, "CHITTAGONG HILL TRACTS", 92, 676, t, 340.48, stagger=0.05, size=58, col=GREEN_ACC, max_w=780)
    k = sm(t, 340.30, 340.60)
    if k > 0.004:
        x, y = cam.project(92.35, 22.55)
        pulse_marker(fr, x, y, r0=16, color=GREEN_ACC, t=t, alpha=k, ringmax=64)
    return fr


# ================================================================== S32 343.04–359.34  calendar & restrictions
def calendar_strip(fr, x, y, cw, ch, t, dots, alpha=1.0):
    months = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
    if alpha <= 0.004:
        return
    base = sm(t, 346.20, 346.80) * alpha
    for i, m in enumerate(months):
        x0 = x + i * cw
        cx = x0 + cw / 2
        pts = rrect_pts(x0 + 3, y, x0 + cw - 3, y + ch, 10)
        fill_poly(fr, pts, (226, 232, 244), alpha=0.05 * base)
        glow_stroke(fr, pts, (226, 232, 244), 2.2, alpha=0.30 * base, closed=True, glow=0.0, glow_alpha=0.0)
        draw_text(fr, m, cx, y + ch - 22, "inter", 22, 800, fill=(226, 232, 244), anchor="mm",
                  alpha=0.62 * base)
    for (mi, _slot, col, t0) in dots:
        k = sm(t, t0, t0 + 0.30) * alpha
        if k <= 0.004:
            continue
        cx = x + mi * cw + cw / 2
        cy = y + 18
        fill_circle(fr, cx, cy, 8.0, col, alpha=k, glow=10, glow_alpha=0.55 * k)
    return


CAL_DOTS = [(1, 0, AMBER, 348.05), (4, 0, AMBER, 348.25),
            (3, 0, GREEN_ACC, 348.85), (6, 0, GREEN_ACC, 349.05),
            (5, 0, SKYB, 349.65), (8, 0, SKYB, 349.85),
            (2, 0, CORAL, 350.35), (7, 0, CORAL, 350.50), (11, 0, CORAL, 350.65),
            (0, 0, GOLD, 349.30), (9, 0, AMBER, 350.00), (10, 0, GREEN_ACC, 350.20)]


def s32_calendar(t, lt):
    fr, cam = wbg(t, "bgd8", 90.30, 23.60, 7.90, cx=1280, cy=555, ind=GOLD_MAP, dark=0.42, l=0.86, lf=0.58,
                  clouds=0.5, cloud_amt=0.10)
    fa = 1.0 - sm(t, 351.46, 351.70)
    # ---- phase A: cultural calendar
    kicker(fr, "RELIGIOUS DIVERSITY IN ITS", 96, 146, t, 343.20, size=26, t1=351.66)
    head(fr, "CULTURAL CALENDAR", 92, 252, t, 345.95, size=96, col=GOLD, max_w=800, t1=351.66)
    calendar_strip(fr, 92, 356, 64, 80, t, CAL_DOTS, alpha=fa)
    kicker(fr, "MAJOR FESTIVALS FROM DIFFERENT TRADITIONS", 96, 500, t, 347.95, size=25, col=WHITE,
           t1=351.66)
    line_in(fr, "ARE WIDELY OBSERVED", 96, 556, t, 350.05, size=34, col=GOLD, t1=351.66)
    # ---- phase B: tensions and restrictions
    kicker(fr, "THOUGH", 96, 146, t, 351.85, size=27, col=AMBER)
    tile(fr, 480, 300, 800, 100, "tab_alert-triangle", ["SOCIAL TENSIONS"], col=AMBER, t=t, t0=352.95, size=46)
    tile(fr, 480, 420, 800, 100, "tab_gavel", ["LEGAL RESTRICTIONS"], col=CORAL, t=t, t0=354.12, size=46)
    tile(fr, 480, 554, 800, 118, "tab_speakerphone", ["CERTAIN FORMS OF EXPRESSION", "& MEDIA"], col=CORAL,
         t=t, t0=355.05, size=38, sub_size=26)
    line_in(fr, "STILL EXIST IN PRACTICE", 96, 706, t, 357.25, size=38, col=WHITE)
    return fr


# ================================================================== S33 359.34–367.02  what people love (intro)
CAM33 = [(359.34, 90.32, 23.58, 7.88, 0.0), (367.02, 90.30, 23.60, 7.96, 0.0)]


def s33_love_intro(t, lt):
    fr, cam = _map("bgd8", CAM33, t, 1280, 555, ind=GOLD_MAP, dark=0.22, l=0.86, lf=0.55, clouds=0.6,
                   cloud_amt=0.10)
    kicker(fr, "WHEN YOU ASK WHAT PEOPLE", 96, 150, t, 359.48, size=27, t1=363.05)
    words(fr, "LOVE", 92, 340, t, 361.05, stagger=0.05, size=184, col=GOLD, max_w=620, t1=363.05)
    line_in(fr, "ABOUT LIVING IN BANGLADESH", 96, 470, t, 361.95, size=34, col=(244, 236, 220), max_w=740,
            t1=363.05)
    kicker(fr, "THE ANSWERS ARE ALMOST ALWAYS", 96, 150, t, 363.25, size=27, col=WHITE)
    words(fr, "HUMAN & SENSORY", 92, 360, t, 364.72, stagger=0.08, size=122, col=GOLD, max_w=800)
    return fr


# ================================================================== S34 367.02–382.26  the five loves
def s34_love_list(t, lt):
    fr, cam = wbg(t, "bgd8", 90.30, 23.60, 7.90, cx=1280, cy=555, ind=GOLD_MAP, dark=0.24, l=0.84, lf=0.56,
                  clouds=0.55, cloud_amt=0.10)
    tcol(fr, 500, 248, [(367.15, "WARMTH & HOSPITALITY", "THE SPIRIT OF LOCAL COMMUNITIES", "tab_heart-handshake", CORAL),
                        (370.45, "LANGUAGE & POETRY", "A DEEP SOURCE OF BENGALI PRIDE", "tab_feather", GOLD),
                        (374.20, "STREET FOOD & TEA CULTURE", "A VIBRANT PART OF DAILY LIFE", "tab_cup", AMBER),
                        (377.12, "LUSH GREEN LANDSCAPES", "AFTER THE MONSOON", "tab_leaf", GREEN_ACC),
                        (379.42, "THE SUNDARBANS", "THE ICONIC MANGROVE FOREST", "tw_1f30a", SKYB)],
         t, w=840, h=94, step=106, size=38, sub_size=21)
    return fr


# ================================================================== S35 382.26–395.48  the global stage
GLOBAL_KEYS = [(382.26, 88.0, 20.0, 500.0, 1280.0, 548.0, 0.0),
               (386.30, 74.0, 20.0, 640.0, 1270.0, 548.0, 0.0),
               (395.48, 72.0, 20.0, 660.0, 1270.0, 548.0, 0.0)]
GLOBAL_ARCS = [((10.0, 48.0), -0.24, 386.55), ((45.0, 25.0), -0.16, 387.15), ((115.0, 30.0), 0.20, 387.75),
               ((140.0, -25.0), 0.26, 388.35)]


def s35_global(t, lt):
    fr, gc = gshot(t, GLOBAL_KEYS, phase=0.35, s=0.9, scale=1.0)
    globe_country(fr, gc, "India", col=(190, 200, 220), line_w=1.6, glow=3, alpha=0.32, core=(236, 240, 250))
    globe_country(fr, gc, "Bangladesh", col=GOLD, fill_a=0.34, line_w=4.0, glow=12, core=GOLD_CORE)
    scrim(fr, "l", 0.88, 0.56)
    gflag(fr, gc, 90.41, 23.81, "bangladesh", "BANGLADESH", t=t, t0=382.5, t1=395.4, col=GOLD,
          role="bottom", dy=8, flag_size=56, size=24)
    for (pt, bend, t0) in GLOBAL_ARCS:
        garc(fr, gc, (90.41, 23.81), pt, bend=bend, col=GOLD, t=t, t0=t0, dur=0.85, w=4.2, arrow=True,
             dash=16, gap=11, gain=-8.0)
    # ---- phase A: best known for two things
    kicker(fr, "ON THE GLOBAL STAGE", 96, 150, t, 382.40, size=27, t1=385.98)
    words(fr, "BEST KNOWN", 92, 300, t, 383.95, stagger=0.08, size=128, col=WHITE, max_w=700, t1=385.98)
    words(fr, "FOR TWO THINGS", 92, 445, t, 384.70, stagger=0.07, size=116, col=GOLD, max_w=760, t1=385.98)
    # ---- phase B: garments & microfinance
    tile(fr, 500, 290, 840, 110, "tab_building-factory-2", ["READY-MADE GARMENTS & TEXTILES"], col=GOLD,
         t=t, t0=386.10, size=40)
    tag(fr, "SUPPLIES MAJOR BRANDS AROUND THE WORLD", 140, 400, t, 389.20, col=WHITE, size=27,
        icon="tab_globe", anchor="lm")
    tile(fr, 500, 540, 840, 110, "tab_coins", ["MICROFINANCE & NGO INNOVATION"], col=GREEN_ACC, t=t,
         t0=392.50, size=42)
    return fr


# ================================================================== S36 395.48–403.08  what people dislike (intro)
CAM36 = [(395.48, 90.30, 23.60, 7.86, 0.0), (403.08, 90.28, 23.62, 7.94, 0.0)]


def s36_dislike_intro(t, lt):
    fr, cam = _map("bgd8", CAM36, t, 1280, 555, ind=GOLD_MAP, dark=0.30, l=0.84, lf=0.56, clouds=1.0,
                   cloud_amt=0.30)
    rain(fr, t, n=170, alpha=0.42)
    kicker(fr, "WHEN YOU ASK WHAT PEOPLE", 96, 150, t, 395.62, size=27, t1=398.85)
    words(fr, "DISLIKE", 92, 350, t, 396.55, stagger=0.05, size=146, col=CORAL, max_w=700, t1=398.85)
    line_in(fr, "— OR WHAT THEY HAVE SUFFERED FROM THE MOST —", 96, 470, t, 398.98, size=26,
            col=(244, 236, 220), max_w=780, t1=401.22)
    words(fr, "THE REALITY IS", 92, 360, t, 401.35, stagger=0.07, size=88, col=WHITE, max_w=700)
    words(fr, "STRAIGHTFORWARD", 92, 480, t, 401.92, stagger=0.05, size=118, col=CORAL, max_w=800)
    return fr


SHOTS_C = [
    (255.82, 269.10, s24_question),
    (269.10, 275.80, s25_answer),
    (275.80, 288.26, s26_resources),
    (288.26, 296.58, s27_soil),
    (296.58, 306.32, s28_harvest),
    (306.32, 318.32, s29_people),
    (318.32, 329.70, s30_bengali),
    (329.70, 343.04, s31_religion),
    (343.04, 359.34, s32_calendar),
    (359.34, 367.02, s33_love_intro),
    (367.02, 382.26, s34_love_list),
    (382.26, 395.48, s35_global),
    (395.48, 403.08, s36_dislike_intro),
]
