"""Vidéo 3 « Le calcul qui fait mal » : voix off Gemini (Laomedeia, la voix de la vidéo 1) en UNE prise, lignes l01..l09.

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

# Calcul d'exemple : 500 (zém) + 1 500 (shawarma) + 500 (crédit) = 2 500 F par jour ; × 365 = 912 500 F.
LINES = [
    "Cette année, t'as dépensé presque un million…",
    "…et t'as récupéré : zéro.",
    "Zém, shawarma, crédit : deux mille cinq cents par jour.",
    "Fois trois cent soixante-cinq : plus de neuf cent mille francs.",
    "Tout ça… parti.",
    "Et si une partie revenait ?",
    "Avec Bakko, tu paies comme d'habitude, même en espèces… et une partie te revient.",
    "Jamais de dépôt. C'est gratuit : bakko point win !",
    "Et toi, tu dépenses combien par jour ?",
]

STYLE = (
    "French voiceover for a TikTok video aimed at young people in Lomé, Togo. A smart, close friend telling you a "
    "shocking fact about your own money, straight to camera. Natural, warm, conversational, quick punchy rhythm with "
    "tiny breaths, never robotic, never shouting, never sounding like an advert. Emotional arc, line by line: "
    "« Cette année, t'as dépensé presque un million… » is intriguing and a little shocked, leaning in, stressing "
    "« presque un million ». « …et t'as récupéré : zéro. » is a deadpan punch, a tiny pause before a flat, heavy « zéro ». "
    "« Zém, shawarma, crédit : deux mille cinq cents par jour. » is a quick rhythmic list, like counting on your fingers. "
    "« Fois trois cent soixante-cinq : plus de neuf cent mille francs. » builds and accelerates, ending in disbelief on "
    "« neuf cent mille francs ». « Tout ça… parti. » is low, slow and deflated, a sigh, a real pause before « parti ». "
    "Then the mood flips: « Et si une partie revenait ? » is soft, hopeful, curious, with a smile. « Avec Bakko, tu paies "
    "comme d'habitude, même en espèces… et une partie te revient. » is bright, warm and confident, a happy lift on "
    "« une partie te revient ». « Jamais de dépôt. » is firm and calm; « C'est gratuit : bakko point win ! » is upbeat and "
    "clear. « Et toi, tu dépenses combien par jour ? » is a playful, smiling, direct challenge to the viewer."
)

V.LINES = LINES
V.IDS = [f"l{i:02d}" for i in range(1, len(LINES) + 1)]
V.STYLE = STYLE
V.D = HERE
V.TMP = os.path.join(HERE, ".tmp-tts")
V.RAW = os.path.join(HERE, "assets", "voice", "take.wav")
os.makedirs(V.TMP, exist_ok=True)
os.makedirs(os.path.join(HERE, "assets", "voice"), exist_ok=True)

if __name__ == "__main__":
    if "--install" not in sys.argv:
        V.generate()
    V.install()
