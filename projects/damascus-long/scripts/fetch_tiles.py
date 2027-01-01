#!/usr/bin/env python3
"""Fetch ESRI World Imagery tiles and build mosaics for the Damascus film."""
from __future__ import annotations
import concurrent.futures as cf, json, math, time, urllib.request
from pathlib import Path
import cv2, numpy as np

ROOT = Path(__file__).resolve().parent.parent
GEO = ROOT / "assets" / "geo"; GEO.mkdir(parents=True, exist_ok=True)
URL = "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/125 Safari/537.36"}

REGIONS = {
    "damascus10": dict(z=10, lon=(35.55, 37.05), lat=(33.00, 33.85)),
    "damascus12": dict(z=12, lon=(36.05, 36.55), lat=(33.38, 33.64)),
    "damascus14": dict(z=14, lon=(36.18, 36.45), lat=(33.44, 33.58)),
}

def tile_xy(lon, lat, z):
    n = 1 << z
    x = (lon + 180.0) / 360.0 * n
    y = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n
    return x, y

def fetch_one(args):
    z, x, y, path = args
    if path.exists() and path.stat().st_size > 2000: return True
    for a in range(4):
        try:
            req = urllib.request.Request(URL.format(z=z, x=x, y=y), headers=UA)
            with urllib.request.urlopen(req, timeout=20) as r: data = r.read()
            if len(data) < 2000: raise RuntimeError("short tile")
            tmp = path.with_suffix(".tmp"); tmp.write_bytes(data); tmp.replace(path); return True
        except Exception: time.sleep(0.4 * (a + 1))
    return False

def build(name, force=False):
    cfg = REGIONS[name]
    if not force and (GEO / f"esri_{name}.jpg").exists() and (GEO / f"esri_{name}.json").exists():
        print(f"[{name}] present, skip", flush=True); return
    z = cfg["z"]
    xf, yf = tile_xy(cfg["lon"][1], cfg["lat"][0], z)
    xn, yn = tile_xy(cfg["lon"][0], cfg["lat"][1], z)
    x0, x1 = int(math.floor(xn)), int(math.floor(xf)) - 1
    y0, y1 = int(math.floor(yn)), int(math.floor(yf)) - 1
    x1 = min(x1, (1 << z) - 1); y1 = min(y1, (1 << z) - 1)
    tdir = GEO / f"tiles_{name}"; tdir.mkdir(exist_ok=True)
    jobs = [(z, x, y, tdir / f"{x}_{y}.jpg") for x in range(x0, x1+1) for y in range(y0, y1+1)]
    ok = 0
    with cf.ThreadPoolExecutor(max_workers=40) as ex:
        for r in ex.map(fetch_one, jobs): ok += int(r)
    W, H = (x1-x0+1)*256, (y1-y0+1)*256
    img = np.zeros((H, W, 3), np.uint8); missing = 0
    for x in range(x0, x1+1):
        for y in range(y0, y1+1):
            im = cv2.imread(str(tdir / f"{x}_{y}.jpg"), cv2.IMREAD_COLOR)
            if im is None: missing += 1; continue
            img[(y-y0)*256:(y-y0+1)*256, (x-x0)*256:(x-x0+1)*256] = im
    cv2.imwrite(str(GEO / f"esri_{name}.jpg"), img, [cv2.IMWRITE_JPEG_QUALITY, 93])
    meta = dict(name=name, z=z, x0=x0, x1=x1, y0=y0, y1=y1, W=W, H=H,
                lon_min=cfg["lon"][0], lon_max=cfg["lon"][1], lat_min=cfg["lat"][0], lat_max=cfg["lat"][1], missing=missing)
    (GEO / f"esri_{name}.json").write_text(json.dumps(meta, indent=1))
    print(f"[{name}] z{z} tiles={len(jobs)} ok={ok} missing={missing} {W}x{H}", flush=True)

if __name__ == "__main__":
    import sys
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(REGIONS)
    for nm in names: build(nm, force="--force" in sys.argv)
