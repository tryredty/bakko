"""v2 dialogue : nettoie « Akpé ! » (souffle coupé), coupe les silences en tête et en fin de chaque réplique
(les écarts entre répliques sont ensuite fixés dans generer.py), applique un léger tempo, met à jour audio_meta.json.
Les répliques non retouchées sont gardées dans assets/voice/raw/.
    python serrer.py
"""
import json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from voix_google import lufs  # noqa: E402

V = os.path.join(HERE, "assets", "voice")
TEMPO = {"l05": 1.12, "l13": 1.08, "l14": 1.08}   # le calcul et la fin plus vifs
DEFAULT_TEMPO = 1.06
# blancs à l'intérieur d'une réplique : ceux de plus de MAXP[lid] s sont ramenés à cette durée
MAXP = {"l08": 0.30, "l07": 0.5, "l05": 0.10}
DEFAULT_MAXP = 0.16


def inner_silences(p, a, b):
    o = run("ffmpeg", "-hide_banner", "-i", p, "-af", "silencedetect=n=-40dB:d=0.12", "-f", "null", "-").stderr
    s = list(map(float, re.findall(r"silence_start: (-?[\d.]+)", o)))
    e = list(map(float, re.findall(r"silence_end: ([\d.]+)", o)))
    return [(x, y) for x, y in zip(s, e) if x > a + 0.02 and y < b - 0.02]


def run(*a):
    return subprocess.run(list(a), capture_output=True, text=True)


def dur(p):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p).stdout)


def speech(p):
    o = run("ffmpeg", "-hide_banner", "-i", p, "-af", "silencedetect=n=-42dB:d=0.05", "-f", "null", "-").stderr
    s = list(map(float, re.findall(r"silence_start: (-?[\d.]+)", o)))
    e = list(map(float, re.findall(r"silence_end: ([\d.]+)", o)))
    d = dur(p)
    a = e[0] if s and s[0] <= 0.01 else 0.0
    b = s[-1] if s and (len(e) < len(s) or e[-1] >= d - 0.01) else d
    return a, b, d


meta = json.load(open(os.path.join(HERE, "audio_meta.json"), encoding="utf-8"))
if not os.listdir(os.path.join(V, "raw")):
    for v in meta["voices"]:
        shutil.copy(os.path.join(HERE, v["path"]), os.path.join(V, "raw", os.path.basename(v["path"])))
    json.dump(meta, open(os.path.join(V, "raw", "audio_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
meta = json.load(open(os.path.join(V, "raw", "audio_meta.json"), encoding="utf-8"))

# « Akpé ! » : la prise 6 (sans accent) attaque le mot par un « h » soufflé ; on le coupe, en gardant le « a ».
AKPE_START = 0.16   # le « h » soufflé (0,05-0,16 s) part, le « a » (0,17 s) reste
l15 = os.path.join(V, "raw", "l15.wav")
if not os.path.exists(l15 + ".orig"):
    shutil.copy(l15, l15 + ".orig")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", l15 + ".orig", "-af", f"atrim=start={AKPE_START},asetpts=N/SR/TB",
                "-ar", "44100", "-ac", "1", l15], check=True)

for v in meta["voices"]:
    lid = v["id"]
    raw = os.path.join(V, "raw", f"{lid}.wav")
    a, b, d = speech(raw)
    a, b = max(0.0, a - 0.03), min(d, b + 0.07)
    k = TEMPO.get(lid, DEFAULT_TEMPO)
    mp = MAXP.get(lid, DEFAULT_MAXP)
    keep, t = [], a
    for x, y in inner_silences(raw, a, b):
        if y - x > mp:
            keep.append((t, x + mp / 2))
            t = y - mp / 2
    keep.append((t, b))

    def remap(tt):
        acc = 0.0
        for x, y in keep:
            if tt <= y:
                return (acc + max(0.0, tt - x)) / k
            acc += y - x
        return acc / k
    parts = "".join(f"[0:a]atrim={x:.4f}:{y:.4f},asetpts=N/SR/TB[p{i}];" for i, (x, y) in enumerate(keep))
    chain = (parts + "".join(f"[p{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1,atempo={k},"
             "afade=t=in:d=0.01,areverse,afade=t=in:d=0.02,areverse[o]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-filter_complex", chain, "-map", "[o]",
                    "-ar", "44100", "-ac", "1", os.path.join(HERE, v["path"])], check=True)
    if lid == "l15":
        v["words"] = [{"text": "Akpé", "start": 0.0, "end": round(dur(os.path.join(HERE, v["path"])), 3)}]
    else:
        for w in v["words"]:
            w["start"] = round(remap(w["start"]), 3)
            w["end"] = round(remap(w["end"]), 3)
    print(f"{lid} {b - a:5.2f} s -> {dur(os.path.join(HERE, v['path'])):5.2f} s (tempo {k})")
meta["tempo"] = {v["id"]: TEMPO.get(v["id"], DEFAULT_TEMPO) for v in meta["voices"]}
json.dump(meta, open(os.path.join(HERE, "audio_meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total parole :", round(sum(dur(os.path.join(HERE, v["path"])) for v in meta["voices"]), 2), "s")
