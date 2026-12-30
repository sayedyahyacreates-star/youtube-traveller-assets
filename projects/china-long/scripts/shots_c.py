#!/usr/bin/env python3
"""Shots S38–S56 (289.32–438.44 s): the question, HDI and GDP numbers, comparisons, what people love, struggles, memory."""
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


def _stat_card(fr, cx, cy, w, h, icon, lines, col, t, t0, t1=None, size=44, sub=22, gain=-2.4):
    return tile(fr, cx, cy, w, h, icon, lines, col=col, t=t, t0=t0, size=size, sub_size=sub, gain=gain, t1=t1,
                fill=(10, 15, 26), fill_alpha=0.92)


# ================================================================== S38 289.32–301.45  pause; one hand / other hand
def s38_pause(t, lt):
    cam = wck([(289.2, 104.0, 35.5, 4.88, 0.0), (298.0, 104.2, 35.4, 4.94, 0.0), (301.6, 104.4, 35.3, 4.98, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.36, l=0.86, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.12)
    T2 = 292.02
    # pause prompt
    kicker(fr, "PAUSE FOR A SECOND", 96, 150, t, 289.42, col=GOLD, size=30, t1=T2)
    head(fr, "AND ASK YOURSELF THIS:", 96, 300, t, 290.46, size=108, col=WHITE, max_w=1300, t1=T2)
    # one hand
    kicker(fr, "WITH SO MUCH", 96, 150, t, T2 + 0.14, col=GOLD, size=30)
    _stat_card(fr, 96 + 360, 300, 720, 150, "tab_building-skyscraper", ["ULTRA-MODERN", "INFRASTRUCTURE"],
               BLUE_ACC, t, 293.22, size=52, sub=26)
    line_in(fr, "ON ONE HAND", 100, 448, t, 295.16, face="cond", size=56, weight=900, col=BLUE_ACC)
    # the other hand
    line_in(fr, "AND SUCH INTENSE", 100, 540, t, 296.34, face="inter", size=30, weight=800, col=SAND)
    lrow(fr, 96 + 340, 614, 680, 90, "tab_arrows-exchange", "COMPETITION", accent=CORAL, t=t, t0=297.02, num="01",
         title_size=50, gain=-2.4)
    lrow(fr, 96 + 340, 712, 680, 90, "tab_globe", "GEOGRAPHY", accent=AMBER, t=t, t0=298.02, num="02", title_size=50,
         gain=-2.4)
    lrow(fr, 96 + 340, 810, 680, 90, "tab_device-mobile", "DISTINCT DIGITAL RULES", accent=GOLD, t=t, t0=298.88,
         num="03", title_size=44, gain=-2.4)
    return fr


# ================================================================== S38b 301.45–309.04  daily life? next fifty years of trade?
def s38b_daily(t, lt):
    cam = wck([(301.3, 104.4, 35.3, 4.98, 0.0), (305.0, 104.2, 35.4, 4.92, 0.0), (309.2, 104.0, 35.5, 4.86, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.30, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.13)
    T2 = 304.70
    kicker(fr, "SO WHAT IS", 96, 150, t, 301.60, col=SAND, size=30, t1=T2)
    head(fr, "DAILY LIFE", 96, 280, t, 301.96, size=212, col=WHITE, max_w=1300, t1=T2)
    head(fr, "ACTUALLY LIKE INSIDE CHINA?", 96, 468, t, 302.66, size=104, col=GOLD, max_w=1400, t1=T2, glow=8,
         glow_color=(110, 70, 10))
    kicker(fr, "AND HOW DOES ITS LOCATION ON THE MAP", 96, 150, t, T2 + 0.22, col=SAND, size=29)
    head(fr, "SHAPE THE NEXT", 96, 268, t, 305.36, size=126, col=WHITE, max_w=1100)
    head(fr, "FIFTY YEARS", 96, 440, t, 306.70, size=216, col=GOLD, max_w=1200, glow=8, glow_color=(110, 70, 10))
    head(fr, "OF GLOBAL TRADE?", 96, 632, t, 307.84, size=112, col=TEAL, max_w=1200, glow=8, glow_color=(10, 70, 80))
    if t >= 306.3:
        pulse_pt(fr, cam, 121.47, 31.23, t, col=GOLD, alpha=sm(t, 306.3, 306.6) * 0.9, r0=14, ringmax=120)
    return fr


# ================================================================== S39 309.04–319.08  very high human development, HDI 0.813
def s39_hdi(t, lt):
    cam = ck("chn7", [(308.9, 104.0, 35.5, 5.00, 0.0), (314.0, 104.4, 35.3, 5.06, 0.0), (319.2, 104.8, 35.2, 5.10, 0.0)],
             t, cx=1070, cy=546)
    fr = mapshot("chn7", cam, GREEN_MAP, dark=0.40, l=0.84, lf=0.54, t=0.28, b=0.46, clouds=0.35, cloud_t=t,
                 cloud_amt=0.07, cloud_zoom=2.2, cloud_lon=104.4, cloud_lat=35.3, border_alpha=0.18)
    kicker(fr, "LET'S LOOK AT THE NUMBERS OBJECTIVELY", 96, 150, t, 309.16, col=SAND, size=29)
    kicker(fr, "CHINA HAS OFFICIALLY ENTERED THE", 96, 236, t, 311.50, col=GREEN_ACC, size=30)
    head(fr, "VERY HIGH", 96, 356, t, 313.04, size=190, col=WHITE, max_w=900)
    head(fr, "HUMAN DEVELOPMENT", 96, 528, t, 313.94, size=106, col=GREEN_ACC, max_w=920, glow=6,
         glow_color=(10, 70, 30))
    line_in(fr, "CATEGORY", 100, 640, t, 314.72, face="inter", size=42, weight=800, col=CREAM)
    # HDI ring panel
    px, py = 1470.0, 492.0
    pa, psc = panel(fr, px, py, 740, 560, t, 315.4, accent=GREEN_ACC, fill=(8, 16, 14), fill_alpha=0.90, gain=-3.0)
    if pa > 0.004:
        draw_text(fr, "HUMAN DEVELOPMENT INDEX", px, py - 226, "inter", 25, 800, fill=SAND, anchor="mm",
                  alpha=pa * sm(t, 315.7, 316.0), shadow=0.85, sy=2, sblur=4)
        rr = 150
        cy_ = py - 16
        ring(fr, px, cy_, rr, (255, 255, 255), 16.0, alpha=pa * 0.12)
        frac = 0.813 * smooth(ramp(t, 317.52, 318.72))
        ring_count(fr, px, cy_, rr, frac, GREEN_ACC, alpha=pa, width=22.0, glow=18.0)
        counter(fr, px, cy_ - 8, t, 317.52, 1.2, 0.813, fmt="{:.3f}", v0=0.0, size=132, anchor="mm", col=WHITE,
                kind="none", glow=6, glow_color=(10, 70, 30))
        draw_text(fr, "HDI · 0 TO 1 SCALE", px, py + 194, "mono", 20, 500, fill=SAND, anchor="mm",
                  alpha=sm(t, 317.6, 318.0) * pa * 0.82, shadow=0.85, sy=2, sblur=4)
        tag(fr, "VERY HIGH · 0.800+", px, py + 242, t, 318.1, col=GREEN_ACC, size=24, anchor="mm", bg=(8, 22, 14),
            bg_alpha=0.9)
    return fr


# ================================================================== S40 319.08–324.90  first country: low -> very high in a few decades
def s40_climb(t, lt):
    cam = ck("chn7", [(318.9, 104.8, 35.2, 5.10, 0.0), (325.0, 105.0, 35.3, 5.04, 0.0)], t, cx=1040, cy=546)
    fr = mapshot("chn7", cam, GREEN_MAP, dark=0.44, l=0.84, lf=0.54, t=0.28, b=0.46, clouds=0.3, cloud_t=t,
                 cloud_amt=0.06, cloud_zoom=2.2, cloud_lon=104.9, cloud_lat=35.2, border_alpha=0.16)
    kicker(fr, "THE FIRST COUNTRY IN HISTORY", 96, 150, t, 319.24, col=GREEN_ACC, size=30)
    head(fr, "TO CLIMB ALL THE WAY", 96, 256, t, 320.66, size=92, col=WHITE, max_w=920)
    head(fr, "FROM LOW", 96, 392, t, 321.84, size=150, col=(255, 170, 120), max_w=900, glow=8, glow_color=(90, 40, 10))
    head(fr, "TO VERY HIGH", 96, 546, t, 322.60, size=142, col=GREEN_ACC, max_w=900, glow=8, glow_color=(10, 70, 30))
    line_in(fr, "WITHIN A FEW DECADES", 100, 668, t, 323.94, face="inter", size=38, weight=800, col=CREAM, max_w=900)
    # staircase illustration (4 HDI tiers)
    tiers = [("LOW", 170, (255, 160, 110), 321.84), ("MEDIUM", 270, (255, 214, 130), 322.02),
             ("HIGH", 370, (200, 232, 160), 322.20), ("VERY HIGH", 470, (140, 240, 170), 322.60)]
    base_y = 716
    for i, (nm, hh, col, t0) in enumerate(tiers):
        u = sm(t, t0, t0 + 0.45)
        if u <= 0.004:
            continue
        x0 = 1020 + i * 212
        y0 = base_y - hh * u
        rect(fr, x0, y0, x0 + 176, base_y, col, alpha=0.80 * u)
        rect(fr, x0, y0, x0 + 176, y0 + 5, (255, 255, 255), alpha=0.30 * u)
        draw_text(fr, nm, x0 + 88, base_y + 34, "cond", 34, 900, fill=col if i == 3 else WHITE, anchor="mm",
                  alpha=u, shadow=0.8, sy=2, sblur=5)
    # climbing marker
    pu = sm(t, 322.35, 323.25)
    if pu > 0.004:
        mx = 1020 + 88 + 3 * 212 * pu
        my = base_y - (170 + (470 - 170) * pu) - 26
        fill_circle(fr, mx, my, 15, (255, 255, 255), alpha=0.95, glow=16, glow_alpha=0.6)
        fill_circle(fr, mx, my, 8, GOLD, alpha=0.95)
    ill_tag(fr, "HDI CATEGORY TIERS · ILLUSTRATIVE", 1560, 232, t, 321.9, col=SAND, size=18, alpha=0.72)
    return fr


# ================================================================== S41 324.90–332.80  GDP per capita $14,874, ~75th
def s41_gdppc(t, lt):
    cam = wck([(324.7, 104.0, 35.5, 4.88, 0.0), (332.9, 104.2, 35.4, 4.96, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.32, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.12)
    kicker(fr, "ITS NOMINAL GDP PER CAPITA SITS AROUND", 96, 150, t, 325.54, col=GOLD, size=29)
    counter(fr, 92, 312, t, 327.80, 1.1, 14874, fmt="${:,.0f}", v0=0.0, size=226, anchor="lm", col=WHITE,
            kind="boom", gain=0.0, glow=6, glow_color=(90, 60, 10))
    line_in(fr, "NOMINAL · PER PERSON · US DOLLARS", 100, 436, t, 328.92, face="mono", size=21, weight=500, col=SAND,
            alpha=0.85)
    kicker(fr, "RANKING ROUGHLY", 96, 548, t, 330.86, col=SAND, size=30)
    counter(fr, 92, 682, t, 331.24, 0.8, 75, fmt="{:,.0f}", v0=40.0, size=196, anchor="lm", col=GOLD, prefix="#",
            suffix="  GLOBALLY", suffix_col=(255, 232, 176), suffix_size=86, kind="boom", gain=-1.0, glow=6,
            glow_color=(90, 60, 10))
    ill_tag(fr, "RANKING · APPROXIMATE", 1860, 92, t, 331.6, col=SAND, size=17, alpha=0.66, anchor="rm")
    return fr


# ================================================================== S42 332.80–345.0  ahead of many developing nations
def s42a_ahead(t, lt):
    cam = wck([(332.6, 104.4, 35.3, 4.96, 0.0), (338.0, 104.0, 35.5, 4.9, 0.0), (345.2, 104.2, 35.4, 4.86, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.36, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.11)
    kicker(fr, "THAT PUTS CHINA AHEAD OF MANY DEVELOPING NATIONS", 96, 150, t, 333.0, col=GOLD, size=28)
    rows = [("tab_world", "SOUTH ASIA", 335.84, (255, 196, 110)), ("tab_world", "SUB-SAHARAN AFRICA", 336.88,
                                                                     (255, 170, 120)),
            ("tab_world", "PARTS OF LATIN AMERICA", 338.24, (140, 240, 170)), ("tab_world", "SOUTHEAST ASIA", 339.44,
                                                                              (140, 214, 255))]
    for i, (ic, nm, t0, col) in enumerate(rows):
        lrow(fr, 96 + 330, 286 + i * 104, 660, 92, ic, nm, accent=col, t=t, t0=t0, num=f"0{i + 1}", title_size=50,
             gain=-2.4)
    line_in(fr, "IN TERMS OF", 100, 706, t, 340.62, face="inter", size=30, weight=800, col=SAND)
    tag(fr, "INFRASTRUCTURE", 228, 782, t, 340.96, col=BLUE_ACC, size=28, icon="tab_road", anchor="mm", bg=(8, 16, 28))
    tag(fr, "AVERAGE INCOME", 566, 782, t, 341.58, col=GOLD, size=28, icon="tab_coins", anchor="mm", bg=(24, 18, 8))
    tag(fr, "LIFE EXPECTANCY", 906, 782, t, 343.00, col=GREEN_ACC, size=28, icon="tab_heartbeat", anchor="mm",
        bg=(8, 22, 14))
    return fr


# ================================================================== S42b 345.0–351.96  still trailing wealthier economies
def s42b_trailing(t, lt):
    cam = wck([(344.8, 104.2, 35.4, 4.86, 0.0), (350.0, 104.4, 35.3, 4.90, 0.0), (352.2, 104.6, 35.2, 4.94, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.40, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.10)
    kicker(fr, "YET IT IS STILL", 96, 150, t, 345.08, col=CORAL, size=30)
    head(fr, "TRAILING", 96, 272, t, 345.62, size=190, col=WHITE, max_w=900)
    # items row: wealthier Western economies, Japan, South Korea, Singapore
    items = [(430, "badge", "tab_building-bank", "WEALTHIER WESTERN", "ECONOMIES", 345.62, (140, 206, 255)),
             (780, "flag", "japan", "JAPAN", None, 347.22, (255, 170, 150)),
             (1120, "flag", "south_korea", "SOUTH KOREA", None, 348.06, (150, 214, 255)),
             (1460, "flag", "singapore", "SINGAPORE", None, 348.86, (255, 150, 130))]
    for cx_, kind, key, l1, l2, t0, col in items:
        if t < t0:
            continue
        ev(t0, "pop", -2.4)
        a, sc = pop(t, t0, 0.32, 2.0)
        cy_ = 470.0
        if kind == "flag":
            draw_flag(fr, key, cx_, cy_, size=int(140 * sc), alpha=a, scale=1.0)
        else:
            draw_badge(fr, cx_, cy_, key, int(130 * sc), bg=col, fg=fg_for(col), alpha=a, border=5)
        draw_text(fr, l1, cx_, cy_ + 116, "cond", int(46 * sc), 900, fill=WHITE, anchor="mm", alpha=a, shadow=0.75,
                  sy=3, sblur=7)
        if l2:
            draw_text(fr, l2, cx_, cy_ + 116 + int(46 * sc), "cond", int(46 * sc), 900, fill=WHITE, anchor="mm",
                      alpha=a, shadow=0.75, sy=3, sblur=7)
    line_in(fr, "IN PER-CAPITA WEALTH", 100, 742, t, 349.88, face="cond", size=64, weight=900, col=GOLD, max_w=1000)
    line_in(fr, "AND SOCIAL SAFETY NETS", 100, 830, t, 350.58, face="cond", size=64, weight=900, col=(255, 232, 176),
            max_w=1000)
    return fr


# ================================================================== S43 351.96–358.22  what do people love? first, convenience & safety
def s43_love(t, lt):
    cam = ck("shanghai10", [(351.8, 121.47, 31.23, 10.0, 0.0), (355.5, 121.50, 31.24, 10.25, 0.0),
                            (358.4, 121.48, 31.23, 10.35, 0.0)], t)
    fr = mapshot("shanghai10", cam, GOLD_MAP, dark=0.30, l=0.86, lf=0.54, t=0.28, b=0.44, clouds=0.4, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=3.4, cloud_lon=121.47, cloud_lat=31.23, border_alpha=0.14)
    T2 = 355.68
    kicker(fr, "SO, WHAT DO PEOPLE LOVE", 96, 150, t, 352.10, col=GOLD, size=30, t1=T2)
    head(fr, "ABOUT LIVING", 96, 274, t, 353.18, size=160, col=WHITE, max_w=1150, t1=T2)
    head(fr, "IN CHINA?", 96, 448, t, 354.66, size=196, col=GOLD, max_w=1100, t1=T2, glow=8, glow_color=(110, 70, 10))
    kicker(fr, "FIRST,", 96, 150, t, T2 + 0.10, col=GOLD, size=30)
    head(fr, "CONVENIENCE", 96, 286, t, 356.58, size=184, col=GREEN_ACC, max_w=1120, glow=8, glow_color=(10, 70, 30))
    head(fr, "& SAFETY", 96, 474, t, 357.42, size=184, col=WHITE, max_w=1000)
    if t >= 356.4:
        draw_badge(fr, 1580, 760, "tab_shield-check", 150, bg=GREEN_ACC, fg=(6, 26, 16), alpha=sm(t, 356.5, 356.9),
                   border=6)
    return fr


# ================================================================== S44 358.22–366.08  street crime low; Shanghai, Chengdu, Beijing at midnight
def s44_midnight(t, lt):
    cam = ck("chn5", [(358.1, 108.0, 33.5, 4.82, 0.0), (362.0, 108.4, 33.8, 4.88, 0.0), (366.2, 108.8, 34.0, 4.92, 0.0)],
             t, cx=1120, cy=548)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.36, l=0.86, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.11)
    kicker(fr, "STREET CRIME IN MAJOR CITIES IS", 96, 150, t, 358.32, col=GOLD, size=29)
    head(fr, "REMARKABLY LOW", 96, 276, t, 360.26, size=158, col=GREEN_ACC, max_w=1050, glow=8,
         glow_color=(10, 70, 30))
    line_in(fr, "YOU CAN WALK THROUGH", 100, 424, t, 362.16, face="inter", size=38, weight=800, col=CREAM)
    for lo, la, t0, nm, dx, dy in ((121.47, 31.23, 362.66, "SHANGHAI", 40, -70),
                                   (104.07, 30.67, 363.40, "CHENGDU", -70, 110),
                                   (116.40, 39.90, 363.98, "BEIJING", 70, -120)):
        apop(fr, cam, lo, la, t, t0, 366.08, kind="chip", icon="tab_building-skyscraper", text=nm, col=GOLD, dx=dx,
             dy=dy, size=32, gain=-3.0, bg=(24, 18, 8), stem=True)
    if t >= 364.5:
        tag(fr, "AT MIDNIGHT · WITHOUT MUCH WORRY", 1824, 150, t, 364.54, col=ICE_C, size=26, icon="tab_moon",
            anchor="rm", bg=(6, 12, 24), bg_alpha=0.86)
    if t >= 362.0:
        halo(fr, 1430, 620, 330, GOLD, 0.035 * sm(t, 362.0, 363.0), sy=0.8)
    return fr


# ================================================================== S45 366.08–371.94  delivery apps: 20 minutes, tiny fee
def s45_delivery(t, lt):
    cam = ck("chn5", [(365.9, 106.0, 33.5, 4.86, 0.0), (369.5, 106.3, 33.6, 4.9, 0.0), (372.1, 106.5, 33.6, 4.94, 0.0)],
             t, cx=1050, cy=548)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.34, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.11)
    kicker(fr, "DELIVERY APPS BRING", 96, 150, t, 366.18, col=GOLD, size=30)
    head(fr, "ALMOST ANYTHING", 96, 266, t, 367.04, size=132, col=WHITE, max_w=1000)
    head(fr, "TO YOUR DOOR", 96, 422, t, 368.32, size=150, col=GOLD, max_w=1000, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "IN", 100, 590, t, 369.12, face="inter", size=42, weight=800, col=CREAM)
    counter(fr, 92, 724, t, 369.42, 0.8, 20, fmt="{:.0f}", v0=0.0, size=206, anchor="lm", col=(140, 240, 170),
            suffix=" MINUTES", suffix_col=(220, 255, 232), suffix_size=92, kind="boom", gain=0.0, glow=6,
            glow_color=(10, 70, 30))
    apop(fr, cam, 121.47, 31.23, t, 366.6, 371.94, kind="tile", icon="tab_bike", col=GREEN_ACC,
         lines=["20-MINUTE DELIVERY", "FOR A TINY FEE"], w=560, h=112, title_size=44, sub_size=22, dx=-160, dy=-120,
         gain=-2.0, bg=(6, 20, 14))
    return fr


# ================================================================== S46 371.94–375.74  high-speed trains cross entire provinces
_Rail = [
    [(116.4, 39.9), (115.4, 37.6), (114.5, 35.0), (114.3, 30.6), (113.4, 28.2), (113.26, 23.13)],
    [(121.47, 31.23), (120.0, 31.6), (118.8, 32.0), (117.3, 31.8), (115.9, 30.9), (114.3, 30.6), (112.9, 30.3),
     (111.3, 30.7), (109.5, 30.4), (107.4, 29.6), (105.5, 29.4), (104.07, 30.67)],
    [(116.4, 39.9), (114.5, 38.0), (112.5, 37.2), (110.5, 35.4), (108.94, 34.34), (107.1, 34.3), (105.7, 33.4),
     (104.07, 30.67)],
    [(113.26, 23.13), (111.8, 23.0), (110.3, 22.7), (108.3, 22.8), (106.6, 23.4), (105.0, 24.3), (102.7, 25.0)],
]


def s46_trains(t, lt):
    cam = ck("east8", [(371.8, 117.4, 33.4, 5.80, 0.0), (373.6, 117.8, 33.2, 5.92, 0.0), (375.9, 118.2, 33.0, 6.0, 0.0)],
             t, cx=1210, cy=535)
    fr = mapshot("east8", cam, GOLD_MAP, dark=0.24, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.45, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=117.5, cloud_lat=33.2, border_alpha=0.18)
    for i, ln in enumerate(_Rail):
        t0 = 371.96 + i * 0.20
        p = sm(t, t0, t0 + 1.5)
        ev(t0, "riser", -9.0)
        if p > 0.004:
            pts = dense_path(ln, 0.12)
            x, y = cam.project(pts[:, 0], pts[:, 1])
            glow_stroke(fr, np.stack([x, y], 1).astype(np.float32), GOLD, 5.0, 0.96, 13, 0.5, progress=p,
                        core_color=(255, 246, 204))
        if p >= 0.999:
            for (lo, la) in (ln[0], ln[-1]):
                px, py = cam.project(lo, la)
                fill_circle(fr, float(px), float(py), 5.0, (255, 240, 196), alpha=0.95, glow=9, glow_alpha=0.5)
    kicker(fr, "HIGH-SPEED TRAINS", 96, 150, t, 371.98, col=GOLD, size=30)
    head(fr, "CROSS ENTIRE", 96, 274, t, 373.10, size=146, col=WHITE, max_w=900)
    head(fr, "PROVINCES", 96, 446, t, 374.04, size=184, col=GOLD, max_w=900, glow=8, glow_color=(110, 70, 10))
    head(fr, "IN A FEW HOURS", 96, 634, t, 374.98, size=104, col=TEAL, max_w=920, glow=6, glow_color=(10, 70, 80))
    apop(fr, cam, 112.98, 28.19, t, 373.4, 375.74, kind="chip", icon="tab_train", text="CHANGSHA · RAIL HUB", col=GOLD,
         dx=-170, dy=130, size=24, gain=-3.4, bg=(24, 18, 8))
    return fr


# ================================================================== S47 375.74–379.86  public transit clean, cheap, punctual
def s47_transit(t, lt):
    cam = ck("beijing10", [(375.6, 116.40, 39.90, 10.0, 0.0), (378.0, 116.42, 39.91, 10.25, 0.0),
                           (380.0, 116.40, 39.90, 10.32, 0.0)], t)
    fr = mapshot("beijing10", cam, COOL_MAP, dark=0.28, l=0.86, lf=0.54, t=0.28, b=0.44, clouds=0.4, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=3.4, cloud_lon=116.4, cloud_lat=39.9, border_alpha=0.14)
    kicker(fr, "AND PUBLIC TRANSIT IS", 96, 150, t, 375.84, col=(150, 214, 240), size=30)
    head(fr, "PUBLIC TRANSIT", 96, 270, t, 376.12, size=160, col=WHITE, max_w=1150)
    rows = [("tab_check", "CLEAN", 377.06, (140, 240, 170)), ("tab_coins", "CHEAP", 377.80, (255, 214, 110)),
            ("tab_clock", "PUNCTUAL", 378.76, (150, 214, 255))]
    for i, (ic, nm, t0, col) in enumerate(rows):
        if t < t0:
            continue
        ev(t0, "pop", -2.4)
        a, sc = pop(t, t0, 0.30, 2.0)
        x = 96 + i * 400
        y = 470 + i * 128
        draw_badge(fr, x + 52 * sc, y, ic, int(96 * sc), bg=col, fg=(8, 16, 22), alpha=a, border=5)
        draw_text(fr, nm, x + 124 + 10, y, "cond", int(150 * sc), 900, fill=col, anchor="lm", alpha=a, shadow=0.75,
                  sy=5, sblur=12)
    return fr


# ================================================================== S48 379.86–391.76  culinary heritage -> feels effortless
def s48_food(t, lt):
    cam = ck("chn5", [(379.7, 105.5, 32.5, 4.80, 0.0), (386.0, 106.0, 32.8, 4.86, 0.0), (392.0, 106.4, 33.0, 4.9, 0.0)],
             t, cx=1050, cy=548)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.34, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.11)
    kicker(fr, "ADD IN AN ASTONISHING", 96, 150, t, 379.98, col=GOLD, size=30)
    head(fr, "CULINARY", 96, 262, t, 380.90, size=176, col=WHITE, max_w=900)
    head(fr, "HERITAGE", 96, 432, t, 381.98, size=186, col=GOLD, max_w=900, glow=8, glow_color=(110, 70, 10))
    apop(fr, cam, 104.07, 30.67, t, 383.54, 391.76, kind="chip", icon="tw_1f372", text="SICHUAN HOTPOT", col=CORAL,
         dx=-70, dy=140, size=28, gain=-3.0, bg=(26, 12, 8), stem=True)
    apop(fr, cam, 113.26, 23.13, t, 385.00, 391.76, kind="chip", icon="tw_1f375", text="CANTONESE DIM SUM", col=AMBER,
         dx=150, dy=10, size=28, gain=-3.0, bg=(26, 18, 8), stem=True)
    apop(fr, cam, 103.80, 36.06, t, 386.42, 391.76, kind="chip", icon="tw_1f35c", text="LANZHOU NOODLES", col=(255, 226, 170),
         dx=-10, dy=-100, size=28, gain=-3.0, bg=(26, 18, 8), stem=True)
    line_in(fr, "AND EVERYDAY LIFE IN MAJOR CITIES", 100, 606, t, 388.36, face="inter", size=36, weight=800, col=CREAM,
            max_w=900)
    head(fr, "CAN FEEL EFFORTLESS", 96, 720, t, 390.64, size=96, col=GREEN_ACC, max_w=980, glow=6,
         glow_color=(10, 70, 30))
    return fr



# ================================================================== S49 391.76–395.72  what do people dislike or struggle with?
def s49_dislike(t, lt):
    cam = wck([(391.6, 104.2, 35.4, 4.86, 0.0), (395.9, 104.0, 35.5, 4.92, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.46, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.10)
    kicker(fr, "AND WHAT DO PEOPLE", 96, 150, t, 391.86, col=CORAL, size=30)
    head(fr, "DISLIKE,", 96, 286, t, 393.12, size=210, col=WHITE, max_w=1100)
    head(fr, "OR STRUGGLE WITH?", 96, 466, t, 393.72, size=110, col=CORAL, max_w=1200)
    head(fr, "THE MOST?", 96, 616, t, 395.04, size=176, col=GOLD, max_w=1000, glow=8, glow_color=(110, 70, 10))
    return fr


# ================================================================== S50 395.72–400.26  hyper-competition & cost of living
def s50_pressure(t, lt):
    cam = wck([(395.6, 104.0, 35.5, 4.92, 0.0), (400.4, 104.2, 35.4, 4.88, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.44, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.10)
    kicker(fr, "THE BIGGEST EVERYDAY PRESSURES ARE", 96, 150, t, 395.84, col=CORAL, size=29)
    head(fr, "HYPER-COMPETITION", 96, 292, t, 397.76, size=126, col=WHITE, max_w=940)
    head(fr, "& COST OF LIVING", 96, 456, t, 399.12, size=132, col=GOLD, max_w=940, glow=8, glow_color=(110, 70, 10))
    # two illustrative pressure gauges
    for cx_, cy_, r, frac, col, t0, lab in ((1290, 470, 148, 0.86, CORAL, 397.76, "COMPETITION"),
                                            (1650, 470, 148, 0.78, GOLD, 399.12, "COST OF LIVING")):
        if t < t0:
            continue
        ev(t0, "pop", -2.4)
        a, sc = pop(t, t0, 0.32, 2.0)
        gauge(fr, cx_, cy_, r * sc, frac * sm(t, t0 + 0.1, t0 + 0.9), col, alpha=a, width=20.0, glow=16.0)
        draw_text(fr, lab, cx_, cy_ + r + 54, "cond", 44, 900, fill=WHITE, anchor="mm", alpha=a, shadow=0.75, sy=3,
                  sblur=7)
    ill_tag(fr, "PRESSURE GAUGES · ILLUSTRATIVE", 1470, 768, t, 398.0, col=SAND, size=17, alpha=0.66)
    return fr


# ================================================================== S51 400.26–405.44  academic pressure, Gaokao
def s51_gaokao(t, lt):
    cam = ck("chn7", [(400.1, 104.6, 35.4, 5.08, 0.0), (405.6, 105.0, 35.2, 5.14, 0.0)], t, cx=1060, cy=546)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.44, l=0.84, lf=0.54, t=0.28, b=0.46, clouds=0.35, cloud_t=t,
                 cloud_amt=0.07, cloud_zoom=2.2, cloud_lon=104.8, cloud_lat=35.3, border_alpha=0.16)
    kicker(fr, "STUDENTS FACE", 96, 150, t, 400.36, col=SAND, size=30)
    head(fr, "INTENSE ACADEMIC", 96, 272, t, 401.72, size=138, col=WHITE, max_w=920)
    head(fr, "PRESSURE", 96, 440, t, 402.18, size=200, col=(255, 214, 110), max_w=900, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "LEADING UP TO THE", 100, 612, t, 403.14, face="inter", size=38, weight=800, col=CREAM)
    px, py = 1470.0, 470.0
    pa, psc = panel(fr, px, py, 740, 440, t, 403.3, accent=GOLD, fill=(16, 12, 8), fill_alpha=0.92, gain=-3.0)
    if pa > 0.004:
        if t >= 403.40:
            ev(403.40, "boom", -1.0)
            aa, sc = pop(t, 403.40, 0.34, 2.0)
            draw_badge(fr, px, py - 118, "tab_file-text", int(96 * sc), bg=GOLD, fg=(24, 18, 8), alpha=aa, border=5)
            draw_text(fr, "GAOKAO", px, py + 6, "cond", int(150 * sc), 900, fill=(255, 226, 150), anchor="mm",
                      alpha=aa, shadow=0.72, sy=6, sblur=14)
            draw_text(fr, "NATIONAL COLLEGE ENTRANCE EXAM", px, py + 118, "inter", int(27 * sc), 800, fill=WHITE,
                      anchor="mm", alpha=aa, shadow=0.85, sy=2, sblur=5)
    return fr


# ================================================================== S52 405.44–413.84  young professionals: hours, housing, job market
def s52_young(t, lt):
    cam = ck("shanghai10", [(405.3, 121.50, 31.22, 10.45, 0.0), (409.0, 121.45, 31.24, 10.7, 0.0),
                            (414.0, 121.47, 31.23, 10.8, 0.0)], t)
    fr = mapshot("shanghai10", cam, COOL_MAP, dark=0.30, l=0.86, lf=0.54, t=0.28, b=0.44, clouds=0.4, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=3.4, cloud_lon=121.47, cloud_lat=31.23, border_alpha=0.14)
    kicker(fr, "YOUNG PROFESSIONALS TALK OPENLY ABOUT", 96, 150, t, 405.56, col=(150, 214, 240), size=29)
    lrow(fr, 96 + 340, 300, 680, 100, "tab_clock-hour-4", "LONG WORKING HOURS", accent=CORAL, t=t, t0=407.54,
         num="01", title_size=52, gain=-2.4)
    lrow(fr, 96 + 340, 422, 680, 100, "tab_home", "HIGH HOUSING PRICES", accent=AMBER, t=t, t0=409.08, num="02",
         title_size=52, gain=-2.4)
    line_in(fr, "RELATIVE TO SALARIES IN MAJOR CITIES", 132, 494, t, 409.96, face="inter", size=27, weight=800,
            col=(255, 214, 150), max_w=680)
    lrow(fr, 96 + 340, 620, 680, 100, "tab_briefcase", "SLOWING JOB MARKET", accent=BLUE_ACC, t=t, t0=412.40,
         num="03", title_size=52, gain=-2.4)
    return fr


# ================================================================== S53 413.84–419.58  aging rapidly -> pensions & healthcare
def s53_aging(t, lt):
    cam = ck("chn7", [(413.7, 104.0, 35.5, 5.00, 0.0), (416.0, 104.2, 35.4, 5.06, 0.0), (419.8, 104.4, 35.3, 5.10, 0.0)],
             t, cx=1080, cy=546)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.42, l=0.84, lf=0.54, t=0.28, b=0.46, clouds=0.35, cloud_t=t,
                 cloud_amt=0.07, cloud_zoom=2.2, cloud_lon=104.2, cloud_lat=35.4, border_alpha=0.16)
    kicker(fr, "ON TOP OF THAT, CHINA IS", 96, 150, t, 414.02, col=GOLD, size=30)
    head(fr, "AGING RAPIDLY", 96, 280, t, 415.32, size=182, col=GOLD, max_w=960, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "PUTTING LONG-TERM PRESSURE ON", 100, 440, t, 416.82, face="inter", size=38, weight=800, col=CREAM,
            max_w=900)
    tile(fr, 96 + 320, 566, 640, 116, "tab_coins", ["PENSIONS"], col=AMBER, t=t, t0=418.14, size=56, gain=-2.4)
    tile(fr, 96 + 330, 706, 660, 116, "tab_heartbeat", ["HEALTHCARE"], col=CORAL, t=t, t0=418.96, size=56, gain=-2.4)
    if t >= 415.5:
        a, sc = pop(t, 415.5, 0.34, 2.0)
        halo(fr, 1490, 500, 280, GOLD, 0.05 * a, sy=1.0)
        draw_badge(fr, 1490, 480, "tab_hourglass", int(190 * sc), bg=(26, 20, 10), fg=GOLD, alpha=a, border=8)
        draw_text(fr, "LONG-TERM PRESSURE", 1490, 662, "inter", 27, 800, fill=SAND, anchor="mm",
                  alpha=a * sm(t, 416.9, 417.3), shadow=0.85, sy=2, sblur=4)
    return fr


# ================================================================== S54 419.58–424.66  rural areas lag behind coastal megacities
def s54_rural(t, lt):
    cam = ck("chn5", [(419.4, 108.5, 33.5, 4.84, 0.0), (424.8, 108.8, 33.7, 4.90, 0.0)], t, cx=1050, cy=548)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.34, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.11)
    kicker(fr, "WHILE RURAL AREAS STILL", 96, 150, t, 419.70, col=GREEN_ACC, size=30)
    head(fr, "LAG BEHIND", 96, 280, t, 420.86, size=190, col=WHITE, max_w=1000)
    head(fr, "COASTAL MEGACITIES", 96, 456, t, 421.80, size=138, col=GOLD, max_w=1080, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "IN INCOME AND SERVICES", 100, 612, t, 423.00, face="inter", size=40, weight=800, col=CREAM, max_w=900)
    apop(fr, cam, 106.70, 26.60, t, 420.12, 424.66, kind="chip", icon="tab_leaf", text="RURAL INTERIOR", col=GREEN_ACC,
         dx=-220, dy=-10, size=27, gain=-3.0, bg=(6, 20, 14), stem=True)
    apop(fr, cam, 121.47, 31.23, t, 421.80, 424.66, kind="tile", icon="tab_building-skyscraper", col=GOLD,
         lines=["COASTAL MEGACITIES", "HIGHER INCOME · MORE SERVICES"], w=620, h=112, title_size=44, sub_size=22,
         dx=-60, dy=140, gain=-2.0, bg=(24, 18, 8))
    return fr


# ================================================================== S55 424.66–432.42  floods, droughts, famines, 20th-century disruptions
def s55_cycles(t, lt):
    cam = wck([(424.5, 104.0, 35.5, 4.88, 0.0), (428.5, 104.2, 35.4, 4.94, 0.0), (432.6, 104.0, 35.5, 4.9, 0.0)], t)
    fr = wmap("chn5", cam, GOLD_MAP, dark=0.46, l=0.84, lf=0.54, t=0.30, b=0.44, cloud_t=t, border_alpha=0.22,
              cloud_amt=0.10)
    kicker(fr, "HISTORICALLY, THE POPULATION HAS ENDURED", 96, 150, t, 424.78, col=SAND, size=29)
    head(fr, "DEVASTATING CYCLES", 96, 268, t, 426.46, size=136, col=WHITE, max_w=1150)
    rows = [("tw_1f30a", "FLOODS", 427.88, (140, 206, 255)),
            ("tab_sun-high", "DROUGHTS", 428.68, (255, 170, 110)),
            ("tab_alert-triangle", "FAMINES", 429.24, CORAL),
            ("tab_clock-exclamation", "20TH-CENTURY DISRUPTIONS", 430.22, (200, 204, 240))]
    for i, (ic, nm, t0, col) in enumerate(rows):
        lrow(fr, 96 + 350, 430 + i * 104, 700, 90, ic, nm, accent=col, t=t, t0=t0, num=f"0{i + 1}",
             title_size=46 if i == 3 else 54, gain=-2.4)
    return fr


# ================================================================== S56 432.42–438.44  memories -> stability, savings, hard work
def s56_values(t, lt):
    cam = ck("chn7", [(432.3, 111.0, 34.5, 5.00, 0.0), (435.0, 111.6, 34.3, 5.08, 0.0), (438.6, 112.0, 34.2, 5.14, 0.0)],
             t, cx=1160, cy=546)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.34, l=0.86, lf=0.54, t=0.28, b=0.44, clouds=0.4, cloud_t=t,
                 cloud_amt=0.08, cloud_zoom=2.2, cloud_lon=111.5, cloud_lat=34.3, border_alpha=0.18)
    kicker(fr, "MEMORIES THAT CONTINUE TO SHAPE", 96, 150, t, 432.54, col=SAND, size=29)
    head(fr, "A DEEP CULTURAL", 96, 262, t, 434.36, size=136, col=WHITE, max_w=1000)
    head(fr, "FOCUS ON", 96, 430, t, 435.10, size=166, col=GOLD, max_w=900, glow=8, glow_color=(110, 70, 10))
    tile(fr, 96 + 340, 548, 680, 108, "tab_scale", ["STABILITY"], col=BLUE_ACC, t=t, t0=435.72, size=54, gain=-2.4)
    tile(fr, 96 + 340, 668, 680, 108, "tab_coins", ["SAVINGS"], col=AMBER, t=t, t0=436.58, size=54, gain=-2.4)
    tile(fr, 96 + 340, 788, 680, 108, "tw_1f4aa", ["HARD WORK"], col=CORAL, t=t, t0=437.58, size=54, gain=-2.4)
    return fr

SHOTS_C = [
    (289.32, 301.45, s38_pause),
    (301.45, 309.04, s38b_daily),
    (309.04, 319.08, s39_hdi),
    (319.08, 324.90, s40_climb),
    (324.90, 332.80, s41_gdppc),
    (332.80, 345.00, s42a_ahead),
    (345.00, 351.96, s42b_trailing),
    (351.96, 358.22, s43_love),
    (358.22, 366.08, s44_midnight),
    (366.08, 371.94, s45_delivery),
    (371.94, 375.74, s46_trains),
    (375.74, 379.86, s47_transit),
    (379.86, 391.76, s48_food),
    (391.76, 395.72, s49_dislike),
    (395.72, 400.26, s50_pressure),
    (400.26, 405.44, s51_gaokao),
    (405.44, 413.84, s52_young),
    (413.84, 419.58, s53_aging),
    (419.58, 424.66, s54_rural),
    (424.66, 432.42, s55_cycles),
    (432.42, 438.44, s56_values),
]
