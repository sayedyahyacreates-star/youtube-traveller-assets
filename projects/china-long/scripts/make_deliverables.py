#!/usr/bin/env python3
"""Build sidecar deliverables for the China landscape long-form film:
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
DURATION = 621.9
VOICE_END = 611.0
N_CUES = 594
OUT_START = 612.85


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
HEADER = """# China — long-form landscape map film · delivery pack

**File:** `out/china-long.mp4` — 1920×1080 (16:9), 30 fps, 621.9 s (10:22, 18,657 frames), H.264 High / yuv420p (tv range, bt709), AAC 48 kHz stereo 320 kb/s, faststart.
**Audio:** −14.1 LUFS integrated, true peak −1.2 dBFS, LRA 4.7 LU; narration normalised to −16 LUFS; original 100 BPM score ducked under speech and lifted for the CTA / galaxy outro; 594 synced SFX cues (pop, boom, tick, riser, swish, whoosh, stamp, chime, telemetry, chirp, thruster).
**Captions:** burned in (single-line, word-synced, active word in gold, script text authoritative) + `out/captions.srt` sidecar.
**Attribution:** every graphic, image, font, icon, flag and sound is listed in `out/SOURCES.md`.

---

## Title

**Why China Lives in Two Different Centuries at Once (Geography & Future Explained)**

Alternates: *Inside China: The Map That Explains 1.4 Billion People* · *China Explained: Ultra-Modern Cities, Extreme Geography & The Afghanistan Route*

## Description (ready to paste)

China is a land of staggering scale and contrast: home to over 1.4 billion people, the world’s largest high-speed rail network, and a civilization spanning more than 4,000 years—all shaped by some of the harshest geography on the planet. In this deep-dive geography explainer, we break down China’s climate extremes, natural resources and rare earth mines, cultural roots, religious demographics, daily quality of life (both what people love and what they struggle with), and how its location on the map predicts its future—including a look at what would happen if a direct trade route opened between India and Afghanistan near the Wakhan Corridor.

Everything is presented neutrally, objectively, and backed by data.

First, the numbers on the ground. China covers roughly 9.6 million km² — the third or fourth largest country on Earth, nearly matching the whole of Europe or the United States — yet more than 90% of its 1.4 billion people live on the eastern side of one imaginary diagonal: the Heihe–Tengchong Line. The west is a fortress of extremes: the Tibetan Plateau, the Himalayas, the Gobi and Taklamakan deserts. The east is watered by two great rivers, the Yellow River and the Yangtze, whose fertile plains fed empires for millennia. The climate swings from Mohe in the far northeast, where winters plunge past −40 °C, to Xinjiang basins and eastern cities that climb past 40 °C in summer, down to the tropical monsoon island of Hainan.

Under the soil, China is the world’s top producer of coal, rare earth elements, tungsten, graphite and gold, and a major supplier of iron ore, lithium and refined copper — the rare earths alone go into phone speakers, EV motors and wind turbines. That resource base and its labour force made it the “world’s factory”: ancient inventions like paper, printing, gunpowder and the compass, and today a global leader in electric vehicles, solar panels, e-commerce and mega-infrastructure. Culturally, the film looks at 56 officially recognised ethnic groups, a Han majority of over 90%, and the country’s beliefs — surveys cited in the narration put a little over half of the population as unaffiliated or non-religious, around 22% in traditional folk religions, roughly 18% Buddhist, about 5% Christian and nearly 2% Muslim — before explaining, in neutral terms, how China governs as a single-party socialist republic, how religion is formally regulated, and how its domestic digital ecosystem (WeChat, Alipay, Douyin, Bilibili) differs from the global internet.

Then the part everyone argues about: daily life. China’s Human Development Index has reached 0.813 — the first country to climb from low to very high development within a few decades — while nominal GDP per capita of around $14,874 ranks roughly 75th globally: ahead of many developing nations, still behind Western economies, Japan, South Korea and Singapore. People love the safety, the 20-minute deliveries, the high-speed trains, the clean public transit and the food — Sichuan hotpot, Cantonese dim sum, hand-pulled Lanzhou noodles. They struggle with hyper-competition, the Gaokao, long working hours, housing prices, a slowing job market, a rapidly ageing population and a rural–urban gap.

Finally, we zoom out to the map. China’s eastern coast sits behind narrow sea chokepoints like the Strait of Malacca, which is why it has spent over a decade building overland rail, road and energy corridors across Central Asia, Pakistan and Europe. And in its far western corner lies the Wakhan Corridor — a narrow mountain finger of Afghanistan that touches Xinjiang for roughly 90 kilometres. What if a direct, modern trade route opened all the way from India through Afghanistan? India would gain a land bridge and Central Asian energy markets; Afghanistan would turn from a landlocked mountain nation into a transit crossroads; China would turn a quiet, high-altitude border into a commercial junction. Paved highways across four-thousand-metre passes in the Pamirs and Hindu Kush are an engineering nightmare — which is exactly why every major Asian economy watches those corridors so closely.

So here is the question to leave you with: when you think about where you would want to live, what matters more — ultra-modern infrastructure, safety and everyday convenience, or an open global digital and media environment? Tell us in the comments.

*Figures are those stated in the narration. Population curves, routes, market bars, comparison cards, gauges, survey bars and the India–Afghanistan–China route are illustrative / approximate and labelled on screen where relevant; the hypothetical route is drawn as an explicitly hypothetical, illustrative dashed line, not an existing road or border. Map borders follow the Natural Earth reference layer and are shown for orientation only.*

## Chapters
0:00 Two Different Centuries
0:58 The Contradiction
1:32 Scale & Climate
2:31 What Lies Beneath
3:23 People & Beliefs
4:16 Governance & Digital
4:49 Pause: The Question
5:09 Quality of Life
6:32 What People Struggle With
7:18 Who Wants to Live Here?
7:48 The Map & the Route
8:40 The Hypothetical Route
9:45 The Final Question
10:01 Your Thoughts (comments)

## Hashtags
#China #Geography #Geopolitics #AnimatedMap #WorldGeography #WakhanCorridor #Asia #History #GlobalTrade #YouTubeTraveller

## Keywords (YouTube tags)
China geography explained, living in China 2026, China quality of life, China HDI 2026, China population density, Heihe Tengchong line, China natural resources, rare earth mines China, China vs India geography, Wakhan Corridor trade route, India Afghanistan China route, how big is China, China climate extremes, geopolitical map animation, world geography documentary, China explained, China documentary, China from space, satellite map, China high-speed rail, WeChat, Alipay, Douyin, Bilibili, Gaokao, Strait of Malacca, Pamirs, Hindu Kush, Kashgar, Xinjiang, Central Asia, China GDP per capita, China 2026

---

## Credits & licences (summary — full list with sources in `out/SOURCES.md`)

- **Narration:** supplied voiceover (`audio/vo_raw.wav`, 611.0 s), used as delivered. Captions and on-screen text follow the supplied script (`script.txt`); the optional `<chuckle>` stage tag is not shown.
- **Music:** original score synthesized for this film (`scripts/music.py` → `music/music.wav`, 100 BPM, D minor with pentatonic colour, 260 bars / 624.0 s), no third-party samples.
- **Sound effects:** Edit Labs AI SFX kit (`pop`, `sub_boom`, `whoosh`, `swish`, `tique`, `papel`, `baque`, `glitch`) plus synthesized accents (riser, chime, stamp, telemetry beeps, chirp, thruster rumble), cued automatically from scene events (`scripts/cues.py`, 594 cues).
- **Satellite imagery:** Esri World Imagery tiles (© Esri, Maxar, Earthstar Geographics and the GIS User Community) — z-level 4–10 mosaics colour-graded in code; attribution on screen (“SATELLITE MAP · ESRI”).
- **Borders / coastlines:** Natural Earth 1:50m countries and states/provinces (public domain).
- **Globe & space:** NASA Blue Marble, NASA cloud layer and NASA Earth-at-night lights (public domain); procedural starfield and Moon disc (illustrated, not photographs); the closing Milky Way is the real Hubble image of the Pinwheel Galaxy M101 (NASA/ESA, STScI-PRC2006-10d, public domain via WikiSky / Wikimedia Commons), cropped, graded and padded into a 5760×3240 plate (`scripts/make_milky_plate.py`).
- **Icons:** Tabler Icons (MIT), Twemoji v14.0.2 (CC-BY 4.0, © Twitter/X), plus custom SVG icons drawn for this series.
- **Flags:** Twemoji flag emojis for China, Afghanistan, Japan, South Korea, Vietnam and Singapore; India drawn procedurally in `scripts/core.py` (simplified for screen; not official emblems).
- **Typefaces:** Archivo Black, IBM Plex Mono and Inter (all SIL Open Font License 1.1).
- **Editorial note:** factual and non-graphic; no AI-generated or real faces, no depictions of political figures. Governance, religion regulation and internet restrictions are described only at the level the narration states. All figures come from the narration or are clearly labelled illustrative; graphs, bars, gauges and the hypothetical route are schematic.
"""


def build_description(cues):
    n = len(cues)
    txt = HEADER.replace("+ `out/captions.srt` sidecar.",
                         f"+ `out/captions.srt` sidecar ({n} cues).")
    (OUT / "description.md").write_text(txt, encoding="utf-8")
    print(f"description.md written ({len(txt)} chars), srt cues {n}")


SOURCES = """# China — sources, attribution & licences

Every asset that appears on screen or in the soundtrack of `out/china-long.mp4`, with its origin and licence.
Nothing in the film comes from an unlisted source. Project path: `china-long/`.

## 1. Narration & script
| Asset | Used for | Source | Licence / note |
|---|---|---|---|
| `audio/vo_raw.wav` (611.0 s) | The whole voiceover | Supplied by the channel owner | Used as delivered; the optional `<chuckle>` stage tag is not captioned or shown |
| `script.txt` | Authoritative text for captions and on-screen wording | Supplied by the channel owner | On-screen text follows the narration; any figure shown on screen is spoken in the script or labelled illustrative |

## 2. Music & sound design
| Asset | Used for | Source | Licence / note |
|---|---|---|---|
| `music/music.wav` | Full-length underscore, 100 BPM, D minor (pentatonic colour), 260 bars / 624.0 s | Original score synthesized by `scripts/music.py` (NumPy) | Created for this film; contains no samples or third-party recordings |
| `audio/sfx_stem.wav` — kit sounds (`pop`, `sub_boom`, `whoosh`, `swish`, `tique`, `papel`, `baque`, `glitch`) | 594 synced cues: pops on every anchored pop-up, ticks on kickers, booms on headlines, whooshes/swishes on cuts and retractions | Edit Labs AI SFX kit (`.opencode/skills/motion-arquivo/motor/kit/sfx`) | Part of the Edit Labs AI production kit |
| `audio/sfx_stem.wav` — synthesized accents (`riser`, `chime`, `stamp`, `telemetry`, `chirp`, `thruster`) | Route/arc risers, brand-line chime, stamp hits, satellite telemetry beeps, orbital chirp, thruster rumble | Synthesized in `scripts/audio_mix.py` (NumPy oscillators + filtered noise) | Created for this film |
| Cue sheet | Timing of every effect | `scripts/cues.py` generated by `scripts/make_cues.py` from the scene event registry (`lkit.ev`) | Project file |

## 3. Imagery on the map
| Asset | Used for | Source | Licence / attribution |
|---|---|---|---|
| Esri World Imagery tiles → 13 mosaics used on screen: `assets/geo/esri_{chn5,chn7,east8,malacca8,shanghai10,beijing10,pearl10,hainan9,mohe9,taklamakan9,bayanobo10,asia4,wakhan10}.jpg` (5 further project mosaics `asia5, eurasia6, west8, chengdu10, lanzhou10` were built as alternates and are not in the final cut) | Every map frame in the film (z = 4–10) | Esri ArcGIS REST `World_Imagery/MapServer`, downloaded with `scripts/fetch_tiles.py` | © Esri, Maxar, Earthstar Geographics, and the GIS User Community. On-screen attribution “SATELLITE MAP · ESRI” |
| Natural Earth `ne_50m_countries.geojson`, `ne_50m_admin_1_states_provinces.geojson` | Borders, coastlines, country fills, China outline / hatch, neighbour highlights | naturalearthdata.com | Public domain |
| `assets/space/world_blue_marble_4k.jpg` | Earth texture on the 3D globe (intro, CTA and outro) | NASA Visible Earth — Blue Marble | Public domain (NASA) |
| `assets/space/fair_clouds_4k.png` | Cloud layer on the globe and drifting cloud veil on map shots | NASA Visible Earth — Blue Marble cloud composite | Public domain (NASA) |
| `assets/space/earth_lights_2048.png` | Night-lights layer (intro globe) | NASA Earth Observatory — Earth at Night | Public domain (NASA) |
| `assets/space/m101_3840.jpg` → `assets/space/milkyway.jpg` (5760×3240 plate) | Closing galaxy after the CTA (from ~613 s) | Hubble Space Telescope image of the Pinwheel Galaxy (M101): NASA, ESA, K. D. Kuntz (JHU), F. Bresolin (UH), J. Trauger (JPL), J. Mold (NOAO), Y.-H. Chu (UIUC), STScI-PRC2006-10d; via WikiSky / Wikimedia Commons | Public domain (NASA/ESA/STScI); cropped to 16:9, graded and padded by `scripts/make_milky_plate.py` |
| Moon disc, starfield, Earth-point dot and lens bloom | Space backdrops and satellite fly-bys | Procedural illustration in `scripts/shotkit.py` / `scripts/space.py` | Original artwork created for this film (not a photograph) |
| Cloud veils over maps | “Live satellite” atmosphere on map shots | Derived from the NASA cloud composite above | Public domain (NASA) |

## 4. Icons, badges & flags
| Asset | Used for | Source | Licence / attribution |
|---|---|---|---|
| `assets/icons/tab_*.png` (172 files, rendered from Tabler SVG 512 px) | All pictograms in chips, badges, checklist rows, poll cards, tiles | Tabler Icons — github.com/tabler/tabler-icons | MIT License |
| `assets/icons/tw_*.png` (167 files: flag emojis of partner countries + pictographic emoji such as mountain, wave, bank, factory, rocket) | Flags and pictograms on chips, tiles, checklists, pops | Twemoji v14.0.2 — github.com/twitter/twemoji | Graphics CC-BY 4.0 (© Twitter/X) |
| `assets/icons/custom_*.png` (10 files: copper, iron, gold bar, crystal, rug, aluminium, drone, trap, missile, phone; only `custom_copper`, `custom_iron`, `custom_goldbar` are used in this cut) | Mineral / product pictograms | Hand-drawn SVG in `assets/icons_svg/` → `scripts/prep_icons.py` | Original artwork created for this series |
| Twemoji flags: China, Afghanistan, Japan, South Korea, Vietnam, Singapore | Flag pops, flags rows, route endpoints | Twemoji flag emojis (as above) | CC-BY 4.0 |
| India flag | Flag pop on the hypothetical route | Drawn procedurally in `scripts/core.py` (`draw_flag`) | Original simplified artwork (not an official emblem) |

## 5. Typography
| Font | Face name in code | Source | Licence |
|---|---|---|---|
| Archivo Black | `cond` | Omnibus-Type — Google Fonts | SIL Open Font License 1.1 |
| IBM Plex Mono Medium | `mono` | IBM — Google Fonts | SIL Open Font License 1.1 |
| Inter (variable) | `inter` | Rasmus Andersson — Google Fonts | SIL Open Font License 1.1 |

## 6. Editorial illustrations (original, no external data)
All charts, curves, bars, counters, checklists, poll cards, schematic route lines and comparison cards are drawn in code
(`scripts/lkit.py`, `scripts/shotkit.py`, `scripts/shots_*.py`) from the figures in the narration:
- the Heihe–Tengchong diagonal, settlement/population bars and climate cards are schematic diagrams labelled on screen;
- the belief distribution bar, HDI gauge (0.813), GDP-per-capita comparison and market bars show only the figures stated in the narration and are marked as survey estimates / illustrative where relevant;
- the governance, religion-regulation and internet sections are neutral register-style cards with no faces or commentary, matching the level of the narration;
- the India → Afghanistan → Wakhan → western China route is drawn as an explicitly **hypothetical, illustrative** dashed line, labelled “HYPOTHETICAL ROUTE · ILLUSTRATIVE” on screen; it is not an existing road, railway or border;
- the ~90 km Wakhan–Xinjiang border figure, 9.6 million km², 1.4 billion, >90% east of the line, −40 °C / +40 °C / +2 °C, HDI 0.813, $14,874 (~75th), 56 ethnic groups, >90% Han, 22% / 18% / 5% / 2% / >50%, 20 minutes, 4,000 m, $20.85 trillion / 4.8 billion t (intro) are stated in the narration.

## 7. Software & tools (build only, not shipped)
Python 3, NumPy, OpenCV, Pillow, FFmpeg/libx264 (video encode, loudness measurement `ebur128`, limiter `alimiter`),
faster-whisper word alignment (`time/words_aligned.json` → `time/phrases.json`) for caption timing only.

## 8. Content notes
- Sensitive content is factual, neutral and non-graphic. No AI-generated or real human faces, no depictions of political
  or religious figures. Governance, religion regulation and internet restrictions are presented only at the level the
  narration states.
- Disputed boundaries: the map uses Natural Earth's reference layer for orientation only; the narration's description of
  the Wakhan Corridor and Xinjiang is presented as stated in the script.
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
    mp4 = OUT / "china-long.mp4"
    use_mp4 = len(fr_files) < 100 and mp4.exists()
    if len(fr_files) < 100 and not use_mp4:
        print("qa_final: frames missing, skipped")
        return
    ts = [round(1.2 + i * (608.0 - 1.2) / 56, 1) for i in range(57)] + [613.2, 614.0, 615.5, 617.0, 618.5, 619.6,
                                                                        620.6, 621.3]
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
