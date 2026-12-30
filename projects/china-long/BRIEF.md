# CHINA — combined production brief (user guide + standing series rules)

Next long-form entry of the satellite-map flyover series: `china-long/` (after `india-long/`).
**Source of truth for content:** the user's guide in [`INSTRUCTIONS.md`](INSTRUCTIONS.md) (verbatim) and the clean
narration in [`script.txt`](script.txt) (= what the voice says, 1,453 words ≈ 10.5 min at India's pace).
**Status (2026-12-30):** brief saved; waiting for the voiceover file `china-long/audio/vo_raw.wav`.

---

## 1. Format & identity (same as india-long)

- Landscape **1920×1080, 16:9, 30 fps**, H.264 High / yuv420p (tv, bt709), AAC 48 kHz stereo 320 kb/s, faststart.
- Look: natural, true-to-life satellite world — **coloured clouds, satellites visible in orbit, realistic music and SFX**;
  the viewer should feel they are watching Earth **in real time from space** (the India film's rule, must beat it).
- Full-bleed real Esri satellite mosaics (library), NASA Blue Marble globe, NASA clouds / night lights.
- Outro after the CTA: pull-back into Earth → deep space → **real Hubble M101** plate (`variants/india-long/space/milkyway.jpg`).
- `script.txt` is authoritative: **whatever the narration says must appear on screen**; no claim invented on screen
  that contradicts or exceeds the narration.

## 2. Content map (from the user's guide)

| # | Guide section (guide time) | What the narration says (must be shown) | Visual direction from the guide |
|---|---|---|---|
| 1 | THE CONTRADICTION (0:00–0:45) | two centuries at once; largest high-speed rail network; cashless megacities (pay with palm); economy ~$20.85T; 4,000+ year civilisation; rural mountain villages; #1-ish solar & wind yet >4.8B t coal/year; central question | fast zoom from space into Shanghai’s glowing skyline → whip-pan to empty desert canyon in the far west → crowded high-speed train terminal |
| 2 | SCALE, CLIMATE & GEOGRAPHY (0:45–2:15) | 9.6M km²; 3rd/4th largest; ≈ Europe or USA; 1.4B+ people; >90% east of the Heihe–Tengchong Line; Tibetan Plateau "Roof of the World"; Himalayas; Gobi & Taklamakan; Yellow River & Yangtze; Mohe −40 °C (boiling water → snow); Xinjiang/east >40 °C, July +2 °C vs baseline; Hainan palms/monsoon | 3D Esri-style map with China border; pins Mohe (N), Turpan (W), Hainan (S) |
| 3 | RESOURCES, MINES & WHAT IT'S KNOWN FOR (2:15–3:45) | top producer coal, rare earths, tungsten, graphite, gold; supplier iron ore, lithium, refined copper; rare earths → speakers, EV motors, wind turbines; "world's factory"; paper, printing, gunpowder, compass; EVs, solar panels, e-commerce, mega-infrastructure | overlays: rare-earth sites, coal belts, shipping lanes from Shanghai & Shenzhen |
| 4 | PEOPLE, BELIEFS, GOVERNANCE & RESTRICTIONS (3:45–5:00) | shared roots Korea/Japan/Vietnam; writing, Confucian values; 56 ethnic groups, Han >90%, Zhuang/Hui/Uyghur/Tibetan/Miao; beliefs >50% unaffiliated, ~22% folk, ~18% Buddhist, ~5% Christian, ~2% Muslim; single-party socialist republic; religion registered under law; Google/YouTube/Instagram/WhatsApp restricted; WeChat, Alipay, Douyin, Bilibili | split-screen East Asia cultural spheres + subtle icons (Buddhism, Taoism, folk, Islam, Christianity) |
| 5 | THE CENTRAL QUESTION (5:00–5:45) | daily life like? how does location shape next 50 years of global trade? | zoom out over Asian landmass, glowing question mark |
| 6 | QUALITY OF LIFE — HIGHS & LOWS (5:45–7:30) | HDI **0.813** ("very high"), first from low → very high in a few decades; GDP/capita **$14,874**, ~75th; ahead of many dev. nations, behind Western economies/Japan/SK/Singapore; loves: safety, delivery in 20 min, HSR, public transit, cuisine (Sichuan hotpot, dim sum, Lanzhou noodles); struggles: hyper-competition, Gaokao, long hours, housing, slowing jobs, ageing, rural gap, historic floods/droughts/famines/20th c.; who wants / doesn't want to live here | bar charts HDI 0.813 / $14,874 + bullet trains, night markets, apartment blocks, older workers |
| 7 | GEOPOLITICS, THE MAP & THE AFGHANISTAN–INDIA ROUTE (7:30–9:00) | eastern coast, island chains, Strait of Malacca chokepoint; decade+ of overland corridors (Central Asia, Pakistan, Europe); **Wakhan Corridor** touches Xinjiang ~90 km; hypothetical India→Afghanistan route → land bridge for India, transit windfall for Afghanistan, commercial junction for China; 4,000 m passes in Pamirs & Hindu Kush | GPX-style route map: coast → Malacca bottleneck → zoom into Wakhan (China/Afghanistan/Pakistan/Tajikistan) → glowing hypothetical line down into India |
| 8 | CLOSING QUESTION & CTA (9:00–9:45) | live for infrastructure/safety/convenience or open digital/media environment? comment; next video about your country; subscribe, follow, like, share | slow pull-back from Earth's night lights over China into deep space → M101 galaxy outro |

Provisional HUD chapters (final names/timestamps cut from the real `vo_raw.wav`):
`THE CONTRADICTION` · `SCALE & CLIMATE` · `RESOURCES` · `PEOPLE & BELIEFS` · `THE QUESTION` · `QUALITY OF LIFE` ·
`THE MAP & THE ROUTE` · `THE FINAL QUESTION` (then blank during CTA + galaxy, as in India).

## 3. Standing series rules (carried over from India, must all hold)

**Narration & timing**
- Timing, captions, cues and cuts are anchored word-by-word to `audio/vo_raw.wav` (forced alignment, as in India).
- Every spoken number/name appears on screen at the word that says it; figures stay in narration's own units
  ($14,874, 0.813, 9.6M km², 4.8B t coal, 56, >90%, 22/18/5/2%, ~90 km, 4,000 m …).
- A calibrated outcome we are proud of: last voice word ends → captions end → `OUT_START`/`OUT_XF` into the galaxy outro,
  exactly like India (captions end at voice end, HUD fades a few seconds later).

**Pop-ups & motion**
- Every pop-up **grows out of the location** being talked about, stays as long as needed, then **retracts back into the same point**.
- No fade in/out in the body: elements appear via `t1`/scale and retract; hard cuts must be **velocity-matched**.
- Every camera move, pop-up, pin, whip, tick and chart event has a **matching sound** (SFX 15–19 dB under voice).
- Shadows under cards/pins; single accent colour logic from the series kit (`gkit.py`/`lkit.py`).
- Charts/bars/dots are clearly illustrative when not literal data; `illustrative` tag where a figure is a reading not spoken.
- Satellites visible in orbit, coloured cloud layer over Earth, realistic music bed (india `music.py` engine) — natural
  "live from space" feel.

**Sensitive-content standard (applies strongly to this script)**
- Factual, non-graphic, neutral: the script itself names governance, religion regulation, restrictions, ethnic groups.
  Show these exactly at the level the narration states them (text/cards/diagrams, register-style icons, split map),
  with no commentary, no caricature, no blame.
- **No AI or real faces; no depictions of political figures.** People only as anonymous illustrations/icons if needed.
- Maps: Esri satellite + Natural Earth borders as in the series; show the Wakhan / India route as an explicit
  **hypothetical** (dashed "what if" line, labelled *hypothetical*); no political claims beyond the narration.
- No sourced-precise-figure invention: numbers come from the narration or are labelled illustrative/verifiable.

**Captions & HUD (same spec as India)**
- Bottom-centred captions, `y_bottom=1034`, size 52, active word **GOLD**, scrim `y≥890`; phrases word-timed from the voice.
- Top-left HUD: dot + `CHINA · <chapter>`; top-right: `SATELLITE MAP · ESRI` at `y=52`.
- Safe area: pop-ups/labels inside `x 60–1860`, `y 85–880`.
- Credits: Esri (on-screen "SATELLITE MAP · ESRI" + description), NASA/ESA/STScI (M101), Tabler (MIT), Twemoji (CC-BY 4.0),
  fonts (SIL OFL), SFX kit — generated into `out/SOURCES.md` + description.

**Brand, CTA & outro**
- "Brought to you by YouTube Traveller" appears **organically** somewhere (India: `brand_line`, late in the film, y≈1010).
- CTA: closing question + comment/subscribe over the China hero map, then `OUT_START` → pull-back into Earth →
  M101 galaxy outro (reuse `space.py` / `make_milky_plate.py` pipeline).
- Chapter HUD is blank from the CTA moment; HUD fades out ~2 s after captions end.

## 4. Assets — reuse from the library first, new China tiles later

Already in the public library (`sayedyahyacreates-star/youtube-traveller-assets`, sync via
`tools/sync_assets.py`; 846 files, 189.5 MB, 62 files in parts — transparent):
- `geo/esri_eurasia6`, `asia5`, `ioc6`, `wakhan10`, `kush10`, `ind7/8`, `ladakh10`, `iran7`, `me6`, `arab7`, `afg8`,
  `world_blue_marble.jpg` (24k Earth texture), `space/*` (Blue Marble 4K, fair clouds, Earth-at-night, M101 + M101 plate,
  M74), icons, fonts, SFX kit, Natural Earth borders.
- Reused directly for: space intro, Earth/cloud/night-lights pass, Wakhan corridor & India route (same mosaics as India),
  icons/fonts/SFX, outro galaxy.

New tiles needed for China (to fetch with the series `fetch_tiles.py` → mosaic `<name>.jpg` + `.json`):
e.g. `chn8` / `chn_east8` (Shanghai–Beijing belt), `southchinasea7`, `tibet8`/`himalaya7`, `xinjiang8`/`taklamakan8`,
`mohe9`, `hainan9`, `gobi8`, `sichuan8` (Chengdu/Chongqing), plus city-level zooms for the opening (Shanghai skyline →
desert canyon → train terminal) — exact names chosen when the shot plan is built.
**Cloud rule:** new tiles/mosaics are fetched **on the GitHub runner** (fast server-side) inside `ci/build.sh` or before
render, and added to the library via a workflow — **no big upload from the Mac** (only scripts + `vo_raw.wav` go up).

## 5. Cloud workflow for this film (applies automatically)

| Thing | Where |
|---|---|
| brief, `script.txt`, `packaging.md`, scripts, `audio/vo_raw.wav`, `audio/report.json`, sidecars | local `china-long/` **and** `projects/china-long/` in `youtube-traveller-assets` |
| assets (library subset ± new China mosaics) | pulled/synced by the runner from the library → `projects/china-long/assets/` (never committed) |
| frames, intermediate audio, MP4 encode | runner scratch only, deleted after encode |
| master + sidecars | GitHub Release `china-long-r<N>` (MP4, `captions.srt`, `description.md`, `SOURCES.md`, `README.md`, `qa_final.jpg`) |

Pipeline (same engine as India): `scripts/music.py` → `scripts/make_cues.py` → `scripts/audio_mix.py` →
`scripts/render.py --workers 4` → ffmpeg (H.264 High, yuv420p tv/bt709, CRF19, AAC 320k, faststart) →
`scripts/make_deliverables.py` → Release. Disk budget on runner ≈ 14 GB free: India peaked at 9.5 GB for 458 s;
this film is ~630 s, so plan a lighter frame pipeline or render in two `--range` halves in `ci/build.sh` if needed.
Audio target: −14.0 LUFS integrated, true peak ≤ −1.2 dBTP (same as India).

## 6. Deliverables (at the end)

`china-long/out/china-long.mp4`, `captions.srt`, `description.md`, `SOURCES.md`, `china-long/README.md`, `time/qa_final.jpg`;
public repo README + manifest updated with any new mosaics; `CLOUD-WORKFLOW.md`/regras already cover the process.

## 7. Open items for the user (short)

1. **Voiceover:** upload the Google AI Studio TTS export as `china-long/audio/vo_raw.wav` (WAV preferred; MP3/M4A also fine —
   we convert). Speaker 1, English, with the `<breath>` tags in `voiceover_tts.txt`. Everything is cut to this file.
2. **`<chuckle>`** before "The map would change overnight." — keep or remove? (Recommended: **remove** for the neutral tone.)
3. **Hashtag:** use `#YouTubeTraveller` (channel spelling) instead of `#YouTubeTraveler`? (Recommended: yes.)
4. **Title:** option 1 "Why China Lives in Two Different Centuries at Once (Geography & Future Explained)"? (Recommended.)
