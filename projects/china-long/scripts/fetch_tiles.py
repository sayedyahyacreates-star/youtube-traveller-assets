#!/usr/bin/env python3
"""Fetch ESRI World Imagery tiles and build mosaics for the China long-form film."""
from __future__ import annotations

import concurrent.futures as cf
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
GEO = ROOT / "assets" / "geo"
GEO.mkdir(parents=True, exist_ok=True)
URL = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/125 Safari/537.36"}

REGIONS = {
    "chn5":   dict(z=5, lon=(33.75, 157.5), lat=(0.0, 67.5)),
    "chn7":   dict(z=7, lon=(70.0, 138.0), lat=(15.0, 56.0)),
    "east8":  dict(z=8, lon=(104.0, 136.0), lat=(19.0, 43.0)),
    "west8":  dict(z=8, lon=(73.0, 105.0), lat=(26.0, 50.0)),
    "shanghai10": dict(z=10, lon=(120.6, 122.6), lat=(30.3, 32.1)),
    "beijing10": dict(z=10, lon=(115.6, 117.4), lat=(39.3, 40.8)),
    "pearl10": dict(z=10, lon=(112.5, 115.0), lat=(21.8, 23.7)),
    "chengdu10": dict(z=10, lon=(103.3, 105.0), lat=(30.1, 31.3)),
    "hainan9": dict(z=9, lon=(108.0, 111.8), lat=(17.7, 20.7)),
    "mohe9":   dict(z=9, lon=(121.2, 126.8), lat=(50.8, 53.8)),
    "taklamakan9": dict(z=9, lon=(77.5, 88.8), lat=(36.6, 42.0)),
    "lanzhou10": dict(z=10, lon=(103.2, 104.6), lat=(35.5, 36.8)),
    "bayanobo10": dict(z=10, lon=(108.8, 111.0), lat=(41.0, 42.5)),
    "malacca8": dict(z=8, lon=(93.5, 106.5), lat=(0.0, 8.0)),
}


def tile_xy(lon, lat, z):
    n = 1 << z
    x = (lon + 180.0) / 360.0 * n
    lat_r = math.radians(lat)
    y = (1.0 - math.asinh(math.tan(lat_r)) / math.pi) / 2.0 * n
    return x, y


def fetch_one(args):
    z, x, y, path = args
    if path.exists() and path.stat().st_size > 2000:
        return True
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL.format(z=z, x=x, y=y), headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r:
                data = r.read()
            if len(data) < 2000:
                raise RuntimeError("short tile")
            tmp = path.with_suffix(".tmp")
            tmp.write_bytes(data)
            tmp.replace(path)
            return True
        except Exception:
            time.sleep(0.4 * (attempt + 1))
    return False


def build(name, force=False):
    cfg = REGIONS[name]
    if not force and (GEO / f"esri_{name}.jpg").exists() and (GEO / f"esri_{name}.json").exists():
        print(f"[{name}] already present, skipping", flush=True)
        return
    z = cfg["z"]
    xf, yf = tile_xy(cfg["lon"][1], cfg["lat"][0], z)  # east, south
    xn, yn = tile_xy(cfg["lon"][0], cfg["lat"][1], z)  # west, north
    x0, x1 = int(math.floor(xn)), int(math.floor(xf)) - 1
    y0, y1 = int(math.floor(yn)), int(math.floor(yf)) - 1
    x1 = min(x1, (1 << z) - 1); y1 = min(y1, (1 << z) - 1)
    tdir = GEO / f"tiles_{name}"
    tdir.mkdir(exist_ok=True)
    jobs = []
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            jobs.append((z, x, y, tdir / f"{x}_{y}.jpg"))
    t0 = time.time()
    ok = 0
    with cf.ThreadPoolExecutor(max_workers=40) as ex:
        for r in ex.map(fetch_one, jobs):
            ok += int(r)
    W, H = (x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256
    img = np.zeros((H, W, 3), np.uint8)
    missing = 0
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            p = tdir / f"{x}_{y}.jpg"
            im = cv2.imread(str(p), cv2.IMREAD_COLOR)
            if im is None:
                missing += 1
                continue
            img[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = im
    cv2.imwrite(str(GEO / f"esri_{name}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 93])
    meta = dict(name=name, z=z, x0=x0, x1=x1, y0=y0, y1=y1, W=W, H=H,
                lon_min=cfg["lon"][0], lon_max=cfg["lon"][1], lat_min=cfg["lat"][0], lat_max=cfg["lat"][1],
                missing=missing)
    (GEO / f"esri_{name}.json").write_text(json.dumps(meta, indent=1))
    print(f"[{name}] z{z} x {x0}-{x1} y {y0}-{y1} tiles={len(jobs)} ok={ok} missing={missing} {W}x{H} {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv[1:]
    names = args or list(REGIONS)
    for nm in names:
        build(nm, force=force)
