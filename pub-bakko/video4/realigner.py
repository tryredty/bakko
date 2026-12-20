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

# Nombres dits en lettres que Parakeet écrit en chiffres : le 1er mot porte le nombre, les suivants sont ignorés.
NUM = {("deux", "mille", "cinq", "cents"): "2500", ("quatre", "cent", "dix"): "410", ("cent", "cinquante"): "150",
       ("cinq", "cents"): "500", ("deux", "cents"): "200", ("soixante",): "60", ("trois",): "3"}


def script_words(line):
    toks = [t for t in line.split() if norm(t)]
    out, i = [], 0
    while i < len(toks):
        for key, val in NUM.items():
            if tuple(norm(t) for t in toks[i:i + len(key)]) == key:
                out += [(toks[i], val)] + [(t, "\0") for t in toks[i + 1:i + len(key)]]
                i += len(key)
                break
        else:
            out.append((toks[i], norm(toks[i])))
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
# « bakko point win » : Parakeet l'entend en un seul mot (« Bacou.win ») ; on répartit ce mot sur les trois.
for v in meta["voices"]:
    ws = v["words"]
    for i in range(len(ws) - 2):
        if [norm(w["text"]) for w in ws[i:i + 3]] == ["bakko", "point", "win"]:
            asr = json.load(open(os.path.join(HERE, ".tmp-tts", "asr_" + v["id"], "transcript.json"), encoding="utf-8"))
            hit = next((a for a in asr if "win" in norm(a["text"]) and len(norm(a["text"])) > 3), None)
            if hit:
                t0, t1 = hit["start"], hit.get("end", ws[i + 2]["end"])
                ws[i - 1]["end"] = t0
                for k in range(3):
                    ws[i + k]["start"] = round(t0 + (t1 - t0) * k / 3, 3)
                    ws[i + k]["end"] = round(t0 + (t1 - t0) * (k + 1) / 3, 3)
                print(v["id"], "bakko point win :", [w["start"] for w in ws[i:i + 3]])
json.dump(meta, open(os.path.join(HERE, "audio_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("audio_meta.json mis à jour")
