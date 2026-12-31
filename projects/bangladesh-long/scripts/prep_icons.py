#!/usr/bin/env python3
"""Download extra Tabler / Twemoji icons for the Afghanistan short and render 512 px PNGs."""
from __future__ import annotations

import concurrent.futures as cf
import io
import sys
import time
import urllib.request
from pathlib import Path

import cairosvg
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "assets" / "icons_svg"
PNG = ROOT / "assets" / "icons"
SVG.mkdir(parents=True, exist_ok=True)
PNG.mkdir(parents=True, exist_ok=True)

TABLER = ["satellite", "satellite-dish", "cpu", "device-mobile", "qrcode", "cloud-rain", "cloud", "cloud-storm",
          "traffic-lights", "car", "clock-hour-4", "building-factory-2", "leaf", "wheat", "coins", "pig-money",
          "currency-rupee", "chart-dots", "arrow-big-up-lines", "rocket", "planet", "telescope", "users-group",
          "user-check", "building-skyscraper", "antenna", "broadcast", "radio", "radar-2", "route", "ship", "truck",
          "train", "plane", "flask", "atom", "temperature-sun", "sun-high", "ripples", "speakerphone", "messages",
          "brand-youtube", "thumb-up", "bell", "message-circle", "mountain", "snowflake", "sun", "droplet",
          "trending-up", "chart-line", "chart-pie", "scale", "trophy", "heart", "users", "school", "briefcase",
          "coin", "diamond", "pick", "building-bank", "gavel", "lock", "lock-open", "globe", "world", "compass",
          "map-2", "map-pin", "flag", "star", "clock", "hourglass", "alert-triangle", "circle-check", "circle-x",
          "ban", "sparkles", "bolt", "flame", "wind", "temperature", "temperature-minus", "temperature-plus",
          "mood-sad", "mood-smile", "hand-stop", "hand-click", "eye", "book", "feather", "crown", "history",
          "building", "building-arch", "home", "heart-handshake", "cash", "cash-banknote", "wallet", "receipt",
          "package", "packages", "arrow-up-right", "arrow-right", "arrows-split-2", "arrows-exchange", "target",
          "crosshair", "check", "x", "plus", "minus", "player-play", "video", "mic", "users-plus", "baby-carriage",
          "stethoscope", "activity", "heartbeat", "weight", "scale-outline", "walk", "bike", "bus", "taxi",
          "steering-wheel", "engine", "gas-station", "charging-pile", "solar-panel", "battery-charging", "plug"]
TWEMOJI = ["1f1e7-1f1e9", "1f1ef-1f1f5", "1f1f8-1f1ec", "1f1e9-1f1ea", "1f1e8-1f1e6", "1f1ea-1f1fa", "1f1f1-1f1f7",
           "1f1e6-1f1ea", "1f1f8-1f1e6", "1f1f3-1f1f5", "1f1f0-1f1f7", "1f1f2-1f1fe", "1f1f9-1f1ed", "1f1fb-1f1f3",
           "1f9d8", "1f3ac", "1f336", "1f3cf", "1f6d5", "1f6f0", "1f680", "1f4bb", "1f4f1", "1f3ed", "1f6a2", "1f6eb",
           "1f682", "1f69b", "1f331", "1f33e", "1f327", "1f321", "1f319", "1f30d", "1f30f", "1f4b0", "1f48e", "1f9d1-200d-1f4bb",
           "1f3ad", "1f941", "1f3ee", "1f549", "2638", "262a", "1f4b9", "1f4b5", "1f4c8", "1f4c9", "1f525", "1f30a",
           "1f3d4", "1f5fb", "1f5fc", "1f3db", "1f54c", "1f54b", "1f6d5", "1f3dd", "1f3d6", "1f30b", "1f30c", "1f4a7",
           "1f343", "1f33f", "1f955", "1f35b", "1f372", "1f35c", "1f35b", "1f964", "2615", "1f375", "1f3cf", "1f3be",
           "1f3f9", "1f6e1", "1f3f0", "1f5fd", "1f5fb", "1f3ef", "1f3df", "1f309", "1f304", "1f305", "1f306", "1f307",
           "1f3d9", "1f5fa", "1f9f3", "1f9f1", "1f3d7", "1f6e3", "1f6e4", "1f6e2", "26fd", "1f6a7", "1f6a6", "1f6a5"]
UA = {"User-Agent": "Mozilla/5.0"}


def fetch(url, path):
    if path.exists() and path.stat().st_size > 100:
        return path.read_bytes()
    last = None
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=8) as r:
                data = r.read()
            path.write_bytes(data)
            return data
        except Exception as e:  # noqa
            last = e
            time.sleep(0.3)
    raise last


def main():
    ok_t, fail_t, ok_w, fail_w = [], [], [], []

    def do_tab(nm):
        try:
            p = SVG / f"tab_{nm}.svg"
            data = fetch(f"https://raw.githubusercontent.com/tabler/tabler-icons/main/icons/outline/{nm}.svg", p)
            s = data.decode("utf-8").replace('stroke="currentColor"', 'stroke="#FFFFFF"')
            if 'stroke="#FFFFFF"' not in s:
                s = s.replace("<svg", '<svg stroke="#FFFFFF"', 1)
            cairosvg.svg2png(bytestring=s.encode(), write_to=str(PNG / f"tab_{nm}.png"), output_width=512, output_height=512)
            return nm, None
        except Exception as e:  # noqa
            return nm, str(e)[:60]

    def do_tw(code):
        try:
            p = SVG / f"tw_{code}.svg"
            data = fetch(f"https://raw.githubusercontent.com/twitter/twemoji/v14.0.2/assets/svg/{code}.svg", p)
            cairosvg.svg2png(bytestring=data, write_to=str(PNG / f"tw_{code}.png"), output_width=512, output_height=512)
            return code, None
        except Exception as e:  # noqa
            return code, str(e)[:60]

    with cf.ThreadPoolExecutor(max_workers=16) as ex:
        for nm, err in ex.map(do_tab, TABLER):
            (fail_t if err else ok_t).append((nm, err) if err else nm)
        for code, err in ex.map(do_tw, TWEMOJI):
            (fail_w if err else ok_w).append((code, err) if err else code)
    print(f"tabler ok {len(ok_t)} fail {fail_t}")
    print(f"twemoji ok {len(ok_w)} fail {fail_w}")

    # custom hand-built icons (white, 512)
    custom = {
        "custom_goldbar": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">
<path d="M62 128 L78 104 H150 L166 128 Z"/><path d="M34 162 L50 138 H122 L138 162 Z"/><path d="M90 162 L106 138 H178 L194 162 Z"/><path d="M100 72 C100 56 118 52 124 64"/></svg>''',
        "custom_crystal": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">
<path d="M108 20 L150 58 L134 168 L78 176 L46 118 L64 52 Z"/><path d="M64 52 L108 20 L102 86 L46 118"/><path d="M102 86 L150 58 M102 86 L134 168 M102 86 L78 176"/><path d="M168 34 l8 -12 M176 46 l14 -4 M24 64 l-12 -6"/></svg>''',
        "custom_iron": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">
<path d="M48 44 H152 M48 156 H152"/><path d="M100 44 V156"/><path d="M48 44 V72 M152 44 V72 M48 156 V128 M152 156 V128"/><path d="M48 72 H152 M48 128 H152"/></svg>''',
        "custom_copper": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">
<path d="M40 150 V92 a60 60 0 0 1 120 0 V150"/><path d="M66 150 V96 a34 34 0 0 1 68 0 V150"/><path d="M92 150 V102 a8 8 0 0 1 16 0 V150"/><path d="M28 162 H162"/></svg>''',
        "custom_rug": '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" fill="none" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" stroke-linejoin="round">
<rect x="34" y="50" width="132" height="100" rx="6"/><path d="M58 74 H142 V126 H58 Z"/><path d="M100 78 L124 100 L100 122 L76 100 Z"/><path d="M26 62 V138 M174 62 V138"/></svg>''',
    }
    for nm, s in custom.items():
        (SVG / f"{nm}.svg").write_text(s)
        cairosvg.svg2png(bytestring=s.encode(), write_to=str(PNG / f"{nm}.png"), output_width=512, output_height=512)
    print("custom ok", list(custom))


if __name__ == "__main__":
    main()
