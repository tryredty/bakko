"""Temps mot à mot plus précis : Parakeet ligne par ligne (en français), puis réécrit audio_meta.json.

Sur la prise entière, Parakeet bascule parfois en anglais ; sur une ligne seule, il reste en français.
    python realigner.py
"""
import difflib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from voix_prise_unique import CLI, duration, norm  # noqa: E402
from voix import LINES  # noqa: E402

NUM = {("deux", "cents"): "200", ("cinq", "cents"): "500", ("dix", "mille"): "10000"}


def script_words(line):
    toks = [t for t in line.split() if norm(t)]
    out, i = [], 0
    while i < len(toks):
        a, b = norm(toks[i]), norm(toks[i + 1]) if i + 1 < len(toks) else ""
        if (a, b) in NUM:
            out += [(toks[i], NUM[(a, b)]), (toks[i + 1], "\0")]
            i += 2
        else:
            out.append((toks[i], a))
            i += 1
    return out


def sim(x, y):
    if not x or not y or x == "\0":
        return -1.0
    return 2 * difflib.SequenceMatcher(None, x, y).ratio() - 1


def align(W, asr):
    A = [norm(w["text"]) for w in asr]
    n, m, GAP = len(W), len(A), -0.45
    S = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        S[i][0] = i * GAP
    for j in range(1, m + 1):
        S[0][j] = j * GAP
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            S[i][j] = max(S[i - 1][j - 1] + sim(W[i - 1][1], A[j - 1]), S[i - 1][j] + GAP, S[i][j - 1] + GAP)
    match, i, j = {}, n, m
    while i > 0 and j > 0:
        sc = sim(W[i - 1][1], A[j - 1])
        if abs(S[i][j] - (S[i - 1][j - 1] + sc)) < 1e-9:
            if sc > -0.2:
                match[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif abs(S[i][j] - (S[i - 1][j] + GAP)) < 1e-9:
            i -= 1
        else:
            j -= 1
    return match


meta = json.load(open(os.path.join(HERE, "audio_meta.json"), encoding="utf-8"))
for v, line in zip(meta["voices"], LINES):
    wav = os.path.join(HERE, v["path"])
    out = os.path.join(HERE, ".tmp-tts", "asr_" + v["id"])
    os.makedirs(out, exist_ok=True)
    subprocess.run(["node", CLI, "transcribe", wav, "-d", out, "--engine", "parakeet", "--json"],
                   capture_output=True, text=True, cwd=HERE)
    asr = json.load(open(os.path.join(out, "transcript.json"), encoding="utf-8"))
    W = script_words(line)
    match = align(W, asr)
    dur = duration(wav)
    t0 = [asr[match[i]]["start"] if i in match else None for i in range(len(W))]
    known = [i for i in range(len(W)) if t0[i] is not None]
    for i in range(len(W)):
        if t0[i] is None:
            lo = max((k for k in known if k < i), default=None)
            hi = min((k for k in known if k > i), default=None)
            if lo is None and hi is None:
                t0[i] = dur * i / len(W)
            elif lo is None:
                t0[i] = t0[hi] * i / max(1, hi)
            elif hi is None:
                t0[i] = t0[lo] + (dur - t0[lo]) * (i - lo) / (len(W) - lo)
            else:
                t0[i] = t0[lo] + (t0[hi] - t0[lo]) * (i - lo) / (hi - lo)
    words = []
    for i, (w, _) in enumerate(W):
        end = t0[i + 1] if i + 1 < len(W) else dur
        words.append({"text": w, "start": round(t0[i], 3), "end": round(max(end, t0[i] + 0.05), 3)})
    v["words"] = words
    print(f"{v['id']} reconnus {len(match)}/{len(W)} : " + " ".join(f"{w['text']}@{w['start']:.2f}" for w in words))
json.dump(meta, open(os.path.join(HERE, "audio_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("audio_meta.json mis à jour")
