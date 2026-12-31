# Series rules — satellite-map films (standing, from the channel owner)

Applies to **every upcoming film** in the satellite-map series (…-long / …-short). Read together with
`CLOUD-WORKFLOW.md` and each film's `BRIEF.md`.

## 1. Camera framing — stay wide, show the round 3D globe (added 2026-12-30)

> "Don't zoom too much onto the map of the country unless it's necessary — when the narration allows,
> otherwise stay farther from the map of the country in a tilted mode to see the round 3D shape of our globe."
> — channel owner, before the next video

- **Default framing:** a wide, pulled-back view — the country sits in its continent with plenty of
  surrounding space; keep the camera farther away from the country map, not tight on its borders.
- **Show the globe as a sphere:** prefer the tilted 3D globe (Blue Marble + clouds + night lights, visible
  curvature and horizon, satellites in orbit) whenever the narration is about the country's place in the
  world, its neighbourhood, routes, seas, climate belts, civilisational context or the big question.
- **Zoom in only when necessary:** go close to the flat country map only where the narration genuinely needs
  a specific local detail (a city, a mine, a line drawn across the territory, a corridor, a landmark). As soon
  as that beat ends, pull back out to the wide / globe view.
- **Never park the camera deep on the country** for general statements (population, economy, culture,
  governance, quality of life, lists, surveys, rankings) — those play over a wider map or the globe.
- Everything else in the house style still holds: natural true-to-life satellite world (coloured clouds,
  satellites in orbit, realistic music/SFX), no fades in the body, hard velocity-matched cuts, pop-ups grown
  and retracted at the location, a sound cue for every camera move / pop-up, HUD + captions as specified in
  the film's brief.

### How to apply it in the build (checklist for the next film's `BRIEF.md`)

- Set the default camera zoom lower than the China/India films: start each chapter from a wide regional or
  globe shot; treat deep zooms as the exception and list them per shot.
- Reuse the existing `space.py` globe tools (`globe_fly`, `render_globe`, `orbit_sats`, `gkit.GlobeCam`) for
  the globe beats — not only intro/outro.
- During QA, check every shot against: "does the narration need this close-up, or is it a general beat?" —
  if general, widen it.

## 2. Realism & continuous camera (mandatory from the Uzbekistan QA, 2026-12-31)

> "The sphere had low quality and the pixels are visible and the satellites are moving around unnaturally and
> they are disappearing right in front of the camera — they should disappear at a long distance or rotate
> around the globe. When zooming from space to the map of a country, zoom without any cut or fade and keep
> the map in tilted 3D mode; the Earth imagery must look as realistic as possible."
> — channel owner, after reviewing the Uzbekistan master

- **High-resolution Earth, full-resolution rendering.** Use `assets/space/world_blue_marble_hi.png`
  (NASA Blue Marble 2002, 3840×1920 lossless PNG) — never the old 2048×1024 JPEG — and render the globe at
  `scale=1.0` (1920×1080) with `cv2.INTER_LANCZOS4` texture sampling, a mild clarity pass and an
  antialiased limb. Never upscale a 0.56× internal buffer.
- **One continuous perspective camera for the space → country flight.** Use `earth3d.EarthCam` +
  `earth3d.render_earth` (via `intro_outro.INTRO_KEYS` / `OUT_KEYS`) for the opening, first map beats and
  outro lift-off: a single perspective camera descends smoothly from deep space to an oblique, tilted 3D
  satellite view with a visible curved horizon. **No cuts, no crossfades, no flattening to a 2D map.**
  The camera keeps a gentle natural fly-over motion while the narration describes the country.
- **Geographically registered detail.** `earth3d.render_earth` blends NASA Blue Marble, drifting clouds and
  the local high-resolution Esri World Imagery mosaic by lon/lat as altitude drops — ground detail resolves
  naturally instead of snapping at a cut. Keep imagery natural: no cartoon country outlines on the hero
  space-to-map shot.
- **Real 3D satellite orbits.** Satellites live in inclined circular orbits centred on the Earth
  (`intro_outro.orbit_sats_3d` for the perspective camera, `space.orbit_sats` for screen-space globes).
  They are projected with perspective, scale with true distance, are smoothly occulted at the planet's limb,
  and fade only when receding far into the distance. **Never fade a satellite out in the middle of the frame.**
- **Cloud pipeline:** `tools/sync_assets.py --project <film>` must deliver `space/world_blue_marble_hi.png`
  and `scripts/earth3d.py`, `scripts/intro_outro.py`; `make_cues.py`, `audio_mix.py`, `ci/build.sh` unchanged.
