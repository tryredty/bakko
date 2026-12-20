"""Génère les lignes Gemini manquantes par lots de 3 (offre gratuite : 3 requêtes / minute),
puis transcrit les lignes déjà générées pour obtenir le temps de chaque mot."""
import json
import os
import subprocess
import sys
import time

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, D)
from voix_google import load_env  # noqa: E402

CLI = "C:/Users/DG/.claude/skills/hyperframes/scripts/plugin-cli.mjs"
AUDIO = "C:/Users/DG/.claude/skills/media-use/audio/scripts/audio.mjs"
TMP = f"{D}/.tmp-tts"
env = load_env()
req = json.load(open(f"{D}/audio_request_gemini.json", encoding="utf-8"))
have = {i for i in range(1, 14) if os.path.exists(f"{D}/assets/voice/g{i:02d}.wav")}
todo = [ln for ln in req["lines"] if int(ln["id"][1:]) not in have]
print("déjà là :", sorted(have), "| à générer :", [ln["id"] for ln in todo], flush=True)


def run(lines, out, extra=None):
    r = dict(req, lines=lines)
    for key, val in (extra or {}).items():
        if val is None:
            r.pop(key, None)
        else:
            r[key] = val
    p = f"{TMP}/req_{os.path.basename(out)}"
    json.dump(r, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    subprocess.run(["node", CLI, "--script", AUDIO, "--request", p, "--hyperframes", D, "--out", out, "--only", "tts"],
                   cwd=D, env=env)


if "--wait" in sys.argv:
    time.sleep(65)
for k in range(0, len(todo), 3):
    if k:
        time.sleep(65)
    run(todo[k:k + 3], f"{TMP}/gemini_meta_b{k // 3}.json")

# transcription des lignes déjà générées (aucune requête Gemini)
rec = [{"id": f"t{i:02d}", "audio": f"assets/voice/g{i:02d}.wav"} for i in sorted(have)]
if rec and "--rec" in sys.argv:
    run(rec, f"{TMP}/gemini_meta_rec.json", {"provider": None, "tts_model": None, "voice": None, "style": None})
print("FINI", flush=True)
