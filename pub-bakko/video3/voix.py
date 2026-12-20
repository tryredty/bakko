"""Vidéo 3 « Le calcul qui fait mal », v2 en dialogue : installe une prise de dialogue_tts.py, lignes l01..l15.

Réutilise la chaîne de la vidéo 1 (../voix_prise_unique.py) : génération, nettoyage des pauses,
découpe par ligne, écriture de audio_meta.json. Puis `python realigner.py` pour les temps mot à mot.

    python voix.py              # génère la prise puis l'installe
    python voix.py --install    # réinstalle la dernière prise sans nouvelle requête

La clé Gemini reste dans ../.env (jamais affichée).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import voix_prise_unique as V  # noqa: E402

# v2 : dialogue Ama / Kossi généré par dialogue_tts.py (une prise Gemini à deux voix) ; on installe la prise choisie.
from dialogue_tts import LINES as DIALOGUE  # noqa: E402

LINES = [t for _, t, _ in DIALOGUE]
SPEAKERS = [s for s, _, _ in DIALOGUE]
STYLE = "dialogue (voir dialogue_tts.py)"
TAKE = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--take=")), "2")

V.LINES = LINES
V.IDS = [f"l{i:02d}" for i in range(1, len(LINES) + 1)]
V.STYLE = STYLE
V.D = HERE
V.TMP = os.path.join(HERE, ".tmp-tts")
V.RAW = os.path.join(HERE, "assets", "voice", "take.wav")
os.makedirs(V.TMP, exist_ok=True)
os.makedirs(os.path.join(HERE, "assets", "voice"), exist_ok=True)

if __name__ == "__main__":
    import json
    import shutil
    src = os.path.join(V.TMP, f"dialogue_{TAKE}.wav")
    shutil.copy(src, V.RAW)
    json.dump({"model": "gemini-3.8-flash-tts", "voice": "Laomedeia+Puck", "lines": LINES},
              open(os.path.join(V.TMP, "take_info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    V.install()
