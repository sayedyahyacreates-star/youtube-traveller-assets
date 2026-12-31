#!/usr/bin/env python3
"""Shots S37–S55 (400.00–527.20 s): cyclones, Dhaka congestion, pollution, uneven infrastructure,
HDI & metrics, Bangladesh in global context, affordability & resilience, Bay of Bengal & climate future."""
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


def _map(t, level, lon, lat, z, cx, cy, ind=None, dark=0.22, l=0.87, lf=0.55, b=0.42, clouds=0.5,
         cloud_amt=0.10, cloud_zoom=2.4, tt=0.24):
    keys = [(400.00, lon, lat, 7.86, cx, cy), (527.20, lon, lat, 7.94, cx, cy)]
    cam = wck(keys, t, level=level, cx=cx, cy=cy)
    fr = mapshot(level, cam, ind, dark=dark, l=l, lf=lf, t=tt, b=b, border_alpha=0.24,
                 clouds=clouds, cloud_t=t, cloud_amt=cloud_amt, cloud_zoom=cloud_zoom,
                 cloud_lon=lon, cloud_lat=lat)
    return fr, cam


# ================================================================== S37 400.00–408.26  cyclones & river erosion
CAM37 = [(400.00, 90.30, 23.60, 7.88, 1280, 555), (408.26, 90.28, 23.62, 7.94, 1280, 555)]


def s37_cyclones(t, lt):
    fr, cam = _map(t, "bgd8", 90.30, 23.60, 7.88, 1280, 555, ind=OUTLINE, dark=0.26, l=0.87, lf=0.55,
                   b=0.42, clouds=0.6, cloud_amt=0.15)
    rain(fr, t, n=130, alpha=0.26)
    kicker(fr, "BANGLADESH IS ONE OF THE MOST", 96, 150, t, 400.15, size=27, t1=404.45)
    words(fr, "VULNERABLE TO CYCLONES", 92, 320, t, 401.65, stagger=0.08, size=114, col=AMBER, max_w=700)
    # tropical cyclone tracking map
    tile(fr, 520, 290, 780, 112, "tab_cloud-storm", ["CYCLONE SEASON: APRIL–MAY & OCTOBER–NOVEMBER"], col=CORAL,
         t=t, t0=400.50, size=42)
    tag(fr, "KILLING WINDS + STORM SURGE", 140, 430, t, 404.10, col=AMBER, size=27, icon="tab_cloud-storm",
        anchor="lm")
    return fr


# ================================================================== S38 408.26–415.16  devastating floods
CAM38 = [(408.26, 90.28, 23.62, 7.94, 1280, 555), (415.16, 90.26, 23.64, 7.98, 1280, 555)]


def s38_floods(t, lt):
    fr, cam = _map(t, "bgd9", 89.90, 23.30, 8.80, 1280, 555, ind=OUTLINE, dark=0.22, l=0.86, lf=0.55,
                   clouds=0.45, cloud_amt=0.08)
    kicker(fr, "DEVASTATING FLOODS EVERY YEAR", 96, 150, t, 408.40, size=27, t1=411.60)
    tile(fr, 480, 300, 800, 108, "tab_droplet", ["MONSOON RAINS CAN EXCEED 2,800 mm/YEAR"], col=CORAL,
         t=t, t0=409.00, size=44)
    tag(fr, "RIVER EROSION", 140, 430, t, 410.55, col=SKYB, size=25, icon="tab_arrows-exchange", anchor="lm")
    tag(fr, "AGRICULTURAL LOSS", 140, 510, t, 411.20, col=AMBER, size=25, icon="tab_plant-2", anchor="lm")
    return fr


# ================================================================== S39 415.16–422.78  Dhaka congestion & traffic
CAM39 = [(415.16, 90.26, 23.64, 7.98, 1280, 555), (422.78, 90.24, 23.66, 8.02, 1280, 555)]


def s39_dhaka(t, lt):
    fr, cam = wbg(t, "dhaka11", 90.02, 23.71, 11.22, cx=1280, cy=555, ind=OUTLINE, dark=0.30, l=0.85, lf=0.54,
                  clouds=0.85, cloud_amt=0.20)
    kicker(fr, "DHAKA IS ONE OF THE DENSEST", 96, 150, t, 415.30, size=27, t1=419.65)
    words(fr, "URBAN CONGESTION", 92, 320, t, 416.55, stagger=0.08, size=112, col=AMBER, max_w=700)
    tile(fr, 500, 300, 760, 110, "tab_traffic-lights", ["DHAKA: 22 MILLION PEOPLE"], col=CORAL,
         t=t, t0=415.80, size=40)
    tag(fr, "HEAVY TRAFFIC", 140, 430, t, 417.10, col=SKYB, size=27, icon="tab_car", anchor="lm")
    tag(fr, "AIR POLLUTION", 140, 514, t, 418.05, col=HOT, size=27, icon="tab_bolt", anchor="lm")
    return fr


# ================================================================== S40 422.78–431.12  air & water pollution
CAM40 = [(422.78, 90.24, 23.66, 8.02, 1280, 555), (431.12, 90.22, 23.68, 8.06, 1280, 555)]


def s40_pollution(t, lt):
    fr, cam = _map(t, "dhaka12", 90.15, 23.73, 12.22, cx=1280, cy=555, ind=OUTLINE, dark=0.32, l=0.84, lf=0.53,
                   clouds=0.80, cloud_amt=0.22)
    kicker(fr, "SEASONAL AIR & WATER POLLUTION", 96, 150, t, 423.00, size=27, t1=429.55)
    tile(fr, 480, 300, 800, 110, "tab_thermometer", ["SEASONAL AIR POLLUTION PM2.5"], col=CORAL,
         t=t, t0=423.80, size=42)
    tag(fr, "WATER POLLUTION", 140, 438, t, 425.20, col=AMBER, size=27, icon="tab_droplet", anchor="lm")
    tile(fr, 480, 500, 800, 110, "tab_building-factory-2", ["INDUSTRIAL EFFLUENT IN RIVERS"], col=SKYB,
         t=t, t0=426.60, size=40)
    return fr


# ================================================================== S41 431.12–442.36  uneven infrastructure
CAM41 = [(431.12, 90.22, 23.68, 8.06, 1280, 555), (442.36, 90.20, 23.70, 8.10, 1280, 555)]


def s41_infra(t, lt):
    fr, cam = _map(t, "dhaka11", 90.18, 23.70, 11.20, cx=1280, cy=555, ind=GOLD_MAP, dark=0.20, l=0.88, lf=0.56,
                   clouds=0.45, cloud_amt=0.07)
    kicker(fr, "UNEVEN INFRASTRUCTURE ACROSS THE", 96, 150, t, 431.30, size=27, col=WHITE)
    tcol(fr, 480, 240, [(432.15, "RELIABLE GRID", "URBAN / SUBURBAN", "tab_home", GREEN_ACC),
                        (434.25, "LIMITED GRID", "RURAL AREAS", "tab_bolt", CORAL),
                        (436.50, "NO ELECTRICITY", "REMOTE VILLAGES", "tab_solar-panel", AMBER)],
         t, w=760, h=96, step=102, size=34, sub_size=18)
    tile(fr, 500, 430, 760, 110, "tab_device-mobile", ["INTERNET ACCESS EXPANDING"], col=GOLD, t=t, t0=433.20, size=40)
    tile(fr, 500, 560, 760, 110, "tab_stethoscope", ["HEALTHCARE GROWING BUT LAGGING"], col=SKYB,
         t=t, t0=435.10, size=40)
    return fr


# ================================================================== S42 442.36–452.96  HDI, life expectancy, poverty, literacy
CAM42 = [(442.36, 90.20, 23.70, 8.10, 1280, 555), (452.96, 90.18, 23.72, 8.14, 1280, 555)]


def s42_hdi(t, lt):
    fr, cam = _map(t, "bgd8", 90.20, 23.70, 8.10, 1280, 555, ind=GOLD_MAP, dark=0.20, l=0.87, lf=0.55,
                   clouds=0.5, cloud_amt=0.08)
    kicker(fr, "ON THE UNITED NATIONS HUMAN", 96, 150, t, 442.50, size=27, t1=447.55)
    words(fr, "DEVELOPMENT INDEX", 92, 320, t, 443.80, stagger=0.08, size=104, col=WHITE, max_w=760, t1=447.55)
    tile(fr, 500, 300, 800, 112, "tab_chart-bar", ["RANK 130TH OUT OF 193 COUNTRIES"], col=AMBER,
         t=t, t0=443.00, size=44)
    # life expectancy
    kicker(fr, "LIFE EXPECTANCY: 71 MEN / 74 WOMEN", 96, 150, t, 448.20, size=26)
    counter(fr, 92, 280, t, 448.40, 0.9, 71, fmt="{:,.0f}", size=140, anchor="lm", col=WHITE, suffix=" yr",
            suffix_size=80, suffix_col=GOLD, t1=450.10)
    counter(fr, 92, 380, t, 449.20, 0.9, 74, fmt="{:,.0f}", size=140, anchor="lm", col=WHITE, suffix=" yr",
            suffix_size=80, suffix_col=GOLD, t1=450.10)
    # poverty
    kicker(fr, "POVERTY: ~1 IN 5 PRE-PANDEMIC", 96, 150, t, 450.50, size=26)
    tile(fr, 500, 430, 800, 108, "tab_coins", ["ROUGHLY ONE IN FIVE LIVED BELOW POVERTY LINE"], col=HOT,
         t=t, t0=451.50, size=40)
    # literacy
    kicker(fr, "LITERACY: NEARLY A QUARTER ILLITERATE", 96, 150, t, 452.30, size=26, t1=455.00)
    tile(fr, 500, 580, 800, 108, "tab_book-open", ["NEARLY A QUARTER OF ADULTS ILLITERATE"], col=CORAL,
         t=t, t0=453.00, size=40)
    return fr


# ================================================================== S43 452.96–463.92  global comparisons
CAM43 = [(452.96, 90.18, 23.72, 8.14, 1280, 555), (463.92, 90.16, 23.74, 8.18, 1280, 555)]


def s43_global_cmp(t, lt):
    fr, cam = _map(t, "bgd8", 90.30, 23.65, 8.16, cx=1280, cy=555, ind=GOLD_MAP, dark=0.18, l=0.87, lf=0.57,
                   clouds=0.5, cloud_amt=0.08)
    kicker(fr, "IN GLOBAL COMPARISON", 96, 150, t, 453.10, size=27, t1=458.00)
    tile(fr, 480, 300, 800, 108, "tab_briefcase", ["OUTPERFORMS LOWER-INCOME NATIONS IN SOUTH ASIA & SUB-SAHARAN AFRICA"],
         col=GREEN_ACC, t=t, t0=454.00, size=42)
    tag(fr, "LIFE EXPECTANCY", 140, 430, t, 455.30, col=GOLD, size=27, icon="tab_temperature-sun",
        anchor="lm")
    tag(fr, "POVERTY REDUCTION", 140, 518, t, 456.80, col=SKYB, size=27, icon="tab_trending-up", anchor="lm")
    # trails higher-income
    tile(fr, 520, 560, 720, 110, "trophy", ["TRAILS HIGHER-INCOME/LOWER-DENSITY COUNTRIES ON TRANSIT & ENVIRONMENT INFRA"], col=HOT,
         t=t, t0=459.00, size=36, sub_size=18)
    return fr


# ================================================================== S44 463.92–473.48  who is it good for?
CAM44 = [(463.92, 90.16, 23.74, 8.18, 1280, 555), (473.48, 90.14, 23.76, 8.22, 1280, 555)]


def s44_who(t, lt):
    kicker(fr, "SO IS IT A GOOD PLACE TO LIVE?", 96, 150, t, 464.10, size=27, t1=469.50)
    # Remote workers look elsewhere
    tile(fr, 480, 300, 800, 100, "tab_computer-mouse", ["REMOTE WORKERS:\n ULTRA-MODERN INFRA, QUIET STREETS,\n MILD DRY CLIMATES\n USUALLY LOOK ELSEWHERE"], col=AMBER,
         t=t, t0=465.20, size=34)
    # entrepreneurs/garment
    tile(fr, 520, 430, 760, 110, "tab_building-factory-2", ["ENTREPRENEURS / GARMENT & SUPPLY-CHAIN PROS\n DYNAMIC, FAST-CHANGING,\n AFFORDABLE OUTSIDE LUXURY ZONES"], col=GOLD,
         t=t, t0=466.50, size=36)
    # cultural travellers
    tile(fr, 480, 580, 800, 110, "tab_briefcase", ["CULTURAL TRAVELERS & LOCALS\n DEEP FAMILY TIES\n ENERGY, RESILIENCE, AFFORDABILITY"], col=GREEN_ACC,
         t=t, t0=468.10, size=34)
    # final question
    tag(fr, "IT DEPENDS ON WHO YOU ARE", 150, 720, t, 471.85, col=HOT, size=32, icon="tab_target", anchor="lm")


# ================================================================== S45 473.48–485.20  resilience & Bay of Bengal
def bay_asset_bar(fr, x, y, w, h, t, label, col, progress, maxval=1000):
    """Draw a progress bar with label."""
    pp = sm(t, 474.10, 481.0)
    if pp > 0.004:
        pp = min(1.0, progress / maxval)
    bar(fr, x, y, w, h, frac=pp, color=col, alpha=0.9, glow=8, glow_alpha=0.5, track_alpha=0.15)


def s45_resilience(t, lt):
    fr, cam = wbg(t, "sundarbans10", 89.30, 22.20, 10.05, cx=1280, cy=560, ind=None, dark=0.22, l=0.86,
                  lf=0.54, clouds=0.30, cloud_amt=0.05)
    kicker(fr, "THE BAY OF BENGAL MAKES BANGLADESH A", 96, 150, t, 473.60, size=27, t1=478.30)
    words(fr, "NATURAL HUB", 92, 320, t, 474.50, stagger=0.07, size=114, col=SKYB, max_w=780)
    # sea level rise
    tile(fr, 500, 300, 800, 112, "tab_waves", ["SEA-LEVEL RISE & INTENSIFYING MONSOONS\nCOULD DISPLACE MILLIONS"], col=CORAL,
         t=t, t0=474.80, size=38)
    # flood defenses
    tag(fr, "FLOOD DEFENSES & CYCLONE SHELTERS", 140, 440, t, 477.00, col=GOLD, size=27,
        icon="tab_shield-check", anchor="lm")
    # resilient urban planning
    tag(fr, "RESILIENT URBAN PLANNING", 140, 530, t, 478.20, col=GREEN_ACC, size=27,
        icon="tab_leaf", anchor="lm")
    return fr


# ================================================================== S46 485.20–495.00  sea-level rise & displacement
CAM46 = [(485.20, 90.12, 23.78, 8.26, 1280, 555), (495.00, 90.10, 23.80, 8.30, 1280, 555)]


def s46_sea_level(t, lt):
    fr, cam = wbg(t, "bgd9", 89.50, 23.40, 10.00, cx=1280, cy=555, ind=OUTLINE, dark=0.28, l=0.85, lf=0.55,
                  clouds=0.60, cloud_amt=0.12)
    kicker(fr, "RISING SEAS + MONSOON INTENSIFICATION", 96, 150, t, 485.40, size=27, t1=491.20)
    tag(fr, "SCIENTISTS PROJECT MILLIONS DISPLACED", 140, 320, t, 487.00, col=AMBER, size=27,
        icon="tab_target", anchor="lm")
    tag(fr, "FLOOD DEFENSES & CYCLONE SHELTERS", 140, 420, t, 488.50, col=GOLD, size=27,
        icon="tab_shield-check", anchor="lm")
    tile(fr, 500, 550, 760, 100, "tab_building-factory-2", ["RESILIENT URBAN PLANNING IS THE NEXT CHALLENGE"], col=SKYB,
         t=t, t0=489.50, size=36)
    return fr


# ================================================================== S47 495.00–506.80  final A/B question
CAM47 = [(495.00, 90.10, 23.80, 8.30, 1280, 555), (506.80, 90.08, 23.82, 8.34, 1280, 555)]


def s47_final_ab(t, lt):
    kicker(fr, "WHEN YOU THINK ABOUT WHERE YOU", 96, 150, t, 495.20, size=27)
    words(fr, "WOULD WANT TO LIVE", 92, 320, t, 496.25, stagger=0.06, size=122, col=WHITE, max_w=740)
    # Two columns
    tile(fr, 480, 380, 800, 110, "tab_rocket", ["INFRA + SAFETY + EVERYDAY CONVENIENCE"], col=GOLD,
         t=t, t0=497.50, size=34, sub_size=20)
    tile(fr, 520, 530, 760, 100, "tab_globe", ["OPEN GLOBAL DIGITAL & MEDIA\n ENVIRONMENT"], col=SKYB,
         t=t, t0=498.80, size=34, sub_size=20)
    tag(fr, "WHAT MATTERS MORE TO YOU?", 150, 720, t, 502.50, col=HOT, size=30, icon="tab_target", anchor="lm")
    return fr


# ================================================================== S48 506.80–518.32  CTA
CAM48 = [(506.80, 90.08, 23.82, 8.34, 1280, 555), (518.32, 90.06, 23.84, 8.38, 1280, 555)]


def s48_cta(t, lt):
    # CTA band
    kicker(fr, "PLEASE SUBSCRIBE, FOLLOW, AND LIKE", 96, 150, t, 507.00, size=27, t1=512.00)
    head(fr, "IF THIS WAS USEFUL", 92, 340, t, 508.40, size=104, col=GOLD, max_w=800, t1=512.00)
    # social icons
    tag(fr, "COMMENT", 1620, 520, t, 509.50, col=ICE_C, size=27, icon="tab_message-circle", anchor="rm")
    tag(fr, "SUBSCRIBE", 1560, 620, t, 510.70, col=GOLD, size=27, icon="tab_speakerphone", anchor="rm")
    tag(fr, "SHARE", 1500, 720, t, 511.90, col=SKYB, size=27, icon="tab_share", anchor="rm")
    # brand line
    tag(fr, "MORE COUNTRIES COMING SOON", 150, 820, t, 513.50, col=AMBER, size=28, icon="tab_world", anchor="lm")
    return fr


# ================================================================== S49 518.32–527.20  brand_line + fade out
CAM49 = [(518.32, 90.06, 23.84, 8.38, 1280, 555), (527.20, 90.04, 23.86, 8.42, 1280, 555)]


def s49_brand(t, lt):
    kicker(fr, "THE JOURNEY CONTINUES", 96, 150, t, 518.45, size=27)
    tag(fr, "BANGLADESH · EPISODE 2 OF N", 150, 760, t, 519.50, col=GOLD, size=34, icon="tab_world",
        anchor="lm")
    # brand_line rendering handled in render
    return fr


SHOTS_D = [
    (400.00, 408.26, s37_cyclones),
    (408.26, 415.16, s38_floods),
    (415.16, 422.78, s39_dhaka),
    (422.78, 431.12, s40_pollution),
    (431.12, 442.36, s41_infra),
    (442.36, 452.96, s42_hdi),
    (452.96, 463.92, s43_global_cmp),
    (463.92, 473.48, s44_who),
    (473.48, 485.20, s45_resilience),
    (485.20, 495.00, s46_sea_level),
    (495.00, 506.80, s47_final_ab),
    (506.80, 518.32, s48_cta),
    (518.32, 527.20, s49_brand),
]
