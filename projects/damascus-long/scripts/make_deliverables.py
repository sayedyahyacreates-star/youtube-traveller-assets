#!/usr/bin/env python3
"""Sidecars for damascus-long: captions.srt, description.md, SOURCES.md (uses render.py beat timing)."""
from __future__ import annotations
import json, os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path.insert(0, str(HERE))

def srt_time(s):
    h = int(s//3600); m = int(s%3600//60); sec = s%60
    return f"{h:02d}:{m:02d}:{sec:06.3f}".replace(".", ",")
def write_srt(script_file, vo_file, outp, env_extra=None):
    env = dict(os.environ); env.update(SCRIPT_FILE=script_file, VO_FILE=vo_file)
    if env_extra: env.update(env_extra)
    os.environ.update(env)
    import importlib, render as R
    importlib.reload(R)
    R.BEATS = None; R.WORDS = None
    R.init()
    words = R.WORDS
    cues, i = [], 0
    while i < len(words):
        chunk = words[i:i+8]
        cues.append((chunk[0][0], chunk[-1][1], " ".join(w for _,_,w in chunk)))
        i += 8
    lines = []
    for n,(a,b,t) in enumerate(cues, 1):
        lines += [str(n), f"{srt_time(a)} --> {srt_time(b)}", t, ""]
    outp.write_text("\n".join(lines), encoding="utf-8")
    ch = [(b["t0"], b["era"].title()) for b in R.BEATS]
    return ch, R.DUR

def main():
    out = ROOT/"out"; out.mkdir(exist_ok=True)
    ch, dur = write_srt("script.txt", "audio/vo.wav", out/"captions.srt")
    chapters = "\n".join(f"{int(t//60):02d}:{int(t%60):02d} {name}" for t,name in ch)
    (out/"description.md").write_text(f"""# Damascus — 3D Timelapse (9000 BC → 2027) · YouTube Traveller

**Title options**
- Damascus: 11,000 Years in One City (3D Timelapse to 2027)
- The Oldest Capital on Earth — Damascus, 9000 BC to 2027
- How One Desert Spring Became a Capital of 2.7 Million

From a Neolithic spring-side village to a capital of about 2.7 million people: Damascus grows era by era over real satellite imagery — Aramaean kingdom, Alexander, Rome, the Umayyad Caliphate, Saladin, Tamerlane, the Ottomans, the Hijaz Railway, independence, civil war, and a labelled 2027 projection. Full narration throughout.

Duration: {dur:.0f} s · 1920×1080, 30 fps · vertical short cutdown: damascus-short.mp4

## Chapters
{chapters}

## Credits & sources
Satellite imagery: Esri World Imagery. Earth texture: NASA Blue Marble 2002 (public domain). Clouds: fair-weather cloud plate via Wikimedia Commons. Population figures are approximate historical estimates, shown for scale; the 2027 footprint is a projection. Narration voice: synthetic neural voice (Microsoft Edge TTS, en-US-ChristopherNeural), script in script.txt. Music: original synthesized score (scripts/music.py, series generator). No footage, artwork or text was taken from any existing video; the reference that inspired the format is credited in README.md.

#damascus #history #timelapse #syria #3dtimelapse
""", encoding="utf-8")
    (out/"SOURCES.md").write_text("""# Sources — damascus-long

| Asset | Source | Licence |
|---|---|---|
| Satellite mosaics (assets/geo/esri_damascus*.jpg) | Esri World Imagery tiles, fetched by scripts/fetch_tiles.py | © Esri, Maxar, Earthstar Geographics (tile terms) |
| Earth texture (assets/space/world_blue_marble_hi.png) | NASA Blue Marble 2002 via Wikimedia Commons 3840px lossless PNG (asset library) | Public domain (NASA) |
| Cloud plate (assets/space/fair_clouds_4k.png) | Asset library (Wikimedia Commons fair-weather clouds) | See library NOTICE.md |
| Fonts (assets/fonts/*) | Asset library (Inter, Archivo Black, Barlow Condensed, IBM Plex Mono) | SIL OFL |
| Narration | script.txt / script_short.txt, synthesized with Microsoft Edge TTS (en-US-ChristopherNeural) | Synthetic voice; script original |
| Music | scripts/music.py (series score generator, synthesized in numpy) | Original to this repo |
| Reference format study | _reference_tehran/ (local study only, not published): "TEHRAN - 3D Timelapse" by Latos Charts (2026) — format inspiration only; no frames, text, art or audio reused | — |

Historical population numbers on screen are round estimates used for scale, not census claims.
""", encoding="utf-8")
    print("deliverables written; duration", round(dur,1))
if __name__ == "__main__":
    main()
