# Uzbekistan — satellite-map documentary, long-form landscape (16:9, 661.0 s)

Long-form landscape entry in the "satellite-map flyover" series (after `../china-long/`). A full-bleed Esri
satellite tour of Uzbekistan built around the supplied narration (`audio/vo_raw.wav`, 650.6 s) and script
(`script.txt`, 1,427 words), with an opening zoom from space, a closing pull-back from the CTA map into Earth
and the real Hubble Pinwheel Galaxy (M101), and 52 continuous-camera shots (no fades in the body; hard
velocity-matched cuts).

**Final master:** `out/uzebistan-long.mp4` — 1920×1080, 30 fps, 19,830 frames, 661.0 s (11:01), H.264 High /
yuv420p (tv range, bt709), AAC 48 kHz stereo 320 kb/s, faststart (≈343 MB). Audio: −14.1 LUFS integrated,
true peak −1.3 dBFS (R128), LRA 5.0 LU. Sidecars: `out/captions.srt` (300 cues, word-synced phrases),
`out/description.md` (titles, description, chapters, hashtags, keywords, credits), `out/SOURCES.md` (full
attribution for every graphic and sound). QA contact sheet: `time/qa_final.jpg` (65 moments across the film).

## Structure (661.0 s)

| section | time | content |
|---|---|---|
| S01–S14 | 0.00–133.89 | Hook (space → tilted map → UZBEKISTAN), vast stores of uranium & natural gas, crossroads of civilizations on the globe, doubly landlocked definition + Liechtenstein, Uzbekistan (39M people), Silk Road hubs (Samarkand, Bukhara) with trade arcs, today at a glance (population, mining, heat, water, boundaries), the map (448,978 km² ≈ California), same-scale silhouettes, the five neighbours + 144 km Afghanistan border, Kyzylkum desert (80%), Tien Shan & Gissaro-Alai (>4,600 m), <10% cultivated + Fergana Valley |
| S15–S23 | 133.89–254.33 | Trapped in the Eurasian landmass; summer heat (>40 °C / 104 °F, up to 47–48 °C) and winter Arctic air (−23 °C / −9 °F, snow in Bukhara); how old is Uzbekistan (independent 1991, cities 2,500+ years, Avicenna, Al-Khwarizmi); people & language (89% Uzbeks, Turkic ties, Russian widely spoken, Karakalpaks/Kazakhs/Tatars); music, architecture, plov, family; daily religion |
| S24–S34 | 254.33–376.17 | Beneath the desert floor: Muruntau open-pit gold mine + uranium, copper, silver, natural gas (~1.84 trillion m³ proven); cotton ("white gold") with Amu Darya & Syr Darya drawn diverted; the shrinking Aral Sea → Aralkum Desert (rusted ships, dust storms) and Karakalpakstan; the central question; how the country operates (constitutional republic, strong presidential system, two-chamber parliament, opening economy, foreign investment, Afrosiyob, tourism |
| S35–S44 | 376.17–527.93 | Quality of life on the ground (Tashkent metro, skyscrapers, cafés, high literacy, electricity & clean water, low street crime); modest incomes vs Western Europe/East Asia ($3,000 GNI, purchasing power stretches) and comparisons vs lower-income and high-income neighbours; beliefs (secular state, no official religion, 90–94% Muslim Sunni, Orthodox minority, Jewish & Buddhist traces), daily religion, legal boundaries (registration, banned religious political parties, secular public schools, face-covering, independent media, online expression, low press freedom); what people love / struggle with; working abroad (Russia, South Korea, Europe) and remittances |
| S45–S52 | 527.93–652.00 | Who wants to live here; who leaves or avoids it; back to the map (obstacle → strategic bridge); east–west corridors (illustrative dashed) vs chokepoints; the young workforce (~1/3 under 15); three balances (water, resources → high-value industries, educated & connected workforce); the final question; CTA (comments, next video, subscribe / follow / like / share) + organic "Brought to you by YouTube Traveller" brand line |

Persistent overlays: HUD dot + "UZBEKISTAN · <chapter>" (top-left, y = 52), "SATELLITE MAP · ESRI" (top-right, y = 52),
single-line word-synced captions at the bottom centre (Inter 800, 52 px, active word in gold, script text
authoritative, `y_bottom = 1034`, scrim y ≥ 890); content safe area x 60–1860, y 85–880.

## Pipeline

```
scripts/
  core.py         drawing primitives (text, glow strokes, icons, chips, panels; Twemoji flags + procedural flags)
  geo.py          Web-Mercator mosaics, Cam, Natural Earth country rings, orthographic Blue Marble globe
  layers.py       Uzbekistan / neighbour polygons, map_base, highlight / hatch, borders
  scenekit.py     palette, cards, pins, bars, dot grids, grades, snow
  kit.py          icons, chips, flags, flashes, sparks
  captions.py     word-synced landscape captions over time/phrases.json + time/words_aligned.json
  earth3d.py      high-resolution perspective 3D Earth camera (NASA Blue Marble hi-res + Esri mosaic)
  intro_outro.py  continuous space -> tilted-3D country flight, real 3D orbits, CTA Earth & outro
  space.py        starfield, full-res globe renderer, 3D satellite orbits, re-exports intro_outro (OUT_START 652.00)
  gkit.py         globe + map helpers (ck, mcam, globe cam, orbit sats, garc, glabel, brand_line) + ev() registry
  lkit.py         landscape scene vocabulary (kicker/head/line_in/counter/tag/panel/tile/arc/apop/badge/ripple/checkrow/row_card)
  shotkit.py      map helpers (poly_ll, arrow_ll, hl, pulse_pt, halo_pt, mapshot, moon_disc)
  shots_a.py      S01–S14  (0.00–133.89)  hook, doubly landlocked, Silk Road, today, the map, neighbours, land
  shots_b.py      S15–S23  (133.89–254.33) climate extremes, age, people & language, culture, minorities
  shots_c.py      S24–S34  (254.33–376.17) beneath the desert, cotton & rivers, Aral Sea, central question, operations
  shots_d.py      S35–S44  (376.17–527.93) quality of life, income comparisons, beliefs, boundaries, loves, struggles, migration
  shots_e.py      S45–S52  (527.93–652.00) who wants to live / who leaves, map & bridge, corridors, young workforce, three balances, final question, CTA
  render.py       compositor: HUD, chapter labels, captions, outro handoff; --stills/--sheet/--range/--workers
  make_cues.py    evaluates every shot with lkit.RECORD=True -> scripts/cues.py (438 cues + intro/outro accents)
  music.py        original 100 BPM score, 276 bars / 662.4 s -> music/music.wav
  audio_mix.py    VO -16 LUFS, ducked/lifted score, SFX from cues.py, master -14 LUFS -> audio/mix_master.wav + report.json
  make_deliverables.py  out/captions.srt, out/description.md, out/SOURCES.md, time/qa_final.jpg
  fetch_tiles.py  ESRI World Imagery tile fetcher / mosaic builder (11 project mosaics, z = 5–12; skips mosaics already present)
```

## Rebuild

```bash
cd uzbekistan-long
../.opencode/bin/mvpy scripts/fetch_tiles.py uzb5 uzb7 tashkent11 samarkand11 bukhara11 fergana9 aral9 aral10 kyzylkum8 muruntau12 tianshan8
../.opencode/bin/mvpy scripts/music.py                # music/music.wav (662.4 s)
../.opencode/bin/mvpy scripts/make_cues.py            # scripts/cues.py
../.opencode/bin/mvpy scripts/audio_mix.py            # audio/mix_master.wav + report.json
# two halves (frames 19,830 total; keep disk under control)
../.opencode/bin/mvpy scripts/render.py --workers 7 --range 0:330
/opt/homebrew/bin/ffmpeg -y -framerate 30 -start_number 0 -i frames/video/f_%05d.jpg -frames:v 9900 \
  -vf "scale=in_range=full:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 19 \
  -profile:v high -level 4.1 -x264-params "colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv:keyint=60:min-keyint=30" \
  -color_range tv -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an out/_part1.mp4
find frames/video -name 'f_*.jpg' -delete
../.opencode/bin/mvpy scripts/render.py --workers 7 --range 330:661.0
/opt/homebrew/bin/ffmpeg -y -framerate 30 -start_number 9900 -i frames/video/f_%05d.jpg -frames:v 9930 \
  -vf "scale=in_range=full:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 19 \
  -profile:v high -level 4.1 -x264-params "colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv:keyint=60:min-keyint=30" \
  -color_range tv -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -an out/_part2.mp4
printf "file '_part1.mp4'\nfile '_part2.mp4'\n" > out/_list.txt
/opt/homebrew/bin/ffmpeg -y -f concat -safe 0 -i out/_list.txt -i audio/mix_master.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy -af "alimiter=limit=0.85:attack=1:release=40:level=disabled" \
  -c:a aac -b:a 320k -ar 48000 -t 661.0 -movflags +faststart out/uzebistan-long.mp4
rm -rf frames/video out/_part1.mp4 out/_part2.mp4 out/_list.txt
../.opencode/bin/mvpy scripts/make_deliverables.py    # out/captions.srt, description.md, SOURCES.md, time/qa_final.jpg
```

`ci/build.sh` runs the same sequence (plus a server-side mosaic fetch) for the cloud runner.

## Audio

- **Voice:** supplied narration (24 kHz mono WAV), normalised to −16.0 LUFS, limiter −1.5 dBTP, fades out over
  650.55–650.95 s (speech ends 650.59 s).
- **Music:** original synthesized score, 100 BPM, D minor with pentatonic colour, 276 bars / 662.4 s; sits 16 LU
  under the voice, side-chain ducked up to 5 dB; after the voice ends it lifts for the CTA hold and eases back
  as the Earth pulls out into the galaxy.
- **SFX:** 438 cues generated from scene events (`lkit.ev`): pops on every anchored pop-up / chip / tile / badge /
  flag, booms on headlines, ticks on kickers, swishes on retractions, risers on routes / arcs and landing ticks,
  plus hand-placed intro and outro accents (thruster, telemetry, chirp, chimes). Gap to voice while speaking:
  median 20.4 dB, p10 13.5 dB; loudest SFX 12.1 dB below active voice.
- **SFX sources:** Edit Labs AI kit (`pop`, `sub_boom`, `whoosh`, `swish`, `tiqe`, `papel`, `baque`, `glitch`) +
  synthesized accents (`riser`, `chime`, `stamp`, `telemetry`, `chirp`, `thruster`).

## Look & rules

- Continuous perspective camera: `earth3d.EarthCam` + `intro_outro.INTRO_KEYS` fly from space to an oblique
  tilted-3D satellite view without cuts or crossfades; high-resolution `world_blue_marble_hi.png` (3840×1920)
  rendered at full 1920×1080 with Lanczos sampling; satellites on physically projected 3D circular orbits
  with limb occultation and distance fade. See `../SERIES-RULES.md` §2.
- Real Esri mosaics only, 11 used on screen: `uzb5`, `uzb7`, `tashkent11`, `samarkand11`, `bukhara11`,
  `fergana9`, `aral9`, `aral10`, `kyzylkum8`, `muruntau12`, `tianshan8` (z = 5–12).
- Natural, true-to-life satellite world: coloured clouds drift over the map and the globe, satellites are visible
  in orbit on the space shots and the outro.
- Every pop-up grows out of the place being talked about (anchored `apop` / `gpop` / `gflag`), holds, and
  retracts back into the same point; every camera move, pop, route and retraction has a matching sound cue.
- The dashed east–west corridors (China, Europe, Middle East, South Asia) are explicitly **illustrative, not actual
  routes**, labelled on screen.
- Figures come only from the narration (39M people, 448,978 km² ≈ California / slightly larger than Iraq & Morocco,
  144 km Afghanistan border, 80% desert / <10% cultivated, >4,600 m, −23 °C / 40 °C / 47–48 °C, 2,500+ years,
  1991, 89% Uzbeks, 90–94% Muslim, ~1.84 trillion m³, $3,000 GNI); charts, bars, gauges and surveys are schematic.
- Sensitive content: factual, neutral, non-graphic; no AI-generated or real faces, no political figures.
  Governance, religion regulation and media restrictions are presented only at the level the narration states.

## Credits & licences (summary — full list in `out/SOURCES.md`)

Narration: supplied voiceover, used as delivered. Music and chime/stamp/riser/telemetry/chirp/thruster SFX:
synthesized here. Other SFX: Edit Labs AI kit. Satellite imagery: Esri World Imagery (© Esri, Maxar,
Earthstar Geographics and the GIS User Community), attributed on screen. Borders: Natural Earth. Globe: NASA
Blue Marble, NASA clouds, NASA Earth at Night. Moon disc, starfield: procedural illustration. Closing galaxy:
Hubble image of the Pinwheel Galaxy M101 (NASA/ESA, STScI-PRC2006-10d, public domain, via WikiSky /
Wikimedia Commons). Icons: Tabler Icons (MIT), Twemoji v14.0.2 (CC-BY 4.0), plus custom icons. Flags: Twemoji.
Type: titles/headings in Avenir Next Condensed + Avenir Next (Apple system fonts, rendered locally on macOS;
not redistributed); Barlow Condensed (SIL OFL 1.1) stands in automatically when the Apple fonts are absent
(Linux / cloud runner); captions and labels in Inter, IBM Plex Mono and Archivo Black (SIL OFL 1.1).

## Cloud & shared assets

- Shared library: public repo `sayedyahyacreates-star/youtube-traveller-assets` — `manifest.json → projects["uzebistan-long"]`
  maps the film's assets (fonts, icons, icons_svg, space plates, Natural Earth borders).
- The 11 project mosaics are fetched **server-side** on GitHub runners: `projects/uzebistan-long/ci/build.sh` runs
  `scripts/fetch_tiles.py` for `uzb5 uzb7 tashkent11 samarkand11 bukhara11 fergana9 aral9 aral10 kyzylkum8 muruntau12 tianshan8`.
  The workflow template `projects/uzebistan-long/ci/fetch-mosaics.yml` builds those mosaics on a runner and
  registers them in the library; copy it to `.github/workflows/fetch-mosaics.yml` once with a token that has the
  `workflow` scope.
- `projects/uzebistan-long/` in that repo holds the scripts, `script.txt`, briefs, `ci/build.sh`, `audio/report.json`,
  caption timing (`time/phrases.json`, `time/words_aligned.json`) and the narration stored as 2 MB chunks
  (`audio/vo_parts/vo_raw.wav.part-000…`, reassembled by `ci/build.sh`).
- Cloud render: Actions → **Render film (cloud)** with `project = uzbekistan-long` → publishes Release
  `uzebistan-long-r<N>` (`out/uzebistan-long.mp4`, `captions.srt`, `description.md`, `SOURCES.md`, `README.md`,
  `time/qa_final.jpg`). `ci/build.sh` renders two halves (0–330 s, 330–661.0 s), encodes and deletes each
  before the next, then stitches and muxes the final mix.
