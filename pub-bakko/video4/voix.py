"""Vidéo 4 « Sans Bakko / Avec Bakko » : voix off Gemini (Laomedeia, la voix de la vidéo 1), en UNE prise.

Réutilise la chaîne de la vidéo 1 (../voix_prise_unique.py) : génération, nettoyage des pauses,
découpe par ligne, audio_meta.json. Puis `python realigner.py` pour les temps mot à mot.

    python voix.py --gen=3        # génère 3 prises (.tmp-tts/take_1..3.wav), sans installer
    python voix.py --take=2       # installe la prise 2 (nettoyage, découpe l01..l09)

La clé Gemini reste dans ../.env (jamais affichée).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import voix_prise_unique as V  # noqa: E402

# Achats d'exemple, taux de la démo : shawarma 2 500 F à 6 % = 150 ; barbier 2 500 F à 8 % = 200 ;
# jus 1 000 F à 6 % = 60 ; total 410 F. Plus de bonus de bienvenue : les 500 places fondateurs sont prises.
# v2 : plus de peps à droite, une gauche franchement triste, remerciement et lots à gagner à la fin.
LINES = [
    "Même shawarma, deux téléphones… mais un seul te rembourse !",
    "À gauche : deux mille cinq cents francs, je paie… et rien. Même pas merci.",
    "À droite : je paie pareil, je scanne… et hop ! Cent cinquante francs qui reviennent direct !",
    "Le barbier ? Plus deux cents ! Le jus ? Plus soixante !",
    "Et à gauche ? Toujours zéro… la tristesse.",
    "Fin de journée : zéro… contre quatre cent dix francs ! De quoi payer mon forfait internet !",
    "Et merci à vous : les cinq cents places fondateurs sont parties en moins de trois jours !",
    "Les inscriptions continuent sur bakko point win, et il y aura des lots à gagner pour les inscrits !",
    "Alors, team gauche ou team droite ? Dis-le en commentaire !",
]

STYLE = (
    "A young woman showing her followers a cool new app on TikTok, talking straight to camera. She speaks natural, "
    "everyday standard French with NO imitated or regional accent: her own neutral, clear voice. MAXIMUM pep: bubbly, "
    "beaming, fast and bouncy, a huge smile you can hear, genuinely thrilled, like telling her best friends a crazy good "
    "plan; tiny breaths only, no dead air, never robotic, never like a radio advert, never shouting. The LEFT phone "
    "lines must sound boring and sad, the RIGHT phone lines must sound exciting, so the contrast is big. Line by line: "
    "« Même shawarma, deux téléphones… mais un seul te rembourse ! » is a teasing, punchy hook, stress « un seul ». "
    "« À gauche : deux mille cinq cents francs, je paie… et rien. Même pas merci. » turns flat, bored and deflated, "
    "lower and slower, a comic sigh before a dry « et rien », then a sulky, mocking « Même pas merci ». "
    "« À droite : je paie pareil, je scanne… » snaps back to bright and fast, building suspense, then « et hop ! Cent "
    "cinquante francs qui reviennent direct ! » explodes with joy, almost laughing. « Le barbier ? Plus deux cents ! "
    "Le jus ? Plus soixante ! » is a fast, rhythmic, triumphant rapid-fire. « Et à gauche ? Toujours zéro… la tristesse. » "
    "drops to a fake-pitying, deadpan, comically sad tone, slow, a little sigh on « la tristesse ». « Fin de journée : "
    "zéro… contre quatre cent dix francs ! » is a proud, gleeful reveal with a beat before « quatre cent dix francs », "
    "then « De quoi payer mon forfait internet ! » is happy and light. « Et merci à vous : les cinq cents places "
    "fondateurs sont parties en moins de trois jours ! » is warm, grateful and amazed, stress « moins de trois jours ». "
    "« Les inscriptions continuent sur bakko point win, et il y aura des lots à gagner pour les inscrits ! » is "
    "thrilling and clear, slow just enough on « bakko point win » and « des lots à gagner ». « Alors, team gauche ou "
    "team droite ? Dis-le en commentaire ! » is a playful, smiling challenge to the viewer."
)

V.LINES = LINES
V.IDS = [f"l{i:02d}" for i in range(1, len(LINES) + 1)]
V.STYLE = STYLE
V.D = HERE
V.TMP = os.path.join(HERE, ".tmp-tts")
V.RAW = os.path.join(HERE, "assets", "voice", "take.wav")
os.makedirs(V.TMP, exist_ok=True)

if __name__ == "__main__":
    gen = next((int(a.split("=", 1)[1]) for a in sys.argv if a.startswith("--gen=")), 0)
    for _ in range(gen):
        V.generate()
        n = 1
        while os.path.exists(os.path.join(V.TMP, f"take_{n}.wav")):
            n += 1
        shutil.copy(V.RAW, os.path.join(V.TMP, f"take_{n}.wav"))
        print(f"prise {n} enregistrée", flush=True)
    take = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--take=")), None)
    if take:
        shutil.copy(os.path.join(V.TMP, f"take_{take}.wav"), V.RAW)
        V.install()
