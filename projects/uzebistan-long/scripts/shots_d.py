#!/usr/bin/env python3
"""Shots S35–S44 (376.17–527.93 s): quality of life, income, comparisons, beliefs, daily religion, legal boundaries, loves, struggles, migration."""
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
LIME = (186, 240, 92)
NEIGH5 = ["Kazakhstan", "Kyrgyzstan", "Tajikistan", "Turkmenistan", "Afghanistan"]
GOLD_CORE = (255, 246, 210)


# ================================================================== S35 376.17–395.17  Tashkent, quality of life contrasts
def s35_tashkent(t, lt):
    cam = mcam("tashkent11", TASHKENT[0], TASHKENT[1], 10.86)
    fr = mapshot("tashkent11", cam, None, dark=0.26, l=0.88, lf=0.58, t=0.24, b=0.44, border_alpha=0.22,
                 clouds=0.30, cloud_t=t, cloud_amt=0.07, cloud_zoom=2.4, cloud_lon=TASHKENT[0], cloud_lat=TASHKENT[1])
    kicker(fr, "ON THE GROUND, QUALITY OF LIFE PRESENTS", 96, 152, t, 376.35, size=26, t1=380.7)
    words(fr, "SHARP CONTRASTS", 92, 290, t, 378.1, stagger=0.07, size=118, max_w=660, col=WHITE, t1=380.7)
    kicker(fr, "IN MAJOR CITIES LIKE", 96, 152, t, 380.95, size=26)
    words(fr, "TASHKENT", 92, 300, t, 381.55, stagger=0.07, size=160, max_w=680, col=WHITE)
    rows = [(382.80, "METRO STATIONS", "Gleaming, ornate platforms", "tab_train", GOLD),
            (385.15, "NEW SKYSCRAPERS", "A changing skyline", "tab_building-skyscraper", ICE_C),
            (386.75, "MODERN CAFÉS", "A lively city scene", "tw_2615", AMBER),
            (388.00, "HIGH LITERACY", "Near-universal reading", "tab_book", MINT),
            (389.70, "ELECTRICITY & CLEAN WATER", "Near-universal access", "tab_bolt", GREEN_ACC),
            (392.25, "LOW STREET CRIME", "Remarkably safe streets", "tab_shield-check", GOLD)]
    tcol(fr, 1360, 262, rows, t, w=820, h=88, step=98, size=38, sub_size=21)
    return fr


# ================================================================== S36 395.17–409.65  modest incomes, $3,000 GNI, purchasing power
def s36_income(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.78, cx=1370.0, cy=560.0)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.16, l=0.88, lf=0.54, t=0.26, b=0.44, border_alpha=0.24,
                 clouds=0.7, cloud_t=t, cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=64.6, cloud_lat=41.6)
    kicker(fr, "AT THE SAME TIME, AVERAGE NOMINAL INCOMES REMAIN", 96, 156, t, 395.4, size=25)
    words(fr, "MODEST", 92, 300, t, 397.2, stagger=0.0, size=150, max_w=620, col=WHITE)
    line_in(fr, "COMPARED TO WESTERN EUROPE OR EAST ASIA", 96, 388, t, 399.15, size=26, col=ICE_C, max_w=680)
    line_in(fr, "GROSS NATIONAL INCOME PER CAPITA HOVERING AROUND", 96, 462, t, 402.05, size=21,
            col=(240, 232, 216), max_w=700)
    counter(fr, 88, 590, t, 404.25, 0.9, 3000, fmt="{:,.0f}", size=196, anchor="lm", col=WHITE, prefix="$")
    kicker(fr, "GROSS NATIONAL INCOME PER CAPITA", 96, 680, t, 404.35, size=24)
    tag(fr, "PURCHASING POWER STRETCHES FURTHER LOCALLY", 150, 760, t, 406.65, col=MINT, size=27,
        icon="tab_wallet", anchor="lm", t1=409.55)
    return fr


# ================================================================== S37 409.65–420.01  compared to lower-income neighbours
LOWER_KEYS = [(409.65, 72.0, 29.0, 404.0, 1260.0, 548.0, 0.0),
              (420.01, 68.0, 32.0, 444.0, 1260.0, 548.0, 0.0)]


def s37_lower(t, lt):
    fr, gc = gshot(t, LOWER_KEYS, phase=0.55, s=0.9, scale=1.0)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.26, line_w=4.2, glow=12, core=GOLD_CORE)
    for nm in ["India", "Pakistan", "Bangladesh", "Nepal", "Afghanistan"]:
        globe_country(fr, gc, nm, col=ICE_C, fill_a=0.08, line_w=1.8, glow=4, alpha=0.55, core=(224, 242, 255))
    glabel(fr, gc, 78.5, 22.0, t, 411.2, 420.0, "SOUTH ASIA", col=ICE_C, size=24, dx=-10, dy=44)
    glabel(fr, gc, 66.0, 34.6, t, 413.2, 420.0, "CONFLICT-AFFECTED AREAS", col=CORAL, size=22, dx=64, dy=-84)
    kicker(fr, "COMPARED TO LOWER-INCOME NEIGHBORS", 96, 156, t, 409.9, size=25, t1=420.0)
    line_in(fr, "IN SOUTH ASIA OR CONFLICT-AFFECTED PARTS OF THE REGION", 96, 216, t, 412.55, size=24, col=ICE_C,
            max_w=700, t1=420.0)
    words(fr, "MUCH STRONGER", 92, 344, t, 415.55, stagger=0.09, size=114, max_w=680, col=GOLD)
    line_in(fr, "UZBEKISTAN OFFERS", 96, 294, t, 415.2, size=27, col=(240, 232, 216))
    rows = [(415.3, "INFRASTRUCTURE", "Roads, power & rail", "tab_road", MINT),
            (418.25, "STABILITY", "A functioning state", "tab_scale-outline", ICE_C),
            (419.2, "SAFETY", "Low street crime", "tab_shield-check", GOLD)]
    tcol(fr, 466, 458, rows, t, w=700, h=96, step=106, size=40, sub_size=22)
    return fr


# ================================================================== S38 420.01–429.11  compared to high-income economies
HIGH_KEYS = [(420.01, 26.0, 42.0, 390.0, 1250.0, 548.0, 0.0),
             (422.9, 46.0, 38.0, 420.0, 1250.0, 548.0, 0.0),
             (424.4, 78.0, 36.0, 418.0, 1250.0, 548.0, 0.0),
             (429.11, 88.0, 40.0, 436.0, 1250.0, 548.0, 0.0)]


def s38_high(t, lt):
    fr, gc = gshot(t, HIGH_KEYS, phase=0.2, s=0.9, scale=1.0)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.26, line_w=4.2, glow=12, core=GOLD_CORE)
    for nm in ("Germany", "Saudi Arabia", "Japan"):
        globe_country(fr, gc, nm, col=ICE_C, fill_a=0.10, line_w=1.8, glow=4, alpha=0.55, core=(224, 242, 255))
    glabel(fr, gc, 10.4, 51.0, t, 421.9, 429.0, "EUROPE", col=ICE_C, size=24, dx=-56, dy=-72)
    glabel(fr, gc, 45.0, 24.0, t, 423.05, 429.0, "THE GULF", col=ICE_C, size=24, dx=-24, dy=58)
    glabel(fr, gc, 122.0, 36.0, t, 423.65, 429.0, "EAST ASIA", col=ICE_C, size=24, dx=30, dy=70)
    kicker(fr, "COMPARED TO HIGH-INCOME ECONOMIES", 96, 156, t, 420.2, size=25, t1=429.0)
    line_in(fr, "IN EUROPE, THE GULF, OR EAST ASIA", 96, 214, t, 421.95, size=27, col=ICE_C, max_w=700, t1=429.0)
    words(fr, "IT LAGS IN", 92, 344, t, 424.45, stagger=0.09, size=124, max_w=680, col=WHITE)
    rows = [(424.55, "AVERAGE WAGES", "Below high-income levels", "tab_cash", CORAL),
            (426.5, "HEALTHCARE SPECIALIZATION", "Still developing", "tab_stethoscope", AMBER),
            (427.85, "GLOBAL PASSPORTS", "Limited visa-free access", "tab_globe", CORAL)]
    tcol(fr, 466, 458, rows, t, w=700, h=96, step=106, size=38, sub_size=22)
    return fr


# ================================================================== S39 429.11–447.83  beliefs, secular state, 90–94% Muslim
def s39_beliefs(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.78, cx=1370.0, cy=560.0)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.16, l=0.88, lf=0.54, t=0.26, b=0.44, border_alpha=0.24,
                 clouds=0.7, cloud_t=t, cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=64.6, cloud_lat=41.6)
    kicker(fr, "WHEN IT COMES TO BELIEFS", 96, 156, t, 429.35, size=27)
    words(fr, "OFFICIALLY", 92, 282, t, 431.8, stagger=0.05, size=120, max_w=640)
    words(fr, "SECULAR STATE", 92, 398, t, 432.6, stagger=0.07, size=120, max_w=680, col=GOLD)
    line_in(fr, "WITH NO OFFICIAL RELIGION", 96, 466, t, 433.85, size=29, col=(240, 232, 216), t1=447.6)
    ring_gauge(fr, 226, 622, 104, 0.92, "90–94%", col=GOLD, t=t, t0=435.95, size=80, thick=20)
    kicker(fr, "OF THE POPULATION IDENTIFIES AS", 360, 580, t, 436.9, size=22, bar=False)
    line_in(fr, "MUSLIM", 362, 640, t, 438.55, size=46, col=GOLD, t1=447.6)
    line_in(fr, "PREDOMINANTLY SUNNI", 362, 692, t, 440.75, size=26, col=(244, 236, 220), t1=447.6)
    tag(fr, "EASTERN ORTHODOX MINORITY", 150, 774, t, 442.0, col=ICE_C, size=26, icon="tab_users", anchor="lm", t1=447.6)
    tag(fr, "TRACES OF JEWISH & BUDDHIST HERITAGE", 150, 842, t, 444.25, col=AMBER, size=26, icon="tab_history",
        anchor="lm", t1=447.6)
    return fr


# ================================================================== S40 447.83–455.69  everyday religious life
def s40_daily(t, lt):
    cam = mcam("samarkand11", SAMARKAND[0], SAMARKAND[1], 10.72, cx=1120.0, cy=560.0)
    fr = mapshot("samarkand11", cam, None, dark=0.24, l=0.88, lf=0.58, t=0.24, b=0.44, border_alpha=0.22,
                 clouds=0.25, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.4, cloud_lon=SAMARKAND[0], cloud_lat=SAMARKAND[1])
    kicker(fr, "EVERYDAY RELIGIOUS LIFE IS VISIBLE IN", 96, 156, t, 448.05, size=25)
    words(fr, "EVERYDAY", 92, 280, t, 448.35, stagger=0.07, size=118, max_w=620)
    words(fr, "RELIGIOUS LIFE", 92, 394, t, 449.15, stagger=0.06, size=118, max_w=660, col=GOLD)
    rows = [(448.15, "MOSQUES", "A visible part of daily life", "tab_building-mosque", GOLD),
            (451.05, "PRAYER ROOMS", "At airports & train stations", "tab_plane", ICE_C),
            (453.2, "FAMILY TRADITIONS", "Deep roots in family life", "tab_users", MINT)]
    tcol(fr, 460, 512, rows, t, w=720, h=92, step=106, size=42, sub_size=23)
    apop(fr, cam, 66.976, 39.655, t, 448.4, 455.6, kind="chip", text="SAMARKAND · REGISTAN", col=GOLD, dx=-80, dy=-140,
         size=28, gain=-2.4)
    return fr


# ================================================================== S41 455.69–476.29  legal boundaries on religion & expression
def s41_boundaries(t, lt):
    cam = mcam("uzb5", 64.6, 41.4, 5.30)
    fr = mapshot("uzb5", cam, None, dark=0.82, border_alpha=0.08, clouds=0.5, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.3)
    kicker(fr, "THE LEGAL SYSTEM ENFORCES", 96, 150, t, 455.9, size=28)
    words(fr, "CLEAR BOUNDARIES", 92, 282, t, 458.15, stagger=0.08, size=124, max_w=900, col=WHITE)
    line_in(fr, "ON RELIGION AND PUBLIC EXPRESSION", 96, 350, t, 457.85, size=29, col=(240, 232, 216), t1=460.0)
    kicker(fr, "RELIGION & EDUCATION", 136, 404, t, 459.4, col=GOLD, size=24, bar=False)
    kicker(fr, "PUBLIC EXPRESSION", 1116, 404, t, 468.4, col=CORAL, size=24, bar=False)
    left_rows = [(460.58, "REGISTERED RELIGIOUS GROUPS", "All must be officially registered", "tab_school", GOLD),
                 (463.63, "RELIGIOUS POLITICAL PARTIES", "Banned", "tab_gavel", AMBER),
                 (465.62, "PUBLIC SCHOOLS", "Remain strictly secular", "tab_book", ICE_C)]
    tcol(fr, 468, 470, left_rows, t, w=696, h=104, step=110, size=36, sub_size=22)
    right_rows = [(468.82, "FACE-COVERING GARMENTS", "Restrictions apply to certain items", "tab_lock", AMBER),
                  (471.25, "INDEPENDENT MEDIA", "Operates under restrictions", "tab_world", ICE_C),
                  (473.03, "ONLINE EXPRESSION", "Regulated & restricted", "tab_globe", SKY),
                  (474.4, "PRESS-FREEDOM RANKINGS", "Remain low", "tab_scale-outline", CORAL)]
    tcol(fr, 1446, 470, right_rows, t, w=696, h=104, step=110, size=36, sub_size=22)
    return fr


# ================================================================== S42 476.29–493.71  what people love
def s42_love(t, lt):
    cam = mcam("uzb5", 64.6, 41.4, 5.30)
    fr = mapshot("uzb5", cam, None, dark=0.80, border_alpha=0.08, clouds=0.5, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.3)
    kicker(fr, "WHAT DO PEOPLE LOVE MOST ABOUT LIVING HERE?", 96, 152, t, 476.45, size=27)
    words(fr, "WHAT PEOPLE LOVE", 92, 284, t, 478.15, stagger=0.09, size=120, max_w=900, col=GOLD)
    rows_l = [(480.08, "HOSPITALITY", "Unmatched warmth to guests", "tab_heart-handshake", GOLD),
              (484.75, "LOW LIVING COSTS", "Everyday costs for locals", "tab_wallet", GREEN_ACC),
              (489.15, "SILK ROAD ARCHITECTURE", "Breathtaking monuments", "tab_building-arch", AMBER)]
    rows_r = [(481.42, "MULTI-GENERATIONAL FAMILIES", "Deeply knit family life", "tab_users-group", MINT),
              (487.4, "WORLD-FAMOUS CUISINE", "A celebrated food culture", "tw_1f35b", AMBER),
              (491.2, "PHYSICAL SAFETY", "A strong sense of security", "tab_shield-check", ICE_C)]
    tcol(fr, 500, 408, rows_l, t, w=800, h=112, step=140, size=42, sub_size=23)
    tcol(fr, 1420, 408, rows_r, t, w=800, h=112, step=140, size=42, sub_size=23)
    return fr


# ================================================================== S43 493.71–515.25  what people struggle with
def s43_struggle(t, lt):
    cam = mcam("uzb5", 64.6, 41.4, 5.30)
    fr = mapshot("uzb5", cam, None, dark=0.82, border_alpha=0.08, clouds=0.5, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.3)
    kicker(fr, "WHAT DO PEOPLE STRUGGLE WITH AND DISLIKE THE MOST?", 96, 152, t, 493.9, size=27)
    words(fr, "THE BIGGEST HARDSHIPS", 92, 284, t, 496.75, stagger=0.07, size=122, max_w=900, col=(255, 214, 200))
    rows_l = [(496.75, "SUMMER HEAT", "Scorching desert summers", "tab_sun-high", HOT),
              (503.95, "AIR POLLUTION IN TASHKENT", "Severe & seasonal", "tab_wind", AMBER),
              (508.7, "LIMITED HIGH-PAYING JOBS", "For a very young population", "tab_briefcase", VIOLET)]
    rows_r = [(500.0, "WINTER ENERGY & HEATING", "Shortages in some regions", "tab_bolt", ICE_C),
              (506.95, "HEAVY TRAFFIC", "Congested city roads", "tab_car", CORAL),
              (512.3, "ARAL DUST & HEALTH", "Lingering impacts", "tab_droplet", SAND)]
    tcol(fr, 500, 408, rows_l, t, w=800, h=112, step=140, size=42, sub_size=23)
    tcol(fr, 1420, 408, rows_r, t, w=800, h=112, step=140, size=42, sub_size=23)
    return fr


# ================================================================== S44 515.25–527.93  working abroad, remittances
MIG_KEYS = [(515.25, 62.0, 38.0, 404.0, 1280.0, 548.0, 0.0),
            (519.8, 52.0, 46.0, 430.0, 1280.0, 548.0, 0.0),
            (523.4, 58.0, 46.0, 452.0, 1280.0, 548.0, 0.0),
            (527.93, 62.0, 45.0, 440.0, 1280.0, 548.0, 0.0)]


def s44_migration(t, lt):
    fr, gc = gshot(t, MIG_KEYS, phase=0.75, s=0.9, scale=1.0)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.26, line_w=4.2, glow=12, core=GOLD_CORE)
    garc(fr, gc, TASHKENT, MOSCOW, bend=0.16, col=GOLD, t=t, t0=519.95, dur=1.05, w=5.4, arrow=True, gain=-8.0,
         dash=20, gap=13)
    garc(fr, gc, TASHKENT, SEOUL, bend=-0.16, col=ICE_C, t=t, t0=522.5, dur=1.0, w=5.4, arrow=True, gain=-8.0,
         dash=20, gap=13)
    garc(fr, gc, TASHKENT, BERLIN, bend=-0.22, col=MINT, t=t, t0=523.5, dur=1.0, w=5.4, arrow=True, gain=-8.0,
         dash=20, gap=13)
    glabel(fr, gc, MOSCOW[0], MOSCOW[1], t, 520.1, 527.9, "RUSSIA", col=CORAL, size=27, dx=-70, dy=-70)
    glabel(fr, gc, SEOUL[0], SEOUL[1], t, 522.65, 527.9, "SOUTH KOREA", col=ICE_C, size=27, dx=70, dy=44)
    glabel(fr, gc, BERLIN[0], BERLIN[1], t, 523.65, 527.9, "EUROPE", col=MINT, size=27, dx=-30, dy=-78)
    glabel(fr, gc, TASHKENT[0], TASHKENT[1], t, 516.2, 527.9, "UZBEKISTAN", col=GOLD, size=25, dx=-90, dy=44)

    kicker(fr, "BECAUSE WAGES ARE LOWER LOCALLY", 96, 156, t, 515.45, size=27, t1=517.65)
    words(fr, "MILLIONS", 92, 282, t, 517.85, stagger=0.0, size=132, max_w=640, col=WHITE)
    words(fr, "WORK ABROAD", 92, 404, t, 519.95, stagger=0.08, size=128, max_w=680, col=GOLD)
    line_in(fr, "ESPECIALLY IN", 96, 474, t, 520.9, size=24, col=(240, 232, 216), t1=525.2)
    tag(fr, "RUSSIA", 150, 556, t, 520.1, col=CORAL, size=32, icon="tab_plane", anchor="lm", t1=525.2)
    tag(fr, "SOUTH KOREA", 150, 636, t, 522.55, col=ICE_C, size=32, icon="tab_plane", anchor="lm", t1=525.2)
    tag(fr, "EUROPE", 150, 716, t, 523.6, col=MINT, size=32, icon="tab_plane", anchor="lm", t1=525.2)
    kicker(fr, "SENDING BILLIONS IN REMITTANCES BACK HOME", 96, 790, t, 525.45, col=GOLD, size=30)
    return fr


SHOTS_D = [
    (376.17, 395.17, s35_tashkent),
    (395.17, 409.65, s36_income),
    (409.65, 420.01, s37_lower),
    (420.01, 429.11, s38_high),
    (429.11, 447.83, s39_beliefs),
    (447.83, 455.69, s40_daily),
    (455.69, 476.29, s41_boundaries),
    (476.29, 493.71, s42_love),
    (493.71, 515.25, s43_struggle),
    (515.25, 527.93, s44_migration),
]
