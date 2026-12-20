"""Vidéo 4 v2 « Sans Bakko / Avec Bakko » : deux téléphones, le même shawarma, un seul rembourse.

Écrit assets/audio/musique.wav, index.html et compositions/{bg,film,cap}.html à partir de audio_meta.json
(voix : voix.py -> realigner.py), des écrans de l'app (capture/capture.mjs) et des séquences (montage.py).
La v1 (avec le bonus de 500 F et bakko.win « 500 premiers ») est dans generer_v1.py.

Arc : « Même shawarma » -> deux téléphones -> à gauche on paie… et rien, même pas merci (musique étouffée puis
coupée, voile gris, téléphone qui s'affaisse) -> à droite on paie pareil, on scanne… et hop, +150 F (flash, secousse,
pluie de pièces, la musique repart) -> barbier +200, jus +60 -> « et à gauche ? toujours zéro… la tristesse »
(trombone triste) -> fin de journée : 0 F contre 410 F -> forfait internet 200 F -> MERCI : 500 places fondateurs
parties en moins de 3 jours -> les inscriptions continuent sur bakko.win, des lots à gagner -> team gauche ou droite ?

Couches : bg (fond et motif sur le temps), film (téléphones, écrans, autocollants), cap (sous-titres mot à mot).
    python generer.py [--sans-musique]
"""
import json
import math
import os
import subprocess
import sys

D = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
GREEN, GREEN_INK, INK, GROUND, MUTED = "#00D26A", "#047857", "#0F172A", "#F8FAFC", "#64748B"
GOLD, GOLD_INK, SLATE, SLATE_BG = "#FACC15", "#713F12", "#475569", "#E2E8F0"

# Achats d'exemple, taux de la démo : 2 500 F à 6 % = 150 ; 2 500 F à 8 % = 200 ; 1 000 F à 6 % = 60.
# Pas de bonus de bienvenue : les 500 places fondateurs sont prises, un nouvel inscrit ne l'a plus.
ACHATS = [("Chez Tonton Shawarma", 2500, 6), ("Fresh Cut Barbershop", 2500, 8), ("Jus & Co", 1000, 6)]
GAINS = [m * r // 100 for _, m, r in ACHATS]
TOTAL_GAIN = sum(GAINS)
DEPENSE = sum(m for _, m, _ in ACHATS)
FORFAIT = 200
assert GAINS == [150, 200, 60] and TOTAL_GAIN == 410 and DEPENSE == 6000 and FORFAIT <= TOTAL_GAIN


def fr(n):
    return f"{n:,}".replace(",", "\u00a0")


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


meta = json.load(open(os.path.join(D, "audio_meta.json"), encoding="utf-8"))
VO = {v["id"]: v for v in meta["voices"]}
GAP = {"l01": 0.10, "l02": 0.08, "l03": 0.10, "l04": 0.06, "l05": 0.10, "l06": 0.10, "l07": 0.14, "l08": 0.10, "l09": 0.10}
ST, DUR = {}, {}
t = 0.0
for v in meta["voices"]:
    DUR[v["id"]] = duration(os.path.join(D, v["path"]))
    t += GAP.get(v["id"], 0.06)
    ST[v["id"]] = round(t, 3)
    t += DUR[v["id"]]
VOICE_END = t
TOTAL = round(VOICE_END + 1.9, 2)


def w(lid, i, frac=0.0):
    x = VO[lid]["words"][i]
    return round(ST[lid] + x["start"] + frac * (x["end"] - x["start"]), 3)


def wend(lid, i):
    return round(ST[lid] + VO[lid]["words"][i]["end"], 3)


CUT = round(w("l02", 9) - 0.12, 3)      # « …et rien » : la musique s'arrête (tape stop)
HOP = round(w("l03", 8) - 0.03, 3)      # « et HOP ! » : la musique repart, +150 F
SAD = (round(ST["l05"] - 0.05, 3), round(ST["l06"] - 0.05, 3))   # « et à gauche ? toujours zéro… » : musique étouffée
DULL = (round(ST["l02"] + 0.05, 3), CUT)                          # « à gauche… je paie… » : musique étouffée

# ------------------------------------------------------------------ musique : amapiano 112 BPM (catalogue HeyGen)
SRC_MUSIC = os.path.join(D, "assets", "audio", "musique_src.wav")
BPM, BEAT0 = 112.0, 0.493
BEAT = 60 / BPM
T_RESTART = BEAT0 + 9 * BEAT            # un temps fort du morceau, calé sur « hop »


def build_music():
    import numpy as np
    sr = 48000
    pcm = lambda src, af=None: np.frombuffer(subprocess.run(
        ["ffmpeg", "-v", "error", "-i", src, "-ac", "2", "-ar", str(sr)] + (["-af", af] if af else []) + ["-f", "f32le", "-"],
        capture_output=True, check=True).stdout, np.float32).reshape(-1, 2)
    x = pcm(SRC_MUSIC)
    # boucle de 8 mesures calée sur les temps, pour tenir au-delà des 30 s du morceau
    bar = 4 * BEAT
    p1 = BEAT0 + math.floor((len(x) / sr - BEAT0 - 0.3) / bar) * bar
    p0 = p1 - 8 * bar
    i0, i1, j0 = int(round(T_RESTART * sr)), int(round(p1 * sr)), int(round(p0 * sr))
    need = int((TOTAL + 0.5 - HOP) * sr)
    xf = int(0.02 * sr)
    tail = x[i0:i1].copy()
    while len(tail) < need:
        seg = x[j0:i1].copy()
        ramp = np.linspace(0, 1, xf)[:, None]
        tail[-xf:] = tail[-xf:] * (1 - ramp) + seg[:xf] * ramp
        tail = np.concatenate([tail, seg[xf:]])
    out = np.zeros((int((TOTAL + 0.5) * sr), 2), np.float32)
    a = x[:int(CUT * sr)].copy()
    f = int(0.25 * sr)                    # descente rapide, sous le « tape stop »
    a[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
    out[:len(a)] += a
    h = int(round(HOP * sr))
    n = min(len(out) - h, len(tail))
    out[h:h + n] += tail[:n]
    # musique étouffée (passe-bas + un peu plus bas) pendant les moments « à gauche »
    tmp = os.path.join(D, ".tmp-tts", "musique_brut.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", tmp],
                   input=out.tobytes(), check=True)
    muf = pcm(tmp, "lowpass=f=420,lowpass=f=420,volume=0.75")[:len(out)]
    env = np.zeros(len(out), np.float32)
    for t0, t1 in (DULL, SAD):
        a0, a1 = int(t0 * sr), int(t1 * sr)
        r = int(0.12 * sr)
        env[a0:a1] = 1
        env[a0:a0 + r] = np.linspace(0, 1, r)
        env[a1 - r:a1] = np.linspace(1, 0, r)
    out = out[:len(muf)] * (1 - env[:len(muf), None]) + muf * env[:len(muf), None]
    dst = os.path.join(D, "assets", "audio", "musique.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", dst],
                   input=out.astype(np.float32).tobytes(), check=True)
    return dst


def beats(t0, t1, first):
    k, out = 0, []
    while first + k * BEAT < t1:
        if first + k * BEAT >= t0:
            out.append(round(first + k * BEAT, 3))
        k += 1
    return out


BEATS = beats(0, CUT, BEAT0) + beats(HOP, TOTAL, HOP)

# ------------------------------------------------------------------ téléphones : géométrie
K = 0.90                                  # échelle du téléphone (cadre 418 × 916 « px appli »)
PW, PH = round(418 * K), round(916 * K)   # 376 × 824
PY = 470
LX, RX = 148, 556
CX0, CY0 = 540, PY + PH / 2               # centre de la caméra au repos
ZOOM = 1.38


def focus(phone_left):
    """x, y de #cam pour cadrer un téléphone au centre (origine de la caméra : CX0, CY0)."""
    pcx = phone_left + PW / 2
    return round(CX0 - (CX0 + (pcx - CX0) * ZOOM), 1), 26


FL, FR_ = focus(LX), focus(RX)

# ------------------------------------------------------------------ CSS et outils
FONTS = """
  @font-face { font-family: 'Plus Jakarta Sans'; src: url('assets/fonts/plus-jakarta-sans-latin-wght-normal.woff2') format('woff2');
               font-weight: 200 800; }
"""


def base_css():
    return FONTS + f"""
  #root {{ position:absolute; inset:0; overflow:hidden; font-family: Outfit, sans-serif; color:{INK}; }}
  .stage {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; }}
  .abs {{ position:absolute; }}
  .sticker {{ position:absolute; font-weight:900; letter-spacing:-.04em; line-height:1; white-space:nowrap; padding:14px 30px 20px;
              border-radius:26px; box-shadow:0 18px 30px rgba(15,23,42,.24); }}
  .pill {{ position:absolute; border-radius:999px; font-weight:800; white-space:nowrap; letter-spacing:-.02em; }}
"""


def scene(sid, body, js, css=""):
    return f"""<template>
<style>{base_css()}{css}</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
<div id="{sid}-stage" class="stage" data-layout-allow-overflow>
{body}
</div>
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
{js}
  window.__timelines["{sid}"] = tl;
</script>
</template>
"""


def pop_in(sel, t, dur=0.32, s0=0.4, ease="back.out(2.4)"):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, scale: {s0} }}, '
            f'{{ opacity: 1, scale: 1, duration: {dur}, ease: "{ease}", immediateRender: false }}, {t:.3f});\n')


def slam(sel, t, s0=2.2, dur=0.13, rot=0):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, scale: {s0}, rotation: {rot} }}, '
            f'{{ opacity: 1, scale: 1, rotation: {rot}, duration: {dur}, ease: "power4.in", immediateRender: false }}, {max(0.0, t - dur):.3f});\n')


def out(sel, t, dur=0.14):
    return f'  tl.to("{sel}", {{ opacity: 0, scale: 0.85, duration: {dur}, ease: "power2.in" }}, {t:.3f});\n'


def punch(sel, t, k=1.06):
    return (f'  tl.to("{sel}", {{ scale: {k}, duration: 0.07, ease: "power2.out" }}, {t:.3f});\n'
            f'  tl.to("{sel}", {{ scale: 1.0, duration: 0.25, ease: "power2.inOut" }}, {t + 0.07:.3f});\n')


def wobble(sel, t, deg=6, dur=0.5, base=0):
    ks = [deg, -0.8 * deg, 0.5 * deg, -0.25 * deg, 0]
    frames = ", ".join(f'{{ rotation: {base + k:.1f}, duration: {dur / len(ks):.3f}, ease: "sine.inOut" }}' for k in ks)
    return f'  tl.to("{sel}", {{ keyframes: [{frames}] }}, {t:.3f});\n'


_cn = [0]


def counter_js(sel, v0, v1, t0, dur, ease="power2.out", suffix=" F"):
    _cn[0] += 1
    n = f"c{_cn[0]}"
    return (f'  const {n} = {{ v: {v0} }};\n'
            f'  tl.to({n}, {{ v: {v1}, duration: {dur:.3f}, ease: "{ease}", onUpdate: () => {{\n'
            f'    const n = {n}.v >= {v1} - 0.5 ? {v1} : Math.round({n}.v);\n'
            f'    document.querySelector("{sel}").textContent = String(n).replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, "\\u00a0") + "{suffix}";\n'
            f'  }} }}, {t0:.3f});\n')


# ------------------------------------------------------------------ bg : fond clair, motif qui tape sur le temps, vert au bilan
def bg():
    s = "bg"
    body = f"""
  <div id="bg-col" class="abs" style="left:0;top:0;width:{W}px;height:{H}px;background:{GROUND}"></div>
  <div id="bg-l" class="abs" style="left:0;top:0;width:{W // 2}px;height:{H}px;background:#E2E6EC"></div>
  <div id="bg-r" class="abs" style="left:{W // 2}px;top:0;width:{W // 2}px;height:{H}px;background:#DDF7E8"></div>
  <div id="bg-green" class="abs" data-layout-allow-overflow style="left:{RX + PW // 2 - 1500}px;top:{round(CY0) - 1500}px;width:3000px;height:3000px;border-radius:50%;background:{GREEN}"></div>
  <div id="bg-dots" class="abs" style="left:-160px;top:-160px;width:{W + 320}px;height:{H + 320}px;
       background-image:radial-gradient(circle, rgba(15,23,42,.09) 0 5px, transparent 6px);background-size:64px 64px"></div>
"""
    js = '  gsap.set(["#bg-l", "#bg-r"], { opacity: 0 });\n  gsap.set("#bg-green", { scale: 0 });\n'
    t_split = w("l01", 2) + 0.2
    js += f'  tl.to(["#bg-l", "#bg-r"], {{ opacity: 1, duration: 0.3, ease: "power2.out" }}, {t_split:.3f});\n'
    # à « quatre cent dix » le vert envahit tout, jusqu'aux remerciements et à l'appel ; retour au clair pour « team gauche / droite »
    t_410 = w("l06", 5) - 0.05
    js += f'  tl.to("#bg-green", {{ scale: 1, duration: 0.45, ease: "expo.out" }}, {t_410:.3f});\n'
    js += f'  tl.to("#bg-green", {{ opacity: 0, duration: 0.3, ease: "power2.inOut" }}, {ST["l09"] - 0.1:.3f});\n'
    js += '  gsap.set("#bg-dots", { x: 0, y: 0, scale: 1 });\n'
    js += f'  tl.to("#bg-dots", {{ x: -64, y: -64, duration: {TOTAL}, ease: "none" }}, 0);\n'
    for i, b in enumerate(BEATS):
        k = 1.04 if i % 2 == 0 else 1.018
        js += (f'  tl.fromTo("#bg-dots", {{ scale: {k} }}, {{ scale: 1, duration: {BEAT * 0.85:.3f}, ease: "power2.out", '
               f'immediateRender: false }}, {b:.3f});\n')
    return scene(s, body, js)


# ------------------------------------------------------------------ le téléphone
SB_LIGHT = "#F4F5F7"
SEQ = json.load(open(os.path.join(D, "assets", "screens", "seq.json")))


def status_bar(sid, bgc, ink):
    return (f'<div id="{sid}" class="abs" style="left:0;top:0;width:390px;height:40px;background:{bgc};color:{ink};'
            f'font-family:\'Plus Jakarta Sans\',sans-serif;font-weight:700;font-size:15px">'
            f'<span class="abs" style="left:34px;top:11px">19:24</span>'
            f'<span class="abs" style="right:30px;top:13px;display:flex;gap:6px;align-items:center">'
            f'<i style="display:inline-block;width:17px;height:11px;border-radius:2px;background:linear-gradient(90deg,{ink} 0 22%,transparent 22% 30%,{ink} 30% 52%,transparent 52% 60%,{ink} 60% 82%,transparent 82%);opacity:.9"></i>'
            f'<i style="display:inline-block;width:24px;height:12px;border-radius:3.5px;border:1.6px solid {ink};position:relative;opacity:.9">'
            f'<b style="position:absolute;left:1.5px;top:1.5px;width:15px;height:6px;border-radius:1.5px;background:{ink}"></b></i></span></div>')


def phone(pid, left, layers):
    """Cadre + écran. layers : HTML des couches empilées dans la zone appli (390 × 844)."""
    return f"""
  <div id="{pid}" class="abs" style="left:{left}px;top:{PY}px;width:{PW}px;height:{PH}px">
    <div class="abs" style="left:0;top:0;width:418px;height:916px;transform:scale({K});transform-origin:0 0">
      <div class="abs" style="left:0;top:0;width:418px;height:916px;border-radius:66px;background:#0B0F17;
           box-shadow:0 0 0 2px #3B4252 inset, 0 40px 70px rgba(15,23,42,.32), 0 10px 20px rgba(15,23,42,.18)"></div>
      <div class="abs" style="left:14px;top:16px;width:390px;height:884px;border-radius:52px;overflow:hidden;background:{SB_LIGHT}">
        {status_bar(pid + '-sbl', SB_LIGHT, INK)}
        {status_bar(pid + '-sbd', '#0A2427', '#FFFFFF')}
        <div id="{pid}-ct" class="abs" style="left:0;top:40px;width:390px;height:844px;overflow:hidden;background:{SB_LIGHT}">
{layers}
        </div>
        <div class="abs" style="left:139px;top:11px;width:112px;height:32px;border-radius:20px;background:#05070B"></div>
      </div>
    </div>
  </div>"""


def img_layer(lid, src, extra=""):
    return (f'          <div id="{lid}" class="abs" style="left:0;top:0;width:390px;height:844px">'
            f'<img src="assets/screens/{src}.png" alt="Écran de l\'app Bakko : {src}" '
            f'style="position:absolute;left:0;top:0;width:390px;height:844px">{extra}</div>\n')


def tap(tid, x, y):
    return (f'<div id="{tid}" class="abs" style="left:{x - 30}px;top:{y - 30}px;width:60px;height:60px;border-radius:50%;'
            f'background:rgba(15,23,42,.18);border:3px solid rgba(255,255,255,.85);box-shadow:0 0 0 2px rgba(15,23,42,.25)"></div>')


def tap_js(tid, t):
    return (f'  tl.fromTo("#{tid}", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.12, ease: "power2.out", immediateRender: false }}, {t - 0.12:.3f});\n'
            f'  tl.to("#{tid}", {{ opacity: 0, scale: 1.5, duration: 0.25, ease: "power2.out" }}, {t + 0.02:.3f});\n')


GIFT = ('<svg width="92" height="92" viewBox="0 0 24 24" fill="none" stroke="#713F12" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13"/>'
        '<path d="M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/>'
        '<path d="M7.5 8a2.5 2.5 0 0 1 0-5A4.8 8 0 0 1 12 8a4.8 8 0 0 1 4.5-5 2.5 2.5 0 0 1 0 5"/></svg>')


# ------------------------------------------------------------------ film : les deux téléphones, la caméra, les autocollants
def film():
    s = "film"
    t_tel, t_seul = w("l01", 2), w("l01", 5)
    t_gauche, t_payL, t_rien, t_merci = ST["l02"], w("l02", 7), w("l02", 10), w("l02", 11)
    t_droite, t_scan, t_150, t_direct = ST["l03"], w("l03", 6), w("l03", 9), w("l03", 14)
    t_barb, t_200, t_jus, t_60 = w("l04", 1), w("l04", 3), w("l04", 6), w("l04", 8)
    t_eag, t_tjr, t_trist = ST["l05"], w("l05", 3), w("l05", 5)
    t_fin, t_zero, t_410, t_forf = ST["l06"], w("l06", 3), w("l06", 5), w("l06", 9)
    t_thx, t_merciT, t_places, t_parties, t_moins = ST["l07"], w("l07", 1), w("l07", 5), w("l07", 10), w("l07", 12)
    t_ins, t_url, t_lots, t_inscrits = ST["l08"], w("l08", 4), w("l08", 12), w("l08", 17)
    t_team, t_g, t_d, t_com = ST["l09"], w("l09", 2), w("l09", 5), w("l09", 6)

    # --- écran gauche : un paiement ordinaire (appli générique, sans marque)
    def left_screen(lid, name, amount, done):
        head = (f'<div class="abs" style="left:0;top:0;width:390px;height:844px;background:#F1F5F9;font-family:\'Plus Jakarta Sans\',sans-serif;color:#1E293B">'
                f'<div class="abs" style="left:24px;top:18px;font-size:20px;font-weight:800">Paiement</div>')
        if not done:
            body = (f'<div class="abs" style="left:20px;top:80px;width:350px;height:96px;border-radius:22px;background:#fff;box-shadow:0 1px 0 #E2E8F0">'
                    f'<div class="abs" style="left:16px;top:16px;width:64px;height:64px;border-radius:16px;overflow:hidden">'
                    f'<img src="assets/img/shawarma.webp" alt="" style="width:64px;height:64px;object-fit:cover"></div>'
                    f'<div class="abs" style="left:94px;top:24px;font-size:18px;font-weight:700">{name}</div>'
                    f'<div class="abs" style="left:94px;top:52px;font-size:14px;color:#64748B">Tokoin, Lomé</div></div>'
                    f'<div class="abs" style="left:0;top:250px;width:390px;text-align:center;font-size:16px;color:#475569;font-weight:600">Montant</div>'
                    f'<div class="abs" style="left:0;top:280px;width:390px;text-align:center;font-size:64px;font-weight:800;letter-spacing:-.03em">{fr(amount)} F</div>'
                    f'<div class="abs" style="left:20px;top:744px;width:350px;height:62px;border-radius:18px;background:#334155;color:#fff;'
                    f'font-size:18px;font-weight:700;text-align:center;line-height:62px">Payer {fr(amount)} F</div>')
        else:
            body = (f'<div class="abs" style="left:135px;top:150px;width:120px;height:120px;border-radius:50%;background:#CBD5E1"></div>'
                    f'<div class="abs" style="left:169px;top:178px;width:52px;height:30px;border-left:9px solid #475569;border-bottom:9px solid #475569;transform:rotate(-45deg)"></div>'
                    f'<div class="abs" style="left:0;top:300px;width:390px;text-align:center;font-size:22px;font-weight:700">Paiement envoyé</div>'
                    f'<div class="abs" style="left:0;top:338px;width:390px;text-align:center;font-size:52px;font-weight:800;letter-spacing:-.03em">−{fr(amount)} F</div>'
                    f'<div class="abs" style="left:0;top:408px;width:390px;text-align:center;font-size:16px;color:#475569">{name}</div>'
                    f'<div class="abs" style="left:20px;top:520px;width:350px;height:76px;border-radius:20px;background:#fff;box-shadow:0 1px 0 #E2E8F0">'
                    f'<div class="abs" style="left:20px;top:25px;font-size:17px;font-weight:600;color:#64748B">Récupéré</div>'
                    f'<div class="abs" style="right:20px;top:20px;font-size:24px;font-weight:800;color:#475569">0 F</div></div>')
        return f'          <div id="{lid}" class="abs" style="left:0;top:0;width:390px;height:844px">{head}{body}</div></div>\n'

    def left_summary(lid):
        rows = "".join(
            f'<div class="abs" style="left:20px;top:{132 + i * 78}px;width:350px;height:66px;border-radius:18px;background:#fff;box-shadow:0 1px 0 #E2E8F0">'
            f'<div class="abs" style="left:18px;top:21px;font-size:16px;font-weight:700">{n}</div>'
            f'<div class="abs" style="right:18px;top:21px;font-size:16px;font-weight:800">−{fr(m)} F</div></div>'
            for i, (n, m, _) in enumerate(ACHATS))
        return (f'          <div id="{lid}" class="abs" style="left:0;top:0;width:390px;height:844px;background:#F1F5F9;'
                f'font-family:\'Plus Jakarta Sans\',sans-serif;color:#1E293B">'
                f'<div class="abs" style="left:24px;top:18px;font-size:20px;font-weight:800">Paiement</div>'
                f'<div class="abs" style="left:24px;top:84px;font-size:16px;font-weight:700;color:#64748B">Aujourd\'hui</div>{rows}'
                f'<div class="abs" style="left:24px;top:390px;font-size:17px;font-weight:600;color:#64748B">Dépensé</div>'
                f'<div class="abs" style="right:24px;top:384px;font-size:24px;font-weight:800">−{fr(DEPENSE)} F</div>'
                f'<div class="abs" style="left:20px;top:440px;width:350px;height:110px;border-radius:22px;background:#E2E8F0">'
                f'<div class="abs" style="left:20px;top:22px;font-size:17px;font-weight:700;color:#64748B">Récupéré</div>'
                f'<div class="abs" style="left:20px;top:48px;font-size:40px;font-weight:800;color:#475569">0 F</div></div></div>\n')

    L_layers = (left_screen("L-pay", ACHATS[0][0], ACHATS[0][1], False)
                + left_screen("L-done", ACHATS[0][0], ACHATS[0][1], True)
                + left_screen("L-barb", ACHATS[1][0], ACHATS[1][1], True)
                + left_screen("L-jus", ACHATS[2][0], ACHATS[2][1], True)
                + left_summary("L-sum")
                + '          ' + tap("L-tap", 195, 775) + '\n'
                + '          <div id="L-grey" class="abs" style="left:0;top:0;width:390px;height:844px;background:rgba(71,85,105,.42)"></div>\n')

    # --- écran droit : l'app Bakko (captures de la démo, sans bonus fondateur)
    cam_bg = ('<div class="abs" style="left:0;top:0;width:390px;height:844px;overflow:hidden">'
              '<img id="R-cam-photo" src="assets/img/comptoir.webp" alt="Comptoir d\'un vendeur de shawarma" '
              'style="position:absolute;left:-180px;top:0;width:1268px;height:844px;object-fit:cover">'
              '<div id="R-chev" class="abs" style="left:118px;top:226px;width:154px;height:206px;border-radius:12px;overflow:hidden;'
              'box-shadow:0 12px 24px rgba(0,0,0,.45)">'
              '<img src="assets/screens/chevalet.png" alt="Chevalet QR Bakko de Chez Tonton" style="width:154px;height:206px"></div></div>')
    found = ('<div id="R-found" class="abs" style="left:60px;top:191px;width:270px;height:270px;border-radius:22px;background:rgba(0,210,106,.9);'
             'font-family:\'Plus Jakarta Sans\',sans-serif;color:#0F172A;text-align:center">'
             '<div class="abs" style="left:103px;top:74px;width:64px;height:36px;border-left:12px solid #0F172A;border-bottom:12px solid #0F172A;transform:rotate(-45deg)"></div>'
             '<div class="abs" style="left:0;top:160px;width:270px;font-size:19px;font-weight:800">Chez Tonton Shawarma</div></div>')
    vid = lambda vid_id, name, t0: (
        f'          <div id="{vid_id}" class="abs" style="left:0;top:0;width:390px;height:844px;background:#0A2427">'
        f'<video id="{vid_id}-v" class="clip" src="assets/screens/{name}.mp4" data-start="{t0:.3f}" data-duration="{SEQ[name]:.3f}" '
        f'data-track-index="5" muted playsinline style="position:absolute;left:0;top:0;width:390px;height:844px"></video></div>\n')
    t_v1 = HOP - 0.12
    t_v2 = t_barb + 0.05
    t_v3 = t_jus + 0.02
    mask = ('<div class="abs" style="left:84px;top:571px;width:150px;height:32px;background:#fff;color:#0F172A;'
            'font-family:\'Plus Jakarta Sans\',sans-serif;font-weight:800;font-size:17px;line-height:32px;padding-left:2px">90 •• •• ••</div>')
    R_layers = (img_layer("R-acc", "accueil")
                + f'          <div id="R-scan" class="abs" style="left:0;top:0;width:390px;height:844px;background:#0F172A">{cam_bg}'
                  f'<img src="assets/screens/scan-camera-a.png" alt="Écran Scanner de l\'app Bakko" style="position:absolute;left:0;top:0;width:390px;height:844px">{found}</div>\n'
                + img_layer("R-m2500", "montant-2500")
                + vid("R-v1", "gain1", t_v1)
                + img_layer("R-g1", "gain1")
                + vid("R-v2", "barbier-gain", t_v2)
                + vid("R-v3", "jus-gain", t_v3)
                + img_layer("R-g3", "jus-gain")
                + img_layer("R-gains", "gains")
                + img_layer("R-forf", "forfait-200", mask)
                + img_layer("R-apres", "accueil-apres")
                + '          ' + tap("R-tap1", 195, 790) + '\n'
                + '          ' + tap("R-tap2", 195, 800) + '\n'
                + '          ' + tap("R-tap3", 195, 802) + '\n'
                + '          <div id="R-toast" class="abs" style="left:16px;top:16px;width:358px;height:72px;border-radius:20px;background:#0F172A;color:#fff;'
                  'font-family:\'Plus Jakarta Sans\',sans-serif;box-shadow:0 12px 24px rgba(15,23,42,.35)">'
                  '<div class="abs" style="left:16px;top:18px;width:36px;height:36px;border-radius:50%;background:#00D26A"></div>'
                  '<div class="abs" style="left:28px;top:24px;width:14px;height:8px;border-left:4px solid #0F172A;border-bottom:4px solid #0F172A;transform:rotate(-45deg)"></div>'
                  '<div class="abs" style="left:66px;top:15px;font-size:16px;font-weight:800">Forfait internet activé</div>'
                  f'<div class="abs" style="left:66px;top:39px;font-size:14px;color:rgba(255,255,255,.7)">{FORFAIT} F · payé avec tes gains</div></div>\n')

    # --- autocollants et éléments hors téléphone (coordonnées de l'image 1080 × 1920)
    NC = 14
    coins = "".join(f'<img id="coin{i}" class="abs" data-layout-ignore src="assets/img/piece-bakko.png" alt="" '
                    f'style="left:{740 - 45}px;top:{760 - 45}px;width:90px;height:90px">' for i in range(NC))
    body = f"""
  <div id="hook" class="abs" style="left:240px;top:620px;width:600px;height:600px;border-radius:44px;overflow:hidden;
       box-shadow:0 30px 60px rgba(15,23,42,.3)">
    <img src="assets/img/shawarma.webp" alt="Un shawarma à la broche" style="width:600px;height:600px;object-fit:cover"></div>
  <div id="hook-t" data-layout-allow-overlap class="sticker" style="left:170px;top:480px;font-size:92px;background:{INK};color:#fff">Même shawarma</div>
  <div id="shake" class="abs" data-layout-allow-overflow style="left:0;top:0;width:{W}px;height:{H}px">
  <div id="cam" class="abs" data-layout-allow-overflow style="left:0;top:0;width:{W}px;height:{H}px">
    <div id="glowR" class="abs" style="left:{RX + PW // 2 - 330}px;top:{round(CY0) - 420}px;width:660px;height:840px;border-radius:50%;
         background:radial-gradient(closest-side, rgba(0,210,106,.6), rgba(0,210,106,0))"></div>
    {phone("phL", LX, L_layers)}
    {phone("phR", RX, R_layers)}
    <div id="pillL" class="pill" style="left:{LX + PW // 2 - 150}px;top:362px;width:300px;height:92px;background:#fff;color:{SLATE};
         box-shadow:0 10px 24px rgba(15,23,42,.14);text-align:center">
      <div style="font-size:26px;line-height:30px;margin-top:9px">Sans Bakko</div><div id="cntL" style="font-size:38px;line-height:44px">0 F</div></div>
    <div id="pillR" class="pill" style="left:{RX + PW // 2 - 150}px;top:362px;width:300px;height:92px;background:{GREEN};color:{INK};
         box-shadow:0 10px 24px rgba(0,120,60,.3);text-align:center">
      <div style="font-size:26px;line-height:30px;margin-top:9px">Avec Bakko</div><div id="cntR" style="font-size:38px;line-height:44px">0 F</div></div>
  </div>
  </div>
  <div id="veil" class="abs" style="left:0;top:0;width:{W}px;height:{H}px;background:rgba(30,41,59,.34)"></div>
  <div id="cash" class="abs" style="left:600px;top:960px;width:300px;height:260px">
    <img src="assets/img/billet-1000.png" alt="Billet de 1 000 F CFA" class="abs" style="left:0;top:20px;width:250px;transform:rotate(-8deg)">
    <img src="assets/img/billet-1000.png" alt="Billet de 1 000 F CFA" class="abs" style="left:30px;top:70px;width:250px;transform:rotate(6deg)">
    <img src="assets/img/piece-500.png" alt="Pièce de 500 F CFA" class="abs" style="left:190px;top:150px;width:100px;height:100px"></div>
  <div id="chip-esp" data-layout-allow-overlap class="pill" style="left:170px;top:1060px;padding:14px 28px;font-size:40px;background:#fff;color:{INK};box-shadow:0 12px 24px rgba(15,23,42,.18)">Payé en espèces</div>
  <div id="zeroL" data-layout-allow-overlap class="sticker" style="left:160px;top:640px;font-size:110px;background:#CBD5E1;color:{SLATE}">+0 F</div>
  <div id="zero2" data-layout-allow-overlap class="sticker" style="left:210px;top:600px;font-size:84px;background:#CBD5E1;color:{SLATE}">Toujours 0 F</div>
  {coins}
  <div id="st150" data-layout-allow-overlap class="sticker" style="left:400px;top:300px;font-size:120px;background:{GOLD};color:{GOLD_INK}">+150 F</div>
  <div id="st200" data-layout-allow-overlap class="sticker" style="left:570px;top:560px;font-size:84px;background:{GOLD};color:{GOLD_INK}">+200 F</div>
  <div id="st60" data-layout-allow-overlap class="sticker" style="left:600px;top:750px;font-size:84px;background:{GOLD};color:{GOLD_INK}">+60 F</div>
  <div id="z2" data-layout-allow-overlap class="sticker" style="left:200px;top:570px;font-size:70px;background:#CBD5E1;color:{SLATE}">+0 F</div>
  <div id="z3" data-layout-allow-overlap class="sticker" style="left:230px;top:955px;font-size:70px;background:#CBD5E1;color:{SLATE}">+0 F</div>
  <div id="bigZero" data-layout-allow-overlap class="sticker" style="left:170px;top:960px;font-size:140px;background:#fff;color:{SLATE}">0 F</div>
  <div id="big410" data-layout-allow-overlap class="sticker" style="left:350px;top:660px;font-size:170px;background:{GOLD};color:{GOLD_INK}">{fr(TOTAL_GAIN)} F</div>
  <div id="merci" data-layout-allow-overlap class="sticker" style="left:236px;top:330px;font-size:150px;background:{INK};color:#fff">Merci !</div>
  <div id="places" data-layout-allow-overlap class="abs" style="left:150px;top:600px;width:780px;height:230px;border-radius:36px;background:#fff;
       box-shadow:0 24px 40px rgba(15,23,42,.25)">
    <div class="abs" style="left:36px;top:30px;font-size:40px;font-weight:800;color:{SLATE}">Places fondateurs</div>
    <div id="plN" class="abs" style="right:36px;top:22px;font-size:56px;font-weight:900;color:{INK};letter-spacing:-.03em">0 / 500</div>
    <div class="abs" style="left:36px;top:130px;width:708px;height:44px;border-radius:22px;background:{SLATE_BG};overflow:hidden">
      <div id="plBar" class="abs" style="left:0;top:0;width:708px;height:44px;border-radius:22px;background:{GREEN}"></div></div></div>
  <div id="complet" data-layout-allow-overlap class="sticker" style="left:470px;top:780px;font-size:80px;background:{INK};color:{GOLD};
       border:6px solid {GOLD}">COMPLET</div>
  <div id="chip3j" data-layout-allow-overlap class="pill" style="left:250px;top:950px;padding:16px 32px;background:{GOLD};color:{GOLD_INK};font-size:54px;
       box-shadow:0 14px 26px rgba(15,23,42,.22)">en moins de 3 jours</div>
  <div id="inscT" data-layout-allow-overlap class="sticker" style="left:190px;top:320px;font-size:72px;line-height:1.02;background:{INK};color:#fff;
       text-align:center;white-space:normal;width:700px">Les inscriptions<br>continuent !</div>
  <div id="url" data-layout-allow-overlap class="pill" style="left:250px;top:560px;width:580px;height:150px;background:#fff;color:{INK};font-size:100px;text-align:center;
       line-height:146px;box-shadow:0 24px 40px rgba(15,23,42,.35)">bakko<span style="color:{GREEN_INK}">.win</span></div>
  <div id="lots" data-layout-allow-overlap class="sticker" style="left:172px;top:770px;background:{GOLD};color:{GOLD_INK};padding:18px 30px 22px;
       display:flex;align-items:center;gap:20px">{GIFT}<div><div style="font-size:60px">Des lots à gagner</div>
       <div style="font-size:38px;letter-spacing:-.01em;margin-top:6px">pour les inscrits</div></div></div>
  <div id="appChip" data-layout-allow-overlap class="pill" style="left:290px;top:1010px;padding:12px 28px;background:#fff;color:{INK};font-size:38px;
       box-shadow:0 12px 24px rgba(15,23,42,.18)">L'appli arrive bientôt</div>
  <div id="teamL" class="pill" style="left:{LX + PW // 2 - 160}px;top:362px;width:320px;height:92px;background:#fff;color:{SLATE};font-size:42px;
       text-align:center;line-height:92px;box-shadow:0 10px 24px rgba(15,23,42,.14)">Team gauche</div>
  <div id="teamR" class="pill" style="left:{RX + PW // 2 - 160}px;top:362px;width:320px;height:92px;background:{GREEN};color:{INK};font-size:42px;
       text-align:center;line-height:92px;box-shadow:0 10px 24px rgba(0,120,60,.3)">Team droite</div>
  <div id="note" class="abs" style="left:128px;top:300px;font-size:24px;font-weight:600;color:{SLATE};white-space:nowrap;background:rgba(255,255,255,.88);padding:5px 16px 7px;border-radius:999px">Aperçu de l'app · boutiques, taux et montants d'exemple</div>
  <div id="flash" class="abs" style="left:0;top:0;width:{W}px;height:{H}px;background:#fff"></div>
"""
    js = ""
    hidden = (["#cam", "#pillL", "#pillR", "#glowR", "#veil", "#flash", "#cash", "#chip-esp", "#zeroL", "#zero2", "#st150", "#st200", "#st60",
               "#z2", "#z3", "#bigZero", "#big410", "#merci", "#places", "#complet", "#chip3j", "#inscT", "#url", "#lots", "#appChip",
               "#teamL", "#teamR", "#note", "#hook-t",
               "#L-done", "#L-barb", "#L-jus", "#L-sum", "#L-tap", "#L-grey",
               "#R-scan", "#R-found", "#R-m2500", "#R-v1", "#R-g1", "#R-v2", "#R-v3", "#R-g3", "#R-gains", "#R-forf",
               "#R-apres", "#R-tap1", "#R-tap2", "#R-tap3", "#R-toast", "#phR-sbd", "#phL-sbd"] + [f"#coin{i}" for i in range(NC)])
    js += f'  gsap.set({json.dumps(hidden)}, {{ opacity: 0 }});\n'
    js += f'  gsap.set("#cam", {{ x: 0, y: 0, scale: 1, transformOrigin: "{CX0}px {CY0}px" }});\n'
    js += '  gsap.set("#shake", { x: 0, y: 0 });\n'
    js += '  gsap.set(["#phL", "#phR"], { y: 0, x: 0, rotation: 0 });\n'
    js += '  gsap.set("#R-chev", { rotation: -4, scale: 0.8 });\n'
    js += '  gsap.set("#plBar", { scaleX: 0, transformOrigin: "0% 50%" });\n'
    js += ''.join(f'  gsap.set("#{i}", {{ rotation: {r} }});\n' for i, r in (
        ("zeroL", -6), ("zero2", -4), ("st150", -5), ("st200", -5), ("st60", 4), ("z2", 5), ("z3", -4), ("bigZero", -6), ("big410", 5),
        ("merci", -4), ("complet", -9), ("chip3j", 3), ("inscT", -3), ("lots", 2), ("hook-t", -4)))

    def screen(sel, t, how="slide", prev=None):
        o = ""
        if how == "slide":
            o += f'  tl.fromTo("{sel}", {{ opacity: 1, x: 390 }}, {{ opacity: 1, x: 0, duration: 0.22, ease: "power3.out", immediateRender: false }}, {t:.3f});\n'
        elif how == "up":
            o += f'  tl.fromTo("{sel}", {{ opacity: 1, y: 300 }}, {{ opacity: 1, y: 0, duration: 0.24, ease: "power3.out", immediateRender: false }}, {t:.3f});\n'
        else:
            o += f'  tl.to("{sel}", {{ opacity: 1, duration: 0.12, ease: "none" }}, {t:.3f});\n'
        if prev:
            o += f'  tl.set("{prev}", {{ opacity: 0 }}, {t + 0.26:.3f});\n'
        return o

    def sb(pid, dark, t):
        return (f'  tl.set("#{pid}-sbd", {{ opacity: {1 if dark else 0} }}, {t:.3f});\n'
                f'  tl.set("#{pid}-sbl", {{ opacity: {0 if dark else 1} }}, {t:.3f});\n')

    def cam(x, y, sc, t, dur=0.5, ease="power3.inOut", pills=True):
        o = f'  tl.to("#cam", {{ x: {x}, y: {y}, scale: {sc}, duration: {dur}, ease: "{ease}" }}, {t:.3f});\n'
        if pills:
            o += (f'  tl.to(["#pillL", "#pillR", "#note"], {{ opacity: {0 if sc > 1 else 1}, duration: 0.2 }}, '
                  f'{t if sc > 1 else t + dur - 0.15:.3f});\n')
        return o

    def burst(t, cx, cy, n=NC, spread=440, seed=0):
        o = ""
        for i in range(n):
            a = (i / n) * 2 * math.pi + seed * 0.37
            dx = math.cos(a) * spread * (0.55 + 0.45 * ((i * 7 + seed) % 5) / 4)
            dy = math.sin(a) * spread * (0.55 + 0.45 * ((i * 3 + seed) % 5) / 4) - 120
            o += (f'  tl.fromTo("#coin{i}", {{ opacity: 1, x: {cx - 740}, y: {cy - 760}, scale: 0.3, rotation: 0 }}, '
                  f'{{ opacity: 1, x: {cx - 740 + dx:.0f}, y: {cy - 760 + dy:.0f}, scale: {0.8 + (i % 3) * 0.25:.2f}, rotation: {(-1) ** i * (90 + 30 * (i % 4))}, '
                  f'duration: 0.75, ease: "power3.out", immediateRender: false }}, {t + i * 0.012:.3f});\n'
                  f'  tl.to("#coin{i}", {{ y: "+=560", opacity: 0, duration: 0.6, ease: "power2.in" }}, {t + 0.75 + i * 0.012:.3f});\n')
        return o

    def flash(t, k=0.8):
        return (f'  tl.fromTo("#flash", {{ opacity: {k} }}, {{ opacity: 0, duration: 0.28, ease: "power2.out", immediateRender: false }}, {t:.3f});\n')

    def shake(t, amp=16):
        ks = [(amp, -amp * 0.6), (-amp * 0.8, amp * 0.5), (amp * 0.5, -amp * 0.3), (-amp * 0.25, amp * 0.2), (0, 0)]
        frames = ", ".join(f'{{ x: {x:.1f}, y: {y:.1f}, duration: 0.05, ease: "none" }}' for x, y in ks)
        return f'  tl.to("#shake", {{ keyframes: [{frames}] }}, {t:.3f});\n'

    def sad_on(t):
        return f'  tl.to("#veil", {{ opacity: 1, duration: 0.35, ease: "power2.out" }}, {t:.3f});\n'

    def sad_off(t):
        return f'  tl.to("#veil", {{ opacity: 0, duration: 0.2, ease: "power2.in" }}, {t:.3f});\n'

    # 0. accroche : la photo du shawarma est là dès la 1re image, « Même shawarma » claque
    js += '  gsap.set("#hook", { opacity: 1, scale: 1, rotation: -3 });\n'
    js += slam("#hook-t", 0.12, s0=2.0, rot=-4)
    js += punch("#hook", 0.13, 1.05)
    js += wobble("#hook", 0.55, 2.5, 0.5, base=-3)
    js += f'  tl.to("#hook", {{ scale: 0.35, y: -700, opacity: 0, rotation: -12, duration: 0.4, ease: "power3.in" }}, {t_tel - 0.12:.3f});\n'
    js += out("#hook-t", t_tel - 0.12)
    # les deux téléphones montent
    js += f'  tl.set("#cam", {{ opacity: 1 }}, {t_tel - 0.05:.3f});\n'
    js += (f'  tl.fromTo("#phL", {{ y: 1300, rotation: -8 }}, {{ y: 0, rotation: 0, duration: 0.45, ease: "back.out(1.4)", immediateRender: false }}, {t_tel - 0.05:.3f});\n'
           f'  tl.fromTo("#phR", {{ y: 1300, rotation: 8 }}, {{ y: 0, rotation: 0, duration: 0.45, ease: "back.out(1.4)", immediateRender: false }}, {t_tel + 0.04:.3f});\n')
    js += pop_in("#pillL", t_tel + 0.3) + pop_in("#pillR", t_tel + 0.36)
    js += pop_in("#note", t_tel + 0.45, s0=0.9, ease="power2.out")
    # « un seul te rembourse » : le droit s'allume, le gauche grisonne
    js += f'  tl.to("#glowR", {{ opacity: 1, duration: 0.3 }}, {t_seul:.3f});\n'
    js += punch("#phR", t_seul, 1.07) + punch("#pillR", t_seul + 0.05, 1.12)
    js += f'  tl.to("#L-grey", {{ opacity: 1, duration: 0.3 }}, {t_seul:.3f});\n'

    # 1. à gauche : je paie… et rien. Même pas merci. (voile gris, musique étouffée puis coupée, le téléphone s'affaisse)
    js += cam(FL[0], FL[1], ZOOM, t_gauche - 0.1)
    js += f'  tl.to("#L-grey", {{ opacity: 0, duration: 0.2 }}, {t_gauche:.3f});\n'
    js += f'  tl.to("#glowR", {{ opacity: 0.2, duration: 0.3 }}, {t_gauche:.3f});\n'
    js += f'  tl.to("#veil", {{ opacity: 0.45, duration: 0.5, ease: "power1.out" }}, {t_gauche:.3f});\n'
    js += tap_js("L-tap", t_payL)
    js += screen("#L-done", t_payL + 0.05, "up", "#L-pay")
    js += f'  tl.to("#L-grey", {{ opacity: 1, duration: 0.5 }}, {t_rien - 0.1:.3f});\n'
    js += sad_on(t_rien - 0.1)
    js += slam("#zeroL", t_rien + 0.05, s0=1.8, rot=-6)
    js += f'  tl.to("#zeroL", {{ y: 40, rotation: -14, duration: 0.6, ease: "bounce.out" }}, {t_rien + 0.1:.3f});\n'
    js += f'  tl.to("#phL", {{ y: 60, rotation: -5, duration: 0.8, ease: "power2.inOut" }}, {t_merci:.3f});\n'
    js += f'  tl.to("#zeroL", {{ y: 110, rotation: -22, duration: 0.7, ease: "power2.in" }}, {t_merci + 0.2:.3f});\n'

    # 2. à droite : je paie pareil (espèces), je scanne… et hop (flash, secousse, pluie de pièces)
    js += out("#zeroL", t_droite - 0.05) + sad_off(t_droite - 0.12)
    js += cam(FR_[0], FR_[1], ZOOM, t_droite - 0.12, dur=0.42)
    js += f'  tl.to("#glowR", {{ opacity: 1, duration: 0.3 }}, {t_droite:.3f});\n'
    js += (f'  tl.fromTo("#cash", {{ opacity: 1, y: 300, rotation: -10 }}, {{ opacity: 1, y: -40, rotation: 0, duration: 0.4, ease: "back.out(1.6)", immediateRender: false }}, {t_droite + 0.05:.3f});\n')
    js += pop_in("#chip-esp", t_droite + 0.2)
    js += f'  tl.to(["#cash", "#chip-esp"], {{ opacity: 0, y: "+=200", duration: 0.25, ease: "power2.in" }}, {t_scan - 0.25:.3f});\n'
    js += tap_js("R-tap1", t_scan - 0.08)
    js += screen("#R-scan", t_scan, "up") + sb("phR", True, t_scan)
    js += f'  tl.fromTo("#R-chev", {{ scale: 0.8 }}, {{ scale: 1.08, duration: 0.5, ease: "power2.out", immediateRender: false }}, {t_scan:.3f});\n'
    js += pop_in("#R-found", t_scan + 0.3, dur=0.18, s0=0.8)
    js += screen("#R-m2500", HOP - 0.32, "slide", "#R-scan") + sb("phR", False, HOP - 0.32)
    js += tap_js("R-tap2", HOP - 0.14)
    js += screen("#R-v1", t_v1, "fade", "#R-m2500") + sb("phR", True, t_v1)
    js += flash(HOP, 0.75) + shake(HOP, 18) + punch("#cam", HOP, 1.05)
    js += burst(HOP + 0.04, 540, 711, seed=1)
    js += slam("#st150", t_150 + 0.04, rot=-5)
    js += counter_js("#cntR", 0, 150, HOP + 0.1, 0.8)
    js += punch("#st150", t_direct, 1.15)
    js += screen("#R-g1", t_v1 + SEQ["gain1"] - 0.1, "fade", "#R-v1")

    # 3. barbier +200, jus +60 : retour aux deux téléphones, le gauche reste à +0
    js += out("#st150", ST["l04"] - 0.05)
    js += cam(0, 0, 1, ST["l04"] - 0.12, dur=0.4)
    js += f'  tl.to("#phL", {{ y: 0, rotation: 0, duration: 0.35, ease: "power2.out" }}, {ST["l04"] - 0.12:.3f});\n'
    js += f'  tl.to("#L-grey", {{ opacity: 0, duration: 0.15 }}, {t_barb:.3f});\n'
    js += screen("#L-barb", t_barb, "up", "#L-done")
    js += screen("#R-v2", t_v2, "fade", "#R-g1")
    js += slam("#st200", t_200 + 0.03, s0=1.8, rot=-5) + slam("#z2", t_200 + 0.1, s0=1.6, rot=5)
    js += counter_js("#cntR", 150, 350, t_200, 0.45)
    js += punch("#pillR", t_200 + 0.05, 1.14) + wobble("#pillL", t_200 + 0.08, 5) + punch("#phR", t_200, 1.04)
    js += screen("#L-jus", t_jus, "up", "#L-barb")
    js += screen("#R-v3", t_v3, "fade", "#R-v2")
    js += slam("#st60", t_60 + 0.03, s0=1.8, rot=4) + slam("#z3", t_60 + 0.1, s0=1.6, rot=-4)
    js += counter_js("#cntR", 350, TOTAL_GAIN, t_60, 0.4)
    js += punch("#pillR", t_60 + 0.05, 1.14) + wobble("#pillL", t_60 + 0.08, 5) + punch("#phR", t_60, 1.04)
    js += screen("#R-g3", t_v3 + SEQ["jus-gain"] - 0.1, "fade", "#R-v3")

    # 4. « Et à gauche ? Toujours zéro… la tristesse. » : gros plan gauche, voile, le téléphone coule
    js += "".join(out(x, t_eag - 0.08) for x in ("#st200", "#st60", "#z2", "#z3"))
    js += cam(FL[0], FL[1], ZOOM, t_eag - 0.1, dur=0.45)
    js += f'  tl.to("#glowR", {{ opacity: 0.2, duration: 0.3 }}, {t_eag:.3f});\n'
    js += sad_on(t_eag + 0.1) + f'  tl.to("#L-grey", {{ opacity: 1, duration: 0.4 }}, {t_eag + 0.1:.3f});\n'
    js += slam("#zero2", t_tjr + 0.05, s0=1.6, rot=-4)
    js += f'  tl.to("#phL", {{ y: 90, rotation: -6, duration: 1.1, ease: "power1.inOut" }}, {t_trist - 0.1:.3f});\n'
    js += f'  tl.to("#zero2", {{ y: 140, rotation: -16, duration: 0.9, ease: "bounce.out" }}, {t_trist:.3f});\n'

    # 5. fin de journée : 0 F contre 410 F (flash, vert), puis le forfait internet 200 F
    js += out("#zero2", t_fin - 0.08) + sad_off(t_fin - 0.1)
    js += cam(0, 0, 1, t_fin - 0.12, dur=0.4)
    js += f'  tl.to("#phL", {{ y: 0, rotation: 0, duration: 0.35, ease: "power2.out" }}, {t_fin - 0.12:.3f});\n'
    js += f'  tl.to("#glowR", {{ opacity: 1, duration: 0.3 }}, {t_fin:.3f});\n'
    js += screen("#L-sum", t_fin, "fade", "#L-jus")
    js += screen("#R-gains", t_fin, "fade", "#R-g3") + sb("phR", False, t_fin)
    js += slam("#bigZero", t_zero + 0.05, s0=1.8, rot=-6)
    js += f'  tl.to("#phL", {{ y: 40, rotation: -3, duration: 0.5, ease: "power2.out" }}, {t_zero + 0.1:.3f});\n'
    js += out("#bigZero", t_410 - 0.1)
    js += slam("#big410", t_410 + 0.02, s0=2.2, rot=5) + flash(t_410 + 0.02, 0.6) + shake(t_410 + 0.02, 12)
    js += burst(t_410 + 0.06, 744, 760, seed=3)
    js += punch("#phR", t_410 + 0.05, 1.07)
    js += out("#big410", t_forf - 0.1)
    js += cam(FR_[0], FR_[1], ZOOM, t_forf - 0.15, dur=0.42)
    js += screen("#R-forf", t_forf + 0.08, "slide", "#R-gains")
    js += tap_js("R-tap3", t_forf + 0.5)
    js += f'  tl.fromTo("#R-toast", {{ opacity: 0, y: -100 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "back.out(1.8)", immediateRender: false }}, {t_forf + 0.6:.3f});\n'

    # 6. MERCI : 500 places fondateurs parties en moins de 3 jours (les téléphones s'en vont)
    js += cam(0, 0, 1, t_thx - 0.15, dur=0.35, pills=False)
    js += f'  tl.to(["#pillL", "#pillR", "#note", "#glowR"], {{ opacity: 0, duration: 0.2 }}, {t_thx - 0.15:.3f});\n'
    js += (f'  tl.to("#phL", {{ y: 1850, rotation: -14, duration: 0.45, ease: "power3.in" }}, {t_thx - 0.15:.3f});\n'
           f'  tl.to("#phR", {{ y: 1850, rotation: 12, duration: 0.45, ease: "power3.in" }}, {t_thx - 0.1:.3f});\n')
    js += slam("#merci", t_merciT + 0.02, s0=2.4, rot=-4) + burst(t_merciT + 0.06, 540, 560, seed=4)
    js += wobble("#merci", t_merciT + 0.5, 3, 0.5, base=-4)
    js += pop_in("#places", t_places - 0.25, dur=0.3, s0=0.7)
    js += f'  tl.to("#plBar", {{ scaleX: 1, duration: 0.9, ease: "power2.inOut" }}, {t_places - 0.05:.3f});\n'
    js += counter_js("#plN", 0, 500, t_places - 0.05, 0.9, ease="power2.inOut", suffix=" / 500")
    js += slam("#complet", t_parties + 0.02, s0=2.4, rot=-9) + shake(t_parties + 0.02, 10)
    js += slam("#chip3j", t_parties + 0.3, s0=1.8, rot=3) + punch("#chip3j", w("l07", 14), 1.12)

    # 7. les inscriptions continuent : bakko.win, des lots à gagner pour les inscrits, l'appli arrive bientôt
    js += "".join(out(x, t_ins + 0.12) for x in ("#merci", "#places", "#complet", "#chip3j"))
    js += slam("#inscT", t_ins + 0.3, s0=1.8, rot=-3)
    js += slam("#url", t_url + 0.02, s0=1.8) + punch("#url", t_url + 0.6, 1.08)
    js += slam("#lots", t_lots + 0.02, s0=2.0, rot=2) + burst(t_lots + 0.06, 540, 860, seed=5)
    js += wobble("#lots", t_lots + 0.45, 4, 0.55, base=2)
    js += pop_in("#appChip", t_url + 0.55)

    # 8. team gauche ou team droite : les téléphones reviennent (boucle)
    js += "".join(out(x, t_team - 0.12) for x in ("#inscT", "#url", "#lots", "#appChip"))
    js += screen("#R-apres", t_team - 0.3, "fade", "#R-forf") + sb("phR", False, t_team - 0.3)
    js += f'  tl.set("#R-toast", {{ opacity: 0 }}, {t_team - 0.3:.3f});\n'
    js += (f'  tl.fromTo("#phL", {{ y: 1300, rotation: -8 }}, {{ y: 0, rotation: 0, duration: 0.45, ease: "back.out(1.3)", immediateRender: false }}, {t_team - 0.1:.3f});\n'
           f'  tl.fromTo("#phR", {{ y: 1300, rotation: 8 }}, {{ y: 0, rotation: 0, duration: 0.45, ease: "back.out(1.3)", immediateRender: false }}, {t_team - 0.02:.3f});\n')
    js += f'  tl.to(["#glowR", "#note"], {{ opacity: 1, duration: 0.3 }}, {t_team + 0.2:.3f});\n'
    js += f'  tl.to("#L-grey", {{ opacity: 1, duration: 0.2 }}, {t_team:.3f});\n'
    js += slam("#teamL", t_g + 0.02, s0=1.7)
    js += f'  tl.to("#teamL", {{ y: 30, rotation: -6, duration: 0.6, ease: "bounce.out" }}, {t_g + 0.2:.3f});\n'
    js += f'  tl.to("#phL", {{ y: 40, rotation: -3, duration: 0.6, ease: "power2.out" }}, {t_g + 0.2:.3f});\n'
    js += slam("#teamR", t_d + 0.02, s0=1.9) + punch("#teamR", t_com, 1.12) + punch("#phR", t_d + 0.05, 1.06)
    js += burst(t_d + 0.06, 744, 620, n=8, spread=300, seed=6)
    return scene(s, body, js)


# ------------------------------------------------------------------ cap : sous-titres mot à mot (bas de la zone sûre)
# (texte affiché, index du mot, style) : style 0 normal, 1 vert (gagné), 2 gris (perdu, côté gauche)
CAPS = [
    ("l01", [("Même", 0, 0), ("shawarma,", 1, 1)]),
    ("l01", [("deux", 2, 0), ("téléphones…", 3, 0)]),
    ("l01", [("un", 5, 1), ("seul", 6, 1), ("te", 7, 0), ("rembourse", 8, 1)]),
    ("l02", [("À", 0, 0), ("gauche :", 1, 0), ("2 500 F", 2, 2)]),
    ("l02", [("je", 7, 0), ("paie…", 8, 0), ("et", 9, 0), ("rien.", 10, 2)]),
    ("l02", [("Même", 11, 0), ("pas", 12, 0), ("merci.", 13, 2)]),
    ("l03", [("À", 0, 0), ("droite :", 1, 0), ("je", 2, 0), ("paie", 3, 0), ("pareil,", 4, 1)]),
    ("l03", [("je", 5, 0), ("scanne…", 6, 1), ("et", 7, 0), ("hop !", 8, 1)]),
    ("l03", [("+150 F", 9, 1), ("qui", 12, 0), ("reviennent", 13, 0)]),
    ("l03", [("direct !", 14, 1)]),
    ("l04", [("Barbier ?", 1, 0), ("+200 F", 3, 1)]),
    ("l04", [("Jus ?", 6, 0), ("+60 F", 8, 1)]),
    ("l05", [("Et", 0, 0), ("à", 1, 0), ("gauche ?", 2, 0)]),
    ("l05", [("Toujours", 3, 0), ("0 F…", 4, 2)]),
    ("l05", [("la", 5, 0), ("tristesse.", 6, 2)]),
    ("l06", [("Fin", 0, 0), ("de", 1, 0), ("journée :", 2, 0)]),
    ("l06", [("0 F", 3, 2), ("contre", 4, 0), (f"{fr(TOTAL_GAIN)} F", 5, 1)]),
    ("l06", [("De", 9, 0), ("quoi", 10, 0), ("payer", 11, 0)]),
    ("l06", [("mon", 12, 0), ("forfait", 13, 1), ("internet !", 14, 1)]),
    ("l07", [("Merci", 1, 1), ("à", 2, 0), ("vous !", 3, 0)]),
    ("l07", [("500", 5, 1), ("places", 7, 0), ("fondateurs", 8, 0)]),
    ("l07", [("sont", 9, 0), ("parties", 10, 0)]),
    ("l07", [("en", 11, 0), ("moins", 12, 0), ("de", 13, 0), ("3 jours !", 14, 1)]),
    ("l08", [("Les", 0, 0), ("inscriptions", 1, 0)]),
    ("l08", [("continuent", 2, 1), ("sur", 3, 0), ("bakko.win", 4, 1)]),
    ("l08", [("Il", 8, 0), ("y", 9, 0), ("aura", 10, 0)]),
    ("l08", [("des", 11, 0), ("lots", 12, 1), ("à", 13, 0), ("gagner", 14, 1)]),
    ("l08", [("pour", 15, 0), ("les", 16, 0), ("inscrits !", 17, 1)]),
    ("l09", [("Team", 1, 0), ("gauche", 2, 2), ("ou", 3, 0), ("team", 4, 0), ("droite ?", 5, 1)]),
    ("l09", [("Dis-le", 6, 0), ("en", 7, 0), ("commentaire", 8, 1), ("↓", 8, 0)]),
]


def cap():
    s = "cap"
    body, js = "", ""
    starts = [w(l, ws[0][1]) for l, ws in CAPS]
    ids = []
    for k, (lid, ws) in enumerate(CAPS):
        t0 = starts[k] - 0.04
        t1 = (starts[k + 1] - 0.06) if k + 1 < len(CAPS) else TOTAL - 0.05
        words = ""
        for j, (txt, wi, em) in enumerate(ws):
            st = {0: "", 1: f"background:{GREEN};color:{INK};padding:0 10px;border-radius:12px",
                  2: f"background:#CBD5E1;color:{SLATE};padding:0 10px;border-radius:12px"}[em]
            words += f'<span id="cw{k}_{j}" style="display:inline-block;margin:0 7px;{st}">{txt}</span>'
        body += (f'  <div id="cp{k}" data-layout-allow-overlap class="abs" style="left:120px;top:1158px;width:840px;text-align:center">'
                 f'<span style="display:inline-block;background:#fff;color:{INK};font-weight:800;font-size:50px;letter-spacing:-.02em;'
                 f'padding:12px 22px 16px;border-radius:24px;box-shadow:0 12px 26px rgba(15,23,42,.18);white-space:nowrap">{words}</span></div>\n')
        ids.append(f"#cp{k}")
        js += f'  tl.set("#cp{k}", {{ opacity: 1 }}, {t0:.3f});\n'
        js += f'  tl.set("#cp{k}", {{ opacity: 0 }}, {t1:.3f});\n'
        for j, (txt, wi, em) in enumerate(ws):
            tw = max(t0, w(lid, wi) - 0.03)
            js += (f'  tl.fromTo("#cw{k}_{j}", {{ opacity: 0, y: 14, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.14, '
                   f'ease: "back.out(2)", immediateRender: false }}, {tw:.3f});\n')
    allw = [f"#cw{k}_{j}" for k, (l, ws) in enumerate(CAPS) for j in range(len(ws))]
    js = f'  gsap.set({json.dumps(ids)}, {{ opacity: 0 }});\n  gsap.set({json.dumps(allw)}, {{ opacity: 0 }});\n' + js
    return scene(s, body, js)


# ------------------------------------------------------------------ index.html
def index():
    hosts = ""
    for sid, z, track, kind in (("bg", 0, 0, "graphics"), ("film", 1, 1, "graphics"), ("cap", 20, 2, "captions")):
        hosts += (f'      <div id="{sid}" class="clip" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
                  f'data-start="0" data-duration="{TOTAL}" data-track-index="{track}" data-track-kind="{kind}" '
                  f'data-width="{W}" data-height="{H}" style="z-index:{z}"></div>\n')
    voices = "".join(f'      <audio id="vo{v[1:]}" class="clip" src="assets/voice/{v}.wav" data-start="{ST[v]:.3f}" '
                     f'data-duration="{DUR[v]:.3f}" data-track-index="4" data-volume="1"></audio>\n' for v in ST)
    fx = []

    def sfx(name, f, t, vol, dur, mstart=None):
        ms = f' data-media-start="{mstart}"' if mstart is not None else ""
        fx.append(f'      <audio id="fx-{name}" class="clip" src="assets/audio/{f}" data-start="{max(0.0, t):.3f}" data-duration="{dur:.3f}"{ms} '
                  f'data-track-index="{7 + len(fx) % 10}" data-volume="{vol}"></audio>\n')

    sfx("hook", "sfx_004.mp3", 0.1, 0.45, 0.55)
    sfx("tel", "sfx_007.mp3", w("l01", 2) - 0.1, 0.5, 0.3)
    sfx("seul", "notif.mp3", w("l01", 5), 0.45, 0.7)
    sfx("payL", "sfx_001.mp3", w("l02", 7) - 0.12, 0.4, 0.26)
    sfx("stop", "tapestop.mp3", CUT - 0.05, 0.6, 1.0)
    sfx("rien", "wobble.mp3", w("l02", 10) + 0.05, 0.4, 1.4)
    sfx("riser", "riser.mp3", ST["l03"], 0.4, HOP - ST["l03"], round(4.97 - (HOP - ST["l03"]), 3))
    sfx("cash", "sfx_007.mp3", w("l03", 3) - 0.15, 0.45, 0.3)
    sfx("scan", "sfx_001.mp3", w("l03", 6) - 0.2, 0.4, 0.26)
    sfx("found", "notif.mp3", w("l03", 6) + 0.3, 0.45, 0.7)
    sfx("send", "sfx_001.mp3", HOP - 0.26, 0.4, 0.26)
    sfx("hop", "impact.mp3", HOP, 0.75, 2.5)
    sfx("coins1", "coins.mp3", HOP + 0.02, 0.5, 2.2, 0.45)
    sfx("reg150", "sfx_003.mp3", w("l03", 9), 0.45, 1.2)
    sfx("barb", "clink.mp3", w("l04", 3), 0.55, 1.0)
    sfx("barbz", "sfx_004.mp3", w("l04", 3) + 0.1, 0.3, 0.55)
    sfx("jus", "clink.mp3", w("l04", 8), 0.55, 1.0)
    sfx("jusz", "sfx_004.mp3", w("l04", 8) + 0.1, 0.3, 0.55)
    sfx("eag", "sfx_007.mp3", ST["l05"] - 0.1, 0.4, 0.3)
    sfx("tjr", "sfx_005.mp3", w("l05", 4), 0.5, 1.5)
    sfx("sad", "sad.wav", w("l05", 5) + 0.05, 0.55, 2.1)
    sfx("fin", "sfx_007.mp3", ST["l06"] - 0.1, 0.4, 0.3)
    sfx("zero", "wobble.mp3", w("l06", 3) + 0.05, 0.35, 1.4)
    sfx("n410", "impact.mp3", w("l06", 5), 0.65, 2.5)
    sfx("coins3", "coins.mp3", w("l06", 5) + 0.05, 0.45, 2.0, 0.45)
    sfx("reg410", "sfx_003.mp3", w("l06", 5) + 0.1, 0.4, 1.2)
    sfx("forf", "sfx_001.mp3", w("l06", 9) + 0.38, 0.4, 0.26)
    sfx("toast", "notif.mp3", w("l06", 9) + 0.6, 0.45, 0.7)
    sfx("out", "sfx_007.mp3", ST["l07"] - 0.15, 0.5, 0.3)
    sfx("merci", "impact.mp3", w("l07", 1), 0.5, 2.0)
    sfx("coins4", "coins.mp3", w("l07", 1) + 0.05, 0.4, 1.8, 0.45)
    sfx("bar", "riser.mp3", w("l07", 5) - 0.05, 0.25, 0.95, 4.0)
    sfx("complet", "sfx_005.mp3", w("l07", 10), 0.6, 1.5)
    sfx("3j", "sfx_004.mp3", w("l07", 10) + 0.3, 0.45, 0.55)
    sfx("insc", "sfx_007.mp3", ST["l08"] + 0.22, 0.45, 0.3)
    sfx("url", "sfx_004.mp3", w("l08", 4), 0.45, 0.55)
    sfx("lots", "sfx_003.mp3", w("l08", 12), 0.45, 1.2)
    sfx("coins5", "coins.mp3", w("l08", 12) + 0.05, 0.35, 1.6, 0.45)
    sfx("app", "sfx_004.mp3", w("l08", 4) + 0.55, 0.3, 0.55)
    sfx("back", "sfx_007.mp3", ST["l09"] - 0.1, 0.45, 0.3)
    sfx("tg", "wobble.mp3", w("l09", 2) + 0.05, 0.3, 1.2)
    sfx("td", "notif.mp3", w("l09", 5), 0.45, 0.7)
    sfx("coins6", "coins.mp3", w("l09", 5) + 0.05, 0.3, 1.5, 0.45)
    sfx("end", "sfx_004.mp3", w("l09", 8) + 0.4, 0.4, 0.55)

    fxchain = {"version": 1, "nodes": [
        {"type": "peaking", "id": "bas", "label": "Moins de bas-médiums sous la voix", "params": {"frequency": 300, "gain": -2.5, "q": 1}},
        {"type": "peaking", "id": "voix", "label": "Place pour la voix", "params": {"frequency": 2600, "gain": -4, "q": 0.8}},
        {"type": "limiter", "id": "lim", "label": "Pas de saturation", "params": {"limit": -2}}]}
    auto = {"version": 1, "lanes": [
        {"target": "volume", "points": [{"t": 0, "v": 0.55}, {"t": CUT, "v": 0.55}, {"t": HOP - 0.01, "v": 0.55}, {"t": HOP, "v": 0.65},
                                        {"t": VOICE_END, "v": 0.65}, {"t": VOICE_END + 0.3, "v": 0.95}, {"t": TOTAL, "v": 0.95}]}]}
    esc = lambda o: json.dumps(o, ensure_ascii=False).replace('"', "&quot;")
    music = (f'      <audio id="music" class="clip" src="assets/audio/musique.wav" data-start="0" data-duration="{TOTAL}" '
             f'data-track-index="6" data-volume="0.85" data-fade-out="0.8" data-fx-chain="{esc(fxchain)}" '
             f'data-automation="{esc(auto)}"></audio>\n')
    return f"""<!doctype html>
<html lang="fr">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {GROUND}; }}
      #root {{ width: 100%; height: 100%; position: relative; font-family: Outfit, sans-serif; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{hosts}
      <!-- Voix off : Laomedeia (la voix de la vidéo 1), une seule prise Gemini, français sans accent imité -->
{voices}
      <!-- Musique : amapiano 112 BPM ; étouffée à gauche, coupée sur « et rien » ({CUT} s), reprend sur un temps fort à « hop » ({HOP} s) -->
{music}
      <!-- Bruitages (sad.wav : trombone triste synthétisé par sad.py) -->
{''.join(fx)}    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""


if __name__ == "__main__":
    import glob
    os.makedirs(os.path.join(D, "compositions"), exist_ok=True)
    for f in glob.glob(os.path.join(D, "compositions", "*.html")):
        os.remove(f)
    for fn in (bg, film, cap):
        open(os.path.join(D, "compositions", fn.__name__ + ".html"), "w", encoding="utf-8").write(fn())
    open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(index())
    if "--sans-musique" not in sys.argv:
        build_music()
    print("voix :", " ".join(f"{k}@{v:.2f}" for k, v in ST.items()), f"fin {VOICE_END:.2f}", f"coupure {CUT}", f"hop {HOP}", f"total {TOTAL}")
