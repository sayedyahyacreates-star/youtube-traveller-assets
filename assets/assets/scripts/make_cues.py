#!/usr/bin/env python3
"""Collect the SFX cue sheet from the scene event registry (lkit.ev) into scripts/cues.py.

Every shot is evaluated near its start and near its end with lkit.RECORD=True so all
primitives that register cues (kicker/head/tile/badge/tag/arc/counter/stamp + custom pops)
report their events. Intro and galaxy-outro accents are appended by hand.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import lkit  # noqa: E402
from shots_a import SHOTS_A  # noqa: E402
from shots_b import SHOTS_B  # noqa: E402
from shots_c import SHOTS_C  # noqa: E402
from shots_d import SHOTS_D  # noqa: E402
from shots_e import SHOTS_E  # noqa: E402
from space import OUT_START, DURATION  # noqa: E402

SHOTS = sorted(SHOTS_A + SHOTS_B + SHOTS_C + SHOTS_D + SHOTS_E, key=lambda s: s[0])

# hand-written accents for the space intro and the Earth -> Milky Way outro
EXTRA = [
    # opening: thruster rumble + telemetry, Earth zoom -> tilted map -> settle
    (0.08, "thruster", -3.0), (0.16, "telemetry", -7.0), (0.80, "whoosh", -3.0), (1.12, "boom", -1.5),
    (1.55, "telemetry", -9.0), (2.08, "tick", -4.0),
    # ending: CTA map lifts off into Earth, satellites chirp, galaxy appears
    (OUT_START, "whoosh", -2.0), (OUT_START + 0.10, "thruster", -2.0), (OUT_START + 0.66, "boom", -1.5),
    (OUT_START + 3.20, "telemetry", -8.0), (OUT_START + 4.00, "chirp", -8.0), (OUT_START + 4.80, "chime", -5.0),
    (OUT_START + 6.10, "chime", -7.0), (OUT_START + 7.60, "swish", -8.0), (DURATION - 0.90, "tick", -9.0),
]


def main():
    lkit.RECORD = True
    for a, b, fn in SHOTS:
        if fn is None:
            continue
        for t in (a + 0.06, b - 0.05):
            ev_fn = fn
            ev_fn(t, t - a)
    got = set(lkit.EVENTS)
    lkit.RECORD = False
    for e in EXTRA:
        got.add((round(float(e[0]), 2), e[1], round(float(e[2]), 1)))
    cues = sorted(e for e in got if 0.0 <= e[0] <= DURATION and e[1] != "none")
    # de-duplicate near-identical events (same kind within 0.03 s): keep the louder one
    out = []
    last = {}
    for t, k, g in cues:
        prev = last.get(k)
        if prev is not None and abs(t - prev[0]) < 0.035:
            if g > prev[2]:
                out[out.index(prev)] = (t, k, g)
                last[k] = (t, k, g)
            continue
        last[k] = (t, k, g)
        out.append((t, k, g))
    out.sort()
    kinds = {}
    for _, k, _ in out:
        kinds[k] = kinds.get(k, 0) + 1
    with open(HERE / "cues.py", "w") as f:
        f.write('"""Auto-generated SFX cue sheet (time s, kind, gain trim dB). Regenerate with make_cues.py."""\n')
        f.write("CUES = [\n")
        for t, k, g in out:
            f.write(f'    ({t:.2f}, "{k}", {g}),\n')
        f.write("]\n")
    print("cues", len(out), kinds)


if __name__ == "__main__":
    main()
