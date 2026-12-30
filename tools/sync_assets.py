#!/usr/bin/env python3
"""Materialise the shared YouTube Traveller asset library into a project.

The library lives in a public GitHub repo (see manifest.json -> "repo").
It is a plain directory tree of assets plus a manifest that maps every
project's original asset paths to library paths, with sha1 / source / licence.

Files larger than ~320 KB are stored in the repo split into parts
(``assets/<path>.part-000``, ``.part-001`` ...) because the upload link that
filled the library had a per-request time limit; the manifest lists the parts
under ``"parts"`` and this tool joins them back into the real file on sync.

Typical use
-----------
    # inside a project folder (creates ./assets/...)
    python tools/sync_assets.py --project india-long --dest .

    # use a local checkout of the library instead of downloading it
    python tools/sync_assets.py --project india-long --dest . --lib /path/to/library

    # copy everything in the library (library layout) into ./assets
    python tools/sync_assets.py --project all --dest .

    # housekeeping
    python tools/sync_assets.py --list            # projects and sizes
    python tools/sync_assets.py --check           # verify library files vs manifest
    python tools/sync_assets.py --verify --project india-long --dest .

Only the Python standard library is used, so it runs on any runner or laptop.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_LIB = HERE.parent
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


def load_manifest(lib: Path) -> dict:
    with open(lib / "manifest.json", "r", encoding="utf-8") as f:
        return json.load(f)


def fetch_remote(manifest_repo: str, branch: str) -> tuple[Path, tempfile.TemporaryDirectory]:
    """Download the library tarball from GitHub into a temp dir and return its root."""
    tmp = tempfile.TemporaryDirectory(prefix="yt-assets-")
    url = f"https://codeload.github.com/{manifest_repo}/tar.gz/refs/heads/{branch}"
    tar_path = Path(tmp.name) / "library.tar.gz"
    print(f"[assets] downloading {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "yt-assets-sync"})
    with urllib.request.urlopen(req, timeout=300) as r, open(tar_path, "wb") as f:
        shutil.copyfileobj(r, f)
    print(f"[assets] downloaded {tar_path.stat().st_size / 1e6:.1f} MB, extracting")
    with tarfile.open(tar_path, "r:gz") as tf:
        tf.extractall(tmp.name)
    roots = [p.parent for p in Path(tmp.name).glob("*/manifest.json")]
    if not roots:
        raise SystemExit("downloaded archive has no manifest.json")
    return roots[0], tmp


def resolve_lib(args) -> tuple[Path, object | None]:
    """Return (library_root, temp_handle_or_None). Downloads if needed."""
    tmp = None
    lib = Path(args.lib).expanduser() if args.lib else None
    env_lib = os.environ.get("YT_ASSET_LIB")
    if lib is None and env_lib:
        lib = Path(env_lib).expanduser()
    if args.pull and lib is None:
        # need repo/branch from a manifest: read local one if present
        mpath = DEFAULT_LIB / "manifest.json"
        if not mpath.is_file() and (Path.cwd() / "manifest.json").is_file():
            mpath = Path.cwd() / "manifest.json"
        if not mpath.is_file():
            raise SystemExit("--pull needs a manifest.json next to tools/ or in the current folder")
        m = json.loads(mpath.read_text(encoding="utf-8"))
        lib, tmp = fetch_remote(m["repo"], m.get("branch", "main"))
    elif lib is None:
        for cand in (DEFAULT_LIB, Path.cwd()):
            if (cand / "manifest.json").is_file():
                lib = cand
                break
        else:
            raise SystemExit("library not found: pass --lib DIR or --pull")
    if not (lib / "manifest.json").is_file():
        raise SystemExit(f"no manifest.json in {lib}")
    return lib, tmp


def read_lib_file(lib: Path, rel: str, meta: dict, verify: bool = False) -> bytes | None:
    """Return the bytes of a logical library file (plain file or joined parts), or None if missing/corrupt."""
    parts = meta.get("parts")
    if parts:
        buf = bytearray()
        for i, pm in enumerate(parts):
            pp = lib / "assets" / part_name(rel, i)
            if not pp.is_file():
                return None
            b = pp.read_bytes()
            if verify and (len(b) != pm["bytes"] or sha1_bytes(b) != pm["sha1"]):
                return None
            buf += b
        data = bytes(buf)
    else:
        p = lib / "assets" / rel
        if not p.is_file():
            return None
        data = p.read_bytes()
    if verify and (len(data) != meta["bytes"] or sha1_bytes(data) != meta["sha1"]):
        return None
    return data


def cmd_list(lib: Path) -> int:
    m = load_manifest(lib)
    print(f"library: {m['repo']} ({m.get('branch', 'main')}) built {m.get('built')}")
    nparts = sum(len(v.get("parts", ())) for v in m["files"].values())
    print(f"files: {m['total_files']}  bytes: {m['total_bytes'] / 1e6:.1f} MB"
          + (f"  ({m['total_files'] - sum(1 for v in m['files'].values() if v.get('parts'))} plain + "
             f"{sum(1 for v in m['files'].values() if v.get('parts'))} files in {nparts} parts)" if nparts else ""))
    for proj, mapping in sorted(m["projects"].items()):
        uniq = set(mapping.values())
        b = sum(m["files"][v]["bytes"] for v in uniq)
        print(f"  {proj:<20} {len(mapping):4d} entries  {len(uniq):4d} files  {b / 1e6:6.1f} MB")
    return 0


def cmd_check(lib: Path) -> int:
    m = load_manifest(lib)
    bad = missing = 0
    listed = set()
    nchunk = nparts = 0
    for rel, meta in m["files"].items():
        listed.add(rel)
        parts = meta.get("parts")
        if parts:
            nchunk += 1
            nparts += len(parts)
            full = hashlib.sha1()
            size = 0
            ok = True
            for i, pm in enumerate(parts):
                pp = lib / "assets" / part_name(rel, i)
                listed.add(part_name(rel, i))
                if not pp.is_file():
                    print(f"  MISSING {part_name(rel, i)}")
                    missing += 1
                    ok = False
                    break
                b = pp.read_bytes()
                if len(b) != pm["bytes"] or sha1_bytes(b) != pm["sha1"]:
                    print(f"  MISMATCH {part_name(rel, i)}")
                    bad += 1
                    ok = False
                full.update(b)
                size += len(b)
            if ok and (size != meta["bytes"] or full.hexdigest() != meta["sha1"]):
                print(f"  MISMATCH {rel} (joined parts do not match manifest)")
                bad += 1
            continue
        p = lib / "assets" / rel
        if not p.is_file():
            print(f"  MISSING {rel}")
            missing += 1
        elif p.stat().st_size != meta["bytes"] or sha1_file(p) != meta["sha1"]:
            print(f"  MISMATCH {rel}")
            bad += 1
    # stray files under assets/
    stray = [p.relative_to(lib / "assets").as_posix() for p in (lib / "assets").rglob("*")
             if p.is_file() and p.relative_to(lib / "assets").as_posix() not in listed]
    for s in stray[:20]:
        print(f"  UNLISTED {s}")
    extra = f" (+{nparts} parts for {nchunk} chunked files)" if nparts else ""
    print(f"checked {len(listed) - nparts} files{extra}: {missing} missing, {bad} mismatched, {len(stray)} unlisted")
    return 1 if (missing or bad or stray) else 0


def copy_one(lib: Path, rel: str, dst: Path, meta: dict, force: bool, verify: bool) -> str:
    """Materialise library file `rel` at dst if needed. Returns 'ok' | 'same' | 'conflict' | 'bad'."""
    if dst.is_file():
        if dst.stat().st_size == meta["bytes"] and sha1_file(dst) == meta["sha1"]:
            return "same"
        if not force:
            return "conflict"
    data = read_lib_file(lib, rel, meta, verify=False)
    if data is None:
        return "bad"
    if verify and (len(data) != meta["bytes"] or sha1_bytes(data) != meta["sha1"]):
        return "bad"
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".part")
    tmp.write_bytes(data)
    os.replace(tmp, dst)
    return "ok"


def cmd_sync(lib: Path, args) -> int:
    m = load_manifest(lib)
    dest_root = Path(args.dest).expanduser().resolve() / "assets"
    counts = {"ok": 0, "same": 0, "conflict": 0, "bad": 0}
    if args.project == "all":
        jobs = [(rel, rel) for rel in m["files"]]
    else:
        if args.project not in m["projects"]:
            print(f"unknown project '{args.project}'. known: {', '.join(sorted(m['projects']))}")
            return 2
        jobs = [(local, librel) for local, librel in m["projects"][args.project].items()]
    conflicts = []
    for local_rel, lib_rel in jobs:
        meta = m["files"][lib_rel]
        if not meta.get("parts") and not (lib / "assets" / lib_rel).is_file():
            print(f"  MISSING in library: {lib_rel}")
            counts["bad"] += 1
            continue
        r = copy_one(lib, lib_rel, dest_root / local_rel, meta, args.force, args.verify)
        counts[r] += 1
        if r == "conflict":
            conflicts.append((local_rel, lib_rel))
    if not args.quiet:
        print(f"[assets] {args.project}: {counts['ok']} copied, {counts['same']} already present, "
              f"{counts['conflict']} conflicts, {counts['bad']} bad -> {dest_root}")
        for local_rel, lib_rel in conflicts[:20]:
            print(f"  conflict: assets/{local_rel} differs from library ({lib_rel}); use --force to replace")
    if args.project != "all" and not args.no_shims:
        install_shims(lib, m, dest_root, args.force, args.verify, args.quiet)
    return 1 if (counts["conflict"] or counts["bad"]) else 0


# Sibling paths that the project scripts expect outside the project folder
# (they worked next to the original workspace layout; in CI they are rebuilt here).
SHIMS = [
    ("sfx/", ".opencode/skills/motion-arquivo/motor/kit/sfx"),
    ("fonts_skill/", ".opencode/skills/motion-vox/fontes"),
]
WORLD_BLUE = ("world_blue_marble.jpg", "ukraine-war-short/assets/world_blue_marble.jpg")


def install_shims(lib: Path, m: dict, dest_root: Path, force: bool, verify: bool, quiet: bool = False) -> None:
    """Place the few assets that scripts read from sibling folders (SFX kit, skill fonts,
    Blue Marble texture for geo.py) where they expect them relative to the project folder."""
    project_dir = dest_root.parent
    sibling = project_dir.parent
    n_ok = n_same = n_conf = 0

    def put(lib_rel: str, dst: Path):
        nonlocal n_ok, n_same, n_conf
        meta = m["files"].get(lib_rel)
        if meta is None:
            return
        if not meta.get("parts") and not (lib / "assets" / lib_rel).is_file():
            return
        if dst.exists() and dst.stat().st_size == meta["bytes"] and sha1_file(dst) == meta["sha1"]:
            n_same += 1
            return
        r = copy_one(lib, lib_rel, dst, meta, force, verify)
        if r in ("ok", "bad"):
            n_ok += 1
        elif r == "same":
            n_same += 1
        else:
            n_conf += 1

    for prefix, sub in SHIMS:
        for lib_rel in m["files"]:
            if lib_rel.startswith(prefix):
                put(lib_rel, sibling / sub / Path(lib_rel).name)
    lib_rel, rel_dst = WORLD_BLUE
    put(lib_rel, sibling / rel_dst)
    if not quiet:
        print(f"[assets] shims: {n_ok} copied, {n_same} already present, {n_conf} conflicts "
              f"(sfx kit + skill fonts + Blue Marble under {sibling})")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Sync the shared YouTube Traveller asset library into a project.")
    ap.add_argument("--project", help="project name from manifest (or 'all' for the full library layout)")
    ap.add_argument("--dest", default=".", help="project folder that receives ./assets (default: .)")
    ap.add_argument("--lib", help="local library checkout (default: next to this script, or cwd)")
    ap.add_argument("--pull", action="store_true", help="download the library from GitHub instead of using a local checkout")
    ap.add_argument("--list", action="store_true", help="list projects available in the library")
    ap.add_argument("--check", action="store_true", help="verify every library file against manifest sha1")
    ap.add_argument("--verify", action="store_true", help="verify sha1 of each file after copying")
    ap.add_argument("--force", action="store_true", help="overwrite existing destination files that differ")
    ap.add_argument("--no-shims", action="store_true", help="do not recreate sibling paths (SFX kit, skill fonts, Blue Marble)")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)
    if not args.list and not args.check and not args.project:
        ap.print_help()
        return 2
    lib, tmp = resolve_lib(args)
    try:
        if args.list:
            return cmd_list(lib)
        if args.check:
            return cmd_check(lib)
        return cmd_sync(lib, args)
    finally:
        if tmp is not None:
            tmp.cleanup()


if __name__ == "__main__":
    sys.exit(main())
