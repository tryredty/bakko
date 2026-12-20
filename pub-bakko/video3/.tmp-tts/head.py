"""Vidéo 3 « Le calcul qui fait mal » : écrit assets/audio/musique.wav, index.html et compositions/*.html
à partir de audio_meta.json (temps mot à mot de realigner.py).

Structure : le choc (presque 1 million dépensé, 0 F récupéré) → le calcul (exemple) → « Tout ça… parti. » (la musique
se coupe) → DROP sur « revenait » (les billets reviennent, fond vert) → Bakko en une phrase → jamais de dépôt, bakko.win
→ « Et toi, tu dépenses combien par jour ? » (question pour les commentaires, qui relance la boucle).
    python generer.py
"""
import json
import math
import os
import subprocess

D = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
GREEN, INK, GROUND, MUTED, RED, DEEP = "#00D26A", "#0F172A", "#F8FAFC", "#64748B", "#EF4444", "#064E2B"

# Calcul d'exemple, marqué « exemple » à l'écran : 500 + 1 500 + 500 = 2 500 F par jour ; × 365 = 912 500 F.
JOUR = [("Zém", 500), ("Shawarma", 1500), ("Crédit", 500)]
PAR_JOUR = sum(v for _, v in JOUR)
PAR_AN = PAR_JOUR * 365
assert (PAR_JOUR, PAR_AN) == (2500, 912500)


def fr(n):
    return f"{n:,}".replace(",", " ")


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


meta = json.load(open(os.path.join(D, "audio_meta.json"), encoding="utf-8"))
VO = {v["id"]: v for v in meta["voices"]}
GAP = {"l06": 0.25, "l07": 0.06, "l08": 0.05, "l09": 0.05}   # silence avant la ligne (le reste est enchaîné)
ST, DUR = {}, {}
t = 0.0
for v in meta["voices"]:
    DUR[v["id"]] = duration(os.path.join(D, v["path"]))
    t += GAP.get(v["id"], 0.0)
    ST[v["id"]] = round(t, 3)
    t += DUR[v["id"]]
VOICE_END = t
TOTAL = round(VOICE_END + 1.7, 2)


def w(lid, i, frac=0.0):
    """Temps absolu du mot i de la ligne lid (frac : fraction de sa durée)."""
    x = VO[lid]["words"][i]
    return ST[lid] + x["start"] + frac * (x["end"] - x["start"])


DROP = round(w("l06", 4), 3)     # « revenait »
CUT = round(w("l05", 2) - 0.03, 3)  # la musique s'arrête sur « parti »

SCENES = [("s1", 0.0, ST["l03"]), ("s2", ST["l03"], ST["l06"]), ("s3", ST["l06"], ST["l07"]),
          ("s4", ST["l07"], ST["l08"]), ("s5", ST["l08"], TOTAL)]
S0 = {s: a for s, a, b in SCENES}


def L(s, t_abs):
    return round(t_abs - S0[s], 3)


# ------------------------------------------------------------------ musique : l'amapiano de la vidéo 1, drop sur « revenait »
SRC_MUSIC = os.path.join(D, "assets", "audio", "amapiano_7777523a.wav")   # catalogue HeyGen, 122 BPM
BPM, BEAT0, DROP_BAR = 122.0, 0.446, 4
BAR = 240 / BPM


def build_music():
    """Intro du morceau allongée sur les mesures pour que son drop tombe pile sur « revenait », puis le corps du morceau."""
    import numpy as np
    sr, xf = 44100, 441
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC_MUSIC, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2)
    b = lambda k: BEAT0 + k * BAR
    drop, intro = b(DROP_BAR), b(DROP_BAR) - b(0)
    m = max(0, math.ceil((DROP - intro) / BAR))
    segs = [(drop - DROP, drop)] if m == 0 else (
        [(b(0) + m * BAR + intro - DROP, b(1))] + [(b(0), b(1))] * (m - 1) + [(b(0), drop)])
    segs.append((drop, drop + TOTAL - DROP + 0.5))
    out = []
    for i, (s0, e0) in enumerate(segs):
        seg = x[int(round(s0 * sr)):int(round(e0 * sr)) + xf].copy()
        if i:
            seg[:xf] *= np.linspace(0, 1, xf)[:, None]
            out[-1][-xf:] *= np.linspace(1, 0, xf)[:, None]
            out[-1][-xf:] += seg[:xf]
            seg = seg[xf:]
        out.append(seg)
    y = np.concatenate(out)
    dst = os.path.join(D, "assets", "audio", "musique.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", "-ar", "48000", dst],
                   input=y.astype(np.float32).tobytes(), check=True)
    return dst


