#!/usr/bin/env python3
"""Align the authoritative script text (script.txt) to whisper word timings and build caption phrases."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIME = ROOT / "time"

WORD_NUM = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight",
            "9": "nine", "10": "ten", "11": "eleven", "12": "twelve", "13": "thirteen", "14": "fourteen",
            "15": "fifteen", "16": "sixteen", "17": "seventeen", "18": "eighteen", "19": "nineteen", "20": "twenty"}


def norm(s):
    s = s.lower().replace("’", "'").replace("“", "").replace("”", "")
    s = s.replace("—", " ").replace("–", " ")
    s = re.sub(r"[^a-z0-9.']+", "", s)
    s = s.replace("'", "")
    return WORD_NUM.get(s, s)


def load_whisper_units():
    raw = json.loads((TIME / "whisper.json").read_text())
    units = []
    for x in raw:
        w = x["w"].strip()
        if units and (w.startswith("-") or w.startswith(",") or w.startswith(".") or w.startswith("'")):
            units[-1]["w"] += w
            units[-1]["e"] = x["e"]
        else:
            units.append({"w": w, "t": x["t"], "e": x["e"]})
    # merge whisper splits that are one script word
    merged = []
    k = 0
    while k < len(units):
        a = units[k]
        if k + 1 < len(units):
            pair = (norm(a["w"]) + norm(units[k + 1]["w"]))
            if pair in ("brandnew", "healthcare"):
                merged.append({"w": a["w"] + ("" if "brand" in pair else "") + units[k + 1]["w"].replace(".", ""),
                               "t": a["t"], "e": units[k + 1]["e"]})
                k += 2
                continue
        merged.append(a)
        k += 1
    return merged


def tokenize_script():
    txt = (ROOT / "script.txt").read_text()
    # split on whitespace; keep em-dash separated? tokens like "what-if", "37" keep as is
    toks = [t for t in txt.split() if t.strip()]
    return toks


def align(script_toks, units):
    n, m = len(script_toks), len(units)
    A = [norm(t) for t in script_toks]
    B = [norm(u["w"]) for u in units]
    INF = 10 ** 9
    # dp[i][j]
    dp = [[INF] * (m + 1) for _ in range(n + 1)]
    bk = [[0] * (m + 1) for _ in range(n + 1)]
    dp[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            cur = dp[i][j]
            if cur >= INF:
                continue
            if i < n and j < m:
                c = 0 if A[i] == B[j] else 1
                # prefer matches slightly; gap-gap (delete+insert) costs 2
                if cur + c < dp[i + 1][j + 1]:
                    dp[i + 1][j + 1] = cur + c
                    bk[i + 1][j + 1] = 1  # diag
            if i < n and cur + 1 < dp[i + 1][j]:
                dp[i + 1][j] = cur + 1
                bk[i + 1][j] = 2  # skip script token (no whisper)
            if j < m and cur + 1 < dp[i][j + 1]:
                dp[i][j + 1] = cur + 1
                bk[i][j + 1] = 3  # skip whisper word
    ops = []
    i, j = n, m
    while i > 0 or j > 0:
        b = bk[i][j]
        if b == 1:
            ops.append(("match", i - 1, j - 1)); i -= 1; j -= 1
        elif b == 2:
            ops.append(("script_only", i - 1, None)); i -= 1
        elif b == 3:
            ops.append(("whisper_only", None, j - 1)); j -= 1
        else:
            raise RuntimeError("traceback broken")
    ops.reverse()
    return ops


def main():
    script_toks = tokenize_script()
    units = load_whisper_units()
    ops = align(script_toks, units)
    # seed matched timings
    times = [None] * len(script_toks)
    n_match = 0
    for kind, i, j in ops:
        if kind == "match":
            times[i] = [units[j]["t"], units[j]["e"]]
            n_match += 1
        elif kind == "whisper_only":
            print("  whisper extra:", repr(units[j]["w"]), units[j]["t"], units[j]["e"])
    # show substitutions
    subs = 0
    for kind, i, j in ops:
        if kind == "match" and norm(script_toks[i]) != norm(units[j]["w"]):
            subs += 1
            if subs <= 40:
                print(f"  sub: script {script_toks[i]!r} <- whisper {units[j]['w']!r}")
    print(f"script tokens {len(script_toks)}, whisper units {len(units)}, matches {n_match}, subs {subs}")
    # interpolate unmatched script tokens between neighbours
    n = len(script_toks)
    i = 0
    while i < n:
        if times[i] is None:
            a = i
            while i < n and times[i] is None:
                i += 1
            b = i  # first matched after gap
            prev_t = times[a - 1][1] if a > 0 else (times[b][0] - 0.5 * (b - a) if b < n else 0.0)
            next_t = times[b][0] if b < n else prev_t + 0.35 * (b - a)
            span = max(next_t - prev_t, 0.15 * (b - a))
            lens = [len(script_toks[k]) + 1 for k in range(a, b)]
            tot = sum(lens)
            cur = prev_t
            for k in range(a, b):
                dur = span * lens[k - a] / tot
                times[k] = [round(cur, 3), round(cur + dur, 3)]
                cur += dur
        else:
            i += 1
    words = [{"w": t, "t": round(times[k][0], 3), "e": round(times[k][1], 3)} for k, t in enumerate(script_toks)]
    # enforce monotonic
    for k in range(1, n):
        if words[k]["t"] < words[k - 1]["e"] - 0.02:
            words[k]["t"] = max(words[k]["t"], words[k - 1]["e"] - 0.02)
        if words[k]["e"] < words[k]["t"] + 0.04:
            words[k]["e"] = round(words[k]["t"] + 0.04, 3)
    (TIME / "words_aligned.json").write_text(json.dumps(words, ensure_ascii=False))

    # -------- phrase segmentation for captions
    FUNC = {"of", "to", "the", "a", "an", "and", "or", "in", "on", "at", "for", "with", "from", "by", "that", "this",
            "is", "are", "was", "were", "as", "but", "its", "their", "his", "her", "it", "be", "has", "have", "had",
            "will", "can", "could", "would", "than", "into", "over", "under", "about", "across", "through"}
    phrases = []
    cur = []

    def flush():
        nonlocal cur
        if cur:
            phrases.append(cur)
            cur = []

    def base(tok):
        return re.sub(r"[^a-z0-9-]", "", tok.lower())

    SENT_END = re.compile(r"[.?!][\"')\]]*$")
    CLAUSE = re.compile(r"[,;:][\"')\]]*$|—$")
    n = len(script_toks)
    for k, tk in enumerate(script_toks):
        cur.append(k)
        nxt = script_toks[k + 1] if k + 1 < n else ""
        is_num = re.match(r"^[\d.,]+$", tk) is not None
        end_sent = (not is_num) and SENT_END.search(tk) is not None
        end_clause = (not is_num) and CLAUSE.search(tk) is not None
        if end_sent:
            flush(); continue
        if end_clause and len(cur) >= 2:
            flush(); continue
        wlen = sum(len(script_toks[q]) + 1 for q in cur) - 1
        too_long = len(cur) >= 7 or wlen >= 40
        if too_long:
            # backtrack to avoid ending on a function word / before a function word
            back = 0
            while len(cur) - back > 3:
                last = base(script_toks[cur[-1 - back]])
                first_next = base(script_toks[cur[-back]]) if back > 0 else base(nxt)
                if (last in FUNC or first_next in FUNC) and not script_toks[cur[-1 - back]].endswith(("-", "—")):
                    back += 1
                else:
                    break
            if back > 0:
                tail = cur[-back:]
                cur = cur[:-back]
                flush()
                cur = tail
            else:
                flush()
    flush()
    out = []
    for p in phrases:
        out.append([[script_toks[q], q, q] for q in p])
    (TIME / "phrases.json").write_text(json.dumps(out, ensure_ascii=False))
    print("phrases", len(out))
    with open(TIME / "phrases.txt", "w") as f:
        for p in out:
            t0 = words[p[0][1]]["t"]; t1 = words[p[-1][2]]["e"]
            f.write(f"{t0:7.2f}-{t1:7.2f}  " + " ".join(tok for tok, _, _ in p) + "\n")
    # quick dump: each phrase with timing
    for p in out:
        t0 = words[p[0][1]]["t"]; t1 = words[p[-1][2]]["e"]
        print(f"{t0:7.2f}-{t1:7.2f}  " + " ".join(tok for tok, _, _ in p))


if __name__ == "__main__":
    main()
