# China — satellite-map documentary, long-form landscape (16:9, 621.9 s)

Long-form landscape entry in the "satellite-map flyover" series (after `../india-long/`). A full-bleed Esri
satellite tour of China built around the supplied narration (`audio/vo_raw.wav`, 611.0 s) and script
(`script.txt`, 1,453 words), with an opening zoom from space, a closing pull-back from the CTA map into Earth
and the real Hubble Pinwheel Galaxy (M101), and 72 continuous-camera shots (no fades in the body; hard
velocity-matched cuts).

**Final master:** `out/china-long.mp4` — 1920×1080, 30 fps, 18,657 frames, 621.9 s (10:22), H.264 High /
yuv420p (tv range, bt709), AAC 48 kHz stereo 320 kb/s, faststart (1.06 GB). Audio: −14.1 LUFS integrated,
true peak −1.2 dBFS (R128), LRA 4.7 LU. Sidecars: `out/captions.srt` (315 cues, word-synced phrases),
`out/description.md` (titles, description, chapters, hashtags, keywords, credits), `out/SOURCES.md` (full
attribution for every graphic and sound). QA contact sheet: `time/qa_final.jpg` (65 moments across the film).

## Structure (621.9 s)

| section | time | content |
|---|---|---|
| Space intro → Two Different Centuries | 0.00–58.26 | Earth zooms in from space and settles on the tilted map; the largest high-speed rail network on Earth, cashless megacities, a $20.85 trillion economy — yet 4,000+ years of continuous civilisation, rural mountain villages, solar & wind leaders still burning 4.8 billion tons of coal; the question |
| The Contradiction | 58.26–91.52 | Headlines vs the map; 9.6 million km² (near Europe / the USA), 1.4 billion people, >90% east of the Heihe–Tengchong Line |
| Scale & Climate | 91.52–151.28 | Fortress of extremes — Tibetan Plateau, Himalayas, Gobi and Taklamakan; Yellow and Yangtze rivers; Mohe −40 °C winters, +40 °C basins, +2 °C Hainan winter |
| What Lies Beneath | 151.28–202.52 | World's top producer of coal, rare earths, tungsten, graphite and gold; iron ore, lithium, refined copper; labour force, "world's factory", ancient inventions, EV / solar / e-commerce leader |
| People & Beliefs | 202.52–255.98 | Confucian roots; 56 ethnic groups, Han >90%; belief rows and stacked survey bar — >50% unaffiliated, 22% folk, 18% Buddhist, 5% Christian, ~2% Muslim |
| Governance & Digital | 255.98–289.32 | Neutral register cards: single-party socialist republic, formal regulation of religion, restricted global platforms vs the domestic ecosystem (WeChat, Alipay, Douyin, Bilibili) |
| The Question | 289.32–309.04 | Pause — what is daily life really like inside China today? |
| Quality of Life | 309.04–391.76 | HDI 0.813 and its climb from low to very high; GDP per capita $14,874 (~75th); ahead of India / Sub-Saharan Africa, trailing Western economies, Japan, South Korea, Singapore; safety, 11-minute deliveries, high-speed trains, clean transit, food (Sichuan hotpot, Cantonese dim sum, Lanzhou noodles) |
| What People Struggle With | 391.76–438.44 | Intense academic pressure, long working hours, rising housing costs, slowing job market, ageing population, rural–urban gap, migration cycles |
| Who Wants to Live Here? | 438.44–468.14 | Drawn by scale and opportunity; not for everyone — household registration and visa rules, language and cultural friction |
| The Map & the Route | 468.14–519.56 | China beside the major sea lanes; Malacca chokepoint; overland rail, road and energy corridors across Central Asia; the Wakhan Corridor touching Xinjiang (~90 km) |
| The Hypothetical Route | 519.56–584.86 | Explicitly hypothetical dashed route India → Afghanistan → Wakhan → western China; gains for India, Afghanistan and China; Pamirs and Hindu Kush engineering nightmare; why every major Asian economy watches those corridors |
| The Final Question | 584.86–600.62 | Poll cards — ultra-modern / infrastructure / safety / everyday convenience (blue) OR open / global digital / media environment (amber) |
| CTA + galaxy outro | 600.62–621.90 | Comments, "the next video is about your country", subscribe / follow / like / share tiles, organic "Brought to you by YouTube Traveller" brand line (611.12 s); at 612.85 the map lifts off into Earth, Earth shrinks to a point on an outer arm of the real Hubble M101, satellites drift past, ends on the galaxy |

Persistent overlays: HUD dot + "CHINA · <chapter>" (top-left, y = 52), "SATELLITE MAP · ESRI" (top-right, y = 52),
single-line word-synced captions at the bottom centre (Inter 800, 52 px, active word in gold, script text
authoritative, `y_bottom = 1034`, scrim y ≥ 890); content safe area x 60–1860, y 85–880.

## Pipeline

```
scripts/
  core.py         drawing primitives (text, glow strokes, icons, chips, panels; Twemoji flags + procedural India flag)
  geo.py          Web-Mercator mosaics, Cam, cam_at, Natural Earth country rings, orthographic Blue Marble globe
  layers.py       China / neighbour polygons, map_base, highlight / hatch, borders
  scenekit.py     palette, cards, pins, bars, dot grids, grades, snow
  kit.py          icons, chips, flags, flashes, sparks
  captions.py     word-synced landscape captions over time/phrases.json + time/words_aligned.json
  space.py        space_frame, globe_fly, space_intro, render_globe, orbit_sats, outro_map, space_outro (OUT_START 612.85)
  make_milky_plate.py  Hubble M101 (public domain) → assets/space/milkyway.jpg (5760×3240 plate)
  make_galaxy.py  earlier procedural-galaxy backup plate (not used in the final cut)
  gkit.py         globe + map helpers (ck, mcam, globe cam, orbit sats, garc, gflag, glabel, brand_line) + ev() registry
  lkit.py         landscape scene vocabulary (kicker/head/line_in/counter/tag/panel/tile/arc/apop/badge/ripple/checkrow/row_card)
  shotkit.py      map helpers (poly_ll, arrow_ll, hl, pulse_pt, halo_pt, mapshot, moon_disc)
  shots_a.py      S01–S20  (0.00–151.28)   Two Different Centuries → Scale & Climate
  shots_b.py      S21–S37  (151.28–289.32) What Lies Beneath → People & Beliefs → Governance & Digital
  shots_c.py      S38–S56  (289.32–438.44) The Question → Quality of Life → What People Struggle With
  shots_d.py      S57–S65b (438.44–519.56) Who Wants to Live Here? → The Map & the Route
  shots_e.py      S66–S72  (519.56–612.85) The Hypothetical Route → Final Question → poll → CTA
  render.py       compositor: HUD, chapter labels, captions, outro handoff; --stills/--sheet/--range/--workers
  make_cues.py    evaluates every shot with lkit.RECORD=True → scripts/cues.py (594 cues + intro/outro accents)
  music.py        original 100 BPM score, 260 bars / 624.0 s → music/music.wav
  audio_mix.py    VO −16 LUFS, ducked/lifted score, SFX from cues.py, master −14 LUFS → audio/mix_master.wav + report.json
  make_deliverables.py  out/captions.srt, out/description.md, out/SOURCES.md, time/qa_final.jpg
  fetch_tiles.py  ESRI World Imagery tile fetcher / mosaic builder (14 new mosaics, z = 5–10; skips mosaics already present)
  prep_icons.py   Tabler / Twemoji / custom SVG → assets/icons/*.png
```

## Rebuild

```bash
cd china-long
../.opencode/bin/mvpy scripts/make_milky_plate.py     # Hubble M101 → assets/space/milkyway.jpg
../.opencode/bin/mvpy scripts/fetch_tiles.py          # missing mosaics only (skips existing)
../.opencode/bin/mvpy scripts/music.py                # music/music.wav (624.0 s)
../.opencode/bin/mvpy scripts/make_cues.py            # scripts/cues.py
../.opencode/bin/mvpy scripts/audio_mix.py            # audio/mix_master.wav + report.json
# two halves (frames ≈ 13 GB in total; keep disk under control)
../.opencode/bin/mvpy scripts/render.py --workers 7 --range 0:312
/opt/homebrew/bin/ffmpeg -y -framerate 30 -start_number 0 -i frames/video/f_%05d.jpg -frames:v 9360 \
  -vf "scale=in_range=full:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 19 \
  -profile:v high -level 4.1 -x264-params "colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv:keyint=60:min-keyint=30" \
  -color_range tv -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an out/_part1.mp4
find frames/video -name 'f_*.jpg' -delete
../.opencode/bin/mvpy scripts/render.py --workers 7 --range 312:621.9
/opt/homebrew/bin/ffmpeg -y -framerate 30 -start_number 9360 -i frames/video/f_%05d.jpg -frames:v 9297 \
  -vf "scale=in_range=full:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 19 \
  -profile:v high -level 4.1 -x264-params "colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv:keyint=60:min-keyint=30" \
  -color_range tv -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an out/_part2.mp4
printf "file '_part1.mp4'\nfile '_part2.mp4'\n" > out/_list.txt
/opt/homebrew/bin/ffmpeg -y -f concat -safe 0 -i out/_list.txt -i audio/mix_master.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -af "alimiter=limit=0.85:attack=1:release=40:level=disabled" \
  -c:a aac -b:a 320k -ar 48000 -t 621.9 -movflags +faststart out/china-long.mp4
rm -rf frames/video out/_part1.mp4 out/_part2.mp4 out/_list.txt
../.opencode/bin/mvpy scripts/make_deliverables.py    # out/captions.srt, description.md, SOURCES.md, time/qa_final.jpg
```

`ci/build.sh` runs the same sequence (plus music/cues/audio mix and a server-side mosaic fetch) for the cloud
runner. `frames/video/`, `music/music.wav`, `audio/mix_master*`, `audio/music_ducked.wav`, `audio/sfx_stem.wav`
and `audio/voice_norm.wav` are scratch and are removed after delivery; `audio/vo_raw.wav` and
`audio/report.json` are kept.

## Audio

- **Voice:** supplied narration (24 kHz mono WAV), normalised to −16.0 LUFS, limiter −1.5 dBTP, fades out over
  611.20–611.60 s (speech ends 611.00 s); the optional `<chuckle>` stage tag is not captioned or shown.
- **Music:** original synthesized score, 100 BPM, D minor with pentatonic colour, 260 bars / 624.0 s; sits 16 LU
  under the voice, side-chain ducked up to 5 dB (ducked −36.1 LUFS); after the voice ends it lifts 6 dB for the
  CTA hold and eases back as the Earth pulls out into the galaxy.
- **SFX:** 594 cues generated from scene events (`lkit.ev`): pops on every anchored pop-up / chip / tile / badge /
  flag, booms on headlines, ticks on kickers, swishes on retractions, risers on routes / arcs and landing ticks,
  stamp hits, plus hand-placed intro and outro accents (thruster, telemetry, chirp, chimes) on the space → map
  and map → galaxy sequences. Gap to voice while speaking: median 20.1 dB, p10 12.8 dB; loudest SFX 12.0 dB
  below active voice. Mix master: −14.1 LUFS, TP −1.2 dBFS, LRA 4.7 LU.
- **SFX sources:** Edit Labs AI kit (`pop`, `sub_boom`, `whoosh`, `swish`, `tique`, `papel`, `baque`, `glitch`) +
  synthesized accents (`riser`, `chime`, `stamp`, `telemetry`, `chirp`, `thruster`).

## Look & rules

- Dark glass panels, left-aligned condensed titles at x ≈ 96 (centred for the final question, poll and CTA),
  HUD top-left / top-right, single-line captions bottom centre.
- Real Esri mosaics only, 13 used on screen: `chn5`, `chn7`, `east8`, `malacca8`, `shanghai10`, `beijing10`,
  `pearl10`, `hainan9`, `mohe9`, `taklamakan9`, `bayanobo10`, `asia4`, `wakhan10` (z = 4–10; `WIDE_LEVEL = chn5`).
  Five further mosaics were built as alternates and are not in the final cut: `asia5`, `eurasia6`, `west8`,
  `chengdu10`, `lanzhou10`.
- Natural, true-to-life satellite world: coloured clouds drift over the map and the globe, satellites are visible
  in orbit on the space shots and the outro.
- Every pop-up grows out of the place being talked about (anchored `apop` / `gpop` / `gflag`), holds, and
  retracts back into the same point; every camera move, pop, route and retraction has a matching sound cue.
- No fade in / fade out inside the body: every cut lands on the narration pause with matched camera velocity.
- The India → Afghanistan → Wakhan → western China route is drawn as an explicitly **hypothetical, illustrative**
  dashed line, labelled "HYPOTHETICAL ROUTE · ILLUSTRATIVE" on screen; it is not an existing road or border.
- Figures come only from the narration (9.6 million km², 1.4 billion, >90%, −40 °C / +40 °C / +2 °C, HDI 0.813,
  $14,874 ≈ 75th, 56 ethnic groups, >90% Han, >50% / 22% / 18% / 5% / ~2%, 11 minutes, ~90 km, 4,000 m,
  $20.85 trillion, 4.8 billion tons); charts, bars, gauges and surveys are schematic and labelled
  "survey estimates / illustrative" where relevant.
- Sensitive content: factual, neutral, matter-of-fact; no AI-generated or real faces, no political figures.
  Governance, religion regulation and internet restrictions are presented only at the level the narration states,
  as neutral register-style cards.

## Credits & licences (summary — full list in `out/SOURCES.md`)

Narration: supplied voiceover, used as delivered (optional `<chuckle>` stage tag not shown). Music and
chime/stamp/riser/telemetry/chirp/thruster SFX: synthesized here. Other SFX: Edit Labs AI kit. Satellite imagery:
Esri World Imagery (© Esri, Maxar, Earthstar Geographics and the GIS User Community), attributed on screen.
Borders: Natural Earth. Globe: NASA Blue Marble, NASA clouds, NASA Earth at Night. Moon disc, starfield:
procedural illustration. Closing galaxy: Hubble image of the Pinwheel Galaxy M101 (NASA/ESA,
STScI-PRC2006-10d, public domain, via WikiSky / Wikimedia Commons). Icons: Tabler Icons (MIT), Twemoji v14.0.2
(CC-BY 4.0), plus custom icons. Flags: Twemoji (China, Afghanistan, Japan, South Korea, Vietnam, Singapore) +
procedural simplified India flag. Type: titles/headings in Avenir Next Condensed + Avenir Next (Apple system
fonts, rendered locally on macOS; not redistributed); Barlow Condensed (SIL OFL 1.1) stands in automatically when
the Apple fonts are absent (Linux / cloud runner); captions and labels in Inter, IBM Plex Mono and Archivo Black
(SIL OFL 1.1).

## Cloud & shared assets (2026-12-30)

- Shared library: public repo `sayedyahyacreates-star/youtube-traveller-assets` — `manifest.json → projects["china-long"]`
  maps the film's assets (fonts, icons, icons_svg, space plates, Natural Earth borders and the library mosaics).
- China mosaics are fetched **server-side** on GitHub runners: `projects/china-long/ci/build.sh` runs
  `scripts/fetch_tiles.py` for the 11 mosaics not yet in the library (`chn5, chn7, east8, malacca8,
  shanghai10, beijing10, pearl10, hainan9, mohe9, taklamakan9, bayanobo10`; `asia4`, `wakhan10` and the
  alternate `asia5`, `eurasia6` come from the library). The workflow template
  `projects/china-long/ci/fetch-mosaics.yml` builds those 11 mosaics on a runner and registers them in the
  library (`assets/geo/esri_*.jpg/.json`, parts > 320 KB) so later films can sync them — copy it to
  `.github/workflows/fetch-mosaics.yml` once with a token that has the `workflow` scope (the local gh token
  only has `repo`). No large upload from the Mac.
- `projects/china-long/` in that repo holds the scripts, `script.txt`, briefs, `ci/build.sh`, `audio/report.json`,
  caption timing (`time/phrases.json`, `time/words_aligned.json`) and the narration stored as 2 MB chunks
  (`audio/vo_parts/vo_raw.wav.part-000…014`, reassembled by `ci/build.sh`; sha1 matches `audio/vo_raw.wav`).
- Cloud render: Actions → **Render film (cloud)** with `project = china-long` → publishes Release
  `china-long-r<N>` (`out/china-long.mp4`, `captions.srt`, `description.md`, `SOURCES.md`, `README.md`,
  `time/qa_final.jpg`). `ci/build.sh` renders two halves (0–312 s, 312–621.9 s), encodes and deletes each
  before the next, then stitches and muxes the final mix.
- Typography: the Apple system faces Avenir Next Condensed / Avenir Next are used on macOS only and are not
  redistributed. `scripts/core.py` falls back automatically (non-macOS or `CHINA_FONTS_OPEN=1`) to Barlow Condensed
  Black / Bold (SIL OFL 1.1, `assets/fonts/BarlowCondensed-*.ttf`, in the library) + Inter — near-identical
  condensed italic look, so the cloud build matches the local master.
- Local scratch removed after delivery: `frames/`, `scripts/__pycache__`. `out/china-long.mp4` is kept locally
  (1.06 GB); `music/` and `audio/` scratch WAVs are regenerable from `audio/vo_raw.wav` + scripts.
  See `../CLOUD-WORKFLOW.md`.

## Open user decisions (recommendations applied)

1. `<chuckle>` before "The map would change overnight." — **not shown/captioned** (neutral tone); the VO is unchanged.
2. Hashtag — **`#YouTubeTraveller`** (double-l).
3. Title — **option 1**: "Why China Lives in Two Different Centuries at Once (Geography & Future Explained)".
