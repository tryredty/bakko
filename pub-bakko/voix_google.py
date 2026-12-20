"""Génère la voix off Google (Gemini TTS) et remplace la voix provisoire.

Prérequis : un fichier pub-bakko/.env contenant une ligne  GEMINI_API_KEY=ta_clé
(la clé n'est jamais affichée ni écrite ailleurs).

    python voix_google.py            # génère g01..g13, nettoie, installe en l01..l13
    python generer_scenes.py         # recale toute l'animation sur la nouvelle voix
"""
import json
import os
import re
import shutil
import subprocess
import sys

D = os.path.dirname(os.path.abspath(__file__))
AUDIO = "C:/Users/DG/.claude/skills/media-use/audio/scripts/audio.mjs"
TMP = f"{D}/.tmp-tts"
os.makedirs(TMP, exist_ok=True)


def load_env():
    env = dict(os.environ)
    path = f"{D}/.env"
    if not os.path.exists(path):
        sys.exit("Il manque pub-bakko/.env avec GEMINI_API_KEY=...")
    for line in open(path, encoding="utf-8-sig"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"').strip("'")
    if not (env.get("GEMINI_API_KEY") or env.get("GOOGLE_API_KEY")):
        sys.exit(".env ne contient pas GEMINI_API_KEY")
    return env


def bounds(path):
    """Début et fin de la parole (seuil -45 dB) dans un fichier."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "silencedetect=n=-45dB:d=0.08", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip())
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    a = ends[0] if starts and starts[0] <= 0.01 and ends else 0.0
    b = starts[-1] if starts and (not ends or starts[-1] > ends[-1]) else dur
    return max(0.0, a - 0.04), min(dur, b + 0.08)


LOUDNESS = {"g03": -17.5}  # cible LUFS par ligne, -16 par défaut


def lufs(path):
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    vals = re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", out, re.M)
    return float(vals[-1]) if vals else -16.0


def speech_segments(path, noise="-38dB", gap=0.11):
    """Plages de parole séparées par des pauses (ffmpeg silencedetect)."""
    out = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=n={noise}:d={gap}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip())
    sil = list(zip([float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)],
                   [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)] + [dur]))
    segs, t = [], 0.0
    for a, b in sil:
        if a - t > 0.05:
            segs.append((t, a))
        t = b
    if dur - t > 0.05:
        segs.append((t, dur))
    return segs or [(0.0, dur)]


def estimate_words(path, text):
    """Temps de chaque mot, estimés : morceaux de phrase (ponctuation) calés sur les plages de parole,
    puis répartition au nombre de lettres dans chaque plage. Sert à synchroniser les mots-clés, pas des sous-titres."""
    chunks = [c.strip() for c in re.split(r"(?<=[.,:;?!…])\s+", text) if c.strip()]
    segs = speech_segments(path)
    while len(segs) > len(chunks):
        # plus de pauses que de morceaux : on recolle les plages séparées par la pause la plus courte
        k = min(range(len(segs) - 1), key=lambda i: segs[i + 1][0] - segs[i][1])
        segs[k:k + 2] = [(segs[k][0], segs[k + 1][1])]
    if len(segs) != len(chunks):
        # pas le même découpage : on fusionne tout en une plage
        segs, chunks = [(segs[0][0], segs[-1][1])], [" ".join(chunks)]
    words = []
    for (a, b), chunk in zip(segs, chunks):
        ws = chunk.split()
        weights = [max(1, len(re.sub(r"\W", "", w))) + 1 for w in ws]
        tot, acc = sum(weights), 0
        for w, wt in zip(ws, weights):
            s0 = a + (b - a) * acc / tot
            acc += wt
            words.append({"text": w, "start": round(s0, 3), "end": round(a + (b - a) * acc / tot, 3)})
    return words


def main():
    meta_tmp = f"{TMP}/gemini_meta.json"
    if "--install-only" not in sys.argv:
        env = load_env()
        r = subprocess.run(["node", AUDIO, "--request", f"{D}/audio_request_gemini.json", "--hyperframes", D,
                            "--out", meta_tmp, "--only", "tts"], cwd=D, env=env)
        if r.returncode != 0:
            sys.exit("La génération Gemini a échoué (voir les messages ci-dessus).")
        if "--generate-only" in sys.argv:
            print("Voix générées (g01..g13), pas encore installées.")
            return
    texts = {ln["id"]: ln["text"] for ln in json.load(open(f"{D}/audio_request_gemini.json", encoding="utf-8"))["lines"]}
    backup = f"{D}/assets/voice/denise"
    os.makedirs(backup, exist_ok=True)
    voices = []
    for gid in sorted(texts):
        src = f"{D}/assets/voice/{gid}.wav"
        if not os.path.exists(src):
            continue
        lid = "l" + gid[1:]
        dst = f"{D}/assets/voice/{lid}.wav"
        if os.path.exists(dst) and not os.path.exists(f"{backup}/{lid}.wav"):
            shutil.copy(dst, f"{backup}/{lid}.wav")
        a, b = bounds(src)
        # même niveau pour toutes les lignes (Gemini varie de plusieurs dB d'une ligne à l'autre)
        gain = LOUDNESS.get(gid, -16.0) - lufs(src)
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af",
                        f"atrim={a:.3f}:{b:.3f},asetpts=N/SR/TB,volume={gain:.2f}dB,alimiter=limit=0.93:level=false,"
                        "afade=t=in:d=0.02,areverse,afade=t=in:d=0.05,areverse",
                        "-ar", "44100", "-ac", "1", dst], check=True)
        words = estimate_words(dst, texts[gid])
        voices.append({"id": lid, "path": f"assets/voice/{lid}.wav", "words": words})
        print(f"{lid}: {b - a:.2f} s, {len(words)} mots")
    json.dump({"tts_provider": "gemini", "voices": voices}, open(f"{D}/audio_meta.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    missing = [f"l{i:02d}" for i in range(1, 14) if f"l{i:02d}" not in {x["id"] for x in voices}]
    print("OK" if not missing else f"Lignes manquantes : {missing}")


if __name__ == "__main__":
    main()
