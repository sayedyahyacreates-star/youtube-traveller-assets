#!/usr/bin/env python3
"""Shots S21–S37 (151.28–289.32 s): what lies beneath, world's factory, people, beliefs, governance, digital."""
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


def _app_tile(fr, cx, cy, w, h, icon, label, col, t, t0, t1=None, sub=None, size=42, gain=-2.0, alpha=1.0,
              dim=False, fill_alpha=0.92):
    """Square-ish app card: badge on top, centred label (may contain \\n), optional sub-line."""
    ev(t0, "pop", gain)
    if t < t0:
        return 0.0
    a, sc = pop(t, t0, 0.30, 2.0)
    if t1 is not None:
        a = min(a, 1 - smooth(ramp(t, t1 - 0.2, t1)))
    a *= alpha
    if a <= 0.003:
        return 0.0
    glass(fr, cx, cy, w, h, a, sc, accent=col if not dim else (92, 104, 122), fill=(10, 15, 26),
          fill_alpha=fill_alpha, radius=26, shadow=0.5)
    bs = int(min(h * 0.40, 84) * sc)
    by = cy - h * sc * 0.17
    draw_badge(fr, cx, by, icon, bs, bg=col if not dim else (66, 78, 96),
               fg=fg_for(col) if not dim else (196, 208, 224), alpha=a, border=max(2, int(5 * sc)))
    lines = label.split("\n")
    tcol = WHITE if not dim else (176, 188, 204)
    ty = cy + h * sc * (0.14 if len(lines) == 1 and not sub else 0.13)
    draw_text(fr, lines[0], cx, ty, "cond", int(size * sc), 900, fill=tcol, anchor="mm", alpha=a, shadow=0.75, sy=3,
              sblur=7)
    if len(lines) > 1:
        draw_text(fr, lines[1], cx, ty + int(size * 0.80 * sc), "cond", int(size * sc), 900, fill=tcol, anchor="mm",
                  alpha=a, shadow=0.75, sy=3, sblur=7)
    if sub:
        draw_text(fr, sub, cx, cy + h * sc * 0.39, "inter", int(19 * sc), 800, fill=col if not dim else (150, 164, 182),
                  anchor="mm", alpha=a, shadow=0.8, sy=2, sblur=4)
    return a


# ================================================================== S21 151.28–156.60  what lies beneath
def s21_beneath(t, lt):
    cam = ck("chn7", [(151.2, 104.0, 35.5, 5.02, 0.0), (156.7, 104.2, 35.4, 5.10, 0.0)], t, cx=1100, cy=548)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.36, l=0.84, lf=0.54, t=0.28, b=0.44, clouds=0.4, cloud_t=t,
                 cloud_amt=0.08, cloud_zoom=2.2, cloud_lon=104.0, cloud_lat=35.5, border_alpha=0.2)
    kicker(fr, "WHAT SITS BENEATH CHINA'S SOIL", 96, 150, t, 151.34, col=GOLD, size=30)
    head(fr, "JUST AS", 96, 270, t, 151.60, size=110, col=SAND, max_w=800)
    head(fr, "DRAMATIC", 96, 410, t, 152.30, size=200, col=WHITE, max_w=980)
    head(fr, "AS WHAT STANDS ABOVE IT", 96, 590, t, 154.10, size=88, col=GOLD, max_w=980, glow=6,
         glow_color=(90, 60, 10))
    # illustrative geological cross-section panel
    px, py = 1530.0, 560.0
    pa, psc = panel(fr, px, py, 620, 480, t, 152.4, accent=GOLD, fill=(12, 10, 8), fill_alpha=0.90, gain=-3.0)
    if pa > 0.004:
        draw_text(fr, "UNDERGROUND CROSS-SECTION", px, py - 196, "inter", 24, 800, fill=SAND, anchor="mm",
                  alpha=pa * 0.95, shadow=0.85, sy=2, sblur=4)
        strata = [("TOPSOIL", (118, 86, 54)), ("SEDIMENT", (160, 118, 70)), ("LIMESTONE", (150, 140, 122)),
                  ("SHALE", (92, 92, 104)), ("GRANITE · ORE", (170, 132, 84))]
        for i, (nm, col) in enumerate(strata):
            u = sm(t, 152.75 + i * 0.24, 153.15 + i * 0.24)
            if u <= 0.004:
                continue
            y0 = py - 148 + i * 66
            x0 = px - 262
            x1 = x0 + (524 - (524 - 300)) * u + 224
            rect(fr, x0, y0, x1, y0 + 52, col, alpha=0.88 * pa * u)
            rect(fr, x0, y0, x1, y0 + 6, (255, 240, 210), alpha=0.16 * pa * u)
            draw_text(fr, nm, x1 - 14, y0 + 27, "cond", 30, 900, fill=(255, 248, 230), anchor="rm", alpha=pa * u,
                      shadow=0.8, sy=2, sblur=4)
            rect(fr, x0, y0 + 52, x1, y0 + 55, (0, 0, 0), alpha=0.45 * pa * u)
        ill_tag(fr, "SCHEMATIC · NOT TO SCALE", px, py + 212, t, 154.2, col=SAND, size=17, alpha=0.66 * pa)
    return fr


# ================================================================== S22 156.60–162.32  rich in natural resources, vast mining
def s22_mining(t, lt):
    cam = ck("chn7", [(156.5, 104.0, 35.4, 5.06, 0.0), (160.0, 108.6, 36.6, 5.22, 0.0), (162.4, 111.0, 37.0, 5.26, 0.0)],
             t, cx=1190, cy=548)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.24, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.42, cloud_t=t,
                 cloud_amt=0.09, cloud_zoom=2.2, cloud_lon=108.0, cloud_lat=36.5, border_alpha=0.2)
    kicker(fr, "CHINA IS", 96, 150, t, 156.70, col=SAND, size=30)
    head(fr, "RICH IN", 96, 268, t, 157.90, size=170, col=WHITE, max_w=860)
    head(fr, "NATURAL RESOURCES", 96, 424, t, 158.30, size=108, col=GOLD, max_w=880, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "AND HOLDS", 100, 548, t, 159.48, face="inter", size=34, weight=800, col=CREAM)
    head(fr, "VAST MINING OPERATIONS", 96, 650, t, 159.82, size=88, col=WHITE, max_w=900)
    line_in(fr, "ACROSS THE COUNTRY", 100, 744, t, 161.06, face="inter", size=36, weight=800, col=SAND)
    apop(fr, cam, 109.97, 41.77, t, 159.86, 162.30, kind="chip", icon="tw_1f48e", text="BAYAN OBO · RARE EARTHS",
         col=GOLD, dx=120, dy=-120, size=24, gain=-4.0, bg=(24, 16, 6))
    apop(fr, cam, 113.30, 40.08, t, 160.20, 162.30, kind="chip", icon="tab_pick", text="DATONG · COAL",
         col=AMBER, dx=170, dy=20, size=24, gain=-4.0, bg=(26, 16, 6))
    apop(fr, cam, 123.0, 41.1, t, 160.62, 162.30, kind="chip", icon="custom_iron", text="ANSHAN · IRON ORE",
         col=(220, 190, 160), dx=-120, dy=120, size=24, gain=-4.0, bg=(20, 16, 12))
    return fr


# ================================================================== S23 162.32–173.12  top producer / major supplier
def s23_producers(t, lt):
    cam = ck("chn7", [(162.2, 113.0, 36.0, 5.02, 0.0), (168.7, 112.6, 36.2, 5.08, 0.0), (173.2, 111.0, 36.0, 4.98, 0.0)],
             t, cx=1250, cy=548)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.32, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.4, cloud_t=t,
                 cloud_amt=0.08, cloud_zoom=2.2, cloud_lon=113.0, cloud_lat=36.5, border_alpha=0.2)
    TA, TB = 162.42, 168.72
    # ---- phase A: world's top producer
    kicker(fr, "IT IS THE WORLD'S", 96, 150, t, TA, col=SAND, size=30, t1=TB)
    head(fr, "TOP PRODUCER", 96, 252, t, TA + 0.1, size=124, col=GOLD, max_w=760, t1=TB, glow=8, glow_color=(110, 70, 10))
    rowsA = [("tab_pick", "COAL", 164.24, AMBER), ("tw_1f48e", "RARE EARTH ELEMENTS", 164.94, GOLD),
             ("tab_flame", "TUNGSTEN", 166.42, HOT), ("tab_atom", "GRAPHITE", 167.30, (190, 200, 214)),
             ("custom_goldbar", "GOLD", 168.04, (255, 214, 110))]
    for i, (ic, nm, t0, col) in enumerate(rowsA):
        lrow(fr, 96 + 350, 364 + i * 106, 700, 92, ic, nm, accent=col, t=t, t0=t0, num=f"0{i + 1}", t1=TB,
             title_size=54, gain=-2.6)
    # ---- phase B: major supplier
    kicker(fr, "AND A", 96, 150, t, TB + 0.22, col=SAND, size=30)
    head(fr, "MAJOR SUPPLIER", 96, 252, t, TB + 0.32, size=116, col=WHITE, max_w=760)
    rowsB = [("custom_iron", "IRON ORE", 170.08, (222, 194, 164)), ("tab_battery-charging", "LITHIUM", 170.94, (150, 222, 255)),
             ("custom_copper", "REFINED COPPER", 171.72, (255, 160, 100))]
    for i, (ic, nm, t0, col) in enumerate(rowsB):
        lrow(fr, 96 + 350, 382 + i * 122, 700, 104, ic, nm, accent=col, t=t, t0=t0, num=f"0{i + 1}", title_size=56,
             gain=-2.6)
    # ---- anchored mining sites
    end = 173.12
    for lo, la, t0, txt, col, dx, dy, bg, sz in (
            (113.30, 40.08, 164.24, "DATONG · COAL", AMBER, 110, -96, (26, 14, 6), 24),
            (109.97, 41.77, 164.94, "BAYAN OBO · RARE EARTHS", GOLD, -160, 116, (24, 16, 6), 24),
            (120.40, 37.36, 168.04, "ZHAOYUAN · GOLD", (255, 214, 110), -70, 110, (26, 18, 6), 24),
            (122.99, 41.11, 170.08, "ANSHAN · IRON ORE", (222, 194, 164), -60, 116, (20, 14, 10), 24)):
        apop(fr, cam, lo, la, t, t0, end, kind="chip", text=txt, col=col, dx=dx, dy=dy, size=sz, gain=-3.6, bg=bg,
             stem=True)
    return fr


# ================================================================== S24 173.12–182.40  rare earths -> phones / EVs / wind turbines
def s24_rareearth(t, lt):
    cam = ck("bayanobo10", [(173.0, 109.60, 41.76, 7.55, 0.0), (178.4, 109.78, 41.78, 7.95, 0.0), (182.5, 109.95, 41.78, 8.2, 0.0)],
             t, cx=1130, cy=512)
    fr = mapshot("bayanobo10", cam, GOLD_MAP, dark=0.26, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.4, cloud_t=t,
                 cloud_amt=0.09, cloud_zoom=3.2, cloud_lon=109.97, cloud_lat=41.77, border_alpha=0.16)
    halo(fr, 1130, 512, 300, GOLD, 0.04 + 0.02 * math.sin(t * 2.0), sy=0.8)
    kicker(fr, "THOSE RARE EARTH MINES, IN PARTICULAR", 96, 150, t, 173.22, col=GOLD, size=29)
    head(fr, "CRUCIAL TO THE", 96, 266, t, 175.64, size=140, col=WHITE, max_w=930)
    head(fr, "MODERN WORLD", 96, 428, t, 176.40, size=176, col=GOLD, max_w=960, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "THEY GO INTO EVERYTHING FROM", 100, 572, t, 177.82, face="inter", size=34, weight=800, col=CREAM,
            max_w=880)
    apop(fr, cam, 109.97, 41.77, t, 173.85, 182.36, kind="tile", icon="tw_1f48e", col=GOLD,
         lines=["BAYAN OBO", "RARE EARTH MINES · INNER MONGOLIA"], w=600, h=116, title_size=46, sub_size=22,
         dx=-120, dy=210, gain=-2.0, bg=(24, 16, 6))
    # application tiles (right column)
    apps = [("tab_device-mobile", "SMARTPHONE\nSPEAKERS", 178.62, (255, 214, 110)),
            ("tab_engine", "ELECTRIC VEHICLE\nMOTORS", 179.96, (140, 240, 170)),
            ("tab_wind", "WIND\nTURBINES", 181.70, (130, 214, 255))]
    for i, (ic, lab, t0, col) in enumerate(apps):
        _app_tile(fr, 1585, 286 + i * 176, 500, 148, ic, lab, col, t, t0, size=44, gain=-2.4)
    return fr


# ================================================================== S25 182.40–191.80  world's factory
def s25_factory(t, lt):
    cam = ck("pearl10", [(182.3, 113.72, 22.92, 7.30, 0.0), (186.8, 113.60, 22.80, 7.75, 0.0), (191.9, 113.50, 22.72, 8.05, 0.0)],
             t, cx=1170, cy=520)
    fr = mapshot("pearl10", cam, COOL_MAP, dark=0.26, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.45, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=3.0, cloud_lon=113.6, cloud_lat=22.8, border_alpha=0.16)
    kicker(fr, "BECAUSE OF THAT RESOURCE BASE AND ITS", 96, 150, t, 182.50, col=(150, 214, 240), size=29)
    head(fr, "MASSIVE LABOR FORCE", 96, 260, t, 183.10, size=104, col=WHITE, max_w=900)
    head(fr, "THE WORLD'S", 96, 420, t, 186.92, size=140, col=WHITE, max_w=900)
    head(fr, "FACTORY", 96, 574, t, 188.80, size=230, col=(140, 226, 255), max_w=900, glow=8, glow_color=(10, 60, 90))
    apop(fr, cam, 114.06, 22.54, t, 187.40, 191.78, kind="tile", icon="tab_building-factory-2", col=(140, 226, 255),
         lines=["PEARL RIVER DELTA", "MANUFACTURING HEARTLAND"], w=560, h=116, title_size=44, sub_size=22,
         dx=-250, dy=-30, gain=-2.0, bg=(6, 16, 26))
    return fr


# ================================================================== S26 191.80–194.96  ancient inventions
def s26_inventions(t, lt):
    cam = ck("chn7", [(191.7, 108.5, 34.8, 5.08, 0.0), (195.0, 109.5, 34.6, 5.12, 0.0)], t, cx=1080, cy=540)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.38, l=0.84, lf=0.54, t=0.28, b=0.44, clouds=0.4, cloud_t=t,
                 cloud_amt=0.08, cloud_zoom=2.2, cloud_lon=109.0, cloud_lat=34.8, border_alpha=0.2)
    kicker(fr, "A PIONEER OF", 96, 150, t, 191.86, col=GOLD, size=30)
    head(fr, "ANCIENT", 96, 266, t, 191.90, size=180, col=WHITE, max_w=900)
    head(fr, "INVENTIONS", 96, 436, t, 191.98, size=190, col=GOLD, max_w=960, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "THAT TRAVELLED THE WORLD", 100, 592, t, 192.6, face="inter", size=30, weight=800,
            col=CREAM)
    items = [("tw_1f4dc", "PAPER", 192.16, GOLD), ("tab_file-text", "PRINTING", 193.10, GOLD),
             ("tab_bomb", "GUNPOWDER", 193.66, HOT), ("tab_compass", "COMPASS", 194.46, SKY)]
    for i, (ic, nm, t0, col) in enumerate(items):
        _app_tile(fr, 1560, 238 + i * 162, 580, 136, ic, nm, col, t, t0, size=52, gain=-2.4)
    return fr


# ================================================================== S27 194.96–202.52  today: global leader
def s27_leader(t, lt):
    cam = ck("chn7", [(194.85, 108.0, 34.8, 5.04, 0.0), (199.0, 109.5, 35.0, 5.12, 0.0), (202.6, 111.0, 35.2, 5.18, 0.0)],
             t, cx=1080, cy=540)
    fr = mapshot("chn7", cam, COOL_MAP, dark=0.28, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.45, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=2.2, cloud_lon=109.0, cloud_lat=35.0, border_alpha=0.2)
    fr = cool_grade(fr, 0.10)
    kicker(fr, "AND TODAY, A", 96, 150, t, 195.05, col=(150, 214, 240), size=30)
    head(fr, "GLOBAL", 96, 266, t, 195.30, size=186, col=WHITE, max_w=900)
    head(fr, "LEADER", 96, 436, t, 196.60, size=196, col=(140, 226, 255), max_w=900, glow=8, glow_color=(10, 60, 90))
    line_in(fr, "IN FOUR EXPORT POWERHOUSES", 100, 594, t, 196.8, face="inter", size=30, weight=800, col=CREAM)
    tiles = [("tab_car", "ELECTRIC\nVEHICLES", 196.86, (140, 240, 170)),
             ("tab_solar-panel", "SOLAR\nPANELS", 198.08, (255, 214, 110)),
             ("tab_device-mobile", "E-COMMERCE", 199.20, (150, 214, 255)),
             ("tab_building-arch", "MEGA-\nINFRASTRUCTURE", 200.28, (255, 176, 120))]
    for i, (ic, lab, t0, col) in enumerate(tiles):
        cx_ = 1200 + (i % 2) * 440
        cy_ = 290 + (i // 2) * 190
        _app_tile(fr, cx_, cy_, 420, 166, ic, lab, col, t, t0, size=42, gain=-2.4)
    return fr


# ================================================================== helper: belief rows + stacked survey bar
def _belief_row(fr, x, y, pct, label, sub, col, t, t0, sub_t=None, size=116, lab_size=60, t1=None, wmax=820):
    if t < t0:
        return
    ev(t0, "pop", -2.0)
    a, sc = pop(t, t0, 0.30, 2.0)
    if t1 is not None:
        a = min(a, 1 - smooth(ramp(t, t1 - 0.2, t1)))
    if a <= 0.004:
        return
    draw_text(fr, pct, x, y, "cond", int(size * sc), 900, fill=col, anchor="lm", alpha=a, shadow=0.75, sy=4, sblur=9)
    pw = int(text_width(pct, "cond", size, 900)[0] * sc)
    lx = x + pw + 34
    draw_text(fr, label, lx, y - (20 if sub else 0), "cond", int(lab_size * sc), 900, fill=WHITE, anchor="lm",
              alpha=a, shadow=0.75, sy=4, sblur=8)
    if sub:
        st = sub_t if sub_t is not None else t0 + 0.25
        if t >= st:
            aa, sc2 = pop(t, st, 0.28, 2.0)
            aa = min(aa, 1 - smooth(ramp(t, (t1 - 0.2 if t1 is not None else 1e9), t1))) if t1 is not None else aa
            draw_text(fr, sub, lx + 2, y + 36, "inter", int(25 * sc2), 800, fill=col, anchor="lm", alpha=aa, shadow=0.85,
                      sy=2, sblur=4)


def _share_bar(fr, x0, x1, y, h, segs, t, static_frac=0.0, label="APPROXIMATE SURVEY SHARES · ILLUSTRATIVE BAR"):
    """Stacked horizontal share bar. segs: list of (frac, col, t_on, pct_text, dark_text)."""
    a_l = 1.0
    rect(fr, x0, y, x1, y + h, (8, 11, 18), alpha=0.78 * a_l)
    rect(fr, x0, y, x1, y + 3, (255, 255, 255), alpha=0.10 * a_l)
    W = x1 - x0
    cx = float(x0)
    for frac, col, ton, pct, dark in segs:
        wseg = W * frac
        if ton is None:
            u = smooth(ramp(t, 232.95, 233.4))
        else:
            u = smooth(ramp(t, ton, ton + 0.75))
            if u > 0.004 and u < 0.999:
                pass
        if u > 0.004:
            xe = cx + wseg * u
            rect(fr, cx + 2, y + 4, xe - 2, y + h - 4, col, alpha=0.95 * a_l)
            if u > 0.55 and pct:
                draw_text(fr, pct, (cx + xe) / 2, y + h / 2 + 1, "cond", 36, 900, fill=(20, 16, 10) if dark else WHITE,
                          anchor="mm", alpha=smooth(ramp(u, 0.55, 0.95)) * a_l, shadow=0.0 if dark else 0.7, sy=2, sblur=4)
        cx += wseg
    if a_l > 0.004:
        draw_text(fr, label, x0, y - 30, "mono", 19, 500, fill=SAND, anchor="lm", alpha=0.74 * a_l, shadow=0.85, sy=2,
                  sblur=4)


# ================================================================== S28 202.52–211.12  philosophical roots -> Korea, Japan, Vietnam
def s28_roots(t, lt):
    cam = ck("chn5", [(202.4, 106.5, 33.2, 4.70, 0.0), (207.0, 107.0, 33.6, 4.74, 0.0), (211.2, 107.5, 34.0, 4.78, 0.0)],
             t, cx=1120, cy=548)
    fr = mapshot("chn5", cam, GOLD_MAP, dark=0.26, l=0.84, lf=0.52, t=0.28, b=0.44, clouds=0.5, cloud_t=t,
                 cloud_amt=0.11, cloud_zoom=2.4, cloud_lon=112.0, cloud_lat=33.0, border_alpha=0.2)
    kicker(fr, "CULTURALLY AND HISTORICALLY", 96, 150, t, 202.62, col=SAND, size=29)
    head(fr, "DEEP PHILOSOPHICAL", 96, 272, t, 205.30, size=116, col=WHITE, max_w=960)
    head(fr, "ROOTS", 96, 438, t, 206.20, size=214, col=GOLD, max_w=800, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "SHARED WITH NEIGHBORING", 100, 592, t, 206.72, face="inter", size=36, weight=800, col=CREAM)
    line_in(fr, "EAST ASIAN SOCIETIES", 100, 668, t, 207.50, face="inter", size=36, weight=800, col=CREAM)
    line_in(fr, "ESPECIALLY", 100, 758, t, 208.60, face="cond", size=58, weight=900, col=SAND)
    src = (108.94, 34.34)
    for (lo, la, flag, nm, t0, bend, dx, dy, col) in (
            (126.98, 37.57, "south_korea", "KOREA", 209.20, -0.16, 16, -116, GOLD),
            (139.50, 35.50, "japan", "JAPAN", 209.98, -0.22, -34, 118, (255, 170, 150)),
            (105.85, 21.03, "vietnam", "VIETNAM", 210.64, 0.18, 150, -118, (255, 150, 110))):
        arc(fr, cam, src, (lo, la), bend=bend, col=col, t=t, t0=t0, dur=0.8, w=5.0, arrow=True, gain=-8.0,
            phase=-t * 30.0)
        apop(fr, cam, lo, la, t, t0 + 0.08, 211.12, kind="flag", flag=flag, text=nm, col=col, dx=dx, dy=dy, size=28,
             flag_size=78, gain=-3.0, bg=(12, 12, 18), stem=True)
    if t >= 209.9:
        pulse_pt(fr, cam, src[0], src[1], t, col=GOLD, alpha=0.8 * sm(t, 209.9, 210.2), r0=10, ringmax=70)
    return fr


# ================================================================== S29 211.12–218.94  writing influences + Confucian values
def s29_confucian(t, lt):
    cam = ck("chn7", [(211.0, 116.2, 35.6, 5.94, 0.0), (215.0, 116.6, 35.7, 6.10, 0.0), (219.0, 116.9, 35.8, 6.22, 0.0)],
             t, cx=1210, cy=540)
    fr = mapshot("chn7", cam, GREEN_MAP, dark=0.24, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.5, cloud_t=t,
                 cloud_amt=0.10, cloud_zoom=2.6, cloud_lon=116.6, cloud_lat=35.7, border_alpha=0.18)
    T2 = 214.36
    kicker(fr, "THROUGH CENTURIES OF", 96, 150, t, 211.22, col=GREEN_ACC, size=29, t1=T2)
    head(fr, "SHARED WRITING", 96, 266, t, 211.92, size=122, col=WHITE, max_w=940, t1=T2)
    head(fr, "INFLUENCES", 96, 420, t, 212.70, size=170, col=GREEN_ACC, max_w=940, t1=T2, glow=6,
         glow_color=(10, 70, 30))
    # phase B: Confucian values
    kicker(fr, "AND", 96, 150, t, T2 + 0.04, col=GREEN_ACC, size=30)
    head(fr, "CONFUCIAN VALUES", 96, 262, t, T2 + 0.14, size=124, col=WHITE, max_w=940)
    rows = [("tab_home", "FAMILY HARMONY", 215.34, GREEN_ACC), ("tab_school", "EDUCATION", 216.36, (150, 214, 255)),
            ("tab_heart-handshake", "RESPECT FOR ELDERS", 217.36, GOLD)]
    for i, (ic, nm, t0, col) in enumerate(rows):
        lrow(fr, 96 + 350, 410 + i * 116, 700, 100, ic, nm, accent=col, t=t, t0=t0, num=f"0{i + 1}", title_size=52,
             gain=-2.4)
    apop(fr, cam, 116.99, 35.58, t, 214.55, 218.90, kind="tile", icon="tab_book", col=GOLD,
         lines=["QUFU · SHANDONG", "TRADITIONAL HOME OF CONFUCIAN THOUGHT"], w=620, h=116, title_size=42, sub_size=21,
         dx=60, dy=-160, gain=-2.0, bg=(16, 14, 8), sub_col=(255, 226, 170))
    return fr


# ================================================================== S30 218.94–226.76  56 ethnic groups, Han >90%
def s30_ethnic56(t, lt):
    cam = ck("chn7", [(218.8, 104.0, 35.2, 5.00, 0.0), (223.0, 104.2, 35.3, 5.04, 0.0), (226.8, 104.0, 35.4, 5.08, 0.0)],
             t, cx=1130, cy=548)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.26, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.42, cloud_t=t,
                 cloud_amt=0.09, cloud_zoom=2.2, cloud_lon=104.0, cloud_lat=35.2, border_alpha=0.2)
    T2 = 223.26
    # phase A
    kicker(fr, "WITHIN CHINA, THERE ARE", 96, 150, t, 219.02, col=SAND, size=30, t1=T2)
    counter(fr, 92, 300, t, 220.14, 1.2, 56, fmt="{:.0f}", v0=0.0, size=230, anchor="lm", col=WHITE,
            suffix=" ETHNIC GROUPS", suffix_col=GOLD, suffix_size=92, kind="boom", gain=0.0)
    line_in(fr, "OFFICIALLY RECOGNIZED", 100, 428, t, 221.56, face="inter", size=38, weight=800, col=CREAM)
    ill_off = sm(t, 222.0, 222.4) * (1 - sm(t, T2 - 0.25, T2 - 0.05))
    # phase B
    kicker(fr, "WITH THE", 96, 150, t, T2 + 0.02, col=SAND, size=30)
    head(fr, "HAN MAJORITY", 96, 262, t, T2 + 0.10, size=140, col=WHITE, max_w=960)
    counter(fr, 92, 448, t, 224.78, 1.2, 90, fmt="{:.0f}", v0=0.0, size=224, anchor="lm", col=GOLD,
            prefix=">", suffix="%", suffix_col=(255, 232, 176), suffix_size=160, kind="boom", gain=0.0, glow=6,
            glow_color=(90, 60, 10))
    line_in(fr, "OF THE POPULATION", 100, 590, t, 225.70, face="inter", size=40, weight=800, col=CREAM)
    ill_tag(fr, "SHARE OF TOTAL POPULATION", 1130, 876, t, 225.9, col=SAND, size=18, alpha=0.74)
    return fr


# ================================================================== S31 226.76–232.42  Zhuang, Hui, Uyghur, Tibetan, Miao
def s31_ethnic5(t, lt):
    cam = ck("chn7", [(226.6, 98.0, 33.5, 4.98, 0.0), (230.0, 98.6, 33.7, 5.02, 0.0), (232.5, 99.0, 33.8, 5.05, 0.0)],
             t, cx=1130, cy=545)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.26, l=0.86, lf=0.54, t=0.28, b=0.42, clouds=0.42, cloud_t=t,
                 cloud_amt=0.09, cloud_zoom=2.2, cloud_lon=99.0, cloud_lat=33.6, border_alpha=0.2)
    kicker(fr, "ALONGSIDE VIBRANT COMMUNITIES", 96, 150, t, 226.84, col=SAND, size=29)
    head(fr, "INCLUDING", 96, 254, t, 228.40, size=96, col=WHITE, max_w=700)
    for lo, la, t0, nm, col, dx, dy, bg in (
            (80.90, 39.50, 228.88, "ZHUANG", (140, 240, 170), 30, -100, (6, 20, 14)),
            (106.20, 36.80, 229.64, "HUI", GOLD, 60, -110, (24, 16, 6)),
            (86.00, 41.20, 230.36, "UYGHUR", (255, 176, 120), -40, -120, (26, 12, 6)),
            (89.50, 30.80, 231.12, "TIBETAN", (150, 208, 255), -170, 120, (6, 16, 30)),
            (107.60, 26.80, 231.84, "MIAO", (240, 170, 220), 190, 60, (24, 10, 20))):
        apop(fr, cam, lo, la, t, t0, 232.42, kind="chip", text=nm, col=col, dx=dx, dy=dy, size=34, gain=-3.0, bg=bg,
             stem=True)
    return fr


# ================================================================== S32 232.42–247.38  beliefs: unaffiliated >50%, folk 22%
def s32_beliefs(t, lt):
    cam = ck("chn7", [(232.3, 104.0, 35.5, 5.00, 0.0), (240.0, 104.3, 35.3, 5.07, 0.0), (247.5, 104.6, 35.2, 5.10, 0.0)],
             t, cx=1090, cy=548)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.52, l=0.82, lf=0.52, t=0.28, b=0.46, clouds=0.35, cloud_t=t,
                 cloud_amt=0.06, cloud_zoom=2.2, cloud_lon=104.0, cloud_lat=35.4, border_alpha=0.16)
    kicker(fr, "WHEN IT COMES TO BELIEFS, SURVEYS SHOW", 96, 150, t, 232.52, col=GOLD, size=29)
    line_in(fr, "A LITTLE OVER HALF OF THE POPULATION", 100, 244, t, 235.56, face="inter", size=34, weight=800,
            col=CREAM, max_w=1700)
    _belief_row(fr, 96, 386, ">50%", "UNAFFILIATED", "OR NON-RELIGIOUS", (176, 196, 226), t, 235.92, sub_t=238.02,
                size=132, lab_size=68)
    _belief_row(fr, 96, 590, "22%", "TRADITIONAL CHINESE FOLK RELIGIONS", "ANCESTOR VENERATION · TAOIST IDEAS",
                (120, 224, 172), t, 240.90, sub_t=244.60, size=132, lab_size=56)
    _share_bar(fr, 96, 1824, 800, 72, [(0.52, (122, 140, 172), 235.90, ">50%", False),
                                       (0.22, (120, 224, 172), 240.90, "22%", True)], t)
    ill_tag(fr, "SURVEY ESTIMATES · SHARES APPROXIMATE", 1824, 742, t, 241.4, col=SAND, size=17, alpha=0.7, anchor="rm")
    return fr


# ================================================================== S33 247.38–255.98  Buddhist 18%, Christian 5%, Muslim 2%
def s33_beliefs2(t, lt):
    cam = ck("chn7", [(247.2, 104.6, 35.2, 5.10, 0.0), (251.5, 104.2, 35.4, 5.14, 0.0), (256.0, 104.0, 35.5, 5.18, 0.0)],
             t, cx=1050, cy=548)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.52, l=0.82, lf=0.52, t=0.28, b=0.46, clouds=0.35, cloud_t=t,
                 cloud_amt=0.06, cloud_zoom=2.2, cloud_lon=104.4, cloud_lat=35.3, border_alpha=0.16)
    kicker(fr, "WHEN IT COMES TO BELIEFS, SURVEYS SHOW", 96, 150, t, 247.44, col=GOLD, size=29)
    _belief_row(fr, 96, 318, "18%", "BUDDHIST", "INCLUDING TIBETAN BUDDHISM", (255, 196, 110), t, 247.94, sub_t=250.22,
                size=124, lab_size=66)
    _belief_row(fr, 96, 492, "5%", "CHRISTIAN", None, (140, 206, 255), t, 252.46, size=124, lab_size=66)
    _belief_row(fr, 96, 636, "2%", "MUSLIM", None, (196, 160, 255), t, 254.48, size=124, lab_size=66)
    _share_bar(fr, 96, 1824, 800, 72, [(0.52, (122, 140, 172), None, ">50%", False),
                                       (0.22, (120, 224, 172), None, "22%", True),
                                       (0.18, (255, 196, 110), 247.94, "18%", True),
                                       (0.05, (140, 206, 255), 252.46, "5%", True),
                                       (0.02, (196, 160, 255), 254.48, "2%", True)], t)
    ill_tag(fr, "SURVEY ESTIMATES · SHARES APPROXIMATE", 1824, 742, t, 248.3, col=SAND, size=17, alpha=0.7, anchor="rm")
    return fr


# ================================================================== S34 255.98–261.88  governance: single-party socialist republic
def s34_gov(t, lt):
    cam = ck("chn7", [(255.8, 104.0, 35.5, 5.02, 0.0), (262.0, 104.2, 35.4, 5.08, 0.0)], t, cx=1100, cy=548)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.48, l=0.84, lf=0.54, t=0.28, b=0.44, clouds=0.35, cloud_t=t,
                 cloud_amt=0.07, cloud_zoom=2.2, cloud_lon=104.0, cloud_lat=35.4, border_alpha=0.18)
    kicker(fr, "IN TERMS OF GOVERNANCE", 96, 150, t, 256.06, col=GOLD, size=30)
    line_in(fr, "CHINA OPERATES AS", 100, 252, t, 258.32, face="inter", size=38, weight=800, col=CREAM)
    head(fr, "A SINGLE-PARTY", 96, 396, t, 259.52, size=156, col=WHITE, max_w=820)
    head(fr, "SOCIALIST REPUBLIC", 96, 574, t, 260.40, size=124, col=GOLD, max_w=860, glow=8,
         glow_color=(110, 70, 10))
    if t >= 258.5:
        pa, psc = panel(fr, 1480, 452, 700, 240, t, 258.6, accent=GOLD, fill=(12, 12, 18), fill_alpha=0.9, gain=-3.0)
        if pa > 0.004:
            draw_text(fr, "OFFICIAL NAME & FORM OF STATE", 1480, 380, "mono", 19, 500, fill=SAND, anchor="mm",
                      alpha=0.76 * pa, shadow=0.85, sy=2, sblur=4)
            draw_text(fr, "PEOPLE'S REPUBLIC OF CHINA", 1480, 446, "cond", 54, 900, fill=WHITE, anchor="mm", alpha=pa,
                      shadow=0.75, sy=3, sblur=8)
            draw_text(fr, "SINGLE-PARTY SOCIALIST REPUBLIC", 1480, 512, "inter", 27, 800, fill=GOLD, anchor="mm",
                      alpha=pa, shadow=0.85, sy=2, sblur=5)
            draw_flag(fr, "china", 1480, 664, size=108, alpha=sm(t, 259.55, 259.85) * pa)
    return fr


# ================================================================== S35 261.88–270.68  religion regulated, registration
def s35_register(t, lt):
    cam = ck("chn7", [(261.7, 104.0, 35.5, 5.04, 0.0), (266.0, 104.4, 35.3, 5.08, 0.0), (270.8, 104.8, 35.2, 5.06, 0.0)],
             t, cx=1060, cy=548)
    fr = mapshot("chn7", cam, GOLD_MAP, dark=0.56, l=0.82, lf=0.52, t=0.28, b=0.46, clouds=0.3, cloud_t=t,
                 cloud_amt=0.06, cloud_zoom=2.2, cloud_lon=104.0, cloud_lat=35.4, border_alpha=0.14)
    kicker(fr, "RELIGION IS FORMALLY REGULATED", 96, 150, t, 261.96, col=GOLD, size=29)
    head(fr, "UNDER NATIONAL LAWS", 96, 262, t, 263.98, size=110, col=WHITE, max_w=800)
    line_in(fr, "THAT REQUIRE", 100, 402, t, 265.00, face="inter", size=38, weight=800, col=CREAM)
    line_in(fr, "RELIGIOUS GROUPS TO", 100, 482, t, 265.20, face="inter", size=34, weight=800, col=SAND)
    # register-style card
    pa, psc = panel(fr, 1390, 500, 900, 470, t, 265.5, accent=GOLD, fill=(11, 12, 18), fill_alpha=0.92, gain=-3.0)
    if pa > 0.004:
        draw_text(fr, "RELIGIOUS ORGANISATIONS · REGISTRATION", 1390, 320, "mono", 21, 500, fill=SAND, anchor="mm",
                  alpha=0.78 * pa, shadow=0.85, sy=2, sblur=4)
        rect(fr, 990, 356, 1790, 360, GOLD, alpha=0.35 * pa)
        lrow(fr, 1390, 446, 800, 110, "tab_file-text", "REGISTER WITH THE STATE", accent=GOLD, t=t, t0=266.84,
             num="01", title_size=50, gain=-2.4)
        lrow(fr, 1390, 592, 800, 110, "tab_circle-check", "OPERATE WITHIN APPROVED FRAMEWORKS", accent=GREEN_ACC, t=t,
             t0=268.16, num="02", title_size=35, gain=-2.4)
        draw_text(fr, "FORMAL REQUIREMENTS UNDER NATIONAL LAW", 1390, 700, "inter", 22, 800, fill=SAND, anchor="mm",
                  alpha=sm(t, 267.0, 267.4) * pa * 0.85, shadow=0.85, sy=2, sblur=4)
    return fr



# ================================================================== S36 270.68–283.04  international platforms restricted
def s36_restricted(t, lt):
    cam = wck([(270.5, 104.0, 35.5, 4.88, 0.0), (277.0, 104.2, 35.4, 4.94, 0.0), (283.2, 104.4, 35.3, 4.90, 0.0)], t)
    fr = wmap("chn5", cam, COOL_MAP, dark=0.52, l=0.82, lf=0.52, t=0.28, b=0.46, cloud_t=t, border_alpha=0.20,
              cloud_amt=0.09)
    T2 = 274.52
    kicker(fr, "SIMILARLY, THE DIGITAL ENVIRONMENT IS", 96, 150, t, 270.80, col=(140, 214, 255), size=29, t1=T2)
    head(fr, "DISTINCT", 96, 286, t, 272.92, size=206, col=WHITE, max_w=1000, t1=T2)
    head(fr, "FROM THE REST", 96, 454, t, 273.30, size=110, col=(140, 214, 255), max_w=900, t1=T2)
    head(fr, "OF THE WORLD", 96, 590, t, 273.98, size=110, col=(140, 214, 255), max_w=900, t1=T2)
    kicker(fr, "INTERNATIONAL PLATFORMS", 96, 150, t, T2 + 0.14, col=SAND, size=30)
    head(fr, "GLOBAL", 96, 286, t, 275.44, size=180, col=WHITE, max_w=900)
    head(fr, "PLATFORMS", 96, 454, t, 276.02, size=152, col=(140, 214, 255), max_w=900, glow=6, glow_color=(10, 40, 80))
    line_in(fr, "RESTRICTED INSIDE MAINLAND CHINA", 100, 600, t, 279.62, face="cond", size=58, weight=900,
            col=(255, 150, 120), max_w=900)
    apps = [("tab_world", "GOOGLE", 276.30), ("tab_brand-youtube", "YOUTUBE", 277.10),
            ("tab_device-mobile", "INSTAGRAM", 277.88), ("tab_message-circle", "WHATSAPP", 278.68)]
    for i, (ic, nm, t0) in enumerate(apps):
        cx_ = 1205 + (i % 2) * 440
        cy_ = 310 + (i // 2) * 196
        a = _app_tile(fr, cx_, cy_, 420, 172, ic, nm, (150, 176, 206), t, t0, t1=283.04, size=44, gain=-2.4, dim=True)
        if a > 0.004 and t >= 279.62:
            la, lsc = pop(t, 279.62 + (i % 2) * 0.07 + (i // 2) * 0.07, 0.28, 1.8)
            draw_badge(fr, cx_ + 150, cy_ - 52, "tab_lock", int(54 * lsc), bg=(255, 120, 96), fg=(26, 10, 8), alpha=la,
                       border=3)
    if t >= 279.62:
        tag(fr, "RESTRICTED INSIDE MAINLAND CHINA", 1435, 632, t, 279.62, col=(255, 170, 140), size=27,
            icon="tab_lock", anchor="mm", bg=(28, 12, 10), bg_alpha=0.9)
    return fr


# ================================================================== S37 283.04–289.32  domestic ecosystem / super-apps
def s37_ecosystem(t, lt):
    cam = wck([(282.9, 104.4, 35.3, 4.90, 0.0), (289.4, 104.0, 35.5, 4.86, 0.0)], t)
    fr = wmap("chn5", cam, COOL_MAP, dark=0.46, l=0.84, lf=0.54, t=0.28, b=0.44, cloud_t=t, border_alpha=0.20,
              cloud_amt=0.10)
    kicker(fr, "REPLACED BY A MASSIVE", 96, 150, t, 283.10, col=GOLD, size=30)
    head(fr, "DOMESTIC", 96, 286, t, 283.50, size=186, col=WHITE, max_w=950)
    head(fr, "ECOSYSTEM", 96, 456, t, 283.90, size=170, col=GOLD, max_w=950, glow=8, glow_color=(110, 70, 10))
    line_in(fr, "BUILT AROUND SUPER-APPS LIKE", 100, 614, t, 285.26, face="inter", size=34, weight=800, col=CREAM,
            max_w=880)
    apps = [("tw_1f4ac", "WECHAT", "MESSAGING · PAYMENTS · SERVICES", 285.88, (140, 240, 170)),
            ("tw_1f4b0", "ALIPAY", "DIGITAL WALLET · PAYMENTS", 286.88, (140, 214, 255)),
            ("tab_player-play", "DOUYIN", "SHORT VIDEO · LIVE COMMERCE", 287.66, (255, 170, 190)),
            ("tab_video", "BILIBILI", "VIDEO · LIVE STREAMING", 288.52, (255, 196, 110))]
    for i, (ic, nm, sub, t0, col) in enumerate(apps):
        cx_ = 1205 + (i % 2) * 440
        cy_ = 310 + (i // 2) * 196
        _app_tile(fr, cx_, cy_, 420, 172, ic, nm, col, t, t0, size=44, gain=-2.0, sub=sub)
    return fr

SHOTS_B = [
    (151.28, 156.60, s21_beneath),
    (156.60, 162.32, s22_mining),
    (162.32, 173.12, s23_producers),
    (173.12, 182.40, s24_rareearth),
    (182.40, 191.80, s25_factory),
    (191.80, 194.96, s26_inventions),
    (194.96, 202.52, s27_leader),
    (202.52, 211.12, s28_roots),
    (211.12, 218.94, s29_confucian),
    (218.94, 226.76, s30_ethnic56),
    (226.76, 232.42, s31_ethnic5),
    (232.42, 247.38, s32_beliefs),
    (247.38, 255.98, s33_beliefs2),
    (255.98, 261.88, s34_gov),
    (261.88, 270.68, s35_register),
    (270.68, 283.04, s36_restricted),
    (283.04, 289.32, s37_ecosystem),
]
