#!/usr/bin/env python3
"""Shots S66–S73 (519.56–612.85 s): the hypothetical India–Afghanistan–China route, what it would do for
India / Afghanistan / China, the mountain-pass reality, the final question, the poll cards and the CTA."""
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
RED_BLOCK = (255, 126, 110)

GOLD_CORE = (255, 246, 210)
ICE_CORE = (226, 244, 255)
AMBER_CORE = (255, 236, 200)
CORAL_CORE = (255, 214, 200)


# ================================================================== local helpers
def _cardrow(fr, x, y, icon, label, t, t0, col, size=58, t1=None):
    """Poll-card row: round icon badge + condensed label popping in; fades at t1."""
    ev(t0, "pop", -3.0)
    if t < t0:
        return
    a, sc = pop(t, t0, 0.30, 2.0)
    if t1 is not None:
        a *= 1.0 - sm(t, t1 - 0.20, t1)
    if a <= 0.004:
        return
    off = (1.0 - ease_out(ramp(t, t0, t0 + 0.26), 3.0)) * 30
    draw_badge(fr, x + off, y, icon, int(96 * sc), bg=col, fg=fg_for(col), alpha=min(1.0, a * 1.15), border=6)
    draw_text(fr, label, x + 64 + off, y - 2, "cond", int(size), 900, fill=WHITE, anchor="lm", alpha=a, shadow=0.75, sy=5,
              sblur=12)


def _route(fr, cam, pts, col, t, t0, dur, w=6.2, dash=18, gap=11, glow=14.0, core=GOLD_CORE, gain=-8.0, dot=True):
    """Progress-drawn dashed hypothetical route along lon/lat points (with moving head dot). Registers cues."""
    ev(t0, "riser", gain)
    ev(t0 + dur, "tick", -6.0)
    pr = smooth(ramp(t, t0, t0 + dur))
    if pr <= 0.004:
        return
    poly_ll(fr, cam, pts, col=col, w=w, p=pr, alpha=0.95, glow=glow, dash=dash, gap=gap, phase=-t * 23.0, core=core)
    if dot and pr < 0.995:
        dp = dense_path(np.asarray(pts, np.float64), 0.08)
        j = int(round(pr * (len(dp) - 1)))
        hx, hy = cam.project(float(dp[j, 0]), float(dp[j, 1]))
        fill_circle(fr, float(hx), float(hy), 7.5, col, alpha=0.95, glow=16, glow_alpha=0.75)
        fill_circle(fr, float(hx), float(hy), 3.0, WHITE, alpha=0.95)


# ================================================================== S66 519.56–531.90  the hypothetical scenario
def s66_hypo(t, lt):
    cam = ck("chn5", [(519.40, 92.00, 34.00, 4.86, 0.0), (523.40, 91.00, 34.30, 4.90, 0.0),
                      (527.40, 90.00, 34.50, 4.92, 0.0), (532.20, 89.50, 34.60, 4.94, 0.0)], t, cx=1150, cy=548)
    fr = mapshot("chn5", cam, GOLD_MAP, dark=0.40, l=0.86, lf=0.54, t=0.30, b=0.44, clouds=0.45, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=1.6, cloud_lon=92.0, cloud_lat=34.0, border_alpha=0.20)
    # ---------- phase A: hypothetical scenario
    T_A = 522.48
    kicker(fr, "NOW IMAGINE THIS", 96, 140, t, 519.72, col=ICE_C, size=30, t1=T_A)
    head(fr, "HYPOTHETICAL", 96, 256, t, 520.70, size=150, col=GOLD, max_w=1100, t1=T_A, glow=8, glow_color=(110, 70, 10))
    head(fr, "SCENARIO", 96, 404, t, 521.52, size=150, col=WHITE, max_w=760, t1=T_A)
    # ---------- phase B: what if a direct, modern trade route opened up
    T_B = 530.04
    kicker(fr, "WHAT IF A DIRECT, MODERN", 96, 132, t, 522.58, col=ICE_C, size=30, t1=T_B)
    head(fr, "TRADE ROUTE", 96, 232, t, 524.96, size=136, col=WHITE, max_w=820, t1=T_B)
    head(fr, "OPENS UP", 96, 370, t, 525.60, size=136, col=GOLD, max_w=700, t1=T_B, glow=8, glow_color=(110, 70, 10))
    tag(fr, "HYPOTHETICAL ROUTE · ILLUSTRATIVE", 100, 486, t, 526.58, col=GOLD, size=24, icon="tab_route",
        anchor="lm", bg=(24, 18, 8), bg_alpha=0.92)
    # dashed hypothetical route: India -> Afghanistan -> Wakhan -> western China
    route = [(77.21, 28.61), (75.20, 30.50), (73.20, 32.60), (70.60, 34.00), (69.17, 34.53), (70.40, 35.90),
             (72.00, 36.60), (74.30, 37.10), (75.50, 38.30), (75.99, 39.47)]
    _route(fr, cam, route, GOLD, t, 526.55, 2.75, w=6.4, dash=18, gap=11)
    apop(fr, cam, 77.21, 28.61, t, 527.64, T_B, kind="flag", flag="india", text="INDIA", col=GOLD, dx=120, dy=16,
         size=25, flag_size=64, gain=-3.0, bg=(24, 18, 8))
    apop(fr, cam, 69.17, 34.53, t, 528.82, T_B, kind="flag", flag="afghanistan", text="AFGHANISTAN", col=ICE_C,
         dx=-130, dy=80, size=25, flag_size=64, gain=-3.0, bg=(10, 14, 22))
    pulse_pt(fr, cam, 75.99, 39.47, t, col=GOLD, alpha=sm(t, 529.30, 529.6) * 0.9, r0=9, ringmax=56)
    # ---------- phase C: the map would change overnight
    line_in(fr, "THE MAP WOULD CHANGE", 100, 692, t, 530.10, face="inter", size=38, weight=800, col=CREAM)
    head(fr, "OVERNIGHT.", 96, 806, t, 531.08, size=108, col=GOLD, max_w=700, glow=8, glow_color=(110, 70, 10))
    return fr


# ================================================================== S67 531.90–549.18  India's land bridge, energy, western China
def s67_india(t, lt):
    cam = ck("chn5", [(531.80, 84.00, 26.60, 4.88, 0.0), (535.80, 83.80, 27.00, 4.93, 0.0),
                      (539.80, 83.60, 27.60, 4.96, 0.0), (543.80, 82.80, 29.00, 4.98, 0.0),
                      (546.50, 83.00, 30.20, 4.97, 0.0), (549.40, 84.00, 31.40, 4.95, 0.0)], t, cx=1100, cy=548)
    fr = mapshot("chn5", cam, GOLD_MAP, dark=0.40, l=0.84, lf=0.54, t=0.30, b=0.44, clouds=0.42, cloud_t=t,
                 cloud_amt=0.09, cloud_zoom=1.6, cloud_lon=84.0, cloud_lat=29.0, border_alpha=0.20)
    # India tint (fades once the focus moves to western China)
    p_in = smooth(ramp(t, 532.30, 533.10)) * (1.0 - sm(t, 544.6, 545.4))
    if p_in > 0.004:
        hl(fr, cam, "India", GOLD, t, 532.3, fa=0.09, oa=0.60, w=3.0, p=p_in, ha=0.0)
    # ---------- phase 1: separated from direct overland access
    T1 = 538.66
    kicker(fr, "INDIA, CURRENTLY", 96, 140, t, 532.50, col=GOLD, size=30, t1=T1)
    head(fr, "SEPARATED", 96, 244, t, 533.78, size=112, col=WHITE, max_w=640, t1=T1)
    line_in(fr, "FROM DIRECT OVERLAND ACCESS", 100, 338, t, 534.42, face="inter", size=36, weight=800, col=CREAM, t1=T1)
    head(fr, "TO CENTRAL ASIA", 96, 438, t, 536.20, size=94, col=GOLD, max_w=720, t1=T1, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "BY GEOGRAPHY & BORDERS", 100, 534, t, 537.10, face="inter", size=36, weight=800, col=ICE_C, t1=T1)
    ev(533.45, "riser", -9.0)
    ev(534.30, "tick", -8.0)
    pb = smooth(ramp(t, 533.45, 534.30)) * (1.0 - sm(t, 538.34, 538.66))
    if pb > 0.004:
        arrow_ll(fr, cam, (77.21, 28.61), (74.30, 33.10), bend=-0.06, col=RED_BLOCK, w=5.4, p=pb, arrow=True, dash=14,
                 gap=10, phase=-t * 22.0, glow=12.0, head=22, alpha=0.95, core=CORAL_CORE)
    apop(fr, cam, 74.30, 33.10, t, 534.30, 538.62, kind="chip", icon="tab_ban", text="NO DIRECT OVERLAND ACCESS",
         col=RED_BLOCK, dx=210, dy=40, size=25, gain=-3.0, bg=(26, 12, 10))
    # ---------- phase 2: land bridge into Afghanistan
    T2 = 542.44
    kicker(fr, "WOULD SUDDENLY GAIN A", 96, 632, t, 538.80, col=GOLD, size=30, t1=T2)
    head(fr, "LAND BRIDGE", 96, 742, t, 540.10, size=126, col=GOLD, max_w=760, t1=T2, glow=8, glow_color=(110, 70, 10))
    _route(fr, cam, [(77.21, 28.61), (75.00, 30.20), (72.60, 32.10), (70.60, 33.60), (69.17, 34.53)], GOLD, t, 538.95,
           1.50, w=6.6, dash=18, gap=11)
    pulse_pt(fr, cam, 77.21, 28.61, t, col=GOLD, alpha=sm(t, 538.95, 539.2) * 0.85, r0=9, ringmax=52)
    pulse_pt(fr, cam, 69.17, 34.53, t, col=GOLD, alpha=sm(t, 540.45, 540.75) * 0.9, r0=9, ringmax=56)
    apop(fr, cam, 69.17, 34.53, t, 541.18, 549.18, kind="flag", flag="afghanistan", text="AFGHANISTAN", col=ICE_C,
         dx=92, dy=96, size=25, flag_size=64, gain=-3.0, bg=(10, 14, 22))
    # ---------- phase 3: Central Asian energy markets
    T3 = 544.56
    kicker(fr, "CENTRAL ASIAN", 96, 150, t, 542.58, col=AMBER, size=30, t1=T3)
    head(fr, "ENERGY", 96, 246, t, 543.46, size=132, col=WHITE, max_w=640, t1=T3)
    head(fr, "MARKETS", 96, 392, t, 543.88, size=132, col=GOLD, max_w=640, t1=T3, glow=8, glow_color=(110, 70, 10))
    _route(fr, cam, [(74.30, 37.10), (72.30, 38.30), (70.60, 39.90), (69.24, 41.30)], AMBER, t, 542.78, 1.24, w=5.8,
           dash=16, gap=11, core=AMBER_CORE)
    apop(fr, cam, 69.24, 41.30, t, 543.46, T3, kind="chip", icon="tab_bolt", text="ENERGY", col=AMBER, dx=170, dy=-64,
         size=26, gain=-3.0, bg=(24, 18, 8))
    pulse_pt(fr, cam, 69.24, 41.30, t, col=AMBER, alpha=sm(t, 544.02, 544.30) * 0.85, r0=8, ringmax=50)
    # ---------- phase 4: straight into western China's overland trade grid
    line_in(fr, "AND POTENTIALLY STRAIGHT INTO", 96, 146, t, 544.74, face="inter", size=34, weight=800, col=SAND)
    head(fr, "WESTERN CHINA", 96, 240, t, 546.28, size=100, col=WHITE, max_w=720)
    head(fr, "OVERLAND", 96, 368, t, 547.32, size=126, col=ICE_C, max_w=640)
    head(fr, "TRADE GRID", 96, 502, t, 548.02, size=126, col=GOLD, max_w=680, glow=8, glow_color=(110, 70, 10))
    _route(fr, cam, [(74.30, 37.10), (75.40, 38.30), (75.99, 39.47), (80.20, 42.00), (83.50, 43.20), (87.60, 43.80)],
           GOLD, t, 545.25, 1.75, w=6.4, dash=18, gap=11)
    _route(fr, cam, [(87.60, 43.80), (93.50, 42.80), (98.50, 39.70), (103.80, 36.06), (108.94, 34.34)], ICE_C, t, 547.25,
           1.10, w=5.0, dash=13, gap=9, glow=12.0, core=ICE_CORE, gain=-9.0)
    apop(fr, cam, 87.60, 43.80, t, 546.60, 549.18, kind="chip", icon="tab_route", text="ÜRÜMQI", col=GOLD, dx=20, dy=122,
         size=26, gain=-3.0, bg=(24, 18, 8))
    pulse_pt(fr, cam, 75.99, 39.47, t, col=GOLD, alpha=sm(t, 546.20, 546.5) * 0.85, r0=8, ringmax=48)
    pulse_pt(fr, cam, 87.60, 43.80, t, col=GOLD, alpha=sm(t, 547.00, 547.3) * 0.9, r0=9, ringmax=56)
    pulse_pt(fr, cam, 108.94, 34.34, t, col=ICE_C, alpha=sm(t, 548.35, 548.6) * 0.8, r0=8, ringmax=46)
    return fr


# ================================================================== S68 549.18–559.64  what it would do for Afghanistan
def s68_afghan(t, lt):
    cam = ck("chn5", [(549.00, 66.00, 34.55, 5.40, 0.0), (554.50, 66.20, 34.60, 5.40, 0.0),
                      (559.80, 66.50, 34.55, 5.40, 0.0)], t, cx=1000, cy=480)
    fr = mapshot("chn5", cam, GOLD_MAP, dark=0.38, l=0.82, lf=0.52, t=0.30, b=0.48, clouds=0.40, cloud_t=t,
                 cloud_amt=0.08, cloud_zoom=2.0, cloud_lon=66.0, cloud_lat=34.5, border_alpha=0.20)
    pa = smooth(ramp(t, 549.45, 550.25))
    if pa > 0.004:
        hl(fr, cam, "Afghanistan", AMBER, t, 549.45, fa=0.12, oa=0.82, w=3.2, p=pa, ha=0.10)
    kicker(fr, "FOR AFGHANISTAN", 96, 134, t, 549.32, col=AMBER, size=32)
    line_in(fr, "IT WOULD TRANSFORM", 100, 196, t, 550.56, face="inter", size=36, weight=800, col=CREAM)
    head(fr, "A LANDLOCKED", 96, 280, t, 551.64, size=98, col=WHITE, max_w=680)
    head(fr, "MOUNTAIN NATION", 96, 384, t, 552.44, size=88, col=WHITE, max_w=760)
    head(fr, "CENTRAL TRANSIT", 96, 486, t, 554.16, size=92, col=ICE_C, max_w=760)
    head(fr, "CROSSROADS", 96, 616, t, 555.68, size=128, col=GOLD, max_w=800, glow=8, glow_color=(110, 70, 10))
    pulse_pt(fr, cam, 69.17, 34.53, t, col=AMBER, alpha=sm(t, 549.45, 549.75) * 0.85, r0=9, ringmax=54)
    # radiating transit links from Kabul
    hub = (69.17, 34.53)
    spokes = [((69.24, 41.30), -0.10), ((75.99, 39.47), -0.12), ((73.05, 33.70), 0.12), ((62.20, 34.35), 0.10),
              ((65.70, 31.60), -0.08)]
    for tgt, bend in spokes:
        arc(fr, cam, hub, tgt, bend=bend, col=AMBER, t=t, t0=555.68, dur=0.9, w=4.8, arrow=True, dash=14, gap=10,
            phase=-t * 24.0, gain=-9.0)
    pulse_pt(fr, cam, 69.17, 34.53, t, col=AMBER, alpha=sm(t, 555.68, 555.95) * 0.9, r0=10, ringmax=64)
    # benefits
    tiles = [("tab_coins", "TRANSIT FEES", 555.68, AMBER, 350), ("tab_truck", "LOGISTICS JOBS", 557.30, GREEN_ACC, 960),
             ("tab_road", "NEW INFRASTRUCTURE", 558.52, ICE_C, 1570)]
    for ic, lab, t0, col, cx in tiles:
        tile(fr, cx, 800, 580, 96, ic, [lab], col=col, t=t, t0=t0, size=40, gain=-2.4)
    return fr


# ================================================================== S69 559.64–569.84  what it would do for China
def s69_china(t, lt):
    cam = ck("chn5", [(559.40, 81.40, 34.50, 4.90, 0.0), (563.00, 81.00, 34.35, 4.93, 0.0),
                      (566.00, 80.20, 34.20, 4.94, 0.0), (569.90, 79.50, 34.10, 4.94, 0.0)], t, cx=1000, cy=548)
    fr = mapshot("chn5", cam, GOLD_MAP, dark=0.40, l=0.84, lf=0.54, t=0.30, b=0.44, clouds=0.42, cloud_t=t,
                 cloud_amt=0.09, cloud_zoom=1.6, cloud_lon=81.0, cloud_lat=34.4, border_alpha=0.20)
    kicker(fr, "AND FOR CHINA", 96, 134, t, 559.76, col=ICE_C, size=32)
    line_in(fr, "IT WOULD TURN A", 100, 204, t, 561.20, face="inter", size=36, weight=800, col=CREAM)
    head(fr, "QUIET,", 96, 290, t, 561.68, size=100, col=WHITE, max_w=560)
    head(fr, "HIGH-ALTITUDE", 96, 392, t, 562.42, size=92, col=WHITE, max_w=640)
    head(fr, "BORDER", 96, 502, t, 563.26, size=100, col=GOLD, max_w=600, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "INTO AN ACTIVE", 100, 588, t, 564.14, face="inter", size=34, weight=800, col=CREAM)
    head(fr, "COMMERCIAL", 96, 672, t, 564.84, size=112, col=WHITE, max_w=760)
    head(fr, "JUNCTION", 96, 786, t, 565.42, size=112, col=GOLD, max_w=620, glow=8, glow_color=(110, 70, 10))
    # quiet border marker
    qa = sm(t, 562.42, 562.7) * (1.0 - sm(t, 564.0, 564.3))
    halo_pt(fr, cam, 74.30, 37.10, 90, ICE_C, alpha=0.10 * sm(t, 562.5, 563.0) * (1.0 - sm(t, 564.1, 564.5)))
    pulse_pt(fr, cam, 74.30, 37.10, t, col=ICE_C, alpha=qa * 0.9, r0=9, ringmax=54)
    # commercial junction at Kashgar
    halo_pt(fr, cam, 75.99, 39.47, 130, GOLD, alpha=0.13 * sm(t, 564.84, 565.2))
    pulse_pt(fr, cam, 75.99, 39.47, t, col=GOLD, alpha=sm(t, 564.84, 565.1) * 0.95, r0=10, ringmax=64)
    # links to South Asia, Central Asia, East Asia
    arc(fr, cam, (75.99, 39.47), (77.21, 28.61), bend=-0.10, col=GOLD, t=t, t0=565.86, dur=0.85, w=5.8, arrow=True,
        dash=16, gap=10, phase=-t * 24.0, gain=-8.0)
    arc(fr, cam, (75.99, 39.47), (69.24, 41.30), bend=0.12, col=AMBER, t=t, t0=567.00, dur=0.80, w=5.8, arrow=True,
        dash=16, gap=10, phase=-t * 24.0, gain=-8.0)
    arc(fr, cam, (75.99, 39.47), (116.40, 39.90), bend=0.14, col=ICE_C, t=t, t0=568.16, dur=1.10, w=5.8, arrow=True,
        dash=16, gap=10, phase=-t * 24.0, gain=-8.0)
    pulse_pt(fr, cam, 77.21, 28.61, t, col=GOLD, alpha=sm(t, 566.65, 566.95) * 0.85, r0=8, ringmax=52)
    pulse_pt(fr, cam, 69.24, 41.30, t, col=AMBER, alpha=sm(t, 567.75, 568.0) * 0.85, r0=8, ringmax=48)
    pulse_pt(fr, cam, 116.40, 39.90, t, col=ICE_C, alpha=sm(t, 569.20, 569.5) * 0.85, r0=8, ringmax=50)
    apop(fr, cam, 77.21, 28.61, t, 565.90, 569.84, kind="chip", icon="tab_globe", text="SOUTH ASIA", col=GOLD, dx=150,
         dy=40, size=26, gain=-3.0, bg=(24, 18, 8))
    apop(fr, cam, 69.24, 41.30, t, 567.34, 569.84, kind="chip", icon="tab_globe", text="CENTRAL ASIA", col=AMBER,
         dx=-20, dy=-112, size=26, gain=-3.0, bg=(24, 18, 8))
    apop(fr, cam, 116.40, 39.90, t, 568.16, 569.84, kind="flag", flag="china", text="EAST ASIA", col=ICE_C, dx=-90,
         dy=112, size=26, flag_size=66, gain=-3.0, bg=(6, 14, 26))
    return fr


# ================================================================== S70 569.84–584.86  passes, engineering nightmare, watched corridors
def s70_watch(t, lt):
    cam = ck("chn5", [(569.70, 70.60, 36.70, 5.50, 0.0), (572.50, 70.80, 36.90, 5.62, 0.0),
                      (575.50, 70.70, 36.85, 5.66, 0.0), (577.60, 70.60, 36.80, 5.60, 0.0),
                      (578.20, 71.80, 36.60, 5.45, 0.0), (578.80, 75.50, 36.00, 5.15, 0.0),
                      (579.40, 79.50, 35.50, 4.98, 0.0), (580.20, 83.50, 35.00, 4.90, 0.0),
                      (582.50, 85.00, 34.90, 4.88, 0.0), (585.20, 86.00, 34.80, 4.90, 0.0)], t, cx=1020, cy=548)
    fr = mapshot("chn5", cam, GOLD_MAP, dark=0.42, l=0.84, lf=0.52, t=0.30, b=0.46, clouds=0.40, cloud_t=t,
                 cloud_amt=0.09, cloud_zoom=1.8, cloud_lon=71.0, cloud_lat=36.5, border_alpha=0.20)
    # ---------- phase 1 (569.84–577.55): four-thousand-meter passes
    T1 = 577.55
    kicker(fr, "EVEN THOUGH BUILDING", 96, 134, t, 570.00, col=SAND, size=30, t1=T1)
    head(fr, "PAVED HIGHWAYS", 96, 232, t, 571.08, size=110, col=WHITE, max_w=860, t1=T1)
    line_in(fr, "ACROSS FOUR-THOUSAND-METER", 100, 324, t, 571.88, face="inter", size=36, weight=800, col=CREAM, t1=T1)
    head(fr, "MOUNTAIN PASSES", 96, 418, t, 573.22, size=100, col=GOLD, max_w=800, t1=T1, glow=8, glow_color=(110, 70, 10))
    apop(fr, cam, 73.50, 38.50, t, 574.26, T1, kind="chip", icon="tab_mountain", text="PAMIRS", col=AMBER, dx=-120,
         dy=-84, size=26, gain=-3.0, bg=(24, 18, 8))
    apop(fr, cam, 69.50, 35.50, t, 575.20, T1, kind="chip", icon="tab_mountain", text="HINDU KUSH", col=AMBER, dx=48,
         dy=140, size=26, gain=-3.0, bg=(24, 18, 8))
    pulse_pt(fr, cam, 73.50, 38.50, t, col=AMBER, alpha=sm(t, 574.26, 574.5) * 0.8, r0=8, ringmax=44)
    pulse_pt(fr, cam, 69.50, 35.50, t, col=AMBER, alpha=sm(t, 575.20, 575.45) * 0.8, r0=8, ringmax=44)
    head(fr, "ENGINEERING", 96, 520, t, 576.02, size=96, col=WHITE, max_w=640, t1=T1)
    head(fr, "NIGHTMARE", 96, 646, t, 576.74, size=126, col=CORAL, max_w=680, t1=T1)
    # ---------- phase 2 (577.6–584.86): every major Asian economy watches the corridors
    kicker(fr, "THE MERE GEOGRAPHY SHOWS WHY", 96, 136, t, 577.70, col=ICE_C, size=28)
    head(fr, "EVERY MAJOR", 96, 232, t, 579.40, size=108, col=WHITE, max_w=700)
    head(fr, "ASIAN ECONOMY", 96, 352, t, 580.44, size=104, col=WHITE, max_w=820)
    head(fr, "WATCHES THOSE", 96, 468, t, 581.34, size=96, col=SAND, max_w=720)
    head(fr, "NARROW CORRIDORS", 96, 586, t, 582.06, size=96, col=GOLD, max_w=880, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "SO CLOSELY.", 100, 690, t, 583.56, face="inter", size=42, weight=800, col=CREAM)
    _route(fr, cam, [(116.40, 39.90), (104.00, 38.60), (92.00, 37.90), (82.00, 37.55), (74.30, 37.10)], ICE_C, t, 581.40,
           0.95, w=4.4, dash=12, gap=10, glow=12.0, core=ICE_CORE, gain=-10.0)
    _route(fr, cam, [(121.47, 31.23), (110.00, 33.60), (98.00, 35.60), (85.00, 36.70), (74.30, 37.10)], ICE_C, t, 581.52,
           1.05, w=4.4, dash=12, gap=10, glow=12.0, core=ICE_CORE, gain=-10.0)
    halo_pt(fr, cam, 74.30, 37.10, 120, GOLD, alpha=0.12 * sm(t, 581.34, 581.8))
    pulse_pt(fr, cam, 116.40, 39.90, t, col=ICE_C, alpha=sm(t, 581.5, 581.8) * 0.75, r0=8, ringmax=44)
    pulse_pt(fr, cam, 77.21, 28.61, t, col=ICE_C, alpha=sm(t, 581.6, 581.9) * 0.7, r0=8, ringmax=44)
    pulse_pt(fr, cam, 74.30, 37.10, t, col=GOLD, alpha=sm(t, 583.0, 583.3) * 0.9, r0=9, ringmax=56)
    return fr


# ================================================================== S71a 584.86–590.62  the final question
def s71a_question(t, lt):
    cam = ck("chn5", [(584.70, 86.00, 34.80, 4.92, 0.0), (587.60, 86.20, 34.70, 4.94, 0.0),
                      (590.80, 86.50, 34.60, 4.96, 0.0)], t, cx=960, cy=548)
    fr = mapshot("chn5", cam, GOLD_MAP, dark=0.62, l=0.52, lf=0.62, r=0.52, rf=0.62, t=0.34, b=0.46, clouds=0.45,
                 cloud_t=t, cloud_amt=0.10, cloud_zoom=1.5, cloud_lon=86.0, cloud_lat=34.6, border_alpha=0.16)
    T1 = 587.62
    line_in(fr, "SO HERE IS THE QUESTION", 960, 336, t, 584.96, face="inter", size=38, weight=800, col=SAND,
            anchor="mm", t1=T1)
    head(fr, "I WANT TO LEAVE YOU WITH", 960, 470, t, 586.48, size=122, col=WHITE, anchor="mm", max_w=1500, t1=T1)
    line_in(fr, "WHEN YOU THINK ABOUT", 960, 330, t, 587.80, face="inter", size=38, weight=800, col=SAND, anchor="mm")
    head(fr, "WHERE WOULD YOU", 960, 458, t, 589.00, size=150, col=WHITE, anchor="mm", max_w=1500)
    head(fr, "WANT TO LIVE?", 960, 622, t, 590.02, size=170, col=GOLD, anchor="mm", max_w=1500, glow=10,
         glow_color=(110, 70, 10))
    return fr


# ================================================================== S71b 590.62–600.62  what matters more to you? (poll cards)
def s71b_poll(t, lt):
    cam = ck("chn5", [(590.45, 86.50, 34.60, 4.96, 0.0), (595.50, 86.70, 34.55, 4.97, 0.0),
                      (600.80, 86.80, 34.50, 4.98, 0.0)], t, cx=960, cy=548)
    fr = backdrop(cam, level="chn5", dark=0.76, blur=5.0,
                  ind=dict(fill_alpha=0.10, hatch_alpha=0.14, outline_alpha=0.42))
    ev(590.72, "tick", -6.0)
    aq = sm(t, 590.72, 591.05) * (1.0 - sm(t, 600.36, 600.58))
    if aq > 0.004:
        yo = (1.0 - ease_out(ramp(t, 590.72, 591.15), 3.0)) * 16
        draw_text(fr, "WHAT MATTERS MORE TO YOU?", 960, 140 + yo, "inter", 38, 800, fill=SAND, anchor="mm", alpha=aq,
                  shadow=0.92, sy=4, sblur=10, spacing=1.04)
    T_END = 600.56
    af = 1.0 - sm(t, T_END - 0.22, T_END)
    # ---- left card: ultra-modern infrastructure, safety, everyday convenience
    a_l, _ = panel(fr, 490, 575, 760, 540, t, 592.30, accent=BLUE_ACC, alpha=af, fill=(8, 14, 24), fill_alpha=0.90,
                   radius=28, gain=-3.0, t1=T_END)
    if a_l > 0.004:
        _cardrow(fr, 160, 446, "tab_building-skyscraper", "ULTRA-MODERN", t, 592.78, BLUE_ACC, size=56, t1=T_END)
        _cardrow(fr, 160, 540, "tab_road", "INFRASTRUCTURE", t, 593.60, BLUE_ACC, size=56, t1=T_END)
        _cardrow(fr, 160, 634, "tab_shield-check", "SAFETY", t, 594.78, BLUE_ACC, size=56, t1=T_END)
        _cardrow(fr, 160, 732, "tab_clock-hour-4", "EVERYDAY CONVENIENCE", t, 595.52, BLUE_ACC, size=46, t1=T_END)
    # ---- OR
    ev(596.76, "pop", -4.0)
    if t >= 596.76:
        a_o, sc_o = pop(t, 596.76, 0.28, 2.0)
        a_o *= af
        if a_o > 0.004:
            rr = 54.0 * (0.7 + 0.3 * sc_o)
            fill_circle(fr, 960.0, 575.0, rr, (12, 16, 28), alpha=min(1.0, a_o * 0.96))
            ring(fr, 960.0, 575.0, rr, GOLD, 3.6, alpha=a_o, glow=10, glow_alpha=0.5 * a_o)
            draw_text(fr, "OR", 960, 573, "cond", int(52 * sc_o), 900, fill=WHITE, anchor="mm", alpha=a_o, shadow=0.7,
                      sy=4, sblur=9)
    # ---- right card: an open global digital and media environment
    a_r, _ = panel(fr, 1430, 575, 760, 540, t, 597.02, accent=AMBER, alpha=af, fill=(22, 16, 8), fill_alpha=0.90,
                   radius=28, gain=-3.0, t1=T_END)
    if a_r > 0.004:
        _cardrow(fr, 1200, 482, "tab_lock-open", "OPEN", t, 597.52, AMBER, size=58, t1=T_END)
        _cardrow(fr, 1200, 604, "tab_world", "GLOBAL DIGITAL", t, 598.32, AMBER, size=52, t1=T_END)
        _cardrow(fr, 1200, 720, "tab_broadcast", "MEDIA ENVIRONMENT", t, 599.30, AMBER, size=46, t1=T_END)
    return fr


# ================================================================== S72 600.62–612.85  comments, next video, subscribe/follow/like/share
def s72_cta(t, lt):
    fr = sp.outro_map()
    # ---------- phase A: share your thoughts in the comments below
    T_A = 602.48
    head(fr, "SHARE YOUR THOUGHTS", 960, 352, t, 600.74, size=130, col=WHITE, anchor="mm", max_w=1600, t1=T_A)
    head(fr, "IN THE COMMENTS BELOW", 960, 512, t, 601.46, size=130, col=GOLD, anchor="mm", max_w=1640, glow=10,
         glow_color=(110, 70, 10), t1=T_A)
    ev(601.50, "pop", -3.0)
    ab = sm(t, 601.50, 601.80) * (1.0 - sm(t, T_A - 0.20, T_A))
    if ab > 0.004:
        sc = 0.86 + 0.14 * ease_out(ramp(t, 601.50, 601.82), 2.2)
        ripple(fr, 960.0, 700.0, t, 601.50, color=GOLD, n=3, gap=0.5, speed=300, alpha=0.55 * ab, width=5)
        draw_badge(fr, 960.0, 700.0, "tab_message-circle", int(96 * sc), bg=GOLD, fg=INK, alpha=ab, border=7, ring=True,
                   t=t, ring_color=(255, 240, 180))
    # ---------- phase B: the next video is about your country
    T_B = 606.95
    line_in(fr, "AND THE NEXT VIDEO IS ABOUT", 960, 300, t, 602.66, face="inter", size=38, weight=800, col=SAND,
            anchor="mm", t1=T_B)
    head(fr, "YOUR COUNTRY", 960, 458, t, 603.10, size=206, col=GOLD, anchor="mm", max_w=1700, glow=10,
         glow_color=(110, 70, 10), t1=T_B)
    line_in(fr, "SO IF YOU DO NOT WANT TO MISS IT", 960, 628, t, 605.62, face="inter", size=36, weight=800, col=CREAM,
            anchor="mm", t1=T_B)
    ev(605.90, "pop", -3.0)
    ag = sm(t, 605.90, 606.20) * (1.0 - sm(t, T_B - 0.18, T_B))
    if ag > 0.004:
        sc = 0.86 + 0.14 * ease_out(ramp(t, 605.90, 606.22), 2.2)
        ripple(fr, 960.0, 736.0, t, 605.90, color=GOLD, n=2, gap=0.5, speed=280, alpha=0.50 * ag, width=4.5)
        draw_badge(fr, 960.0, 736.0, "tab_clock-hour-4", int(96 * sc), bg=GOLD, fg=INK, alpha=ag, border=7, ring=True,
                   t=t, ring_color=(255, 240, 180))
    # ---------- phase C: subscribe, follow, like, share
    cta = [("tab_bell", "SUBSCRIBE", 607.04, CORAL, 294), ("tab_users-plus", "FOLLOW", 607.86, ICE_C, 738),
           ("tab_thumb-up", "LIKE", 608.26, GOLD, 1182), ("tab_heart", "SHARE", 609.86, GREEN_ACC, 1626)]
    for ic, lab, t0, col, cx in cta:
        tile(fr, cx, 500, 400, 150, ic, [lab], col=col, t=t, t0=t0, size=52, gain=-2.2)
    line_in(fr, "IF THIS WAS USEFUL", 1182, 608, t, 608.66, face="inter", size=26, weight=800, col=CREAM, anchor="mm")
    line_in(fr, "WITH THOSE YOU LOVE", 960, 692, t, 610.40, face="inter", size=40, weight=800, col=GOLD, anchor="mm")
    brand_line(fr, t, 611.12, y=1010)
    return fr


SHOTS_E = [
    (519.56, 531.90, s66_hypo),
    (531.90, 549.18, s67_india),
    (549.18, 559.64, s68_afghan),
    (559.64, 569.84, s69_china),
    (569.84, 584.86, s70_watch),
    (584.86, 590.62, s71a_question),
    (590.62, 600.62, s71b_poll),
    (600.62, 612.85, s72_cta),
]
