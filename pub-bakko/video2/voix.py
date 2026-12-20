"""Vidéo 2 « C'est quoi le piège ? » : voix off Gemini (Laomedeia) en UNE prise, découpée en lignes l01..l11.

Réutilise la chaîne de la vidéo 1 (../voix_prise_unique.py) : génération, nettoyage des pauses,
découpe mot à mot avec Parakeet, écriture de audio_meta.json (temps de chaque mot).

    python voix.py              # génère la prise puis l'installe
    python voix.py --install    # réinstalle la dernière prise sans nouvelle requête

La clé Gemini reste dans ../.env (jamais affichée).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import voix_prise_unique as V  # noqa: E402

# « Mix » (et non « Mixx ») dans le texte lu ; les montants en lettres pour la voix.
LINES = [
    "C'est quoi le piège ?",
    "Bonne question. Le vrai piège… je te le montre à la fin.",
    "Avec Bakko, tu ne déposes jamais un seul franc. Jamais.",
    "Tu paies comme d'habitude, même en espèces.",
    "C'est le vendeur qui paie Bakko… et Bakko t'en reverse une grande partie.",
    "Résultat : plus de deux cents inscrits à Lomé en vingt-quatre heures ! T'es de quel quartier ?",
    "Et si tu fais partie des cinq cents premiers, tu reçois cinq cents francs de bonus, débloqués après ton premier achat chez un commerçant partenaire.",
    "Alors… le vrai piège ?",
    "C'est de dépenser tous les jours… sans jamais rien récupérer.",
    "Plus de la moitié des places sont déjà prises.",
    "Réserve la tienne, c'est gratuit : bakko point win !",
]

STYLE = (
    "French voiceover for a TikTok ad aimed at young people in Lomé, Togo, answering a viewer's comment. Natural, warm, "
    "close to the listener, like a smart friend talking straight to camera. Quick, punchy rhythm with tiny breaths, never "
    "robotic, never shouting. Emotional arc, line by line: « C'est quoi le piège ? » is playful and knowing, a raised "
    "eyebrow, quoting the viewer's own doubt. « Bonne question. » is warm and amused; « Le vrai piège… je te le montre à "
    "la fin. » is a mysterious, confident teaser, slightly lower, a promise. « Avec Bakko, tu ne déposes jamais un seul "
    "franc. Jamais. » is firm and calm, with a strong, short, decisive « Jamais. ». « Tu paies comme d'habitude, même en "
    "espèces. » is light and easy. « C'est le vendeur qui paie Bakko… et Bakko t'en reverse une grande partie. » is clear "
    "and confident, with a happy lift on « une grande partie ». Then burst with pride and excitement: « Résultat : plus de "
    "deux cents inscrits à Lomé en vingt-quatre heures ! » is thrilled, almost amazed, stressing « vingt-quatre heures »; "
    "« T'es de quel quartier ? » is a playful, smiling challenge. The bonus line is generous and very clear, slower and "
    "well articulated so every word is understood: « cinq cents premiers », « cinq cents francs de bonus », « débloqués "
    "après ton premier achat chez un commerçant partenaire ». Then slow down: « Alors… le vrai piège ? » is low, slower, "
    "dramatic, followed by a short pause. « C'est de dépenser tous les jours… sans jamais rien récupérer. » carries a "
    "touch of frustration and sadness, it hits home. Then urgent and energetic: « Plus de la moitié des places sont déjà "
    "prises. » Finish warm, bright and triumphant on « Réserve la tienne, c'est gratuit : bakko point win ! »."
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
