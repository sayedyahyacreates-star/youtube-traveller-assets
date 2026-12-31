#!/usr/bin/env python3
"""Shots S01–S12 (0.00–130.25 s): the hook, 177M on 147,570 km², three rivers, the questions,
Bengal, 1947, the Radcliffe Line, two halves of Pakistan."""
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

# illustrative trace of the 1947 Radcliffe Line through Bengal (West Bengal / East Bengal)
RADCLIFFE = [(88.20, 26.65), (88.26, 26.20), (88.30, 25.70), (88.36, 25.20), (88.48, 24.75), (88.62, 24.30),
             (88.78, 23.85), (88.90, 23.40), (88.98, 22.95), (89.06, 22.50), (89.14, 22.05), (89.28, 21.60),
             (89.48, 21.15), (89.72, 20.72)]


# ================================================================== S01 0.00–7.90  space -> tilted Earth -> BANGLADESH
def s01_open(t, lt):
    fr = sp.space_intro(t)
    scrim(fr, "l", 0.46, 0.52)
    kicker(fr, "IMAGINE TAKING MORE THAN HALF THE POPULATION OF THE UNITED STATES", 96, 150, t, 2.35, size=24)
    words(fr, "BANGLADESH", 92, 332, t, 2.95, stagger=0.07, size=176, col=WHITE, max_w=980)
    line_in(fr, "AND PLACING EVERY SINGLE PERSON", 96, 428, t, 4.3, size=28, col=(240, 232, 216))
    tag(fr, "INSIDE ONE SMALL PATCH OF LAND", 150, 520, t, 6.95, col=GOLD, size=34, icon="tab_map-pin", anchor="lm")
    return fr


# ================================================================== S02 7.90–13.30  size of Iowa, 40% of Germany
def s02_iowa(t, lt):
    fr = sp.intro_earth(t)
    scrim(fr, "l", 0.46, 0.52)
    kicker(fr, "A PATCH OF LAND ROUGHLY THE SIZE OF", 96, 150, t, 8.1, size=26)
    words(fr, "IOWA", 92, 318, t, 9.3, stagger=0.09, size=190, col=WHITE)
    line_in(fr, "— OR ABOUT —", 96, 408, t, 11.3, size=28, col=(240, 232, 216))
    words(fr, "40% THE SIZE OF GERMANY", 92, 520, t, 11.85, stagger=0.06, size=96, col=GOLD, max_w=760)
    return fr


# ================================================================== S03 13.30–24.60  three Himalayan rivers, underwater
def s03_rivers(t, lt):
    fr = sp.intro_earth(t)
    scrim(fr, "l", 0.48, 0.52)
    scrim(fr, "b", 0.30, 0.34)
    kicker(fr, "THIS LAND SITS DIRECTLY AT THE MOUTH OF", 96, 150, t, 13.8, size=26)
    head(fr, "THREE MASSIVE", 92, 296, t, 16.4, size=136, max_w=780)
    head(fr, "HIMALAYAN RIVERS", 92, 432, t, 17.65, size=136, max_w=780, col=GOLD)
    line_in(fr, "HUGE PARTS OF IT DISAPPEAR", 96, 528, t, 20.7, size=32, col=(224, 240, 255))
    words(fr, "UNDERWATER", 92, 664, t, 21.6, stagger=0.08, size=150, col=SKYB, max_w=820)
    tag(fr, "EVERY SINGLE SUMMER", 150, 760, t, 23.2, col=SKYB, size=32, icon="tab_cloud-rain", anchor="lm")
    return fr


# ================================================================== S04 24.60–29.85  on paper, impossible
def s04_impossible(t, lt):
    fr = sp.intro_earth(t)
    scrim(fr, "l", 0.50, 0.56)
    kicker(fr, "ON PAPER", 96, 152, t, 25.1, size=30)
    words(fr, "IMPOSSIBLE", 92, 330, t, 26.3, stagger=0.09, size=176, col=CORAL, max_w=960)
    line_in(fr, "TO BUILD A THRIVING MODERN NATION HERE", 96, 446, t, 28.0, size=32, col=WHITE, max_w=900)
    return fr


# ================================================================== S05 29.85–36.45  yet it is not only surviving
def s05_surviving(t, lt):
    fr, cam = wbg(t, "bgd7", 90.35, 23.7, 7.06, ind=GOLD_MAP, dark=0.18, l=0.86, lf=0.56)
    kicker(fr, "YET BANGLADESH IS", 96, 150, t, 30.1, size=30)
    head(fr, "NOT ONLY", 92, 278, t, 30.45, size=120, col=WHITE)
    head(fr, "SURVIVING", 92, 410, t, 31.3, size=144, col=GOLD)
    line_in(fr, "IT IS ONE OF THE LARGEST", 96, 516, t, 33.3, size=30, col=(244, 236, 220))
    words(fr, "CLOTHING EXPORTERS", 92, 640, t, 34.2, stagger=0.07, size=104, max_w=820, col=WHITE)
    line_in(fr, "ON THE ENTIRE PLANET", 96, 722, t, 35.45, size=30, col=GOLD)
    return fr


# ================================================================== S06 36.45–47.60  177 million on 147,570 km²
def s06_numbers(t, lt):
    fr, cam = wbg(t, "bgd7", 90.35, 23.7, 7.06, ind=GOLD_MAP, dark=0.18, l=0.88, lf=0.58)
    kicker(fr, "A POPULATION OF ROUGHLY", 96, 140, t, 36.65, size=26)
    counter(fr, 92, 300, t, 36.8, 1.1, 177, fmt="{:,.0f}", size=200, anchor="lm", col=WHITE)
    line_in(fr, "MILLION PEOPLE", 100, 392, t, 37.6, size=38, col=GOLD)
    kicker(fr, "LIVING ON JUST", 96, 472, t, 40.7, col=(244, 236, 220), size=26)
    counter(fr, 92, 614, t, 40.8, 1.6, 147570, fmt="{:,.0f}", size=150, anchor="lm", col=WHITE)
    line_in(fr, "SQUARE KILOMETERS", 100, 700, t, 42.6, size=38, col=GOLD)
    apop(fr, cam, 90.41, 23.81, t, 37.7, 47.4, kind="chip", text="177M PEOPLE · 147,570 km²", col=GOLD, dx=150, dy=-170,
         size=28, icon="tab_users", gain=-2.0)
    return fr


# ================================================================== S07 47.60–60.80  two questions
def s07_questions(t, lt):
    fr, cam = wbg(t, "bgd8", 90.35, 23.85, 7.32, ind=GOLD_MAP, dark=0.20, l=0.86, lf=0.54)
    kicker(fr, "TWO QUESTIONS", 96, 150, t, 47.8, size=28)
    tile(fr, 470, 288, 780, 112, "tab_users", ["PACKED & WATER-LOGGED", "HOW DID SO MANY PEOPLE END UP HERE?"], col=SKYB,
         t=t, t0=48.1, t1=52.95, size=46, sub_size=23)
    tile(fr, 470, 288, 780, 112, "tab_mountain", ["ALMOST NO MOUNTAINS", "A FLAT DELTA WITH NO HIGHLANDS"], col=ICE_C,
         t=t, t0=53.15, size=46, sub_size=23)
    tile(fr, 470, 408, 780, 112, "tab_cloud-rain", ["CONSTANT SEASONAL FLOODS", "HUGE AREAS UNDERWATER EVERY YEAR"],
         col=SKYB, t=t, t0=54.6, size=46, sub_size=23)
    tile(fr, 470, 528, 780, 112, "tab_trending-up", ["SO HOW DOES IT KEEP", "MOVING FORWARD?"], col=GREEN_ACC,
         t=t, t0=56.6, size=46, sub_size=23)
    apop(fr, cam, 90.30, 24.15, t, 48.3, 60.6, kind="chip", text="BANGLADESH", col=GOLD, dx=-40, dy=-150, size=32,
         icon="tab_map-pin", gain=-2.0)
    return fr


# ================================================================== S08 60.80–78.10  how the borders were drawn; Bengal
def s08_bengal(t, lt):
    fr, cam = wbg(t, "bgd8", 90.2, 24.0, 7.3, ind=GOLD_MAP, dark=0.20, l=0.86, lf=0.56)
    kicker(fr, "TO UNDERSTAND BANGLADESH — START WITH ITS BORDERS", 96, 150, t, 61.25, size=24, t1=65.6)
    line_in(fr, "HOW ITS BORDERS", 96, 262, t, 63.35, size=44, col=WHITE, t1=65.6)
    line_in(fr, "WERE DRAWN", 96, 322, t, 63.9, size=44, col=GOLD, t1=65.6)
    kicker(fr, "FOR CENTURIES THIS REGION WAS KNOWN AS", 96, 150, t, 65.8, size=25, t1=72.6)
    words(fr, "BENGAL", 92, 312, t, 67.1, stagger=0.08, size=184, col=GOLD, t1=72.6)
    line_in(fr, "ONE OF THE WEALTHIEST AGRICULTURAL &", 96, 414, t, 69.9, size=26, col=(244, 236, 220), t1=72.6)
    line_in(fr, "TEXTILE HUBS IN HISTORY", 96, 456, t, 70.6, size=26, col=GOLD, t1=72.6)
    tcol(fr, 430, 566, [(72.95, "BENGAL SULTANATE", None, "tab_crown", GOLD),
                        (74.25, "MUGHAL EMPIRE", None, "tab_building-arch", AMBER),
                        (76.4, "BRITISH RULE", None, "tab_flag", CORAL)], t, w=700, h=88, step=102, size=46, t1=78.0)
    apop(fr, cam, 89.7, 24.85, t, 65.95, 72.7, kind="chip", text="BENGAL · HISTORIC REGION (ILLUSTRATIVE)", col=GOLD,
         dx=40, dy=-160, size=24, icon="tab_map", gain=-2.0)
    return fr


# ================================================================== S09 78.10–86.00  1947, Indian Independence Act
def s09_1947(t, lt):
    fr, cam = wbg(t, "bgd7", 90.35, 23.7, 7.06, ind=GOLD_MAP, dark=0.28, l=0.88, lf=0.56)
    kicker(fr, "THAT CHANGED IN THE SUMMER OF", 96, 150, t, 78.3, size=26)
    words(fr, "1947", 92, 350, t, 80.2, stagger=0.0, size=236, col=GOLD)
    tag(fr, "INDIAN INDEPENDENCE ACT", 150, 492, t, 82.9, col=ICE_C, size=34, icon="tab_gavel", anchor="lm")
    line_in(fr, "BRITISH RULE WAS SET TO END IN AUGUST", 96, 566, t, 84.4, size=28, col=WHITE, max_w=720)
    return fr


# ================================================================== S10 86.00–106.15  Cyril Radcliffe draws the line
def s10_radcliffe(t, lt):
    fr, cam = wbg(t, "bgd8", 90.0, 23.9, 7.25, ind=GOLD_MAP, dark=0.22, l=0.86, lf=0.56)
    kicker(fr, "A BRITISH LAWYER NAMED", 96, 150, t, 86.45, size=26, t1=94.2)
    words(fr, "CYRIL RADCLIFFE", 92, 300, t, 87.45, stagger=0.06, size=116, col=WHITE, max_w=700, t1=94.2)
    kicker(fr, "BROUGHT IN TO CHAIR THE BOUNDARY COMMISSIONS", 96, 386, t, 89.55, size=25, gain=-5.0, t1=94.2)
    kicker(fr, "TO DIVIDE THE SUBCONTINENT INTO INDIA & PAKISTAN", 96, 438, t, 91.75, size=25, col=ICE_C, gain=-5.0, t1=94.2)
    # illustrative line tracing the Radcliffe Line through Bengal
    pm = sm(t, 96.0, 98.4)
    if pm > 0.004:
        ev(96.0, "whoosh", -6.0)
        poly_ll(fr, cam, RADCLIFFE, col=REDL, w=7.0, p=pm, alpha=0.96, glow=18, dash=26, gap=12, phase=-t * 26.0,
                core=(255, 226, 210))
    kicker(fr, "IN JUST A FEW WEEKS", 96, 150, t, 94.4, col=CORAL, size=28)
    line_in(fr, "THE RADCLIFFE LINE SLICED", 96, 220, t, 95.9, size=30, col=WHITE)
    line_in(fr, "STRAIGHT THROUGH BENGAL", 96, 264, t, 97.6, size=30, col=GOLD)
    tag(fr, "EAST BENGAL", 150, 356, t, 100.15, col=GOLD, size=36, icon="tab_map-pin", anchor="lm")
    tag(fr, "LATER CALLED EAST PAKISTAN", 150, 434, t, 102.4, col=AMBER, size=30, icon="tab_arrow-right", anchor="lm")
    line_in(fr, "BASED LARGELY ON CONTIGUOUS", 96, 524, t, 103.55, size=27, col=(244, 236, 220))
    line_in(fr, "MUSLIM-MAJORITY DISTRICTS", 96, 566, t, 104.3, size=27, col=GOLD)
    apop(fr, cam, 88.55, 24.9, t, 96.6, 106.0, kind="chip", text="RADCLIFFE LINE · ILLUSTRATIVE TRACE", col=REDL, dx=-170,
         dy=-120, size=23, icon="tab_target", gain=-2.0)
    apop(fr, cam, 90.9, 23.3, t, 100.3, 106.0, kind="chip", text="EAST BENGAL → EAST PAKISTAN", col=GOLD, dx=120, dy=120,
         size=25, icon="tab_flag", gain=-2.0)
    return fr


# ================================================================== S11 106.15–117.60  August 17; cut through everything
def s11_august(t, lt):
    fr, cam = wbg(t, "bgd9", 90.0, 23.9, 7.95, ind=GOLD_MAP, dark=0.22, l=0.86, lf=0.56)
    pm = 1.0
    poly_ll(fr, cam, RADCLIFFE, col=REDL, w=7.0, p=pm, alpha=0.92, glow=16, dash=26, gap=12, phase=-t * 20.0,
            core=(255, 226, 210))
    kicker(fr, "THE LINE WAS PUBLISHED ON", 96, 150, t, 106.55, size=26)
    words(fr, "AUGUST 17, 1947", 92, 306, t, 107.3, stagger=0.07, size=122, col=GOLD, max_w=760)
    line_in(fr, "TWO DAYS AFTER INDEPENDENCE TOOK EFFECT", 96, 396, t, 109.25, size=27, col=(244, 236, 220), max_w=720)
    kicker(fr, "THE LINE CUT RIGHT THROUGH", 96, 486, t, 112.55, col=CORAL, size=28)
    tcol(fr, 430, 590, [(112.95, "ROADS", None, "tab_road", AMBER),
                        (114.25, "RAILWAYS", None, "tab_train", ICE_C),
                        (115.35, "IRRIGATION CANALS", None, "tab_droplet", SKYB),
                        (116.55, "INDIVIDUAL FARMS", None, "tab_plant-2", GREEN_ACC)], t, w=680, h=72, step=82, size=40)
    apop(fr, cam, 89.9, 22.7, t, 112.7, 117.4, kind="chip", text="BORDER CUTS ROADS, RAILS & FARMS", col=REDL, dx=300,
         dy=-80, size=24, icon="tab_target", gain=-2.0)
    return fr


# ================================================================== S12 117.60–130.25  two halves, 1,000+ miles apart
TWO_KEYS = [(117.60, 74.0, 27.0, 396.0, 1250.0, 548.0, 0.0),
            (124.0, 76.0, 26.0, 428.0, 1250.0, 548.0, 0.0),
            (130.25, 76.0, 25.0, 452.0, 1250.0, 548.0, 0.0)]


def s12_twoparts(t, lt):
    fr, gc = gshot(t, TWO_KEYS, phase=0.4, s=0.9, scale=1.0)
    globe_country(fr, gc, "Pakistan", col=ICE_C, fill_a=0.22, line_w=3.4, glow=10, core=(226, 242, 255))
    globe_country(fr, gc, "Bangladesh", col=GOLD, fill_a=0.30, line_w=4.0, glow=12, core=GOLD_CORE)
    globe_country(fr, gc, "India", col=(190, 200, 220), line_w=1.6, glow=3, alpha=0.45, core=(236, 240, 250))
    # distance arc across Indian territory
    garc(fr, gc, (90.41, 23.81), (67.01, 24.86), bend=-0.26, col=CORAL, t=t, t0=125.9, dur=1.15, w=5.4, arrow=True,
         dash=18, gap=12, gain=-8.0)
    gflag(fr, gc, 67.01, 24.86, "pakistan", "WEST PAKISTAN", sub="KARACHI", t=t, t0=121.4, t1=130.1, col=ICE_C,
          dy=-120, flag_size=64, size=25)
    gflag(fr, gc, 90.41, 23.81, "bangladesh", "EAST PAKISTAN", sub="DHAKA", t=t, t0=122.1, t1=130.1, col=GOLD,
          role="bottom", dy=8, flag_size=64, size=25)
    glabel(fr, gc, 77.2, 21.7, t, 127.3, 130.1, "1,000+ MILES", col=CORAL, size=30, dx=-60, dy=56)
    glabel(fr, gc, 80.5, 24.9, t, 128.5, 130.1, "INDIAN TERRITORY", col=(226, 232, 244), size=23, dx=0, dy=-30)

    kicker(fr, "FOR TWENTY-FOUR YEARS", 96, 150, t, 118.1, size=27)
    words(fr, "ONE NATION", 92, 304, t, 118.6, stagger=0.08, size=136, max_w=620, col=WHITE)
    counter(fr, 92, 478, t, 119.6, 0.9, 24, fmt="{:,.0f}", size=170, anchor="lm", col=GOLD)
    line_in(fr, "YEARS", 300, 478, t, 121.45, size=36, col=GOLD, anchor="lm")
    line_in(fr, "EAST PAKISTAN  +  WEST PAKISTAN", 96, 566, t, 121.5, size=30, col=ICE_C)
    line_in(fr, "SEPARATED BY MORE THAN A THOUSAND MILES", 96, 654, t, 127.0, size=24, col=(244, 236, 220), max_w=640)
    line_in(fr, "OF INDIAN TERRITORY", 96, 694, t, 128.6, size=24, col=CORAL)
    return fr


SHOTS_A = [
    (0.00, 7.90, s01_open),
    (7.90, 13.30, s02_iowa),
    (13.30, 24.60, s03_rivers),
    (24.60, 29.85, s04_impossible),
    (29.85, 36.45, s05_surviving),
    (36.45, 47.60, s06_numbers),
    (47.60, 60.80, s07_questions),
    (60.80, 78.10, s08_bengal),
    (78.10, 86.00, s09_1947),
    (86.00, 106.15, s10_radcliffe),
    (106.15, 117.60, s11_august),
    (117.60, 130.25, s12_twoparts),
]
