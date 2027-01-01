# Damascus — 3D Timelapse, 9000 BC → 2027 (YouTube Traveller)

A better-version remake of the reference format studied in `_reference_tehran/`
("TEHRAN - 3D Timelapse" by Latos Charts, 12:17, 1080p60, silent): same timelapse
grammar — year/population HUD, era label, compass, event cards with leader lines,
a city physically growing over time — upgraded with:

- **Full English narration** (22 beats, `script.txt`, synthesized voice `audio/vo.mp3`)
  instead of silence + music only.
- **Continuous space→city camera**: orthographic Blue Marble globe (real clouds,
  limb shading) zooms without a cut into the satellite mosaic for the intro, and
  pulls back out to the globe for the outro (no fades, per SERIES-RULES.md §2).
- **Geographically registered growth**: the built-up footprint expands over real
  Esri imagery by era (Aramaean town → Roman walls/Via Recta → Umayyad capital →
  Ottoman walls → Hijaz Railway → modern sprawl), Barada river, Mt Qasioun, Ghouta labels.
- **A labelled 2027 projection ending** (dashed footprint + "PROJECTED" card),
  where the reference stops at 2026.
- **Vertical short cutdown** (`damascus-short.mp4`, 1080×1920): an 8-beat condensed
  re-render (`script_short.txt`, `DAMASCUS_SHORT=1`) with its own narration, blurred-pad reframed.

Subject: **Damascus** (chosen as the different-city subject): settled ~9000 BC at
Tell Ramad by the Barada springs — older than the reference's 4830 BC Cheshmeh-Ali
start, and not yet covered by the channel's country films.

## Deliverables (cloud Release)
- `out/damascus-long.mp4` — 1920×1080, 30 fps, ~474 s, narration + ducked original score
- `out/damascus-short.mp4` — 1080×1920 vertical, ~101 s
- `out/captions.srt`, `out/description.md`, `out/SOURCES.md`, `time/qa_final.jpg`

## Build (GitHub Actions "Render film (cloud)", project = damascus-long)
`ci/build.sh`: decode VO → fetch Esri mosaics (z10/z12/z14) → `music.py` score →
audio mixes (sidechain-ducked, loudnorm −14 LUFS target) → render in halves →
encode → short re-render → deliverables. Assets (fonts + Blue Marble/cloud plates)
sync from the shared library via the `damascus-long` manifest mapping.

Population numbers on screen are round historical estimates for scale; the 2027
footprint/population is an explicit projection, not a census claim.
