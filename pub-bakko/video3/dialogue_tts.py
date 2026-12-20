"""Vidéo 3 v2 « Le calcul » en dialogue : deux amis de Lomé, une seule prise Gemini à deux voix.

Ama (Laomedeia, la voix de la vidéo 1) connaît Bakko ; Kossi (Puck) découvre ce qu'il dépense.
Mot éwé : « Woézon ! » (bienvenue) au début, « Akpé ! » (merci) à la fin. Le texte lu écrit « Woézo » pour que la
voix française ne nasalise pas la fin ; l'écran garde l'orthographe « Woézon ».

    python dialogue_tts.py            # génère la prise -> .tmp-tts/dialogue_<n>.wav
    python dialogue_tts.py --probe    # petit essai à deux voix pour vérifier que l'API accepte deux locuteurs

La clé Gemini reste dans ../.env (jamais affichée).
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(HERE, ".tmp-tts")
MODEL = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--model=")), "gemini-3.8-flash-tts")
VOICES = {"Ama": "Laomedeia", "Kossi": "Puck"}

# (locuteur, texte lu). Calcul d'exemple : 500 + 1 500 + 500 = 2 500 F par jour ; × 365 = 912 500 F.
LINES = [
    ("Ama", "Woé-zo, mon frère ! Tu sais combien t'as dépensé cette année ?",
     "« Woé-zo » is the Ewe welcome: say it slowly and proudly in three clear syllables, wo-é-zo, like greeting a friend "
     "who just arrived; then a teasing question, leaning in"),
    ("Kossi", "Euh… pas beaucoup ?", "casual, unsure, a little laugh"),
    ("Ama", "Presque un million !", "drops the bomb with relish, big smile, punchy"),
    ("Kossi", "Hein ?! Un million ?!", "genuinely shocked, voice jumps up, cuts in fast"),
    ("Ama", "Zém, shawarma, crédit, deux mille cinq cents par jour, fois trois cent soixante-cinq !",
     "one fast fluid breath, no pauses between the items, quick and playful like counting on her fingers, "
     "accelerating up to « trois cent soixante-cinq »"),
    ("Kossi", "Neuf cent mille ?! Et j'ai récupéré combien ?", "stunned on « neuf cent mille », then worried and hopeful"),
    ("Ama", "Zéro.", "a beat of silence, then flat, deadpan, heavy"),
    ("Kossi", "Aïe aïe aïe… tout ça, parti !", "dramatic lament, half laughing, half crying, very expressive"),
    ("Ama", "Et si une partie te revenait ?", "softer, mysterious, a knowing smile"),
    ("Kossi", "Comment ça ?", "intrigued, quick"),
    ("Ama", "Avec Bakko ! Tu paies comme d'habitude, même en espèces… et une partie te revient !",
     "bursts with excitement on « Avec Bakko ! », then bright and clear, a happy lift on « une partie te revient »"),
    ("Kossi", "Faut déposer de l'argent ?", "suspicious, half joking"),
    ("Ama", "Jamais ! Et c'est gratuit : bakko point win !", "firm and joyful on « Jamais ! », clear and upbeat on « bakko point win »"),
    ("Kossi", "Je m'inscris direct ! Et toi, tu dépenses combien par jour ? Dis-le en commentaire !",
     "won over and excited, then turns to the viewer with a playful challenge; no laugh"),
    ("Ama", "Akpé !", "warm and grateful, calm, no laugh before it (« Akpé » is Ewe for thank you, said ak-pé, the kp said together)"),
]

STYLE = (
    "Real, lively conversation between two young friends, recorded for TikTok. They speak natural, everyday standard "
    "French with NO imitated or regional accent: no African, no Parisian street, no foreign accent, just their own "
    "neutral, clear French voice. Casual and spontaneous, like friends chatting, never a voice-over. Full of energy, "
    "joy and genuine emotion, fast back-and-forth with almost no dead air, never robotic, never like an advert, never "
    "shouting. Ama is the clever, playful friend who knows the trick, a big smile in her voice. Kossi is the spender "
    "who discovers it: expressive, dramatic, very reactive, funny. Only the two Ewe words (« Woé-zo » and « Akpé ») "
    "are said the Ewe way, naturally, without changing the accent of the rest."
)

PROBE = [LINES[0], LINES[3], LINES[-1]]


def key():
    for line in open(os.path.join(os.path.dirname(HERE), ".env"), encoding="utf-8"):
        k, _, v = line.strip().partition("=")
        if k in ("GEMINI_API_KEY", "GOOGLE_API_KEY") and v:
            return v.strip().strip('"').strip("'")
    sys.exit("Clé Gemini introuvable dans ../.env")


def synth(lines, out):
    secret = key()
    body = {
        "model": MODEL,
        "input": [{"type": "user_input", "content": [
            {"type": "text", "text": t, "annotations": [{"type": "speech_metadata", "speaker": s,
                                                          "style": f"{STYLE} This line: {e}."}]}
            for s, t, e in lines]}],
        "response_format": {"type": "audio", "mime_type": "audio/wav"},
        "generation_config": {"speech_config": [{"voice": v, "speaker": s} for s, v in VOICES.items()]},
        "store": False,
    }
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/interactions",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "x-goog-api-key": secret})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                payload = json.load(r)
            break
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace").replace(secret, "[redacted]")
            print(f"HTTP {e.code} : {detail[:900]}")
            if e.code in (500, 503, 429) and attempt < 3:
                time.sleep(25)
                continue
            sys.exit(1)
        except Exception as e:  # timeout, réseau
            print("erreur :", str(e).replace(secret, "[redacted]")[:300])
            if attempt < 3:
                time.sleep(25)
                continue
            sys.exit(1)
    audio = [p for st in payload.get("steps", []) if st.get("type") == "model_output"
             for p in st.get("content", []) if p.get("type") == "audio"]
    if payload.get("status") != "completed" or len(audio) != 1:
        sys.exit(f"Réponse inattendue : statut {payload.get('status')}, {len(audio)} bloc(s) audio")
    open(out, "wb").write(base64.b64decode(audio[0]["data"]))
    print("OK :", out)


if __name__ == "__main__":
    os.makedirs(TMP, exist_ok=True)
    if "--probe" in sys.argv:
        synth(PROBE, os.path.join(TMP, "probe.wav"))
    else:
        n = len([f for f in os.listdir(TMP) if f.startswith("dialogue_") and f.endswith(".wav")]) + 1
        synth(LINES, os.path.join(TMP, f"dialogue_{n}.wav"))
        json.dump({"model": MODEL, "voices": VOICES, "style": STYLE, "lines": LINES},
                  open(os.path.join(TMP, f"dialogue_{n}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
