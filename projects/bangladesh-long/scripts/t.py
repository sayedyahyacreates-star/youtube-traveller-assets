#!/usr/bin/env python3
"""Authoring helper: look up word timings by phrase. usage: mvpy scripts/t.py "phrase" [nth]"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W = json.loads((ROOT / "time" / "words_aligned.json").read_text())


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


if __name__ == "__main__":
    q = sys.argv[1]
    nth = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    toks = [norm(x) for x in q.split()]
    hits = []
    for i in range(len(W) - len(toks) + 1):
        if all(norm(W[i + k]["w"]) == toks[k] for k in range(len(toks))):
            hits.append(i)
    if not hits:
        print("not found")
    else:
        if nth >= len(hits):
            nth = 0
        i = hits[nth]
        print(f"[{i}..{i+len(toks)-1}] {W[i]['t']:.2f} - {W[i+len(toks)-1]['e']:.2f}  ({len(hits)} hits)  " + " ".join(W[i + k]["w"] for k in range(len(toks))))
