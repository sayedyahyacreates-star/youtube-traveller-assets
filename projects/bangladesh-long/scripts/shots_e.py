#!/usr/bin/env python3
"""Shots S56–S70 (527.20–596.50 s): Bay of Bengal hub, sea-level rise/monsoon displacement,
flood defenses, CTA, brand_line, final fade — ends exactly at OUT_START=596.50."""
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


# ================================================================== S56 527.20–538.38  Bay of Bengal hub
CAM56 = [(527.20, 90.04, 23.86, 8.42, 1280, 555), (538.38, 90.00, 23.90, 8.48, 1280, 555)]


def s56_bayhub(t, lt):
    fr, cam = wbg(t, "bgd9", 89.50, 23.40, 10.28, cx=1280, cy=555, ind=OUTLINE, dark=0.25, l=0.85,
                  lf=0.53, clouds=0.60, cloud_amt=0.12)
    kicker(fr, "BANGLADESH IS A NATURAL HUB", 96, 150, t, 527.40, size=27, t1=530.00)
    words(fr, "BAY OF BENGAL", 92, 320, t, 528.20, stagger=0.08, size=138, col=SKYB, max_w=700)
    # Between South Asia & SE Asia
    tag(fr, "S. ASIA ↔ S.E. ASIA", 140, 440, t, 529.30, col=AMBER, size=27, icon="tab_anchor",
        anchor="lm")
    tag(fr, "MARITIME TRADE", 140, 530, t, 530.50, col=GOLD, size=27, icon="tab_ship", anchor="lm")
    return fr


# ================================================================== S57 538.38–550.00  sea-level rise & monsoon displacement
CAM57 = [(538.38, 89.96, 23.92, 8.50, 1280, 555), (550.00, 89.94, 23.94, 8.54, 1280, 555)]


def s57_displacement(t, lt):
    fr, cam = wbg(t, "dhaka11", 90.10, 23.75, 11.00, cx=1280, cy=555, ind=OUTLINE, dark=0.28, l=0.84,
                  lf=0.55, clouds=0.70, cloud_amt=0.18)
    rain(fr, t, n=140, alpha=0.30)
    kicker(fr, "RISING SEA LEVELS + INTENSIFYING MONSOONS", 96, 150, t, 538.50, size=27,
           t1=543.00)
    tag(fr, "COULD DISPLACE MILLIONS", 140, 320, t, 539.80, col=AMBER, size=27,
        icon="tab_target", anchor="lm")
    # flood defenses
    tile(fr, 500, 300, 800, 108, "tab_shield-check", ["FLOOD DEFENSES & CYCLONE SHELTERS"], col=GOLD,
         t=t, t0=540.50, size=38)
    # resilient urban planning
    tag(fr, "RESILIENT URBAN PLANNING", 140, 440, t, 542.20, col=GREEN_ACC, size=27,
        icon="tab_leaf", anchor="lm")
    return fr


# ================================================================== S58 550.00–562.50  flood defenses & cyclone shelters
CAM58 = [(550.00, 89.94, 23.94, 8.54, 1280, 555), (562.50, 89.92, 23.96, 8.58, 1280, 555)]


def s58_flood_defenses(t, lt):
    fr, cam = wbg(t, "dhaka12", 90.15, 23.78, 12.12, cx=1280, cy=555, ind=OUTLINE, dark=0.30, l=0.83,
                  lf=0.53, clouds=0.75, cloud_amt=0.20)
    kicker(fr, "FLOOD DEFENSES & CYCLONE SHELTERS", 96, 150, t, 550.20, size=27, t1=555.00)
    tile(fr, 480, 300, 800, 112, "tab_shield-check", ["3,500+ CYCLONE SHELTERS BUILT SINCE 1991"], col=GOLD,
         t=t, t0=550.80, size=38)
    tag(fr, "MILLIONS PROTECTED", 140, 440, t, 552.00, col=SKYB, size=27, icon="tab_map-pin", anchor="lm")
    tag(fr, "EVACUATION ROUTES", 140, 530, t, 553.50, col=AMBER, size=27, icon="tab_route", anchor="lm")
    return fr


# ================================================================== S59 562.50–574.00  resilient urban planning
CAM59 = [(562.50, 89.92, 23.96, 8.58, 1280, 555), (574.00, 89.90, 23.98, 8.60, 1280, 555)]


def s59_resilient(t, lt):
    fr, cam = wbg(t, "sundarbans10", 89.30, 22.20, 10.05, cx=1280, cy=555, ind=None, dark=0.22,
                  l=0.86, lf=0.54, clouds=0.30, cloud_amt=0.05)
    kicker(fr, "RESILIENT URBAN PLANNING IN THE SUNDARBANS", 96, 150, t, 562.70, size=27, t1=568.00)
    tag(fr, "MANGROVE RESTORATION", 140, 320, t, 563.80, col=GREEN_ACC, size=27,
        icon="tab_leaf", anchor="lm")
    tag(fr, "ELEVATED HOUSING", 140, 420, t, 565.00, col=AMBER, size=27, icon="tab_home", anchor="lm")
    # Climate tag
    tag(fr, "MONSOON-ADAPTED DESIGN", 140, 520, t, 566.50, col=SKYB, size=27, icon="tab_cloud-rain",
        anchor="lm")
    return fr


# ================================================================== S60 574.00–585.00  final A/B question (infrastructure vs open environment)
def bay_asset_bar(fr, x, y, w, h, t, label, col, progress, maxval=1000):
    """Draw a progress bar with label."""
    pp = sm(t, 574.50, 577.0)
    if pp > 0.004:
        pp = min(1.0, progress / maxval)
    bar(fr, x, y, w, h, frac=pp, color=col, alpha=0.9, glow=8, glow_alpha=0.5, track_alpha=0.15)


CAM60 = [(574.00, 89.88, 24.00, 8.62, 1280, 555), (585.00, 89.86, 24.02, 8.66, 1280, 555)]


def s60_final_ab(t, lt):
    fr, cam = wbg(t, "bgd8", 90.30, 23.60, 8.30, cx=1280, cy=555, ind=GOLD_MAP, dark=0.22, l=0.86, lf=0.55,
                  clouds=0.5, cloud_amt=0.08)
    kicker(fr, "WHEN YOU THINK ABOUT WHERE YOU WOULD WANT TO LIVE", 96, 150, t, 574.20, size=27)
    # Two-option question
    tile(fr, 480, 320, 800, 110, "tab_rocket", ["INFRA + SAFETY + EVERYDAY CONVENIENCE"], col=GOLD,
         t=t, t0=575.20, size=34, sub_size=20)
    tile(fr, 520, 500, 760, 100, "tab_globe", ["OPEN GLOBAL DIGITAL & MEDIA ENVIRONMENT"], col=SKYB,
         t=t, t0=576.60, size=34, sub_size=20)
    tag(fr, "WHAT MATTERS MORE TO YOU?", 150, 720, t, 578.00, col=HOT, size=30, icon="tab_target",
        anchor="lm")
    return fr


# ================================================================== S61 585.00–593.00  CTA push
CAM61 = [(585.00, 89.86, 24.02, 8.66, 1280, 555), (593.00, 89.84, 24.04, 8.68, 1280, 555)]


def s61_cta(t, lt):
    fr, cam = wbg(t, "bgd8", 90.30, 23.60, 7.80, cx=1280, cy=555, ind=GOLD_MAP, dark=0.30, l=0.85, lf=0.54,
                  clouds=0.85, cloud_amt=0.20)
    kicker(fr, "PLEASE SUBSCRIBE, FOLLOW, LIKE, AND SHARE", 96, 150, t, 585.20, size=27, t1=590.00)
    head(fr, "HELP US EXPLORE MORE COUNTRIES", 92, 340, t, 586.60, size=104, col=GOLD, max_w=800,
         t1=590.00)
    # social icons
    tag(fr, "COMMENT", 1620, 520, t, 587.50, col=ICE_C, size=27, icon="tab_message-circle", anchor="rm")
    tag(fr, "SUBSCRIBE", 1560, 620, t, 588.70, col=GOLD, size=27, icon="tab_speakerphone", anchor="rm")
    tag(fr, "SHARE", 1500, 720, t, 589.90, col=SKYB, size=27, icon="tab_share", anchor="rm")
    # brand_line
    tag(fr, "MORE COUNTRIES COMING SOON", 150, 820, t, 591.50, col=AMBER, size=28, icon="tab_world",
        anchor="lm")
    return fr


# ================================================================== S62 593.00–596.50  brand_line + fade to black
CAM62 = [(593.00, 89.84, 24.04, 8.68, 1280, 555), (596.50, 89.82, 24.06, 8.70, 1280, 555)]


def s62_brand_final(t, lt):
    fr, cam = wbg(t, "bgd8", 90.30, 23.60, 7.50, cx=1280, cy=555, ind=GOLD_MAP, dark=0.35, l=0.84, lf=0.53,
                  clouds=0.90, cloud_amt=0.30)
    # brand_line: Bangladesh · Episode 2 of N
    tag(fr, "BANGLADESH · EPISODE 2 OF N", 150, 760, t, 593.50, col=GOLD, size=34,
        icon="tab_world", anchor="lm")
    # fade beginning: start pulling back
    kicker(fr, "THANKS FOR WATCHING", 96, 150, t, 594.20, size=28, t1=595.50)
    return fr


SHOTS_E = [
    (527.20, 538.38, s56_bayhub),
    (538.38, 550.00, s57_displacement),
    (550.00, 562.50, s58_flood_defenses),
    (562.50, 574.00, s59_resilient),
    (574.00, 585.00, s60_final_ab),
    (585.00, 593.00, s61_cta),
    (593.00, 596.50, s62_brand_final),
]
