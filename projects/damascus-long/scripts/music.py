#!/usr/bin/env python3
"""Original organic-cinematic score for the Damascus long-form film (reused series score generator). 100 BPM, D minor (pentatonic colour),
276 bars = 662.4 s. Synthesized in numpy: drone, evolving pads, sub, bass ostinato, kick/hats/toms,
hand drums, breathy flute phrases, plucked arpeggios, bells, braams and risers. Arranged in sections
that follow the chapter map of the film."""
from __future__ import annotations

import math
import time
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "music"
OUT.mkdir(exist_ok=True)
SR = 48000
BPM = 100.0
BEAT = 60.0 / BPM
BAR = BEAT * 4
NBARS = 276
TOTAL = NBARS * BAR          # 662.4 s
_SB = lambda b: min(NBARS, int(round(b * NBARS / 260.0)))   # China bar landmark -> Uzbekistan bar
N = int(round(TOTAL * SR))
L = np.zeros(N, np.float32)
R = np.zeros(N, np.float32)


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def add(sig, t, gl=1.0, gr=1.0):
    i = int(round(t * SR))
    if i < 0:
        sig = sig[-i:]; i = 0
    if i >= N:
        return
    n = min(len(sig), N - i)
    if n <= 0:
        return
    L[i:i + n] += sig[:n] * gl
    R[i:i + n] += sig[:n] * gr


def add_st(sigl, sigr, t):
    i = int(round(t * SR))
    if i < 0:
        sigl = sigl[-i:]; sigr = sigr[-i:]; i = 0
    if i >= N:
        return
    n = min(len(sigl), len(sigr), N - i)
    if n <= 0:
        return
    L[i:i + n] += sigl[:n]
    R[i:i + n] += sigr[:n]


# ================================================================== instruments
def pad_chord(notes, dur, amp):
    n = int((dur + 1.0) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.clip(np.minimum(t / 0.55, 1.0), 0, 1) * np.clip((dur + 0.95 - t) / 0.95, 0, 1)
    env = env ** 1.3
    outl = np.zeros(n, np.float32); outr = np.zeros(n, np.float32)
    for j, note in enumerate(notes):
        f = midi(note)
        K = int(max(3, min(22, 1700.0 / f)))
        for ch in (0, 1):
            det = -0.0028 if ch == 0 else 0.0028
            ph = 2 * np.pi * f * (1 + det) * t + 0.3 * np.sin(2 * np.pi * 0.17 * t + j * 1.1 + ch) + 0.5 * j
            v = np.zeros(n, np.float32)
            for k in range(1, K + 1):
                v += np.sin(k * ph + 0.45 * k) / (k ** 1.75)
            v *= 0.85 + 0.15 * np.sin(2 * np.pi * (0.06 + 0.011 * j) * t + j)
            if ch == 0:
                outl += v
            else:
                outr += v
    g = amp * env / np.sqrt(max(1, len(notes)))
    return outl * g, outr * g


def sub_note(f, dur, amp):
    n = int((dur + 0.8) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.clip(np.minimum(t / 0.25, 1.0), 0, 1) * np.clip((dur + 0.78 - t) / 0.78, 0, 1)
    v = np.sin(2 * np.pi * f * t) + 0.30 * np.sin(2 * np.pi * 2 * f * t + 0.5) + 0.08 * np.sin(2 * np.pi * 3 * f * t + 1.1)
    return (v * env * amp).astype(np.float32)


def bass_pluck(f, dur, amp, bright=1.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.minimum(t / 0.005, 1.0) * np.exp(-t * 9.5)
    fcur = f * (1 + 0.035 * np.exp(-t * 55))
    ph = 2 * np.pi * np.cumsum(fcur) / SR
    v = np.sin(ph) + 0.44 * bright * np.sin(2 * ph + 0.3) * np.exp(-t * 15) + 0.22 * bright * np.sin(3 * ph) * np.exp(-t * 23)
    v += 0.12 * bright * np.sin(4 * ph) * np.exp(-t * 32)
    return (v * env * amp).astype(np.float32)


def arp_pluck(f, dur, amp, soft=0.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.minimum(t / (0.006 if soft else 0.003), 1.0) * np.exp(-t * (11.0 if soft else 17.0))
    ph = 2 * np.pi * f * t
    v = np.sin(ph) + 0.48 * np.sin(2 * ph + 0.2) + 0.26 * np.sin(3 * ph + 0.5) * np.exp(-t * 8) + 0.14 * np.sin(5 * ph) * np.exp(-t * 22)
    return (v * env * amp).astype(np.float32)


def kick(amp, f0=105.0, f1=44.0, dur=0.36, decay=13.0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 28)
    ph = 2 * np.pi * np.cumsum(f) / SR
    v = np.sin(ph) * np.exp(-t * decay) + 0.24 * np.exp(-t * 170) * np.sin(2 * np.pi * 2100 * t)
    return (v * amp).astype(np.float32)


def hat(amp, dur=0.045, decay=75.0, seed=0):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(seed)
    noise = np.diff(rng.normal(0, 1, n).astype(np.float32), prepend=0.0)
    noise = np.diff(noise, prepend=0.0)
    noise = np.diff(noise, prepend=0.0)
    return (noise * np.exp(-t * decay) * amp).astype(np.float32)


def clap(amp, seed=3, dur=0.22):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(seed)
    x = rng.normal(0, 1, n).astype(np.float32)
    x = np.convolve(x, np.ones(5) / 5, mode="same")
    env = np.zeros(n, np.float32)
    for dd in (0.0, 0.011, 0.024):
        i = int(dd * SR)
        env[i:] += np.exp(-(t[: n - i]) * 42) * 0.6
    env += np.exp(-t * 18) * 0.5
    return (x * env * amp).astype(np.float32)


def bell(f, dur, amp):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    v = (np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2)
         + 0.42 * np.sin(2 * np.pi * 2.005 * f * t + 0.4) * np.exp(-t * 3.4)
         + 0.20 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 5.2)
         + 0.10 * np.sin(2 * np.pi * 4.2 * f * t) * np.exp(-t * 8.0))
    env = np.minimum(t / 0.004, 1.0)
    return (v * env * amp).astype(np.float32)


def braam(f, dur, amp):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.minimum(t / 0.035, 1.0) * np.exp(-t * 1.3)
    v = np.zeros(n, np.float32)
    for k in range(1, 16):
        v += np.sin(2 * np.pi * f * k * t + 0.2 * k) * np.exp(-t * (1.5 + 0.18 * k)) / (k ** 0.85)
    sub = np.sin(2 * np.pi * (f * 0.5) * t) * np.exp(-t * 1.1) * 0.8
    return ((v * 0.55 + sub) * env * amp).astype(np.float32)


def tom(amp, f0=120.0, f1=62.0, dur=0.35):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f = f1 + (f0 - f1) * np.exp(-t * 18)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return ((np.sin(ph) * np.exp(-t * 11) + 0.1 * np.random.default_rng(int(f0)).normal(0, 1, n) * np.exp(-t * 60)) * amp).astype(np.float32)


def riser(dur, amp, seed=7):
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    rng = np.random.default_rng(seed)
    x = rng.normal(0, 1, n).astype(np.float32)
    hp = np.diff(x, prepend=0.0)
    hp2 = np.diff(hp, prepend=0.0)
    env = (t / dur) ** 2.4
    tone = np.sin(2 * np.pi * (220 + 660 * (t / dur) ** 3) * t) * 0.25
    return ((hp * 0.5 + hp2 * 0.5 + tone) * env * amp).astype(np.float32)


def flute(f, dur, amp, seed=0, vib=5.1, vib_depth=0.010, breath=0.085, scoop=0.028):
    """Soft bansuri-like flute: sine + 2nd/3rd harmonics, breath noise, late vibrato, pitch scoop."""
    n = int((dur + 0.30) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.clip(t / 0.085, 0, 1) ** 1.3 * np.clip((dur + 0.26 - t) / 0.26, 0, 1) ** 1.2
    vdepth = vib_depth * np.clip((t - 0.20) / 0.38, 0, 1)
    fcur = f * (1 + vdepth * np.sin(2 * np.pi * vib * t + 0.7) + scoop * np.exp(-t * 20))
    ph = 2 * np.pi * np.cumsum(fcur) / SR
    v = np.sin(ph) + 0.30 * np.sin(2 * ph + 0.4) * np.exp(-t * 1.4) + 0.09 * np.sin(3 * ph + 0.9) * np.exp(-t * 3.2)
    rng = np.random.default_rng(seed + 991)
    nz = rng.normal(0, 1, n).astype(np.float32)
    br = np.diff(nz, prepend=0.0)
    k = 10
    br = np.convolve(br, np.ones(k, dtype=np.float32) / k, mode="same")
    br *= (0.30 + 0.70 * np.exp(-t * 2.6))
    return ((v * 0.88 + breath * 5.0 * br) * env * amp).astype(np.float32)


def tabla(amp, f=146.0, dur=0.24, bend=1.08, bright=0.45, seed=0):
    """Hand-drum hit: pitched membrane with a fast glide, inharmonic overtone and a short slap."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    fcur = f * (1 + (bend - 1) * np.exp(-t * 40))
    ph = 2 * np.pi * np.cumsum(fcur) / SR
    v = np.sin(ph) * np.exp(-t * 15) + 0.46 * np.sin(2 * np.pi * f * 2.03 * t + 0.3) * np.exp(-t * 27) * bright
    v += 0.22 * np.sin(2 * np.pi * f * 3.08 * t) * np.exp(-t * 42) * bright
    rng = np.random.default_rng(seed)
    nz = rng.normal(0, 1, n).astype(np.float32)
    click = np.diff(nz, prepend=0.0) * np.exp(-t * 150) * 0.35
    return ((v + click) * amp).astype(np.float32)


def add_tanpura(t0, t1, amp=0.05, seed=4, chunk=6.0):
    """Tanpura-like drone: four strings, shimmering harmonics, slow amplitude blooms. Continuous."""
    rng = np.random.default_rng(seed)
    strings = [(73.42, 1.00), (110.0, 0.55), (146.83, 0.42), (220.0, 0.20)]
    H = 10
    amps = rng.uniform(0.55, 1.0, (len(strings), H)).astype(np.float32)
    phs = rng.uniform(0, 6.28, (len(strings), H)).astype(np.float32)
    n1 = min(N, int(t1 * SR))
    tt = t0
    while tt * SR < n1:
        i0 = int(round(tt * SR))
        n = min(int(chunk * SR), n1 - i0)
        if n <= 0:
            break
        t = (i0 + np.arange(n, dtype=np.float32)) / SR
        l = np.zeros(n, np.float32); r = np.zeros(n, np.float32)
        for si, (f, a) in enumerate(strings):
            for k in range(1, H + 1):
                fk = f * k * (1 + 0.0005 * k)
                if fk > 4200:
                    break
                am = 0.70 + 0.30 * np.sin(2 * np.pi * (0.061 + 0.012 * k + 0.027 * si) * t + phs[si, k - 1] + si)
                sig = a * amps[si, k - 1] / (k ** 1.35) * am
                w = np.sin(2 * np.pi * fk * t + phs[si, k - 1])
                pan = 0.20 * math.sin(si * 1.3 + 0.4)
                l += sig * w * (0.62 + pan)
                r += sig * w * (0.62 - pan)
        # short cross-fades on chunk seams (1.5 ms) avoid clicks
        m = min(72, n // 2)
        if m > 0:
            ramp = np.linspace(0, 1, m, dtype=np.float32)
            l[:m] *= ramp; r[:m] *= ramp
            l[-m:] *= ramp[::-1]; r[-m:] *= ramp[::-1]
        L[i0:i0 + n] += l * amp
        R[i0:i0 + n] += r * amp
        tt += n / SR


# ================================================================== harmony / arrangement
BAR2 = BAR * 2


def _sec(n, *prog):
    """n two-bar pairs cycling through a progression."""
    return [prog[i % len(prog)] for i in range(n)]


# 130 two-bar pairs (each pair = 4.8 s). Section lengths follow the China chapter map:
#   p0-2 intro | p3-11 hook | p12-18 size | p19-30 climate | p31-41 resources | p42-52 culture/beliefs
#   p53-59 governance/digital | p60-63 the question | p64-81 quality of life / loves / struggles
#   p82-91 struggles -> who wants | p92-97 who wants / who doesn't | p98-107 map & route (Wakhan)
#   p108-121 hypothetical route | p122-124 final question | p125-126 CTA | p127-129 galaxy outro
CH_OLD = (
    _sec(3, "Dm", "Dm", "Bb")                                         # p0-2 intro
    + _sec(9, "Dm", "F", "C", "Dm", "Bb", "Gm", "Dm", "A", "Bb")      # p3-11 hook
    + _sec(7, "Dm", "F", "C", "Gm", "Bb", "A", "Dm")                  # p12-18 size / Heihe line
    + _sec(6, "Dm", "Bb", "F", "Gm", "Dm", "A")                       # p19-24 western fortress
    + _sec(6, "Dm", "Bb", "F", "C", "Gm", "A")                        # p25-30 Mohe / heat / Hainan
    + _sec(4, "Dm", "Bb", "F", "C")                                   # p31-34 mines
    + _sec(4, "Gm", "Dm", "Bb", "A")                                  # p35-38 rare earths / factory
    + _sec(3, "Dm", "F", "C")                                         # p39-41 inventions / EVs
    + _sec(4, "Dm", "C", "Bb", "F")                                   # p42-45 shared roots
    + _sec(3, "Gm", "Dm", "A")                                        # p46-48 56 ethnic groups
    + _sec(4, "Dm", "Bb", "F", "C")                                   # p49-52 religions
    + _sec(3, "Dm", "A", "Gm")                                        # p53-55 governance / registration
    + _sec(4, "Bb", "F", "C", "Dm")                                   # p56-59 digital platforms
    + _sec(4, "Dm", "Bb", "Gm", "A")                                  # p60-63 the central question
    + _sec(3, "Bb", "F", "C")                                         # p64-66 HDI
    + _sec(5, "Dm", "C", "Bb", "F", "Gm")                             # p67-71 GDP / comparisons
    + _sec(4, "F", "C", "Dm", "Bb")                                   # p72-75 daily life / loves
    + _sec(4, "Dm", "Bb", "F", "C")                                   # p76-79 convenience
    + _sec(2, "Gm", "A")                                              # p80-81 culinary
    + _sec(4, "Dm", "A", "Gm", "Bb")                                  # p82-85 struggles
    + _sec(3, "F", "C", "Dm")                                         # p86-88 ageing / rural lag
    + _sec(2, "Bb", "A")                                              # p89-90 history hard times
    + _sec(1, "Dm")                                                   # p91 stability / savings
    + _sec(2, "Bb", "F")                                              # p92-93 who wants
    + _sec(3, "Dm", "Gm", "A")                                        # p94-96 who doesn't
    + _sec(5, "Dm", "Bb", "F", "C", "Gm")                             # p97-101 coast / Malacca
    + _sec(2, "Dm", "A")                                              # p102-103 diversify
    + _sec(3, "Bb", "Gm", "Dm")                                       # p104-106 Wakhan
    + _sec(2, "Gm", "A")                                              # p107-108 hypothetical
    + _sec(4, "Dm", "Bb", "F", "C")                                   # p109-112 hypothesis / land bridge
    + _sec(4, "Gm", "Dm", "Bb", "A")                                  # p113-116 land bridge / Afghanistan
    + _sec(3, "Dm", "F", "C")                                         # p117-119 Afghanistan / junction
    + _sec(3, "Bb", "F", "A")                                         # p120-122 passes / every economy
    + _sec(3, "Dm", "Bb", "Gm")                                       # p123-125 final question
    + _sec(2, "F", "C")                                               # p126-127 CTA
    + _sec(2, "Dm", "Dm")                                             # p127-129 outro pads
)
assert len(CH_OLD) == 130, len(CH_OLD)
CH = [CH_OLD[min(129, int(b * 130 / 138))] for b in range(NBARS // 2)]
assert len(CH) == NBARS // 2, len(CH)

PAD = {
    "Dm": [38, 45, 50, 53, 57], "Bb": [34, 41, 46, 50, 53], "Gm": [43, 50, 55, 58, 62],
    "C": [36, 43, 48, 52, 55], "F": [41, 48, 53, 57, 60], "A": [33, 40, 45, 49, 52],
}
SUB = {"Dm": 26, "Bb": 34, "Gm": 31, "C": 36, "F": 29, "A": 33}
ROOT2 = {"Dm": 38, "Bb": 46, "Gm": 43, "C": 48, "F": 41, "A": 45}
ARP = {
    "Dm": [74, 77, 81, 86, 81, 77, 74, 77], "Bb": [74, 77, 82, 86, 82, 77, 74, 70],
    "Gm": [74, 79, 82, 86, 82, 79, 74, 79], "C": [72, 76, 79, 84, 79, 76, 72, 76],
    "F": [72, 77, 81, 84, 81, 77, 72, 77], "A": [73, 76, 81, 85, 81, 76, 73, 69],
}
MOTIF = {"Dm": [74, 77, 81], "Bb": [74, 77, 82], "Gm": [74, 79, 82], "C": [72, 76, 79], "F": [72, 77, 81], "A": [73, 76, 81]}

# groove map (bar numbers, which track the chapter map at 2.4 s per bar):
# 0 intro/ambient, 1 half-time pulse, 2 full groove, 3 driving 16th groove, 4 breakdown (no kit)
_GROOVE_RUNS = [
    (0, 6, 0), (6, 10, 1), (10, 20, 3), (20, 24, 1),                 # hook 0-57.6 s
    (24, 30, 2), (30, 34, 1), (34, 38, 2),                           # size / Heihe line
    (38, 44, 3), (44, 48, 2), (48, 54, 1), (54, 58, 3), (58, 62, 2),  # climate: west / Mohe / heat / Hainan
    (62, 70, 2), (70, 78, 3), (78, 84, 2),                           # resources
    (84, 92, 2), (92, 98, 4), (98, 106, 2),                          # culture / ethnic groups / religions
    (106, 112, 1), (112, 120, 3),                                    # governance / digital
    (120, 128, 4),                                                   # the central question
    (128, 134, 2), (134, 144, 3), (144, 152, 2), (152, 160, 3), (160, 164, 2),  # numbers / loves
    (164, 172, 2), (172, 178, 1), (178, 182, 4), (182, 184, 2),      # struggles
    (184, 188, 2), (188, 192, 1), (192, 196, 2),                     # who wants / who doesn't
    (196, 206, 3), (206, 208, 2), (208, 212, 4), (212, 216, 1),      # map & route / Wakhan
    (216, 222, 2), (222, 230, 3), (230, 238, 2), (238, 244, 3),      # hypothetical route
    (244, 250, 4), (250, 254, 1), (254, 260, 0),                     # final question / CTA / outro
]
GROOVE = [0] * NBARS
for a, b, g in _GROOVE_RUNS:
    for k in range(_SB(a), min(_SB(b), NBARS)):
        if g == 23:
            GROOVE[k] = 2 if k % 2 == 0 else 3
        else:
            GROOVE[k] = g

_PG_B = [_SB(b) for b in [0, 6, 10, 20, 24, 30, 34, 38, 44, 48, 54, 58, 62, 70, 78, 84, 92, 98, 106, 112, 120, 128, 134, 144, 152, 160, 164, 172, 178, 182, 184, 192, 196, 206, 212, 216, 222, 230, 238, 244, 250, 254, 260]]
_PG_B[-1] = NBARS
_PG_V = [0.50, 0.56, 0.64, 0.70, 0.76, 0.84, 0.80, 0.86, 0.90, 0.94, 0.84, 0.90, 0.92, 0.94, 0.96, 0.88, 0.84, 0.90, 0.94, 0.96, 0.80, 0.88, 0.94, 0.98, 0.94, 0.90, 0.94, 0.96, 0.90, 0.86, 0.90, 0.94, 0.96, 0.98, 0.86, 0.82, 0.94, 0.98, 1.00, 0.96, 0.90, 0.86, 0.62]
_DR_B = [_SB(b) for b in [0, 6, 10, 20, 24, 30, 34, 38, 44, 48, 54, 58, 62, 70, 78, 84, 92, 98, 106, 112, 120, 128, 134, 144, 152, 160, 164, 172, 178, 182, 184, 188, 192, 196, 206, 208, 212, 216, 222, 230, 238, 244, 250, 254, 260]]
_DR_B[-1] = NBARS
_DR_V = [0.70, 0.78, 0.86, 0.92, 0.94, 0.94, 0.92, 0.94, 0.94, 0.96, 0.88, 0.94, 0.94, 0.98, 1.00, 0.94, 0.90, 0.94, 0.94, 1.00, 0.86, 0.94, 1.00, 1.00, 0.96, 0.94, 0.96, 0.98, 0.90, 0.92, 0.94, 0.92, 0.98, 1.00, 0.98, 0.90, 0.94, 0.98, 1.00, 0.98, 0.94, 0.98, 0.94, 0.88, 0.80]

t_start = time.time()
# continuous tanpura drone (D) under the whole film
add_tanpura(0.0, TOTAL, amp=0.052)
# slow swelling second drone an octave up appears in reflective sections
for (a, b) in ((0, 24), (84, 98), (120, 128), (244, 260)):
    add_tanpura(_SB(a) * BAR, min(TOTAL, _SB(b) * BAR), amp=0.022, seed=9 + a)

# ---------------- pads + subs (2-bar units) ----------------
for p in range(138):
    b0 = p * 2
    ch = CH[p]
    t0 = b0 * BAR
    pg = float(np.interp(b0, _PG_B, _PG_V))
    notes = PAD[ch]
    if b0 >= 259:
        notes = notes + [notes[-1] + 12]          # airy octave lift for the final question / CTA / outro
    pl, pr = pad_chord(notes, BAR2 + 0.2, 0.086 * pg)
    add_st(pl, pr, t0 - 0.18)
    add(sub_note(midi(SUB[ch]), BAR2, 0.150 * (0.8 if p < 1 else 1.0)), t0 - 0.1)

# ---------------- rhythm section ----------------
for b in range(NBARS):
    ch = CH[b // 2]
    t0 = b * BAR
    g = GROOVE[b]
    # bass ostinato 8ths
    offs = [0, 0, 7, 0, 0, 12, 0, 7] if g in (2, 3) else [0, 0, 0, 7, 0, 0, 7, 0]
    vels = [1.0, 0.48, 0.82, 0.56, 0.92, 0.52, 0.84, 0.60]
    for e in range(8):
        if g in (0, 4) and e in (1, 2, 3, 4, 5, 6):
            continue
        if g == 1 and e in (1, 5):
            continue
        note = ROOT2[ch] + offs[e]
        sig = bass_pluck(midi(note), 0.32, 0.25 * vels[e] * (0.6 + 0.14 * g), bright=1.0 if g >= 2 else 0.7)
        pan = 0.5 + 0.08 * np.sin(e * 0.9 + b * 0.4)
        add(sig, t0 + e * BEAT * 0.5, gl=math.cos(pan * math.pi / 2), gr=math.sin(pan * math.pi / 2))
    # kit
    if g == 0:
        if b in (1, 3):
            for e in (0, 2, 4, 6):
                add(hat(0.026, seed=200 + e), t0 + e * BEAT * 0.5, gl=0.8, gr=1.1)
    elif g == 1:
        for beat, a in ((0, 0.48), (2, 0.40)):
            add(kick(a), t0 + beat * BEAT)
        for e in range(8):
            add(hat(0.024 * (1.0 if e % 2 == 0 else 0.55), seed=b * 8 + e), t0 + e * BEAT * 0.5, gl=0.8, gr=1.15)
    elif g == 4:
        pass
    else:
        for beat, a in ((0, 0.60), (1, 0.32 if g == 3 else 0.0), (2, 0.54), (3, 0.28 if (g == 3 and b % 2 == 1) else 0.0)):
            if beat == 1 and b % 2 == 0 and g == 3:
                continue
            if a > 0:
                add(kick(a), t0 + beat * BEAT)
        if b % 8 == 0 and b >= 30:
            add(kick(0.44, f0=78, f1=36, dur=0.5, decay=8.0), t0)
            add(tom(0.18, 130, 68), t0 + 3.5 * BEAT)
        if g >= 3:
            add(clap(0.14, seed=b), t0 + BEAT, gl=0.85, gr=1.1)
            add(clap(0.14, seed=b + 50), t0 + 3 * BEAT, gl=1.1, gr=0.85)
        hcnt = 16 if g >= 3 else 8
        for e in range(hcnt):
            tt = t0 + e * BEAT * 0.25 if hcnt == 16 else t0 + e * BEAT * 0.5
            hv = (1.0 if e % (4 if hcnt == 16 else 2) == 0 else 0.50) * (0.86 + 0.14 * min(1, b / 24))
            hv *= 1.0 if e % 2 == 0 else 0.7
            add(hat(0.032 * hv, seed=b * 16 + e, decay=60 + 20 * (e % 3)), tt, gl=0.75, gr=1.2)
    # hand drums (tabla-like) — the organic pulse of the score
    if g in (2, 3, 23):
        pat = [(0.0, 96.0, 1.00, 1.10, 0.30), (0.5, 152.0, 0.46, 0.93, 0.55), (1.0, 128.0, 0.60, 1.05, 0.45),
               (1.5, 176.0, 0.42, 0.95, 0.50), (2.5, 132.0, 0.52, 1.06, 0.45), (3.0, 96.0, 0.72, 1.10, 0.30),
               (3.5, 164.0, 0.44, 0.94, 0.55)]
        if g == 3:
            pat += [(0.75, 188.0, 0.30, 0.95, 0.6), (2.25, 110.0, 0.42, 1.08, 0.4), (2.75, 188.0, 0.28, 0.95, 0.6)]
        if b % 4 == 3:
            pat = [(x, f, a * 1.15, bd, br) for (x, f, a, bd, br) in pat]
        for e, f, a, bd, br in pat:
            sig = tabla(0.115 * a, f=f, dur=0.26 if f < 140 else 0.20, bend=bd, bright=br, seed=b * 7 + int(e * 4))
            pan = 0.5 + 0.24 * (0.5 if f < 140 else -0.5)
            add(sig, t0 + e * BEAT, gl=math.cos(pan * math.pi / 2) * 1.15, gr=math.sin(pan * math.pi / 2) * 1.15)
    elif g == 4:
        # breakdown: sparse hand-drum cycle + soft shaker
        for e, f, a, bd, br in ((0.0, 96.0, 0.9, 1.10, 0.3), (1.5, 170.0, 0.45, 0.94, 0.5), (2.0, 128.0, 0.55, 1.05, 0.4), (3.5, 160.0, 0.40, 0.95, 0.5)):
            sig = tabla(0.10 * a, f=f, dur=0.26, bend=bd, bright=br, seed=b * 5 + int(e * 2))
            add(sig, t0 + e * BEAT, gl=0.8, gr=1.0)
        for e in range(8):
            add(hat(0.016 * (1.0 if e % 2 == 0 else 0.5), seed=b * 8 + e, decay=90), t0 + e * BEAT * 0.5, gl=0.7, gr=1.2)
    elif g == 1 and b >= _SB(250):
        for e, f, a, bd, br in ((0.0, 96.0, 0.8, 1.08, 0.3), (2.0, 128.0, 0.45, 1.04, 0.4)):
            add(tabla(0.09 * a, f=f, dur=0.28, bend=bd, bright=br, seed=b + int(e)), t0 + e * BEAT, gl=0.85, gr=1.0)
    # santoor-style arpeggio layer from bar 8 on (softer in ambient sections)
    if b >= 8 and (g >= 2 or g == 4):
        seq = ARP[ch]
        if g == 4:
            steps = [(0, 0.0), (2, 0.8), (4, 1.0), (6, 0.55)]           # half-time feel
            for s, a in steps:
                sig = arp_pluck(midi(seq[s % 8] + 12), 0.5, 0.040 * a, soft=1.0)
                pan = 0.5 + 0.30 * math.sin(s * 1.3 + b * 0.5)
                add(sig, t0 + s * BEAT * 0.5, gl=math.cos(pan * math.pi / 2), gr=math.sin(pan * math.pi / 2))
        else:
            for s in range(16):
                if g == 3 and s % 2 == 1:
                    continue
                if g == 2 and s % 2 == 1 and b % 2 == 0:
                    continue
                note = seq[s % 8] + (12 if (g == 3 and s in (6, 14)) else 0)
                sig = arp_pluck(midi(note), 0.26, 0.048 * (0.9 + 0.1 * (s % 4 == 0)))
                pan = 0.5 + 0.30 * math.sin(s * 1.3 + b * 0.5)
                add(sig, t0 + s * BEAT * 0.25, gl=math.cos(pan * math.pi / 2), gr=math.sin(pan * math.pi / 2))
    # bell motif every 2 bars (sparser in driving sections)
    if b % 2 == 0 and not (g == 3 and b % 4 == 2):
        notes = MOTIF[ch]
        for k, (off, amp) in enumerate(((0.5, 0.056), (1.0, 0.044), (1.5, 0.050))):
            sig = bell(midi(notes[k] + (12 if b >= 8 else 0)), 2.4, amp * (0.85 if b < 4 else 1.0))
            tt = t0 + off * BEAT
            add(sig, tt, gl=0.85, gr=1.0)
            add(sig, tt + 0.30, gl=0.32, gr=0.40)
            add(sig, tt + 0.60, gl=0.16, gr=0.10)

# ---------------- flute phrases (bansuri-like lead) ----------------
_P1 = [(0.0, 74, 2.0), (2.0, 77, 1.0), (3.0, 81, 1.0), (4.0, 79, 1.5), (5.5, 77, 0.5), (6.0, 74, 2.0)]
_P2 = [(0.5, 81, 1.5), (2.0, 84, 1.0), (3.0, 82, 1.5), (4.5, 81, 0.5), (5.0, 77, 1.0), (6.0, 74, 2.0)]
_P3 = [(0.0, 69, 2.0), (2.0, 74, 2.0), (4.0, 77, 1.0), (5.0, 79, 1.0), (6.0, 81, 2.0)]
_P4 = [(0.0, 86, 1.5), (1.5, 84, 1.0), (2.5, 81, 1.0), (3.5, 79, 1.5), (5.0, 77, 1.0), (6.0, 74, 2.0)]
_P5 = [(0.0, 74, 1.0), (1.0, 77, 1.0), (2.0, 79, 1.5), (3.5, 81, 0.5), (4.0, 79, 1.0), (5.0, 77, 1.0), (6.0, 74, 2.0)]
FLUTE = [
    (2, _P5, 0.90), (5, _P1, 0.85),
    (28, _P1, 0.92), (30, _P3, 0.92), (32, _P5, 0.88),                   # Heihe line mystery
    (48, _P3, 0.90), (50, _P1, 0.85), (56, _P2, 0.88),                   # Mohe cold / heat
    (86, _P1, 0.92), (88, _P5, 0.90), (90, _P4, 0.88),                   # shared roots
    (94, _P3, 0.88), (96, _P1, 0.86),                                    # 56 ethnic groups
    (100, _P2, 0.86), (102, _P5, 0.86), (104, _P1, 0.88),                # religions
    (121, _P3, 0.95), (123, _P1, 0.95), (125, _P5, 0.92), (127, _P4, 0.92),  # the central question
    (170, _P3, 0.86), (172, _P5, 0.84), (176, _P1, 0.86), (179, _P3, 0.88),  # struggles / hard times
    (182, _P2, 0.86), (184, _P1, 0.90), (186, _P4, 0.88),                # stability -> who wants
    (206, _P3, 0.90), (209, _P1, 0.92), (211, _P5, 0.92),                # Malacca -> Wakhan
    (214, _P3, 0.88), (218, _P2, 0.88), (222, _P1, 0.88), (226, _P5, 0.90), (230, _P4, 0.90),
    (236, _P2, 0.90), (240, _P3, 0.92),                                  # Afghanistan -> passes
    (246, _P3, 0.98), (248, _P1, 0.96), (250, _P5, 0.92),                # final question
    (253, _P2, 0.86),                                                    # CTA
    (256, _P1, 0.94), (258, _P5, 0.90), (260, _P3, 0.82),                # galaxy outro
]
for k, (b0, ph, a) in enumerate(FLUTE):
    for off, nt, db in ph:
        tt = _SB(b0) * BAR + off * BEAT
        if tt >= TOTAL - 0.6:
            continue
        dur = min(db * BEAT, TOTAL - 0.35 - tt)
        sig = flute(midi(nt), dur, 0.085 * a, seed=k * 31 + nt, breath=0.085 if b0 >= 63 else 0.06)
        add(sig, tt, gl=0.80, gr=0.98)
        # short airy echo
        add(flute(midi(nt), dur * 0.9, 0.020 * a, seed=k * 17 + nt, breath=0.02), tt + 0.33, gl=0.30, gr=0.50)

# ---------------- section braams + risers ----------------
for b, amp in ((0, 0.20), (6, 0.24), (10, 0.26), (20, 0.26), (24, 0.24), (30, 0.26), (34, 0.24), (38, 0.28),
               (44, 0.24), (48, 0.22), (54, 0.26), (58, 0.24), (62, 0.26), (70, 0.28), (78, 0.24), (84, 0.24),
               (92, 0.26), (98, 0.24), (106, 0.24), (112, 0.28), (120, 0.28), (128, 0.24), (134, 0.28),
               (144, 0.24), (152, 0.28), (160, 0.24), (164, 0.26), (172, 0.24), (178, 0.26), (182, 0.26),
               (184, 0.24), (188, 0.26), (192, 0.24), (196, 0.30), (206, 0.24), (208, 0.30), (212, 0.24),
               (216, 0.30), (222, 0.28), (230, 0.28), (238, 0.30), (244, 0.32), (250, 0.28), (254, 0.24),
               (257, 0.22)):
    bb = _SB(b)
    ch = CH[min(bb // 2, len(CH) - 1)]
    sig = braam(midi(ROOT2[ch] - 12), 2.8, amp)
    add(sig, bb * BAR, gl=0.92, gr=0.92)
for b in (4, 8, 18, 22, 28, 32, 36, 42, 46, 52, 56, 60, 68, 76, 82, 90, 96, 104, 110, 118, 126, 132, 142, 150,
          158, 162, 170, 176, 180, 186, 190, 194, 204, 210, 214, 220, 228, 236, 242, 248, 252, 256):
    bb = _SB(b)
    sig = riser(2.40, 0.10 if b in (10, 38, 70, 112, 152, 196, 222, 238, 244) else 0.085, seed=b)
    add(sig, bb * BAR, gl=0.85, gr=1.0)
    add(sig, bb * BAR + 0.01, gl=0.2, gr=0.8)

# final chord tail: Dm pads sounding (pair 95), soft high bells + sub for the galaxy fade-out
tail_t = _SB(256) * BAR
add(bell(midi(86), 2.6, 0.080), tail_t + 0.25, gl=0.9, gr=0.9)
add(bell(midi(81), 2.4, 0.058), tail_t + 0.80, gl=0.8, gr=1.0)
add(bell(midi(74), 2.6, 0.050), tail_t + 1.40, gl=1.0, gr=0.8)
add(sub_note(midi(26), 3.4, 0.14), tail_t - 0.05)

# global envelope
t = np.arange(N, dtype=np.float32) / SR
env = np.clip(t / 0.6, 0, 1) ** 1.3 * np.clip((TOTAL - t) / 2.0, 0, 1) ** 1.4
st = np.stack([L * env, R * env], axis=1)
peak = float(np.abs(st).max())
st = st / max(peak, 1e-9) * 0.80
st = np.tanh(st * 1.15) / 1.15
pcm = (np.clip(st, -1, 1) * 32767.0).astype("<i2")
with wave.open(str(OUT / "music.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("music.wav", round(N / SR, 2), "s", "peak", round(float(np.abs(st).max()), 3), "built in", round(time.time() - t_start, 1), "s")
