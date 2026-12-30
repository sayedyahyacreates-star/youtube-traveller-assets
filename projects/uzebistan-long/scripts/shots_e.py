#!/usr/bin/env python3
"""Shots S45–S52 (527.93–652.00 s): who wants to live here, who leaves, the map & the bridge, corridors, the young workforce, three balances, final question, CTA."""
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


# ================================================================== S45 527.93–541.99  who wants to live here
def s45_wants(t, lt):
    cam = mcam("uzb5", 64.6, 41.4, 5.30)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.72, border_alpha=0.12, clouds=0.5, cloud_t=t, cloud_amt=0.06,
                 cloud_zoom=2.3, l=0.86, lf=0.52, t=0.26, b=0.48)
    kicker(fr, "WHO WANTS TO LIVE HERE?", 96, 152, t, 528.1, size=28)
    words(fr, "WHO WANTS TO", 92, 284, t, 528.6, stagger=0.09, size=116, max_w=900, col=WHITE)
    words(fr, "LIVE HERE?", 92, 400, t, 529.15, stagger=0.09, size=116, max_w=900, col=GOLD)
    rows_l = [(529.45, "TOURISTS", "Drawn to Silk Road heritage", "tab_plane", ICE_C),
              (531.95, "REMOTE WORKERS", "Tashkent: low costs, fast-improving cafés", "tw_1f4bb", MINT)]
    rows_r = [(530.05, "HISTORY LOVERS", "2,500 years of living monuments", "tab_history", GOLD),
              (538.3, "REGIONAL BUSINESSES", "Central Asia's largest consumer market", "tab_briefcase", AMBER)]
    tcol(fr, 500, 522, rows_l, t, w=840, h=112, step=138, size=42, sub_size=22)
    tcol(fr, 1420, 522, rows_r, t, w=840, h=112, step=138, size=42, sub_size=22)
    apop(fr, cam, TASHKENT[0], TASHKENT[1], t, 532.1, 541.85, kind="chip", text="TASHKENT", col=MINT, dx=40, dy=-110,
         size=30, gain=-2.4)
    return fr


# ================================================================== S46 541.99–557.31  who leaves or avoids it
def s46_leaves(t, lt):
    cam = mcam("uzb5", 64.6, 41.4, 5.32)
    fr = mapshot("uzb5", cam, None, dark=0.82, border_alpha=0.08, clouds=0.5, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.3)
    kicker(fr, "WHO TENDS TO LEAVE OR AVOID MOVING HERE?", 96, 152, t, 542.15, size=28)
    words(fr, "WHO LEAVES?", 92, 284, t, 543.6, stagger=0.08, size=132, max_w=1000, col=WHITE)
    rows = [(545.2, "AMBITIOUS PROFESSIONALS", "Seeking global salaries & scale", "tab_briefcase", GOLD),
            (548.15, "PRESS & POLITICAL FREEDOMS", "Prioritized by journalists & advocates", "tab_world", ICE_C),
            (551.85, "HEAT & LANDLOCKED TRAVEL COSTS", "Sensitive to extreme heat and travel costs", "tab_temperature-plus", HOT)]
    tcol(fr, 960, 430, rows, t, w=1120, h=108, step=126, size=44, sub_size=24)
    return fr


# ================================================================== S47 557.31–574.73  back to the map: obstacle -> bridge
BRIDGE_KEYS = [(557.31, 60.0, 39.0, 412.0, 1260.0, 550.0, 0.0),
               (567.9, 55.0, 39.5, 424.0, 1260.0, 550.0, 0.0),
               (574.73, 60.0, 40.0, 448.0, 1260.0, 550.0, 0.0)]


def s47_bridge(t, lt):
    fr, gc = gshot(t, BRIDGE_KEYS, phase=0.65, s=0.9, scale=0.6)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.24, line_w=4.2, glow=12, core=GOLD_CORE)
    look = sm(t, 560.8, 561.7) * (1 - sm(t, 568.2, 569.2))
    if look > 0.004:
        for nm in NEIGH5:
            globe_country(fr, gc, nm, col=CORAL, line_w=2.0, glow=5, alpha=0.55 * look, core=(255, 226, 220))
    kicker(fr, "NOW LOOK BACK AT THAT MAP", 96, 156, t, 557.5, size=29)
    words(fr, "DOUBLY", 92, 282, t, 560.15, stagger=0.0, size=124, max_w=640, col=WHITE)
    words(fr, "LANDLOCKED", 92, 402, t, 560.65, stagger=0.0, size=124, max_w=680, col=WHITE)
    line_in(fr, "ITS GREATEST OBSTACLE", 96, 472, t, 562.05, size=34, col=CORAL, t1=567.5)
    tag(fr, "RAISING SHIPPING COSTS", 150, 560, t, 563.6, col=CORAL, size=30, icon="tab_route", anchor="lm", t1=567.5)
    tag(fr, "ISOLATED FROM OCEAN TRADE", 150, 640, t, 565.05, col=CORAL, size=30, icon="tab_anchor", anchor="lm", t1=567.5)
    kicker(fr, "YET IN THE 21ST CENTURY", 96, 560, t, 568.1, col=MINT, size=29)
    words(fr, "A STRATEGIC", 92, 672, t, 570.2, stagger=0.08, size=104, max_w=640, col=WHITE)
    words(fr, "BRIDGE", 92, 782, t, 572.3, stagger=0.0, size=118, max_w=640, col=MINT)
    return fr


# ================================================================== S48 574.73–588.91  positioned between four regions; rail, hubs, chokepoints
CORR_KEYS = [(574.73, 72.0, 36.0, 424.0, 1265.0, 548.0, 0.0),
             (588.91, 62.0, 38.0, 446.0, 1265.0, 548.0, 0.0)]


def s48_corridors(t, lt):
    fr, gc = gshot(t, CORR_KEYS, phase=0.85, s=0.9, scale=0.6)
    globe_country(fr, gc, "Uzbekistan", col=GOLD, fill_a=0.24, line_w=4.2, glow=12, core=GOLD_CORE)
    # conceptual dashed corridors (illustrative only)
    garc(fr, gc, TASHKENT, XI_AN, bend=0.18, col=GOLD, t=t, t0=580.7, dur=1.0, w=4.6, arrow=True, gain=-8.0,
         dash=20, gap=14)
    garc(fr, gc, TASHKENT, BERLIN, bend=-0.24, col=GOLD, t=t, t0=581.4, dur=1.0, w=4.6, arrow=True, gain=-8.0,
         dash=20, gap=14)
    garc(fr, gc, TASHKENT, DUBAI, bend=0.16, col=GOLD, t=t, t0=582.1, dur=0.9, w=4.6, arrow=True, gain=-8.0,
         dash=20, gap=14)
    garc(fr, gc, TASHKENT, DELHI, bend=0.22, col=GOLD, t=t, t0=582.8, dur=0.9, w=4.6, arrow=True, gain=-8.0,
         dash=20, gap=14)
    glabel(fr, gc, XI_AN[0], XI_AN[1], t, 575.3, 588.8, "CHINA", col=GOLD, size=26, dx=20, dy=56)
    glabel(fr, gc, BERLIN[0], BERLIN[1], t, 577.1, 588.8, "EUROPE", col=GOLD, size=26, dx=-44, dy=-64)
    glabel(fr, gc, DUBAI[0], DUBAI[1], t, 578.0, 588.8, "MIDDLE EAST", col=GOLD, size=26, dx=-30, dy=66)
    glabel(fr, gc, DELHI[0], DELHI[1], t, 578.75, 588.8, "SOUTH ASIA", col=GOLD, size=26, dx=56, dy=40)

    kicker(fr, "POSITIONED DIRECTLY BETWEEN", 96, 156, t, 574.95, size=28)
    for (t0, label, yy, col, ic) in [(575.75, "CHINA", 300, GOLD, "tab_globe"), (577.3, "EUROPE", 380, GOLD, "tab_globe"),
                                     (578.05, "MIDDLE EAST", 460, GOLD, "tab_globe"), (578.8, "SOUTH ASIA", 540, GOLD, "tab_globe")]:
        tag(fr, label, 150, yy, t, t0, col=col, size=32, icon=ic, anchor="lm", t1=579.42)
    kicker(fr, "INVESTING HEAVILY IN NEW EAST-WEST", 96, 250, t, 579.7, size=25, col=GOLD)
    rows = [(583.15, "RAIL CORRIDORS", "New east–west rail links", "tab_train", ICE_C),
            (584.3, "LOGISTICS HUBS", "Freight & trade nodes", "tab_building-factory-2", AMBER),
            (585.35, "ROUTES THAT BYPASS CHOKEPOINTS", "Alternative trade paths", "tab_route", MINT)]
    tcol(fr, 446, 356, rows, t, w=700, h=100, step=114, size=38, sub_size=23)
    ill_tag(fr, "DASHED ARCS: ILLUSTRATIVE CORRIDORS — NOT ACTUAL ROUTES", 102, 724, t, 580.75, col=(240, 232, 208),
            size=19, anchor="lm")
    return fr


# ================================================================== S49 588.91–601.91  young workforce, geographic position, hub
def s49_young(t, lt):
    cam = mcam("uzb5", 64.6, 41.6, 5.80, cx=1370.0, cy=560.0)
    fr = mapshot("uzb5", cam, GOLD_MAP, dark=0.16, l=0.88, lf=0.54, t=0.26, b=0.44, border_alpha=0.24,
                 clouds=0.7, cloud_t=t, cloud_amt=0.10, cloud_zoom=2.4, cloud_lon=64.6, cloud_lat=41.6)
    kicker(fr, "COMBINED WITH A REMARKABLY YOUNG POPULATION", 96, 156, t, 589.15, size=25)
    ring_gauge(fr, 226, 372, 116, 0.33, "≈ 1/3", col=GOLD, t=t, t0=592.45, size=90, thick=22)
    line_in(fr, "OF CITIZENS ARE UNDER 15", 96, 556, t, 592.9, size=29, col=(240, 232, 216), max_w=620)
    rows = [(595.1, "THE WORKFORCE", "A young, growing labor pool", "tab_users", MINT),
            (597.05, "GEOGRAPHIC POSITION", "At the center of Eurasia", "tab_globe", ICE_C),
            (599.45, "MANUFACTURING, TECH & TRANSIT", "Central Asia's primary hub", "tab_building-factory-2", GOLD)]
    tcol(fr, 460, 664, rows, t, w=720, h=96, step=108, size=36, sub_size=22)
    return fr


# ================================================================== S50 601.91–619.07  three balances
def _balance_card(fr, x, y, w, h, t, t0, num, col, icon, title, lines):
    panel(fr, x, y, w, h, t, t0, accent=col, fill=(10, 15, 26), fill_alpha=0.93)
    if t < t0:
        return
    a, sc = pop(t, t0, 0.30, 2.0)
    draw_text(fr, num, x - w / 2 + 58, y - h / 2 + 68, "cond", 64, 900, fill=col, anchor="lm", alpha=a * 0.92,
              shadow=0.6, sy=4, sblur=8)
    draw_badge(fr, x, y - h / 2 + 150, icon, int(112 * sc), bg=col, fg=INK, alpha=a, border=6)
    draw_text(fr, title, x, y - h / 2 + 258, "cond", 68, 900, fill=WHITE, anchor="mm", alpha=a, shadow=0.7, sy=6,
              sblur=12)
    draw_text_block(fr, [(ln, {}) for ln in lines], x, y - h / 2 + 368, gap=10, anchor="mm", face="inter", size=26, weight=800,
                    fill=(232, 236, 246), alpha=a * 0.96, shadow=0.85, sy=2, sblur=5)


def s50_balances(t, lt):
    cam = mcam("uzb5", 64.6, 41.4, 5.30)
    fr = mapshot("uzb5", cam, None, dark=0.84, border_alpha=0.06, clouds=0.5, cloud_t=t, cloud_amt=0.06, cloud_zoom=2.3)
    kicker(fr, "ITS FUTURE WILL LARGELY DEPEND ON HOW WELL IT BALANCES", 96, 152, t, 602.1, size=27)
    words(fr, "THREE THINGS", 92, 280, t, 604.9, stagger=0.09, size=124, max_w=1000, col=WHITE)
    _balance_card(fr, 350, 590, 560, 520, t, 606.95, "01", ICE_C, "tab_droplet", "WATER",
                  ["MANAGING A SCARCE SUPPLY", "AS TEMPERATURES RISE"])
    _balance_card(fr, 960, 590, 560, 520, t, 611.25, "02", AMBER, "custom_goldbar", "RESOURCES",
                  ["NATURAL RESOURCES INTO", "HIGH-VALUE INDUSTRIES —", "NOT JUST RAW EXPORTS"])
    _balance_card(fr, 1570, 590, 560, 520, t, 614.85, "03", MINT, "tab_school", "WORKFORCE",
                  ["YOUNG WORKFORCE", "EDUCATED & CONNECTED", "TO THE GLOBAL ECONOMY"])
    return fr


# ================================================================== S51 619.07–637.71  the final question
def s51_final(t, lt):
    cam = mcam("uzb5", 64.6, 41.4, 5.30)
    fr = mapshot("uzb5", cam, None, dark=0.86, border_alpha=0.05, clouds=0.5, cloud_t=t, cloud_amt=0.05, cloud_zoom=2.3)
    kicker(fr, "SO HERE IS THE QUESTION I WANT TO LEAVE YOU WITH", 96, 150, t, 619.35, size=27)
    words(fr, "THE FINAL QUESTION", 92, 280, t, 621.55, stagger=0.10, size=128, max_w=1100, col=GOLD)
    # Option A
    panel(fr, 500, 590, 800, 440, t, 625.95, accent=GREEN_ACC, fill=(10, 15, 26), fill_alpha=0.93)
    if t >= 625.95:
        aa, sa = pop(t, 625.95, 0.30, 2.0)
        draw_text(fr, "OPTION A", 500, 414, "inter", 25, 800, fill=GREEN_ACC, anchor="mm", alpha=aa * 0.95, shadow=0.8,
                  sy=2, sblur=5)
        draw_badge(fr, 500, 502, "tab_building-skyscraper", int(104 * sa), bg=GREEN_ACC, fg=INK, alpha=aa, border=6)
        draw_text(fr, "INFRASTRUCTURE", 500, 610, "cond", 74, 900, fill=WHITE, anchor="mm", alpha=aa, shadow=0.7, sy=6,
                  sblur=12)
        draw_chip(fr, "SAFETY", 372, 712, size=34, alpha=aa, scale=sa, fg=WHITE, bg=(18, 24, 38), bg_alpha=0.92,
                  border=GREEN_ACC, border_alpha=0.8, pad_x=24, pad_y=12, icon="tab_shield-check")
        ab, sb = pop(t, 630.2, 0.30, 2.0) if t >= 630.2 else (0.0, 1.0)
        ev(630.2, "pop", -4.0)
        draw_chip(fr, "EVERYDAY CONVENIENCE", 660, 712, size=34, alpha=ab, scale=sb, fg=WHITE, bg=(18, 24, 38),
                  bg_alpha=0.92, border=GREEN_ACC, border_alpha=0.8, pad_x=24, pad_y=12, icon="tab_bolt")
    # Option B
    panel(fr, 1420, 590, 800, 440, t, 632.95, accent=SKY, fill=(10, 15, 26), fill_alpha=0.93)
    if t >= 632.95:
        ab2, sb2 = pop(t, 632.95, 0.30, 2.0)
        draw_text(fr, "OPTION B", 1420, 414, "inter", 25, 800, fill=SKY, anchor="mm", alpha=ab2 * 0.95, shadow=0.8,
                  sy=2, sblur=5)
        draw_badge(fr, 1420, 502, "tab_globe", int(104 * sb2), bg=SKY, fg=INK, alpha=ab2, border=6)
        draw_text(fr, "OPEN GLOBAL DIGITAL", 1420, 610, "cond", 74, 900, fill=WHITE, anchor="mm", alpha=ab2, shadow=0.7,
                  sy=6, sblur=12)
        draw_text(fr, "& MEDIA ENVIRONMENT", 1420, 686, "cond", 74, 900, fill=SKY, anchor="mm", alpha=ab2, shadow=0.7,
                  sy=6, sblur=12)
    # VS
    if t >= 632.4:
        av, sv = pop(t, 632.4, 0.30, 2.2)
        ev(632.4, "pop", -2.0)
        fill_circle(fr, 960, 590, 62 * sv, (12, 16, 26), alpha=0.96 * av, glow=18, glow_alpha=0.45 * av)
        ring(fr, 960, 590, 62 * sv, GOLD, 5.0, alpha=0.95 * av, glow=12, glow_alpha=0.5 * av)
        draw_text(fr, "VS", 960, 590, "cond", int(58 * sv), 900, fill=GOLD, anchor="mm", alpha=av, shadow=0.7, sy=4,
                  sblur=8)
    return fr


# ================================================================== S52 637.71–652.00  CTA
def s52_cta(t, lt):
    cam = mcam("uzb5", 64.6, 41.4, 5.30)
    fr = mapshot("uzb5", cam, None, dark=0.86, border_alpha=0.05, clouds=0.5, cloud_t=t, cloud_amt=0.05, cloud_zoom=2.3)
    kicker(fr, "SHARE YOUR THOUGHTS IN THE COMMENTS BELOW", 96, 152, t, 637.9, size=28)
    kicker(fr, "AND THE NEXT VIDEO IS ABOUT", 96, 236, t, 639.95, size=27, col=GOLD)
    words(fr, "YOUR COUNTRY", 92, 430, t, 640.45, stagger=0.10, size=196, max_w=1280, col=WHITE)
    line_in(fr, "SO IF YOU DO NOT WANT TO MISS IT", 96, 526, t, 642.2, size=30, col=(240, 232, 216), max_w=900)
    for (t0, label, x, ic, col) in [(644.87, "SUBSCRIBE", 272, "tab_bell", CORAL), (646.23, "FOLLOW", 590, "tab_users", ICE_C),
                                     (647.35, "LIKE", 908, "tab_thumb-up", GOLD), (649.32, "SHARE", 1226, "tab_plane", MINT)]:
        w = 280
        cx = x + w / 2
        tile(fr, cx, 668, w, 104, ic, [label], col=col, t=t, t0=t0, size=46, gain=-3.0)
    brand_line(fr, t, 650.62, y=1010)
    return fr


SHOTS_E = [
    (527.93, 541.99, s45_wants),
    (541.99, 557.31, s46_leaves),
    (557.31, 574.73, s47_bridge),
    (574.73, 588.91, s48_corridors),
    (588.91, 601.91, s49_young),
    (601.91, 619.07, s50_balances),
    (619.07, 637.71, s51_final),
    (637.71, 652.00, s52_cta),
]
