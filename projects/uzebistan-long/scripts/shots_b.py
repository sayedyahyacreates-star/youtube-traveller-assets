#!/usr/bin/env python3
"""Shots S15–S23 (133.89–254.33 s): trapped in Eurasia, climate extremes, how old is Uzbekistan, people & language."""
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
GOLD_CORE = (255, 246, 210)


# ================================================================== S15 133.89–145.71  trapped deep in Eurasia
INLAND_KEYS = [(133.89, 52.0, 36.0, 386.0, 1180.0, 552.0, 0.0),
               (139.95, 60.0, 39.0, 420.0, 1180.0, 552.0, 0.0),
               (145.71, 64.6, 41.0, 438.0, 1180.0, 552.0, 0.0)]


def s15_inland(t, lt):
    fr, gc = gshot(t, INLAND_KEYS, phase=0.35, s=0.9, scale=0.6)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.22, line_w=4.0, glow=11, core=GOLD_CORE)
    # pulse at the heart of the landmass
    if t >= 136.3:
        x, y = gc.project(64.6, 41.6)
        g = smooth(ramp(t, 136.3, 136.9))
        ring(fr, x, y, 16 + 46 * ease_out(g, 2.0), GOLD, 4.0, alpha=0.9, glow=10, glow_alpha=0.5)
    kicker(fr, "BECAUSE IT IS TRAPPED DEEP INSIDE", 96, 158, t, 134.0, size=27, t1=139.6)
    head(fr, "THE EURASIAN", 92, 286, t, 136.15, size=124, max_w=660)
    head(fr, "LANDMASS", 92, 408, t, 136.75, size=124, max_w=660)
    line_in(fr, "FAR FROM ANY OCEAN", 96, 502, t, 138.05, size=40, col=ICE_C)
    line_in(fr, "THE CLIMATE SWINGS VIOLENTLY", 96, 610, t, 140.05, size=34, col=WHITE)
    tag(fr, "BETWEEN EXTREMES", 150, 682, t, 143.2, col=GOLD, size=36, icon="tab_temperature-plus", anchor="lm")
    return fr


# ================================================================== S16 145.71–160.57  summer heat
def s16_summer(t, lt):
    cam = mcam("uzb7", 64.2, 40.6, 6.42)
    fr = mapshot("uzb7", cam, None, dark=0.20, l=0.88, lf=0.54, t=0.24, b=0.46, border_alpha=0.26,
                 clouds=0.30, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.2, cloud_lon=64.2, cloud_lat=40.6)
    hot_grade(fr, 0.55)
    # heat pulse markers on the southern plains
    ev(147.4, "pop", -5.0)
    for (lon, lat, t0) in [(62.6, 39.3, 147.5), (65.2, 41.0, 148.0), (67.4, 38.1, 148.5)]:
        pulse_pt(fr, cam, lon, lat, t, col=HOT, alpha=0.9, r0=12, ringmax=54)
    kicker(fr, "IN SUMMER", 96, 158, t, 145.85, col=HOT, size=29)
    head(fr, "INTENSE HEAT", 92, 282, t, 146.35, size=128, max_w=680)
    line_in(fr, "BAKES THE SOUTHERN PLAINS & DESERTS", 96, 366, t, 148.8, size=27, col=(255, 232, 208), max_w=680)
    kicker(fr, "TEMPERATURES REGULARLY CLIMB PAST", 96, 440, t, 150.12, col=(255, 226, 200), size=23)
    counter(fr, 92, 572, t, 150.25, 0.9, 40, fmt="{:,.0f}", size=166, anchor="lm", col=WHITE, suffix="°C")
    tag(fr, "OR 104°F", 474, 548, t, 154.05, col=HOT, size=40, icon="tab_temperature-plus", anchor="lm")
    line_in(fr, "AND HIGHS HAVE HIT NEAR", 96, 674, t, 157.55, size=29, col=(255, 226, 200))
    words(fr, "47–48°C", 92, 790, t, 157.75, stagger=0.08, size=132, col=HOT)
    return fr


# ================================================================== S17 160.57–176.35  winter: Arctic air
def s17_winter(t, lt):
    cam = mcam("uzb5", 64.0, 42.4, 5.62, cx=1210.0, cy=556.0)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.14, l=0.86, lf=0.56, t=0.28, b=0.44, border_alpha=0.25,
                 clouds=0.5, cloud_t=t, cloud_amt=0.08, cloud_zoom=2.3, cloud_lon=64.0, cloud_lat=42.4)
    cool_grade(fr, 0.46)
    # Arctic air sweeping south across the steppes
    for k, (p0, p1, t0, bend) in enumerate([((55.0, 52.6), (61.5, 45.6), 162.55, -0.16),
                                             ((63.5, 53.2), (64.8, 45.4), 162.85, 0.04),
                                             ((72.5, 52.8), (68.2, 45.2), 163.15, 0.14)]):
        pr = sm(t, t0, t0 + 1.15)
        if pr > 0.004:
            ev(t0, "whoosh", -9.0)
            arrow_ll(fr, cam, p0, p1, bend=bend, col=ICE_C, w=6.0, p=pr, arrow=True, glow=16, head=30, core=(232, 245, 255))
    snow(fr, t, n=95, alpha=0.62, seed=11)
    kicker(fr, "YET IN WINTER", 96, 158, t, 160.8, col=ICE_C, size=29)
    head(fr, "FREEZING", 92, 282, t, 161.95, size=130, max_w=620, col=WHITE)
    head(fr, "ARCTIC AIR", 92, 404, t, 162.55, size=130, max_w=620, col=ICE_C)
    line_in(fr, "SWEEPS DOWN ACROSS THE FLAT NORTHERN STEPPES", 96, 492, t, 164.85, size=26, col=(224, 236, 250), max_w=640)
    kicker(fr, "PLUNGING TEMPERATURES TO", 96, 566, t, 167.72, col=(214, 232, 248), size=23)
    counter(fr, 92, 700, t, 167.86, 1.0, 23, fmt="{:,.0f}", size=164, anchor="lm", col=WHITE, prefix="−", suffix="°C")
    tag(fr, "OR −9°F", 556, 676, t, 171.05, col=ICE_C, size=40, icon="tab_snowflake", anchor="lm")
    tag(fr, "BITING WINDS", 150, 796, t, 173.1, col=ICE_C, size=30, icon="tab_wind", anchor="lm")
    tag(fr, "OCCASIONAL SNOW", 430, 796, t, 174.45, col=WHITE, size=30, icon="tab_snowflake", anchor="lm")
    return fr


# ================================================================== S18 176.35–180.39  snow in Bukhara
def s18_bukhara_snow(t, lt):
    cam = mcam("bukhara11", 64.44, 39.78, 10.75)
    fr = mapshot("bukhara11", cam, None, dark=0.24, l=0.86, lf=0.52, t=0.24, b=0.44, border_alpha=0.22,
                 clouds=0.35, cloud_t=t, cloud_amt=0.10, cloud_zoom=2.6, cloud_lon=64.44, cloud_lat=39.78)
    cool_grade(fr, 0.65)
    snow(fr, t, n=150, alpha=0.85, seed=23)
    kicker(fr, "EVEN IN HISTORIC DESERT CITIES LIKE", 96, 158, t, 176.45, col=ICE_C, size=25)
    words(fr, "BUKHARA", 92, 300, t, 177.2, stagger=0.08, size=150, col=WHITE)
    line_in(fr, "OCCASIONAL SNOW ON THE SILK ROAD", 96, 392, t, 177.9, size=29, col=ICE_C)
    apop(fr, cam, 64.46, 39.79, t, 176.95, 180.3, kind="chip", text="SNOW IN BUKHARA", col=ICE_C, dx=190, dy=-100,
         size=32, icon="tab_snowflake", gain=-2.0)
    return fr


# ================================================================== S19 180.39–190.73  how old? modern state 1991
def s19_age(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.80, cx=1370.0, cy=560.0)
    fr = mapshot("uzb5", cam, None, dark=0.22, l=0.88, lf=0.54, t=0.26, b=0.44, border_alpha=0.26,
                 clouds=0.6, cloud_t=t, cloud_amt=0.09, cloud_zoom=2.4, cloud_lon=64.6, cloud_lat=41.6)
    # modern state outline appears as the narration turns to 1991
    pr = sm(t, 185.8, 186.9)
    if pr > 0.004:
        draw_uzb(fr, cam, progress=pr, fill_alpha=0.20, hatch_alpha=0.30)
    kicker(fr, "HOW OLD IS UZBEKISTAN?", 96, 160, t, 180.55, size=30)
    line_in(fr, "THE MODERN REPUBLIC BECAME INDEPENDENT IN", 96, 262, t, 183.0, size=27, col=(240, 232, 216), max_w=700)
    words(fr, "1991", 92, 420, t, 186.25, stagger=0.0, size=220, col=GOLD)
    tag(fr, "BREAKUP OF THE SOVIET UNION", 150, 520, t, 188.32, col=ICE_C, size=30, icon="tab_globe", anchor="lm")
    line_in(fr, "FOLLOWING THE", 96, 474, t, 187.9, size=26, col=(240, 232, 216))
    return fr


# ================================================================== S20 190.73–209.83  ancient cities, 2,500 years, scholars
def s20_ancient(t, lt):
    cam = mcam("uzb7", 65.6, 40.2, 6.42)
    fr = mapshot("uzb7", cam, GOLD_MAP, dark=0.20, l=0.86, lf=0.56, t=0.26, b=0.44, border_alpha=0.26,
                 clouds=0.4, cloud_t=t, cloud_amt=0.07, cloud_zoom=2.2, cloud_lon=65.6, cloud_lat=40.2)
    t1 = 201.35
    apop(fr, cam, SAMARKAND[0], SAMARKAND[1], t, 193.45, t1, kind="chip", text="SAMARKAND", col=GOLD, dx=-70, dy=-112,
         size=34, icon="tab_building-arch", gain=-2.0)
    apop(fr, cam, BUKHARA[0], BUKHARA[1], t, 194.2, t1, kind="chip", text="BUKHARA", col=GOLD, dx=-120, dy=96,
         size=34, icon="tab_building-arch", gain=-2.0)
    kicker(fr, "ITS CITIES ARE ANCIENT", 96, 160, t, 190.85, size=29, t1=195.6)
    counter(fr, 92, 352, t, 195.23, 1.2, 2500, fmt="{:,.0f}", size=176, anchor="lm", col=WHITE, prefix="> ")
    line_in(fr, "YEARS OLD", 96, 452, t, 196.35, size=42, col=GOLD)
    line_in(fr, "SERVING AS CENTERS OF", 96, 548, t, 197.5, size=29, col=(240, 232, 216), t1=201.35)
    tag(fr, "PERSIAN", 150, 630, t, 197.8, col=GOLD, size=34, anchor="lm", t1=t1)
    tag(fr, "TURKIC", 430, 630, t, 198.95, col=GOLD, size=34, anchor="lm", t1=t1)
    tag(fr, "ISLAMIC SCHOLARSHIP", 150, 708, t, 199.65, col=GOLD, size=34, anchor="lm", t1=t1)
    tcol(fr, 440, 640, [(201.75, "AVICENNA", "SHAPED MODERN MEDICINE", "tab_stethoscope", GREEN_ACC),
                        (206.25, "AL-KHWARIZMI", "FOUNDATIONS OF ALGEBRA", "tab_flask", ICE_C)],
         t, w=700, h=104, step=118, size=46, sub_size=24)
    return fr


# ================================================================== S21 209.83–230.79  people & language
def s21_people(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.80, cx=1370.0, cy=560.0)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.16, l=0.88, lf=0.54, t=0.26, b=0.44, border_alpha=0.24,
                 clouds=0.7, cloud_t=t, cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=64.6, cloud_lat=41.6)
    kicker(fr, "BECAUSE OF THIS DEEP HISTORY", 96, 158, t, 209.95, size=27, t1=217.2)
    line_in(fr, "STRONG CULTURAL TIES WITH SEVERAL NEIGHBOURS", 96, 214, t, 212.55, size=28, col=GOLD, max_w=760, t1=217.2)
    ring_gauge(fr, 246, 372, 124, 0.89, "89%", col=GOLD, t=t, t0=217.45, size=108, thick=22.0)
    line_in(fr, "ETHNIC UZBEKS", 96, 556, t, 219.1, size=34, col=GOLD)
    tag(fr, "TURKIC LANGUAGE", 150, 648, t, 221.35, col=MINT, size=36, icon="tab_book", anchor="lm")
    tag(fr, "CLOSELY RELATED TO UYGHUR", 150, 726, t, 223.55, col=(224, 244, 232), size=28, anchor="lm")
    tag(fr, "UNDERSTOOD BY TURKISH · KAZAKH · KYRGYZ SPEAKERS", 150, 800, t, 225.3,
        col=(224, 244, 232), size=24, anchor="lm", gain=-5.0)
    return fr


# ================================================================== S22 230.79–244.87  culture: music, architecture, plov, family; Tajiks
def s22_culture(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.80, cx=1380.0, cy=560.0)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.16, l=0.88, lf=0.54, t=0.26, b=0.44, border_alpha=0.24,
                 clouds=0.7, cloud_t=t, cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=64.6, cloud_lat=41.6)
    kicker(fr, "YET CULTURALLY", 96, 158, t, 230.95, size=29)
    tcol(fr, 430, 262, [(231.5, "MUSIC", None, "tw_1f941", GOLD),
                        (232.35, "ARCHITECTURE", None, "tab_building-arch", GOLD),
                        (235.75, "PLOV", "The iconic rice dish", "tw_1f35b", AMBER),
                        (236.65, "FAMILY TRADITIONS", None, "tab_users", GOLD)],
         t, w=700, h=88, step=100, size=44, sub_size=23)
    tag(fr, "IMMENSE OVERLAP WITH TAJIKIS", 150, 706, t, 237.75, col=MINT, size=34, icon="tab_heart-handshake", anchor="lm")
    apop(fr, cam, SAMARKAND[0], SAMARKAND[1], t, 241.0, 244.75, kind="chip", text="SAMARKAND · TAJIK MINORITY", col=AMBER,
         dx=60, dy=-112, size=26, gain=-2.0)
    apop(fr, cam, BUKHARA[0], BUKHARA[1], t, 241.9, 244.75, kind="chip", text="BUKHARA · TAJIK MINORITY", col=AMBER,
         dx=-60, dy=-112, size=26, gain=-2.0)
    return fr


# ================================================================== S23 244.87–254.33  Russian widely spoken + smaller communities
def s23_minorities(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.78, cx=1370.0, cy=560.0)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.16, l=0.88, lf=0.54, t=0.26, b=0.44, border_alpha=0.24,
                 clouds=0.7, cloud_t=t, cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=64.6, cloud_lat=41.6)
    kicker(fr, "A CENTURY OF SHARED HISTORY ALSO LEFT", 96, 158, t, 245.0, size=25)
    tag(fr, "RUSSIAN WIDELY SPOKEN", 150, 246, t, 247.45, col=ICE_C, size=38, icon="tab_message-circle", anchor="lm")
    line_in(fr, "ALONGSIDE SMALLER COMMUNITIES OF", 96, 330, t, 249.4, size=27, col=(240, 232, 216))
    # 2x2 small tiles
    for (t0, label, x, y, col) in [(249.75, "KARAKALPAKS", 270, 426, GOLD), (252.55, "KAZAKHS", 668, 426, GOLD),
                                    (253.05, "TATARS", 270, 512, GOLD), (253.9, "RUSSIANS", 668, 512, ICE_C)]:
        tile(fr, x, y, 366, 76, None, [label], col=col, t=t, t0=t0, size=34, gain=-2.6)
    apop(fr, cam, TASHKENT[0], TASHKENT[1], t, 247.55, 254.2, kind="chip", text="RUSSIAN WIDELY SPOKEN", col=ICE_C,
         dx=120, dy=-104, size=27, gain=-2.4)
    apop(fr, cam, 59.6, 42.6, t, 249.8, 254.2, kind="chip", text="KARAKALPAKSTAN", col=GOLD, dx=-30, dy=104, size=28,
         icon="tab_map-pin", gain=-2.4)
    return fr


SHOTS_B = [
    (133.89, 145.71, s15_inland),
    (145.71, 160.57, s16_summer),
    (160.57, 176.35, s17_winter),
    (176.35, 180.39, s18_bukhara_snow),
    (180.39, 190.73, s19_age),
    (190.73, 209.83, s20_ancient),
    (209.83, 230.79, s21_people),
    (230.79, 244.87, s22_culture),
    (244.87, 254.33, s23_minorities),
]
