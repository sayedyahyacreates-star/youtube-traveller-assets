#!/usr/bin/env python3
"""Build sidecar deliverables for the Uzbekistan landscape long-form film:
out/captions.srt, out/description.md, out/SOURCES.md and time/qa_final.jpg."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from captions import phrases, phrase_times  # noqa

PHRASES = phrases()

OUT = ROOT / "out"
OUT.mkdir(exist_ok=True)
DURATION = 661.0
VOICE_END = 650.59
OUT_START = 652.00


def srt_time(t):
    t = max(0.0, t)
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap(text, width=56):
    out, cur = [], ""
    for w in text.split(" "):
        if cur and len(cur) + 1 + len(w) > width:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        out.append(cur)
    return out


def build_srt():
    times = [phrase_times(p) for p in PHRASES]
    cues = []
    n = len(PHRASES)
    for i, p in enumerate(PHRASES):
        t0, t1 = times[i]
        nxt = times[i + 1][0] if i + 1 < n else VOICE_END
        start = max(0.0, t0 - 0.05)
        end = min(t1 + 0.32, nxt - 0.07) if i + 1 < n else min(t1 + 0.55, VOICE_END)
        if end <= start + 0.2:
            end = start + 0.35
        text = " ".join(tok for tok, _, _ in p)
        text = text.replace(" .", ".").replace(" ,", ",").replace(" ’", "’").replace(" —", " —")
        cue = " ".join(wrap(text))
        cues.append((start, end, cue))
    lines = []
    for i, (a, b, txt) in enumerate(cues, 1):
        lines += [str(i), f"{srt_time(a)} --> {srt_time(b)}", txt, ""]
    (OUT / "captions.srt").write_text("\n".join(lines), encoding="utf-8")
    print(f"captions.srt: {len(cues)} cues, last cue ends {cues[-1][1]:.2f}s")
    return cues


# ------------------------------------------------------------------ description
HEADER = """# Uzbekistan — long-form landscape map film · delivery pack

**File:** `out/uzbekistan-long.mp4` — 1920×1080 (16:9), 30 fps, 661.0 s (11:01, 19,830 frames), H.264 High / yuv420p (tv range, bt709), AAC 48 kHz stereo 320 kb/s, faststart.
**Audio:** target −14.0 LUFS integrated, true peak ≤ −1.2 dBFS; narration normalised to −16 LUFS; original 100 BPM score ducked under speech and lifted for the CTA / galaxy outro; 438 synced SFX cues (pop, boom, tick, riser, swish, whoosh, chime, telemetry, chirp, thruster).
**Captions:** burned in (single-line, word-synced, active word in gold, script text authoritative) + `out/captions.srt` sidecar.
**Attribution:** every graphic, image, font, icon, flag and sound is listed in `out/SOURCES.md`.

---

## Title

**Uzbekistan: The Silk Road's Hidden Heart — Scale, Extremes, Wealth & the Balancing Act (Geography & Future Explained)**

Alternates: *Uzbekistan Explained: Doubly Landlocked, Desert, Aral Sea & Three Balances* · *The Map That Explains a Trapped Nation*

## Description (ready to paste)

Uzbekistan is a country sitting on one of the largest gold reserves on Earth, holding vast stores of uranium and natural gas, and standing at the exact geographic crossroads of ancient civilizations—yet surrounded entirely by nations that have no direct access to the open ocean. In this deep-dive geography film, we look at the numbers on the ground: a nation of nearly 39 million people stretched across roughly 448,978 square kilometers (about the size of California), double-landlocked behind two international borders, with strict boundaries on everyday life.

Under the surface, Uzbekistan is astonishingly wealthy: it holds some of the world's largest gold deposits—home to the famous Muruntau open-pit gold mine—alongside massive reserves of uranium, copper, silver, and natural gas (around 1.84 trillion cubic meters proven), and its "white gold" cotton was grown by diverting the Amu Darya and Syr Darya rivers through massive Soviet-era irrigation projects.

Its land is mostly dry: roughly 80 percent is desert and semi-desert (the Kyzylkum Desert), while the eastern edges rise into the Tien Shan and Gissaro-Alai mountains above 4,600 m; only under 10 percent is intensively cultivated farmland, and almost all of the population crowds into green river valleys and oases, especially the Fergana Valley.

Because it is trapped deep inside the Eurasian landmass far from any ocean, the climate swings violently: summer heat regularly climbs past 40 °C (104 °F) with highs near 47–48 °C, while winter freezing Arctic air plunges temperatures to −23 °C (−9 °F), with biting winds and occasional snow even in historic desert cities like Bukhara.

Its cities are ancient—Samarkand and Bukhara are more than 2,500 years old, centers of Persian, Turkic, and Islamic scholarship (figures like Avicenna shaped modern medicine; Al-Khwarizmi laid the foundations of algebra)—while the modern Republic became independent in 1991 following the breakup of the Soviet Union. About 89 percent of the population are ethnic Uzbeks speaking a Turkic language closely related to Uyghur, Turkish, Kazakh and Kyrgyz; Tajiks share immense cultural overlap; Russian is widely spoken. The legal system enforces clear boundaries on religion and public expression: a constitutional republic with a strong presidential system and a two-chamber parliament, no official religion, a secular public school system, registration for religious groups, banned religious political parties, and restricted face-covering garments, independent media and online expression.

On the ground, quality of life presents sharp contrasts: in major cities like Tashkent you see gleaming metro stations, new skyscrapers, modern cafes, high literacy rates, near-universal electricity and clean water access, and remarkably low street crime. At the same time, incomes remain modest compared to Western Europe or East Asia (around $3,000 gross national income per capita, though purchasing power stretches much further locally), yet Uzbekistan offers much stronger infrastructure, stability, and safety than lower-income neighbors. And where it lags: average wages, healthcare specialization, and global passports.

What do people love? Unmatched hospitality, deeply knit multi-generational families, low everyday living costs for locals, world-famous cuisine, breathtaking Silk Road architecture, and a strong sense of physical safety. What do people struggle with? Scorching summer heat, winter energy shortages, severe seasonal air pollution in Tashkent, heavy traffic, limited high-paying jobs for a very young population, and the lingering health and dust impacts of the Aral Sea disaster. Because wages are lower locally, millions of young Uzbeks have historically worked abroad—especially in Russia, South Korea, and increasingly Europe—sending billions in remittances back home.

Finally, the map tells the story: doubly landlocked, it turned from an obstacle into a strategic bridge between China, Europe, the Middle East, and South Asia, investing in rail corridors, logistics hubs, and trade routes that bypass traditional chokepoints, while a remarkably young population (nearly a third under 15) could make it Central Asia's primary manufacturing, tech, and transit hub if it balances three things: managing scarce water supply as temperatures rise, turning natural resources into high-value industries, and keeping its young workforce educated and connected.

So here is the question to leave you with: when you think about where you would want to live, what matters more to you—ultra-modern infrastructure, safety, and everyday convenience, or an open global digital and media environment? Tell us in the comments.

*Figures are those stated in the narration. Population curves, routes, comparison cards, gauges, bars and the corridor arcs are illustrative / approximate and labelled on screen where relevant; the dashed east–west corridors are illustrative, not actual routes.*

## Chapters
0:00 DOUBLY LANDLOCKED
0:20 Silk Road & Today
0:42 LOOK AT THE MAP
1:09 CLIMATE EXTREMES
3:00 HOW OLD IS UZBEKISTAN?
3:29 PEOPLE & LANGUAGE
4:14 BENEATH THE DESERT
4:47 COTTON & THE ARAL SEA
5:26 THE CENTRAL QUESTION
5:51 HOW THE COUNTRY OPERATES
6:16 QUALITY OF LIFE
7:09 BELIEFS & EXPRESSION
7:56 WHAT PEOPLE LOVE
8:13 WHAT PEOPLE STRUGGLE WITH
8:47 WHO WANTS TO LIVE HERE?
9:01 WHO LEAVES OR AVOIDS IT?
9:17 THE MAP & THE BRIDGE
9:48 THE YOUNG WORKFORCE
10:01 THREE BALANCES
10:19 THE FINAL QUESTION
10:37 (CTA)

## Hashtags
#Uzbekistan #SilkRoad #Geography #Geopolitics #AnimatedMap #WorldGeography #CentralAsia #AralSea #CentralAsia #YouTubeTraveller

## Keywords (YouTube tags)
Uzbekistan geography explained, Uzbekistan Silk Road, Uzbekistan double landlocked, Uzbekistan Aral Sea, Uzbekistan Kyzylkum desert, Uzbekistan Tien Shan, Uzbekistan Muruntau gold mine, Uzbekistan natural gas 1.84 trillion cubic meters, Uzbekistan cotton, Uzbekistan beliefs and secular state, Uzbekistan quality of life, Uzbekistan migration remittances, Uzbekistan strategic bridge, Uzbekistan vs comparison, how big is Uzbekistan, Uzbekistan documentary, satellite map, Uzbekistan from space, Uzbekistan central Asia, Uzbekistan climate extremes, Uzbekistan language 89 percent Uzbeks

---

## Credits & licences (summary — full list with sources in `out/SOURCES.md`)

- **Narration:** supplied voiceover (`audio/vo_raw.wav`, 650.6 s), used as delivered. Captions and on-screen text follow the supplied script (`script.txt`).
- **Music:** original score synthesized for this film (`scripts/music.py` → `music/music.wav`, 100 BPM, D minor with pentatonic colour, 276 bars / 662.4 s), no third-party samples.
- **Sound effects:** Edit Labs AI SFX kit plus synthesized accents (riser, chime, stamp, telemetry, chirp, thruster); cue sheet in `scripts/cues.py`.
- **Satellite imagery:** Esri World Imagery tiles (© Esri, Maxar, Earthstar Geographics and the GIS User Community) — z-level 4–11 mosaics colour-graded in code; attribution on screen (“SATELLITE MAP · ESRI”).
- **Borders / coastlines:** Natural Earth 1:50m countries and states/provinces (public domain).
- **Globe & space:** NASA Blue Marble, NASA cloud layer and NASA Earth-at-night lights (public domain); procedural starfield and Moon disc (illustrated, not photographs); the closing Milky Way is the real Hubble image of the Pinwheel Galaxy M101 (NASA/ESA, STScI-PRC2006-10d).
- **Icons:** Tabler Icons (MIT), Twemoji v14.0.2 (CC-BY 4.0), plus custom SVG icons drawn for this series.
- **Flags:** Twemoji flag emojis for the partner countries.
- **Typefaces:** Avenir Next Condensed and Avenir Next (Apple system fonts) locally; Barlow Condensed (SIL OFL 1.1) as the open substitute on Linux.
"""


def build_description(cues):
    n = len(cues)
    txt = HEADER.replace("+ `out/captions.srt` sidecar.",
                         f"+ `out/captions.srt` sidecar ({n} cues).")
    (OUT / "description.md").write_text(txt, encoding="utf-8")
    print(f"description.md written ({len(txt)} chars), srt cues {n}")


SOURCES = """# Uzbekistan — sources, attribution & licences

Every asset that appears on screen or in the soundtrack of `out/uzbekistan-long.mp4`, with its origin and licence.
Nothing in the film comes from an unlisted source. Project path: `uzebistan-long/`.

## 1. Narration & script
| Asset | Used for | Source | Licence / note |
|---|---|---|---|
| `audio/vo_raw.wav` (650.6 s) | The whole voiceover | Supplied by the channel owner | Used as delivered; captions and on-screen wording follow the supplied script (`script.txt`) |
| `script.txt` | Authoritative text for captions and on-screen wording | Supplied by the channel owner | On-screen text follows the narration; any figure shown on screen is spoken in the script or labelled illustrative |

## 2. Music & sound design
| Asset | Used for | Source | Licence / note |
|---|---|---|---|
| `music/music.wav` | Full-length underscore, 100 BPM, D minor (pentatonic colour), 276 bars / 662.4 s | Original score synthesized by `scripts/music.py` (NumPy) | Created for this film; contains no samples or third-party recordings |
| `audio/sfx_stem.wav` — kit sounds (`pop`, `sub_boom`, `whoosh`, `swish`, `tiqe`, `papel`, `baque`, `glitch`) | 438 synced cues: pops on every anchored pop-up, ticks on kickers, booms on headlines, whooshes/swishes on cuts and retractions | Edit Labs AI SFX kit (`.opencode/skills/motion-arquivo/motor/kit/sfx`) | Part of the Edit Labs AI production kit |
| `audio/sfx_stem.wav` — synthesized accents (`riser`, `chime`, `stamp`, `telemetry`, `chirp`, `thruster`) | Route/arc risers, brand-line chime, stamp hits, satellite telemetry beeps, orbital chirp, thruster rumble | Synthesized in `scripts/audio_mix.py` (NumPy oscillators + filtered noise) | Created for this film |
| Cue sheet | Timing of every effect | `scripts/cues.py` generated by `scripts/make_cues.py` from the scene event registry (`lkit.ev`) | Project file |

## 3. Imagery on the map
| Asset | Used for | Source | Licence / attribution |
|---|---|---|---|
| Esri World Imagery tiles → 12 project mosaics used on screen: `assets/geo/esri_{uzb5,uzb7,uzb8,tashkent11,samarkand11,bukhara11,fergana9,aral10,kyzylkum8,muruntau12,tianshan8}.jpg` | Every map frame in the film (z = 4–11) | Esri ArcGIS REST `World_Imagery/MapServer`, downloaded with `scripts/fetch_tiles.py` | © Esri, Maxar, Earthstar Geographics, and the GIS User Community. On-screen attribution “SATELLITE MAP · ESRI” |
| Natural Earth `ne_50m_countries.geojson`, `ne_50m_admin_1_states_provinces.geojson` | Borders, coastlines, country fills, Uzbekistan outline / hatch, neighbour highlights | naturalearthdata.com | Public domain |
| `assets/space/world_blue_marble_4k.jpg` | Earth texture on the 3D globe (intro, CTA and outro) | NASA Visible Earth — Blue Marble | Public domain (NASA) |
| `assets/space/fair_clouds_4k.png` | Cloud layer on the globe and drifting cloud veil on map shots | NASA Visible Earth — Blue Marble cloud composite | Public domain (NASA) |
| `assets/space/earth_lights_2048.png` | Night-lights layer (intro globe) | NASA Earth Observatory — Earth at Night | Public domain (NASA) |
| `assets/space/m101_3840.jpg` → `assets/space/milkyway.jpg` (5760×3240 plate) | Closing galaxy after the CTA | Hubble Space Telescope image of the Pinwheel Galaxy (M101): NASA, ESA, STScI-PRC2006-10d; via WikiSky / Wikimedia Commons | Public domain (NASA/ESA/STScI); cropped to 16:9, graded and padded by `scripts/make_milky_plate.py` |
| Moon disc, starfield, Earth-point dot and lens bloom | Space backdrops and satellite fly-bys | Procedural illustration in `scripts/shotkit.py` / `scripts/space.py` | Original artwork created for this film (not a photograph) |
| Cloud veils over maps | "Live satellite" atmosphere on map shots | Derived from the NASA cloud composite above | Public domain (NASA) |

## 4. Icons, badges & flags
| Asset | Used for | Source | Licence / attribution |
|---|---|---|---|
| `assets/icons/tab_*.png` (172 files, rendered from Tabler SVG 512 px) | All pictograms in chips, badges, checklist rows, poll cards, tiles | Tabler Icons — github.com/tabler/tabler-icons | MIT License |
| `assets/icons/tw_*.png` (167 files: flag emojis of partner countries + pictographic emoji such as mountain, wave, bank, factory, rocket) | Flags and pictograms on chips, tiles, checklists, pops | Twemoji v14.0.2 — github.com/twitter/twemoji | Graphics CC-BY 4.0 (© Twitter/X) |
| `assets/icons/custom_*.png` (10 files: copper, iron, gold bar, crystal, rug, aluminium, drone, trap, missile, phone; used: `custom_copper`, `custom_goldbar`) | Mineral / product pictograms | Hand-drawn SVG in `assets/icons_svg/` → `scripts/prep_icons.py` | Original artwork created for this series |
| Twemoji flags: Kazakhstan, Kyrgyzstan, Tajikistan, Turkmenistan, Afghanistan, Russia, South Korea, Europe | Flag pops, flags rows | Twemoji flag emojis | CC-BY 4.0 |
| Uzbekistan flag | State symbol on map | Twemoji flag emoji | CC-BY 4.0 |

## 5. Typography
| Font | Face name in code | Source | Licence |
|---|---|---|---|
| Avenir Next Condensed (Heavy / Heavy Italic / Bold / Demi Bold) | `cond`, `cond_h`, `cond_b`, `cond_demi`, `cond_bi` | Apple macOS system font | Apple system font — rendered into video only |
| Avenir Next (Bold / Demi Bold / Medium) | `av`, `av_demi`, `av_med`, `av_bi` | Apple macOS system font | Apple system font — rendered into video only |
| Barlow Condensed (Black / Black Italic / Bold / Bold Italic / SemiBold) | `cond*` fallback when the Apple fonts are absent (Linux / GitHub runner) | The Barlow Project Authors — Google Fonts (`assets/fonts/BarlowCondensed-*.ttf`, OFL) | SIL Open Font License 1.1 |
| Archivo Black | `archivo` (legacy badge helper) | Omnibus-Type — Google Fonts | SIL Open Font License 1.1 |
| IBM Plex Mono Medium | `mono` | IBM — Google Fonts | SIL Open Font License 1.1 |
| Inter (variable) | `inter`, `av*` fallback | Rasmus Andersson — Google Fonts | SIL Open Font License 1.1 |

## 6. Editorial illustrations (original, no external data)
All charts, curves, bars, counters, checklists, poll cards, schematic route lines and comparison cards are drawn in code
(`scripts/lkit.py`, `scripts/shotkit.py`, `scripts/shots_*.py`) from the figures in the narration:
- the 80% desert / 10% cultivated / 89% ethnic Uzbeks / 90–94% Muslim / 1/3 under 15 figures, the GNI per capita ~$3,000, the gas reserve ~1.84 trillion m³ and the comparison cards show only the figures stated in the narration or are clearly labelled illustrative;
- the dashed east–west corridors (China, Europe, Middle East, South Asia) and the map comparison are illustrative, not actual routes; the route arcs from Tashkent to Moscow/Seoul/Berlin for migration are conceptual;
- the governance, religion-regulation and media sections are neutral register-style cards with no faces or commentary, matching the level of the narration;
- figures such as 448,978 km² ≈ California, slightly larger than Iraq & Morocco, 144 km border with Afghanistan, >4,600 m peaks, −23 °C / 40 °C / 47–48 °C, 2,500+ years, 1991 are stated in the narration.

## 7. Software & tools (build only, not shipped)
Python 3, NumPy, OpenCV, Pillow, FFmpeg/libx264 (video encode, loudness measurement `ebur128`, limiter `alimiter`),
faster-whisper word alignment (`time/words_aligned.json` → `time/phrases.json`) for caption timing only.

## 8. Content notes
- Sensitive content is factual, neutral and non-graphic. No AI-generated or real human faces, no depictions of political or religious figures. Governance, religion regulation and media restrictions are presented only at the level the narration states.
- Disputed boundaries: the map uses Natural Earth reference layer for orientation only; the narration's description of the Aral Sea / Aralkum and the Fergana Valley is presented as stated in the script.
- Third-party marks (Esri, YouTube, etc.) are referenced descriptively; no endorsement is implied.
"""


def build_sources():
    (OUT / "SOURCES.md").write_text(SOURCES, encoding="utf-8")
    print("SOURCES.md written")


def _grab_frame(t, mp4, tmpdir):
    p = Path(tmpdir) / f"qa_{t:07.2f}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(mp4), "-frames:v", "1", "-q:v", "2",
                    str(p)], check=True)
    return cv2.imread(str(p))


def qa_sheet():
    fdir = ROOT / "frames" / "video"
    fr_files = sorted(fdir.glob("f_*.jpg"))
    mp4 = OUT / "uzebistan-long.mp4"
    use_mp4 = len(fr_files) < 100 and mp4.exists()
    if len(fr_files) < 100 and not use_mp4:
        print("qa_final: frames missing, skipped")
        return
    ts = [round(1.2 + i * (610.0 - 1.2) / 56, 1) for i in range(57)] + [652.2, 653.5, 655.0, 656.7, 658.5, 660.0]
    tw, th, cols = 480, 270, 5
    rows = (len(ts) + cols - 1) // cols
    sheet = np.zeros((rows * th, cols * tw, 3), np.uint8)
    tmpdir = ROOT / "time" / "_qa_tmp"
    tmpdir.mkdir(exist_ok=True)
    for i, t in enumerate(ts):
        if use_mp4:
            im = _grab_frame(t, mp4, tmpdir)
        else:
            idx = min(len(fr_files) - 1, int(round(t * 30)))
            im = cv2.imread(str(fr_files[idx]))
        im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
        r, c = divmod(i, cols)
        sheet[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = im
        cv2.putText(sheet, f"{t:.1f}s", (c * tw + 8, r * th + 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    cv2.imwrite(str(ROOT / "time" / "qa_final.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 86])
    for p in tmpdir.glob("qa_*.jpg"):
        p.unlink()
    try:
        tmpdir.rmdir()
    except OSError:
        pass
    print("qa_final.jpg:", sheet.shape)


if __name__ == "__main__":
    cues = build_srt()
    build_description(cues)
    build_sources()
    qa_sheet()
