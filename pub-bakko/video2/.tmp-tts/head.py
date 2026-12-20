"""Vidéo 2 « C'est quoi le piège ? » (version pub) : écrit index.html et compositions/*.html à partir de audio_meta.json.

Structure : accroche (le commentaire) → boucle ouverte (« le vrai piège, à la fin ») → zéro dépôt → comment ça marche
→ DROP 1 : preuve sociale (+200 en 24 h, ton quartier) → bonus de 500 F expliqué → le vrai piège (fond encre)
→ DROP 2 : urgence (plus de la moitié des places prises) → bakko.win.
Chaque texte tombe sur le mot prononcé (temps mot à mot de realigner.py).
    python generer.py
"""
import json
import os
import subprocess

D = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
GREEN, INK, GROUND, MUTED, GOLD, RED = "#00D26A", "#0F172A", "#F8FAFC", "#64748B", "#FACC15", "#EF4444"

# Vérifié le 15 déc. 2026 dans le Google Sheet des inscriptions : 244 inscriptions sur la seule journée du 14 déc.
# (« plus de 200 en 24 h »), 278 inscrits sur 500 places (« plus de la moitié prises »). Aucun chiffre exact à l'écran.
REMPLI = 0.556
QUARTIERS = [["Adidogomé|1er", "Agoè|2e"], ["Hédzranawoé", "Vakpossito"], ["Baguida", "Avedji", "Tokoin"]]

DROP1, DROP2 = 13.70, 31.70   # les deux drops de musique.wav (le morceau recoupé)
TOTAL = 37.6


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


meta = json.load(open(os.path.join(D, "audio_meta.json"), encoding="utf-8"))
VO = {v["id"]: v for v in meta["voices"]}
ST, DUR = {}, {}
t = 0.0
for v in meta["voices"]:
    DUR[v["id"]] = duration(os.path.join(D, v["path"]))
    if v["id"] == "l10":
        assert DROP2 >= t, (DROP2, t)
        t = DROP2
    ST[v["id"]] = t
    t += DUR[v["id"]]
VOICE_END = t


def w(lid, i, frac=0.0):
    """Temps absolu du mot i de la ligne lid (frac : fraction de sa durée)."""
    x = VO[lid]["words"][i]
    return ST[lid] + x["start"] + frac * (x["end"] - x["start"])


SCENES = [("s1", 0.0, ST["l03"]), ("s2", ST["l03"], ST["l04"]), ("s3", ST["l04"], ST["l05"]),
          ("s4", ST["l05"], DROP1), ("s5", DROP1, ST["l07"]), ("s6", ST["l07"], ST["l08"]),
          ("s7", ST["l08"], DROP2), ("s8", DROP2, ST["l11"]), ("s9", ST["l11"], TOTAL)]
S0 = {s: a for s, a, b in SCENES}


def L(s, t_abs):
    return round(t_abs - S0[s], 3)


