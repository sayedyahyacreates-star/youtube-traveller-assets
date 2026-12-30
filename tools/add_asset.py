#!/usr/bin/env python3
"""Add or update files in the shared asset library manifest.

    python tools/add_asset.py FILE LIBRARY_REL_PATH --category satellite --source "..." --licence "..." \
        [--project india-long:LOCAL_REL_PATH ...]

FILE is copied to assets/LIBRARY_REL_PATH; manifest.json is updated in place
(sha1, bytes, category, source, licence; optional project mapping).
Re-running with the same path replaces the entry (use for graded derivatives).

Files larger than PART_BYTES are stored split into parts
(assets/<path>.part-000, .part-001, ...) and listed under "parts" in the
manifest; tools/sync_assets.py joins them back automatically.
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
PART_BYTES = 320_000
PART_SUFFIX = ".part-"


def sha1_bytes(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()


def sha1_file(p: Path) -> str:
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def part_name(rel: str, i: int) -> str:
    return f"{rel}{PART_SUFFIX}{i:03d}"


def remove_old_parts(dst: Path) -> None:
    for old in dst.parent.glob(dst.name + PART_SUFFIX + "*"):
        old.unlink()


def store(dst: Path, data: bytes) -> list[dict] | None:
    """Write data as a plain file or as parts next to dst. Returns parts list or None."""
    remove_old_parts(dst)
    if len(data) <= PART_BYTES:
        dst.write_bytes(data)
        return None
    dst.unlink(missing_ok=True)
    parts = []
    for i, off in enumerate(range(0, len(data), PART_BYTES)):
        chunk = data[off:off + PART_BYTES]
        (dst.parent / Path(part_name(dst.name, i))).write_bytes(chunk)
        parts.append({"sha1": sha1_bytes(chunk), "bytes": len(chunk)})
    return parts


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
    data = src.read_bytes()
    parts = store(dst, data)
    mp = LIB / "manifest.json"
    m = json.loads(mp.read_text(encoding="utf-8"))
    old = m["files"].get(lib_rel)
    entry = {"sha1": sha1_bytes(data), "bytes": len(data), "category": a.category,
             "source": a.source, "licence": a.licence}
    if parts:
        entry["parts"] = parts
    m["files"][lib_rel] = entry
    for spec in a.project:
        proj, local_rel = spec.split(":", 1)
        m["projects"].setdefault(proj, {})[local_rel] = lib_rel
    m["files"] = dict(sorted(m["files"].items()))
    m["projects"] = {p: dict(sorted(v.items())) for p, v in sorted(m["projects"].items())}
    m["total_files"] = len(m["files"])
    m["total_bytes"] = sum(v["bytes"] for v in m["files"].values())
    m["total_parts"] = sum(len(v.get("parts", ())) for v in m["files"].values())
    m["updated"] = time.strftime("%Y-%m-%d")
    mp.write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    how = f"{len(parts)} parts" if parts else "plain file"
    print(f"{'updated' if old else 'added'} assets/{lib_rel} ({len(data)} bytes, {how})")


if __name__ == "__main__":
    main()
