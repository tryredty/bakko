"""Voix off Gemini en UNE seule prise (plus fluide et plus dynamique), découpée en lignes l01..l14.

Une seule requête Gemini pour tout le texte : même énergie du début à la fin, enchaînements naturels.
La prise est ensuite nettoyée (niveau, pauses trop longues raccourcies) puis coupée en lignes dans les
pauses, pour que generer_scenes.py / generer_reels.py calent l'animation sur chaque phrase.

    python voix_prise_unique.py              # génère la prise puis l'installe
    python voix_prise_unique.py --install    # réinstalle la dernière prise sans requête Gemini
    python generer_scenes.py && python generer_reels.py

Prérequis : pub-bakko/.env avec  GEMINI_API_KEY=...  (jamais affichée).
"""
import base64
import difflib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.request
from collections import Counter

from voix_google import D, TMP, estimate_words, load_env, lufs, speech_segments

CLI = "C:/Users/DG/.claude/skills/hyperframes/scripts/plugin-cli.mjs"
AUDIO = "C:/Users/DG/.claude/skills/media-use/audio/scripts/audio.mjs"
VOICE = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--voice=")), "Laomedeia")
MODELS = ["gemini-3.8-flash-tts", "gemini-3.1-flash-tts", "gemini-2.5-pro-preview-tts", "gemini-3.8-flash-lite-tts"]
# Consignes de jeu : arc émotionnel d'une pub (frustration -> curiosité -> révélation -> joie -> urgence -> sourire).
STYLE = ("High-energy French voiceover for a TikTok / Instagram ad, young West African vibe. A big smile in the voice, "
         "genuinely excited and enthusiastic, punchy, fast and bouncy rhythm, no dead air, only tiny breaths between "
         "sentences. Emotional arc: the first three sentences are relatable and teasing, with a playful sigh on "
         "« il part ». « Et s'il revenait ? » is curious and intriguing. « Voici Bakko ! » bursts with joy, like "
         "revealing a great surprise. The explanation is upbeat, confident and crystal clear, stressing the amounts "
         "« deux cents francs » and « dix mille francs ». « Et boum ! » is amazed and happy. The launch sentences are "
         "urgent and thrilling (« cinq cents places »), the bonus sentence generous and excited, with a real smile on « tu reçois cinq cents francs de bonus de départ ! ». Finish warm and "
         "triumphant on « Ton argent revient ! ». Never monotone, never robotic, never shouting.")

# « Mix » (et non « Mixx ») dans le texte lu : sinon la voix dit parfois « micro ». L'écran garde « Mixx by Yas ».
LINES = [
    "À Lomé, chaque jour, tu dépenses.",
    "Un shawarma. Une coupe chez le barbier. Des baskets.",
    "Et tout cet argent… il part.",
    "Et s'il revenait ?",
    "Voici Bakko !",
    "Tu paies comme d'habitude : en espèces, Mix ou Flooz.",
    "Tu scannes le QR Bakko à la caisse, le vendeur valide en deux secondes.",
    "Et boum ! Une partie de ton argent revient direct sur ton téléphone !",
    "Ton solde grimpe à chaque achat. Dès deux cents francs, tu le convertis en forfait internet ou appel.",
    "Et dès dix mille francs, tu retires ton argent sur Mix ou Flooz !",
    "C'est gratuit, et ça marche même en espèces !",
    "L'appli arrive bientôt à Lomé, mais il n'y a que cinq cents places au lancement !",
    "Inscris-toi vite sur la liste d'attente, et tu reçois cinq cents francs de bonus de départ ! Ils sont débloqués dès ton premier achat.",
    "Bakko. Ton argent revient ! Réserve ta place sur bakko point win !",
]
IDS = [f"l{i:02d}" for i in range(1, len(LINES) + 1)]
RAW = f"{D}/assets/voice/take.wav"
MAX_PAUSE = 0.42   # une pause plus longue est raccourcie à SHORT_PAUSE
SHORT_PAUSE = 0.3


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def duration(p):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]).stdout.strip())


def generate():
    env = load_env()
    for model in MODELS:
        req = {"provider": "gemini", "tts_model": model, "voice": VOICE, "lang": "fr", "style": STYLE,
               "bgm": {"mode": "none"}, "lines": [{"id": "take", "text": " ".join(LINES)}]}
        p = f"{TMP}/req_take.json"
        json.dump(req, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        before = os.path.getmtime(RAW) if os.path.exists(RAW) else 0
        r = run(["node", CLI, "--script", AUDIO, "--request", p, "--hyperframes", D, "--out", f"{TMP}/take_meta.json",
                 "--only", "tts"], cwd=D, env=env)
        ok = os.path.exists(RAW) and os.path.getmtime(RAW) > before and duration(RAW) > 20
        msg = (r.stdout + r.stderr)
        quota = "429" in msg or "quota" in msg.lower() or "RESOURCE_EXHAUSTED" in msg
        print(f"{model} : {'OK' if ok else ('quota atteint' if quota else 'échec')}", flush=True)
        if ok:
            shutil.copy(RAW, f"{TMP}/take_{VOICE}_{model}.wav")
            json.dump({"model": model, "voice": VOICE, "style": STYLE, "lines": LINES},
                      open(f"{TMP}/take_info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            return model
        if not quota:
            print(msg[-800:])
    sys.exit("Aucun modèle Gemini n'a pu générer la prise (quota du jour atteint ?).")


def silences(path, noise="-40dB", d=0.06):
    out = run(["ffmpeg", "-hide_banner", "-i", path, "-af", f"silencedetect=n={noise}:d={d}", "-f", "null", "-"]).stderr
    return list(zip([float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", out)],
                    [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]))


def clean(src, dst):
    """Niveau -16 LUFS, début/fin coupés, pauses trop longues raccourcies."""
    tmp = f"{TMP}/take_lvl.wav"
    gain = -16.0 - lufs(src)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", src, "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.93:level=false", "-ar", "44100", "-ac", "1", tmp], check=True)
    dur = duration(tmp)
    sil = [(max(0.0, a), b) for a, b in silences(tmp, "-42dB", 0.06)]
    keep, t = [], 0.0
    for a, b in sil:
        if a <= 0.01:                       # silence de tête
            t = max(0.0, b - 0.05)
            continue
        if b >= dur - 0.01:                 # silence de fin
            keep.append((t, min(dur, a + 0.12)))
            t = None
            break
        if b - a > MAX_PAUSE:               # pause trop longue : on garde le début et la fin
            half = SHORT_PAUSE / 2
            keep.append((t, a + half))
            t = b - half
    if t is not None:
        keep.append((t, dur))
    parts = "".join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=N/SR/TB[p{i}];" for i, (a, b) in enumerate(keep))
    cat = "".join(f"[p{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1,afade=t=in:d=0.02[o]"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", tmp, "-filter_complex", parts + cat,
                    "-map", "[o]", "-ar", "44100", "-ac", "1", dst], check=True)
    return dur, duration(dst)


def weight(text):
    """Poids d'une ligne ~ son temps de parole : lettres + un peu pour chaque ponctuation."""
    return len(re.sub(r"[^\w]", "", text)) + 4 * len(re.findall(r"[,:;]", text)) + 7 * len(re.findall(r"[.?!…]", text))


def cut_points(path):
    """Choisit, parmi les pauses de la prise, celles qui séparent les lignes (programmation dynamique) :
    proche de la position attendue d'après la longueur du texte, et de préférence une vraie pause."""
    segs = speech_segments(path, "-40dB", 0.07)
    gaps = [(segs[j][1], segs[j + 1][0]) for j in range(len(segs) - 1)]
    t0, t1 = segs[0][0], segs[-1][1]
    w = [weight(x) for x in LINES]
    cum, tot = 0, sum(w)
    expect = []
    for x in w[:-1]:
        cum += x
        expect.append(t0 + (t1 - t0) * cum / tot)
    K, M = len(expect), len(gaps)
    if M < K:
        sys.exit(f"Pas assez de pauses dans la prise ({M}) pour {K + 1} lignes.")

    def cost(k, j):
        a, b = gaps[j]
        return ((a + b) / 2 - expect[k]) ** 2 / 0.8 - 1.2 * math.log(max(b - a, 0.07) / 0.07)
    INF = float("inf")
    best = [[INF] * M for _ in range(K)]
    prev = [[-1] * M for _ in range(K)]
    for j in range(M):
        best[0][j] = cost(0, j)
    for k in range(1, K):
        run_min, run_arg = INF, -1
        for j in range(M):
            if j - 1 >= 0 and best[k - 1][j - 1] < run_min:
                run_min, run_arg = best[k - 1][j - 1], j - 1
            if run_arg >= 0:
                best[k][j] = run_min + cost(k, j)
                prev[k][j] = run_arg
    j = min(range(M), key=lambda x: best[K - 1][x])
    chosen = []
    for k in range(K - 1, -1, -1):
        chosen.append(j)
        j = prev[k][j]
    chosen.reverse()
    return [gaps[j] for j in chosen], expect


def norm(w):
    w = unicodedata.normalize("NFD", w.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if unicodedata.category(c) != "Mn"))


def transcribe(path, segs):
    """Transcrit chaque plage de parole (une seule requête au modèle texte Gemini)."""
    key = load_env()["GEMINI_API_KEY"]
    parts = [{"text": "Voici des extraits audio successifs d'une voix off en français. Transcris chaque extrait mot "
                      "à mot, sans rien corriger ni ajouter, nombres écrits en toutes lettres. Réponds uniquement en "
                      "JSON : une liste de chaînes, une par extrait, dans l'ordre."}]
    for i, (a, b) in enumerate(segs):
        clip = f"{TMP}/seg_{i:02d}.wav"
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", path, "-af",
                        f"atrim={max(0, a - 0.03):.3f}:{b + 0.03:.3f}", "-ar", "16000", "-ac", "1", clip], check=True)
        parts.append({"text": f"Extrait {i + 1} :"})
        parts.append({"inline_data": {"mime_type": "audio/wav", "data": base64.b64encode(open(clip, "rb").read()).decode()}})
    n = len(segs)
    schema = {"type": "ARRAY", "minItems": n, "maxItems": n,
              "items": {"type": "OBJECT", "properties": {"extrait": {"type": "INTEGER"}, "texte": {"type": "STRING"}},
                        "required": ["extrait", "texte"]}}
    parts[0]["text"] += f" Il y a exactement {n} extraits : renvoie exactement {n} objets {{extrait, texte}}, extrait = 1 à {n}."
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseMimeType": "application/json", "responseSchema": schema, "temperature": 0}}
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent",
                                 data=json.dumps(body).encode(), headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=180))
    items = json.loads(d["candidates"][0]["content"]["parts"][0]["text"])
    by = {int(x["extrait"]): x["texte"] for x in items}
    out = [by.get(i + 1, "") for i in range(n)]
    if len(by) != n or not all(1 <= k <= n for k in by):
        raise ValueError(f"{len(out)} transcriptions pour {len(segs)} extraits")
    return [str(x) for x in out]


def cut_by_transcript(path):
    """Coupe entre les lignes d'après le texte réellement prononcé dans chaque plage de parole."""
    segs = speech_segments(path, "-40dB", 0.07)
    trans = transcribe(path, segs)
    W, Wl, Wo = [], [], []
    for k, line in enumerate(LINES):
        for w in line.split():
            if norm(w):
                W.append(norm(w)); Wl.append(k); Wo.append(w)
    # mots coupés entre deux plages (« Ba- » / « -cko ») : recollés dans la première plage
    trans = list(trans)
    for i in range(len(trans) - 1):
        a_, b_ = trans[i].rstrip(), trans[i + 1].lstrip()
        if a_.endswith("-") and b_.startswith("-"):
            first, _, rest = b_[1:].partition(" ")
            trans[i], trans[i + 1] = a_[:-1] + first, rest
    vocab = sorted(set(W))
    T, Ts, Tpos = [], [], []
    for i, txt in enumerate(trans):
        ws = [w for w in txt.split() if norm(w)]
        # orthographe approchante (« Backo ») : on la ramène au mot du script
        ws = [w if norm(w) in vocab else (difflib.get_close_matches(norm(w), vocab, 1, 0.75) or [w])[0] for w in ws]
        lens = [len(norm(w)) + 1 for w in ws]
        acc = 0
        for w, ln in zip(ws, lens):
            T.append(norm(w)); Ts.append(i); Tpos.append(acc / max(1, sum(lens))); acc += ln
    tline = [None] * len(T)
    wtime = [None] * len(W)
    for blk in difflib.SequenceMatcher(None, W, T, autojunk=False).get_matching_blocks():
        for o in range(blk.size):
            j = blk.b + o
            tline[j] = Wl[blk.a + o]
            a, b = segs[Ts[j]]
            wtime[blk.a + o] = a + (b - a) * Tpos[j]
    # mots du script non reconnus : temps interpolé entre leurs voisins
    known = [i for i, t in enumerate(wtime) if t is not None]
    for i in range(len(W)):
        if wtime[i] is None:
            lo = max([k for k in known if k < i], default=None)
            hi = min([k for k in known if k > i], default=None)
            if lo is None:
                wtime[i] = wtime[hi]
            elif hi is None:
                wtime[i] = wtime[lo] + 0.25 * (i - lo)
            else:
                wtime[i] = wtime[lo] + (wtime[hi] - wtime[lo]) * (i - lo) / (hi - lo)
    # mots non reconnus : on prend la ligne du mot précédent
    last = 0
    for i in range(len(tline)):
        tline[i] = last if tline[i] is None else max(last, tline[i])
        last = tline[i]
    cuts = []
    for k in range(1, len(LINES)):
        idx = next((i for i, l in enumerate(tline) if l >= k), None)
        if idx is None:
            raise ValueError(f"ligne {k + 1} introuvable dans la transcription")
        s = Ts[idx]
        if idx == 0 or Ts[idx - 1] != s:          # la ligne commence avec une plage : on coupe dans la pause
            a = segs[s - 1][1] if s else 0.0
            cuts.append((a, segs[s][0]))
        else:                                     # pas de pause : coupe à l'intérieur de la plage
            a, b = segs[s]
            t = a + (b - a) * Tpos[idx]
            cuts.append((t - 0.02, t + 0.02))
    for i, (a, b) in enumerate(segs):
        print(f"  [{a:5.2f}-{b:5.2f}] L{min(l for l, ts in zip(tline, Ts) if ts == i) + 1 if i in Ts else '?'} {trans[i]}")
    return cuts, [(Wl[i], Wo[i], wtime[i]) for i in range(len(W))]


def cut_by_parakeet(path):
    """Découpe d'après les temps de chaque mot donnés par Parakeet (transcription locale, mot à mot).

    Plus fiable que la transcription Gemini par morceaux quand le débit est rapide et qu'il y a peu de pauses.
    Renvoie (coupes, [(ligne, mot du script, temps)]) comme cut_by_transcript."""
    out = f"{TMP}/asr_take"
    os.makedirs(out, exist_ok=True)
    r = run(["node", CLI, "transcribe", path, "-d", out, "--engine", "parakeet", "--json"], cwd=D)
    asr = json.load(open(f"{out}/transcript.json", encoding="utf-8"))
    if not asr:
        raise ValueError("transcription vide : " + (r.stdout + r.stderr)[-300:])
    # mots du script ; les nombres dits en toutes lettres sont comparés aux chiffres de la transcription
    W = []  # (ligne, mot original, clé de comparaison)
    for k, line in enumerate(LINES):
        toks = [t for t in line.split() if norm(t)]
        i = 0
        while i < len(toks):
            a, b = norm(toks[i]), norm(toks[i + 1]) if i + 1 < len(toks) else ""
            num = {("deux", "cents"): "200", ("deux", "mille"): "2000", ("dix", "mille"): "10000", ("cinq", "cents"): "500"}.get((a, b))
            if num:
                W += [(k, toks[i], num), (k, toks[i + 1], "\0")]
                i += 2
            else:
                W.append((k, toks[i], a))
                i += 1
    A_ = [norm(w["text"]) for w in asr]
    # alignement global (Needleman-Wunsch) avec un score de ressemblance : tolère « showarma », « Mix », « argument »
    def sim(x, y):
        if not x or not y or x == "\0":
            return -1.0
        return 2 * difflib.SequenceMatcher(None, x, y).ratio() - 1
    n, m, GAP = len(W), len(A_), -0.45
    S = [[0.0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        S[i][0] = i * GAP
    for j in range(1, m + 1):
        S[0][j] = j * GAP
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            S[i][j] = max(S[i - 1][j - 1] + sim(W[i - 1][2], A_[j - 1]), S[i - 1][j] + GAP, S[i][j - 1] + GAP)
    match, i, j = {}, n, m
    while i > 0 and j > 0:
        sc = sim(W[i - 1][2], A_[j - 1])
        if abs(S[i][j] - (S[i - 1][j - 1] + sc)) < 1e-9:
            if sc > -0.2:  # paire assez ressemblante : le mot du script prend le temps du mot entendu
                match[i - 1] = j - 1
            i, j = i - 1, j - 1
        elif abs(S[i][j] - (S[i - 1][j] + GAP)) < 1e-9:
            i -= 1
        else:
            j -= 1
    t0 = [asr[match[i]]["start"] if i in match else None for i in range(len(W))]
    t1 = [asr[match[i]]["end"] if i in match else None for i in range(len(W))]
    known = [i for i in range(len(W)) if t0[i] is not None]
    if len(known) < len(W) * 0.6:
        raise ValueError(f"trop peu de mots reconnus ({len(known)}/{len(W)})")
    for i in range(len(W)):  # mots non reconnus : interpolés entre leurs voisins
        if t0[i] is None:
            lo = max((k for k in known if k < i), default=None)
            hi = min((k for k in known if k > i), default=None)
            if lo is None:
                t0[i] = t0[hi]
            elif hi is None:
                t0[i] = t1[lo] + 0.25 * (i - lo)
            else:
                t0[i] = t0[lo] + (t0[hi] - t0[lo]) * (i - lo) / (hi - lo)
            t1[i] = t0[i] + 0.2
    sil = silences(path, d=0.04)
    cuts = []
    for k in range(1, len(LINES)):
        f = next(i for i, w in enumerate(W) if w[0] == k)
        end_prev, start = t1[f - 1], t0[f]
        lo_, hi_ = min(end_prev, start) - 0.08, max(end_prev, start) + 0.08
        inside = [(a, b) for a, b in sil if b > lo_ and a < hi_]
        if inside:
            a, b = max(inside, key=lambda x: x[1] - x[0])
            cuts.append((max(a, lo_), min(b, hi_)))
        elif start > end_prev:
            cuts.append((end_prev, start))
        else:
            cuts.append((start - 0.04, start - 0.01))
    for k in range(len(LINES)):
        ws = [i for i, w in enumerate(W) if w[0] == k]
        print(f"  L{k + 1:02d} {t0[ws[0]]:6.2f}-{t1[ws[-1]]:6.2f}  reconnus {sum(i in match for i in ws)}/{len(ws)}")
    return cuts, [(W[i][0], W[i][1], t0[i]) for i in range(len(W))]


def install():
    take = f"{D}/assets/voice/take_clean.wav"
    d0, d1 = clean(RAW, take)
    print(f"prise : {d0:.2f} s -> {d1:.2f} s après nettoyage des pauses")
    wt = None
    try:
        cuts, wt = cut_by_parakeet(take)
    except Exception as e:
        print("Parakeet indisponible :", str(e)[:200])
        try:
            cuts, wt = cut_by_transcript(take)
        except Exception as e2:  # pas de réseau : découpe d'après la longueur du texte
            print("transcription indisponible :", str(e2)[:200])
            cuts, _ = cut_points(take)
    total = duration(take)
    bounds_ = [0.0] + [round((a + b) / 2, 3) for a, b in cuts] + [total]
    backup = f"{D}/assets/voice/v3_sulafat"
    os.makedirs(backup, exist_ok=True)
    for f in os.listdir(f"{D}/assets/voice"):
        if re.fullmatch(r"l\d\d\.wav", f) and not os.path.exists(f"{backup}/{f}"):
            shutil.copy(f"{D}/assets/voice/{f}", f"{backup}/{f}")
    for f in os.listdir(f"{D}/assets/voice"):
        if re.fullmatch(r"l\d\d\.wav", f):
            os.remove(f"{D}/assets/voice/{f}")
    voices = []
    for k, (lid, text) in enumerate(zip(IDS, LINES)):
        a, b = bounds_[k], bounds_[k + 1]
        dst = f"{D}/assets/voice/{lid}.wav"
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", take, "-af",
                        f"atrim={a:.4f}:{b:.4f},asetpts=N/SR/TB", "-ar", "44100", "-ac", "1", dst], check=True)
        if wt:
            mine = [(w, t) for l, w, t in wt if l == k]
            words = [{"text": w, "start": round(max(0.0, t - a), 3),
                      "end": round((mine[i + 1][1] if i + 1 < len(mine) else b) - a, 3)} for i, (w, t) in enumerate(mine)]
        else:
            words = estimate_words(dst, text)
        voices.append({"id": lid, "path": f"assets/voice/{lid}.wav", "words": words})
        rate = weight(text) / max(0.1, b - a)
        print(f"{lid} {a:6.2f}-{b:6.2f}  ({b - a:4.2f} s, {rate:4.1f} car/s)  {text[:60]}")
    # les lignes se suivent sans trou : on les pose bout à bout (seule l'ouverture a un temps d'avance)
    gaps = {lid: 0.0 for lid in IDS}
    gaps["l01"] = 0.35
    info = json.load(open(f"{TMP}/take_info.json", encoding="utf-8")) if os.path.exists(f"{TMP}/take_info.json") else {}
    json.dump({"tts_provider": "gemini", "model": info.get("model"), "voice": info.get("voice", VOICE), "single_take": True,
               "gaps": gaps, "voices": voices},
              open(f"{D}/audio_meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("OK : audio_meta.json écrit,", len(voices), "lignes")


if __name__ == "__main__":
    if "--install" not in sys.argv:
        generate()
    install()
