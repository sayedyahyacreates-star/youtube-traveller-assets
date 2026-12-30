# YouTube Traveller — shared asset library (satellite-map films)

Reusable, already-downloaded material for the *satellite-map flyover* films
(`afghanistan-long`, `afghanistan-short`, `india-long`, `iran-us-short`, `ukraine-war-short` and the next ones).
Instead of searching and downloading the same mosaics, space plates, icons, fonts and SFX again, every new project
materialises its `assets/` from this one repo — by a single command, locally or inside GitHub Actions.

- **Repo:** `sayedyahyacreates-star/youtube-traveller-assets` (public)
- **Manifest:** [`manifest.json`](manifest.json) — every file with `sha1`, `bytes`, `category`, `source`, `licence`,
  plus, per film, the mapping `local path → library path`
- **Attribution / licences:** [`NOTICE.md`](NOTICE.md) (must be respected in every video that uses these files)

## What is inside

| category | files | size | what it is |
|---|---:|---:|---|
| satellite mosaic | 72 | 104.1 MB | Esri World Imagery mosaics z=4–10 (`esri_*.jpg` + `.json` bounds): `afg6–8`, `arab7`, `asia4–6`, `band10`, `dc8`, `delhi10`, `eurasia6`, `ghazni10`, `gulf8`, `hormuz8–9`, `ind5–8`, `ioc6`, `iran7`, `jalalabad10`, `kabul9–10`, `kush10`, `ladakh10`, `me6`, `mumbai10`, `south10`, `thar10`, `us5–6`, `wakhan9–10`. The graded `*_grade.jpg` versions are **not stored** — each film's `scripts/geo.py` regenerates them on first use from the plain mosaic |
| space | 8 | 51.1 MB | NASA Blue Marble 4K + 20 MP texture, NASA cloud composite (`fair_clouds_4k.png`), NASA Earth-at-Night lights, Hubble M101 + M74, Hubble M101 16:9 plate (`variants/india-long/space/milkyway.jpg`), procedural galaxy plate (`space/milkyway.jpg`) |
| borders | 2 | 5.4 MB | Natural Earth 1:50m countries + states/provinces GeoJSON |
| icons | 366 | 9.1 MB | Tabler Icons (172), Twemoji (167 emoji/flag PNGs), custom series icons (10) |
| icon source | 352 | 4.2 MB | source SVGs / cutout sources (Tabler, Twemoji, custom) |
| cutout / photo | 14 | 11.2 MB | Ukraine film cutouts + 6 Wikimedia Commons photos with `photos/meta.json` (artist, URL, licence per file) |
| fonts | 18 | 2.7 MB | `assets/fonts/`: Archivo Black, IBM Plex Mono, Inter; `assets/fonts_skill/`: the Edit Labs skill font pack (Archivo Narrow, Fraunces, Playfair Display, Permanent Marker + OFL licence texts) |
| sfx | 13 | 0.9 MB | Edit Labs AI SFX kit: `pop`, `sub_boom`, `whoosh`, `swish`, `tique`, `papel`, `baque`, `glitch`, `chicote`, `clique`, `digitar`, `giz`, `obturador` |

Total: **846 files, 189.5 MB**. Raw tile caches (`assets/geo/tiles_*`), graded derivatives (`*_grade.jpg`) and scratch
folders are **not** stored — only the finished mosaics they were built into.

**Large files are stored in parts.** Because the link that filled the library had a ~65 s limit per HTTP request, every
file larger than 320 KB is committed as `assets/<path>.part-000`, `.part-001`, … (62 files → 592 parts; 784 files are
plain). `manifest.json` lists them under `"parts"` (sha1 + bytes each) and `tools/sync_assets.py` / `add_asset.py`
join and split them transparently — you always see real files in the library and in your project.

### Variants

Where two films used *different content under the same filename*, the most-used version lives at the normal path
and the other one is kept under `variants/<film>/…` (the manifest maps each film to the right one):

- `variants/india-long/geo/esri_asia5.jpg` (+ `.json`) — India's asia5 mosaic differs from Afghanistan's
- `variants/india-long/geo/esri_wakhan10.jpg` (+ `.json`) — India's higher-resolution Wakhan mosaic
- `variants/india-long/space/milkyway.jpg` — the **real Hubble M101 plate** used by the India outro (the canonical
  `space/milkyway.jpg` is the procedural galaxy of the Afghanistan film)

## Use it in a project

From a checkout of this repo (or anywhere, via `--pull`):

```bash
# 1. materialise a film's assets into <project>/assets/ (skip files already identical, sha1-verified)
python tools/sync_assets.py --project india-long --dest ../india-long

# 2. same, but download the library from GitHub instead of a local checkout
python tools/sync_assets.py --pull --project india-long --dest ../india-long

# 3. start a brand-new film with the entire library in normal layout
python tools/sync_assets.py --project all --dest ../new-film

# 4. housekeeping
python tools/sync_assets.py --list                 # films and sizes
python tools/sync_assets.py --check                # verify every library file against manifest sha1
```

`--project <film>` copies exactly the files that film used under their original paths
(`assets/geo/esri_…`, `assets/icons/…`, …) and, unless `--no-shims` is given, also recreates the three sibling
paths the film scripts read outside their own folder:

| script expects | recreated from |
|---|---|
| `<parent>/.opencode/skills/motion-arquivo/motor/kit/sfx/*.wav` | `sfx/` |
| `<parent>/.opencode/skills/motion-vox/fontes/*` | `fonts_skill/` |
| `<parent>/ukraine-war-short/assets/world_blue_marble.jpg` | `world_blue_marble.jpg` |

Options: `--verify` (re-hash after copy), `--force` (overwrite destination files that differ), `--quiet`.

### Add or refresh an asset (after fetching something new)

```bash
python tools/add_asset.py new_mosaic.jpg geo/esri_syria8.jpg \
  --category "satellite mosaic" --source "Esri World Imagery tile cache / mosaic" \
  --licence "© Esri, Maxar, Earthstar Geographics, and the GIS User Community — see NOTICE.md" \
  --project new-film:geo/esri_syria8.jpg
```

The file is copied to `assets/geo/esri_syria8.jpg` and `manifest.json` is updated (sha1, bytes, mapping).
Commit and push. Every film can then pull it.

## Cloud rendering (GitHub Actions)

The same repo carries the workflows that render films **on GitHub's runners** — the Mac stays off.

### `Render film (cloud)` — `.github/workflows/render.yml`

`Actions → Render film (cloud) → Run workflow` with `project = <folder under projects/>`.
The runner:

1. frees disk space, installs Python 3.11 + `numpy`, `opencv-python-headless`, `pillow` (ffmpeg is preinstalled);
2. `tools/sync_assets.py --project <project> --dest projects/<project>` (assets come from this repo, server-side);
3. runs the film pipeline inside `projects/<project>/`:
   - if `ci/build.sh` exists → runs it (use this if a film needs custom steps / commands);
   - otherwise the **default pipeline**: `scripts/music.py` → `scripts/make_cues.py` → `scripts/audio_mix.py` →
     `scripts/render.py --workers 4` → `ffmpeg` H.264/AAC encode of `out/<project>.mp4` → `scripts/make_deliverables.py`;
4. deletes the scratch frames, publishes a **GitHub Release** tagged `<project>-r<run>` with
   `out/<project>.mp4`, `out/captions.srt`, `out/description.md`, `out/SOURCES.md`, `README.md`, `time/qa_final.jpg`;
5. keeps `time/*.log` and `time/qa_final.jpg` as workflow artifacts even for `draft: true` runs.

What a film folder under `projects/<name>/` must contain to render in the cloud:

```
projects/<name>/
  script.txt                 narration text
  audio/vo_raw.wav           supplied voiceover
  scripts/                   the film's scripts (render.py, shots_*.py, audio_mix.py, … from the series engine)
  ci/build.sh                optional: override the default pipeline
  README.md                  optional: shown in the release notes
```

`projects/<name>/assets/` and `frames/` are **not** committed — assets are synced from this library and frames are
scratch. Total upload per new film ≈ 2–5 MB of scripts + the voiceover WAV (~30–90 MB); everything else (≈280 MB of
assets per average film, 8–9 GB of frames, the 0.5–0.7 GB encoder output) stays in GitHub's infrastructure.

**Disk budget on `ubuntu-latest`:** ~14 GB free after the cleanup step. India-long peak use was assets 0.14 GB +
frames 8.7 GB + MP4 0.65 GB ≈ 9.5 GB. If a future film is longer, render it in two halves with
`render.py --range a:b` inside `ci/build.sh` or lower the JPEG quality.

### `Verify asset library` — `.github/workflows/verify.yml`

Runs on every push: `--list`, `--check` (all 846 files incl. every part) and a smoke test that syncs `india-long` into `/tmp` and
checks the mapped files and shims. Also runnable by hand.

## Rules for new films (established with india-long, apply to every upcoming video)

1. **Never re-download something the library already has.** Check `python tools/sync_assets.py --list` / `manifest.json`
   first; only fetch new tiles/plates for areas the library lacks, and add them back with `tools/add_asset.py`.
2. **Mosaics, not tile caches.** `scripts/fetch_tiles.py` builds `assets/geo/esri_<name>.jpg` (+ `_grade.jpg`, `.json`);
   only those finished files go into the library (`tiles_*` folders stay local/runner scratch).
3. **Every asset has provenance.** `category`, `source`, `licence` are mandatory in the manifest; the film's
   `out/SOURCES.md` is generated from the same facts.
4. **Render in the cloud** via `Render film (cloud)`; local disk keeps only scripts, text, SRT/description/SOURCES,
   `vo_raw.wav` and `audio/report.json`. Intermediate WAVs (`mix_master*`, `music_ducked`, `sfx_stem`, `voice_norm`),
   `music/music.wav` and `frames/` are regenerable scratch and are deleted after delivery.
5. **Deliverables live in the GitHub Release** (`<project>-r<run>`): MP4 master + captions.srt + description.md +
   SOURCES.md + README.md + qa_final.jpg. Publish to YouTube from the release asset (or wire the YouTube API next).

## Licences

See [`NOTICE.md`](NOTICE.md). In short: Esri World Imagery © Esri, Maxar, Earthstar Geographics and the GIS User
Community (on-screen attribution "SATELLITE MAP · ESRI" is mandatory); Natural Earth and NASA imagery public domain;
Hubble M101/M74 public domain (NASA/ESA/STScI); Tabler Icons MIT; Twemoji CC-BY 4.0 (© Twitter/X); fonts SIL OFL 1.1;
Wikimedia photos CC BY-SA per file in `assets/photos/meta.json`; Edit Labs AI SFX kit — internal production kit;
custom icons and procedural plates are original artwork of this channel.
