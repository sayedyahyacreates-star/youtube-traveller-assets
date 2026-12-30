#!/usr/bin/env python3
"""Add or update files in the shared asset library manifest.

    python tools/add_asset.py FILE LIBRARY_REL_PATH --category satellite --source "..." --licence "..." \
        [--project india-long:LOCAL_REL_PATH ...]

FILE is copied to assets/LIBRARY_REL_PATH; manifest.json is updated in place
(sha1, bytes, category, source, licence; optional project mapping).
Re-running with the same path replaces the entry (use for graded derivatives).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIB = HERE.parent


def sha1_file(p: Path) -> str:
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("lib_rel")
    ap.add_argument("--category", required=True)
    ap.add_argument("--source", required=True)
    ap.add_argument("--licence", required=True)
    ap.add_argument("--project", action="append", default=[], help="PROJECT:LOCAL_REL (repeatable)")
    a = ap.parse_args()
    src = Path(a.src)
    lib_rel = a.lib_rel.lstrip("/")
    dst = LIB / "assets" / lib_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.resolve() != dst.resolve():
        shutil.copyfile(src, dst)
    mp = LIB / "manifest.json"
    m = json.loads(mp.read_text(encoding="utf-8"))
    old = m["files"].get(lib_rel)
    m["files"][lib_rel] = {"sha1": sha1_file(dst), "bytes": dst.stat().st_size, "category": a.category,
                           "source": a.source, "licence": a.licence}
    for spec in a.project:
        proj, local_rel = spec.split(":", 1)
        m["projects"].setdefault(proj, {})[local_rel] = lib_rel
    m["files"] = dict(sorted(m["files"].items()))
    m["projects"] = {p: dict(sorted(v.items())) for p, v in sorted(m["projects"].items())}
    m["total_files"] = len(m["files"])
    m["total_bytes"] = sum(v["bytes"] for v in m["files"].values())
    m["updated"] = time.strftime("%Y-%m-%d")
    mp.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{'updated' if old else 'added'} assets/{lib_rel} ({dst.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
