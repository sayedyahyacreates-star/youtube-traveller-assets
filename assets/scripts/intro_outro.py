
import math
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from geo import *  # noqa
from core import *  # noqa
import earth3d as e3d  # noqa

SPACE_ASSETS = ROOT / "assets" / "space"


# ------------------------------------------------------------------ unified perspective camera
# (t, lon, lat, log(h), pitch_rad, yaw_rad, fov_deg)
# One continuous camera flight from deep space to an oblique, tilted 3D satellite view of the
# country. No cuts, no crossfades, no flattening to a 2D map.
INTRO_KEYS = [(0.00, 72.0, 8.0, math.log(3.10), 0.16, -0.10, 48.0),
              (0.50, 78.0, 13.0, math.log(2.10), 0.26, -0.07, 48.0),
              (1.00, 84.0, 18.0, math.log(1.25), 0.40, -0.04, 48.0),
              (1.50, 88.0, 21.0, math.log(0.74), 0.54, -0.02, 48.0),
              (2.10, 90.0, 23.2, math.log(0.48), 0.62, 0.00, 48.0),
              (2.80, 90.3, 23.75, math.log(0.42), 0.64, 0.00, 48.0),
              (5.40, 90.8, 23.68, math.log(0.39), 0.62, 0.02, 48.0),
              (9.00, 91.2, 23.6, math.log(0.375), 0.605, 0.03, 48.0),
              (14.0, 91.5, 23.5, math.log(0.368), 0.60, 0.035, 48.0),
              (22.0, 91.95, 23.4, math.log(0.355), 0.585, 0.045, 48.0),
              (30.0, 92.4, 23.3, math.log(0.345), 0.57, 0.055, 48.0)]
OUT_START = 596.50
DURATION = 605.50
OUT_XF0, OUT_XF1 = OUT_START, OUT_START   # zero-length crossfade: continuous camera, no blend
OUT_KEYS = [(596.50, 92.6, 23.3, math.log(0.35), 0.57, 0.05, 48.0),
            (597.60, 90.0, 22.0, math.log(0.72), 0.54, 0.00, 48.0),
            (598.80, 84.0, 17.0, math.log(1.30), 0.41, -0.03, 48.0),
            (600.10, 74.0, 10.0, math.log(2.40), 0.27, -0.07, 48.0),
            (601.70, 56.0, 2.0, math.log(4.20), 0.18, -0.10, 48.0),
            (603.50, 38.0, -6.0, math.log(6.80), 0.14, -0.12, 48.0),
            (605.50, 28.0, -10.0, math.log(9.50), 0.12, -0.12, 48.0)]

CAM_CX, CAM_CY = 1170.0, 560.0


def _cam_from_keys(t, keys):
    v = [float(x) for x in catmull(keys, t)]
    return e3d.EarthCam(v[0], v[1], math.exp(v[2]), pitch=v[3], yaw=v[4], fov=v[5], cx=CAM_CX, cy=CAM_CY)


def intro_cam(t):
    return _cam_from_keys(max(0.0, min(t, 30.0)), INTRO_KEYS)


def outro_cam(t):
    return _cam_from_keys(max(OUT_START, min(t, DURATION)), OUT_KEYS)


def orbit_sats_3d(fr, cam, t, phase=0.6, alpha=1.0, n=3, s=1.0, seed=0):
    """Real 3D circular orbits projected through cam; smooth limb occultation and distance fade."""
    from space import draw_sat
    D = float(np.linalg.norm(cam.C))
    R_app = cam.focal / math.sqrt(max(D * D - 1.0, 1e-6))
    w = -cam.f
    r_orbs = (1.16, 1.30, 1.48, 1.24)
    incs = (0.86, -0.64, 1.22, -1.05)
    speeds = (0.38, -0.30, 0.24, 0.44)
    for k in range(n):
        i = (k + seed) % len(r_orbs)
        a = phase + t * speeds[i] + k * 2.13
        ro, inc = r_orbs[i], incs[i]
        ci, si = math.cos(inc), math.sin(inc)
        P = ro * (math.cos(a) * cam.r + math.sin(a) * (ci * cam.u + si * w))
        proj = cam.project(P)
        if proj is None:
            continue
        sx, sy, z, pxu = proj
        # smooth occultation when the line of sight grazes the planet limb
        v = P - cam.C
        A = float(np.dot(v, v))
        B = 2.0 * float(np.dot(cam.C, v))
        close = float(np.sqrt(max(0.0, float(np.dot(cam.C, cam.C)) - B * B / (4.0 * A))))
        limb = smooth(ramp(close, 0.992, 1.018))
        if limb <= 0.004:
            continue
        dist_fade = 1.0 - smooth(ramp(z, D * 2.4, D * 3.6))
        near_fade = smooth(ramp(z, 0.18, 0.75))
        # physical perspective scale: closer craft grow, receding craft shrink smoothly
        sc = s * 0.90 * (D / max(z, 0.05))
        sc = max(0.035, min(1.35, sc))
        aa = alpha * limb * dist_fade * near_fade
        if aa <= 0.004 or sc <= 0.045:
            continue
        ang = -26.0 + 15.0 * k + 9.0 * math.sin(a * 0.6 + k)
        beacon = 0.5 + 0.5 * math.sin(2 * math.pi * 1.35 * t + k * 1.7)
        beacon = max(0.0, beacon - 0.55) / 0.45
        draw_sat(fr, sx, sy, s=sc, ang=ang, alpha=aa, beacon=beacon, kind=k)


def intro_earth(t, sats=True):
    """Continuous space -> tilted 3D satellite view of Bangladesh (no cut, no crossfade)."""
    cam = intro_cam(t)
    fr = e3d.render_earth(cam, mosaic="bgd7", clouds=0.80, cloud_rot=0.0, atmo=1.0, glint=0.48, night=1.0)
    if sats:
        orbit_sats_3d(fr, cam, t, phase=0.55, alpha=1.0, n=3, s=1.05)
    return fr


def space_intro(t, map_only_fn=None):
    """Frame for the opening: one uninterrupted camera flight from space to the tilted 3D country map."""
    return intro_earth(max(0.0, t))


# ------------------------------------------------------------------ ending: tilted CTA map -> Earth -> Milky Way
MILKY = None
MILKY_S = 0.6667


@lru_cache(maxsize=2)
def _milky():
    global MILKY
    if MILKY is None:
        img = cv2.imread(str(SPACE_ASSETS / "milkyway.jpg"), cv2.IMREAD_COLOR)
        MILKY = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32)
    return MILKY


_GRID = None


def _grid():
    global _GRID
    if _GRID is None:
        _GRID = np.mgrid[0:H, 0:W].astype(np.float32)
    return _GRID


def milky_view(s, gcx, gcy):
    img = _milky()
    a = s * MILKY_S
    M = np.array([[a, 0, gcx - a * img.shape[1] / 2.0], [0, a, gcy - a * img.shape[0] / 2.0]], np.float32)
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    if s > 1.10:
        out = cv2.GaussianBlur(out, (0, 0), float((s - 1.08) * 5.2))
    return out


def outro_map():
    """Hero tilted-3D Earth frame under the CTA (identical camera to the outro lift-off)."""
    return cta_earth(OUT_START)


def cta_earth(t):
    """Slow, continuous tilted-3D Earth drift under the CTA, ending exactly on the outro start."""
    cam0 = outro_cam(OUT_START)
    u = max(0.0, OUT_START - t)
    # gentle drift that settles to zero at OUT_START so the lift-off has zero cut
    cam = e3d.EarthCam(cam0.lon - 0.22 * u, cam0.lat - 0.10 * u, cam0.h * (1.0 + 0.008 * u),
                       pitch=cam0.pitch, yaw=cam0.yaw - 0.004 * u, fov=cam0.fov, cx=CAM_CX, cy=CAM_CY)
    return e3d.render_earth(cam, mosaic="bgd7", clouds=0.80, cloud_rot=0.0, atmo=1.0, glint=0.48, night=1.0)


def space_outro(t, map_fr=None):
    """Continuous tilted 3D Earth pull-back into space, satellites on real orbits, Earth -> Milky Way."""
    if t < OUT_START:
        return map_fr
    cam = outro_cam(t)
    gl = e3d.render_earth(cam, mosaic="bgd7", clouds=0.80, cloud_rot=0.0, atmo=1.0, glint=0.48, night=1.0)
    sat_a = (1.0 - smooth(ramp(t, OUT_START + 4.2, OUT_START + 5.6)))
    if sat_a > 0.004:
        orbit_sats_3d(gl, cam, t, phase=1.35, alpha=sat_a, n=3, s=1.05, seed=1)

    D = float(np.linalg.norm(cam.C))
    R_app = cam.focal / math.sqrt(max(D * D - 1.0, 1e-6))

    # galaxy grows around Earth's position on an outer spiral arm of M101
    e = ease_io(ramp(t, OUT_START + 3.15, OUT_START + 6.05))
    s = 4.9 + (1.08 - 4.9) * e
    s *= 1.0 + 0.045 * ramp(t, OUT_START + 6.05, DURATION)
    gcx = 960.0 + (564.0 - 960.0) * s / 1.08
    gcy = 540.0 + (878.0 - 540.0) * s / 1.08
    milky = milky_view(s, gcx, gcy)
    ga = smooth(ramp(t, OUT_START + 3.00, OUT_START + 4.70))
    from space import space_frame
    space = space_frame()
    out = space * (1.0 - ga) + (space * 0.15 + milky * 1.0) * ga

    # geometric Earth disc mask so the globe's starfield never leaks into the galaxy
    yy, xx = _grid()
    rr_ = np.sqrt((xx - cam.cx) ** 2 + (yy - cam.cy) ** 2)
    _u = np.clip((rr_ - R_app * 0.985) / max(1.0, R_app * 0.06), 0, 1)
    kg = (1.0 - _u * _u * (3.0 - 2.0 * _u))[..., None]
    ea = 1.0 - smooth(ramp(t, OUT_START + 4.15, OUT_START + 5.35))
    out = out * (1 - ea * kg) + gl.astype(np.float32) * ea * kg

    # bright point + lens bloom once Earth has shrunk to a dot
    if t > OUT_START + 2.4:
        pr = max(1.6, min(9.0, R_app * 0.14))
        yy, xx = _grid()
        d2 = (xx - cam.cx) ** 2 + (yy - cam.cy) ** 2
        dot = (np.exp(-d2 / (2 * pr * pr)) * 1.25 + np.exp(-d2 / (2 * (pr * 4.6) ** 2)) * 0.30)
        dot *= smooth(ramp(t, OUT_START + 2.4, OUT_START + 3.4)) * (1.0 - 0.80 * smooth(ramp(t, OUT_START + 5.4, OUT_START + 7.2)))
        out = out + dot[..., None] * np.array([170, 210, 255], np.float32)

    fa = 1.0 - smooth(ramp(t, DURATION - 1.25, DURATION - 0.08))
    return np.clip(out * fa, 0, 255).astype(np.uint8)
