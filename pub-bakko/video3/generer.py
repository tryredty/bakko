"""Vidéo 3 « Le calcul », v2 en dialogue : Ama (qui connaît Bakko) fait le calcul à Kossi (qui dépense sans compter).

Écrit assets/audio/musique.wav, index.html et compositions/*.html à partir de audio_meta.json
(voix : dialogue_tts.py -> voix.py -> realigner.py -> serrer.py).

Arc : « Woézon ! » (accroche, amapiano à fond dès la 1re image) -> presque un million dépensé -> « Hein ?! » -> le calcul
(exemple) -> « Et j'ai récupéré combien ? » (scratch, la musique s'arrête) -> « Zéro. » -> « Aïe aïe aïe… parti ! »
-> « Et si une partie te revenait ? » (fond sombre, montée) -> DROP sur « Bakko » (fond vert) -> jamais de dépôt,
gratuit, bakko.win -> « Et toi, tu dépenses combien par jour ? Dis-le en commentaire ! » -> « Akpé ! »

Couches : bg (fond, motif qui pulse sur le temps), p1..p6 (ce dont on parle), dlg (bulles de dialogue mot à mot).
    python generer.py [--sans-musique]
"""
import json
import math
import os
import subprocess
import sys

D = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
GREEN, INK, GROUND, MUTED, RED, DEEP = "#00D26A", "#0F172A", "#F8FAFC", "#64748B", "#DC2626", "#064E2B"
YEL, YEL_INK, ROSE = "#FACC15", "#713F12", "#FFE4E6"
SPK = {"Ama": {"cls": "ama", "col": GREEN, "ink": DEEP}, "Kossi": {"cls": "kos", "col": YEL, "ink": YEL_INK}}

sys.path.insert(0, D)
from dialogue_tts import LINES as DIALOGUE  # noqa: E402

SPEAKER = {f"l{i:02d}": s for i, (s, _, _) in enumerate(DIALOGUE, 1)}

# Calcul d'exemple, marqué « exemple » à l'écran : 500 + 1 500 + 500 = 2 500 F par jour ; × 365 = 912 500 F.
JOUR = [("Zém", 500), ("Shawarma", 1500), ("Crédit", 500)]
PAR_JOUR = sum(v for _, v in JOUR)
PAR_AN = PAR_JOUR * 365
assert (PAR_JOUR, PAR_AN) == (2500, 912500)


def fr(n):
    return f"{n:,}".replace(",", "\u00a0")


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


meta = json.load(open(os.path.join(D, "audio_meta.json"), encoding="utf-8"))
VO = {v["id"]: v for v in meta["voices"]}
# silence avant chaque réplique : échanges serrés, un temps avant « Zéro. » et avant le changement d'ambiance
GAP = {"l01": 0.15, "l02": 0.08, "l03": 0.06, "l04": 0.0, "l05": 0.06, "l06": 0.04, "l07": 0.34, "l08": 0.12,
       "l09": 0.30, "l10": 0.04, "l11": 0.06, "l12": 0.06, "l13": 0.04, "l14": 0.08, "l15": 0.12}
ST, DUR = {}, {}
t = 0.0
for v in meta["voices"]:
    DUR[v["id"]] = duration(os.path.join(D, v["path"]))
    t += GAP.get(v["id"], 0.06)
    ST[v["id"]] = round(t, 3)
    t += DUR[v["id"]]
VOICE_END = t
TOTAL = round(VOICE_END + 2.0, 2)


def w(lid, i, frac=0.0):
    """Temps absolu du mot i de la réplique lid (frac : fraction de sa durée)."""
    x = VO[lid]["words"][i]
    return ST[lid] + x["start"] + frac * (x["end"] - x["start"])


CUT = round(ST["l06"] + DUR["l06"] + 0.02, 3)   # « …combien ? » : scratch, la musique s'arrête
DROP = round(w("l11", 1) - 0.02, 3)              # « Avec BAKKO ! »

SCENES = [("p1", 0.0, ST["l05"]), ("p2", ST["l05"], ST["l09"]), ("p3", ST["l09"], DROP),
          ("p4", DROP, ST["l12"]), ("p5", ST["l12"], ST["l14"]), ("p6", ST["l14"], TOTAL)]
S0 = {s: a for s, a, b in SCENES}
S0.update({"bg": 0.0, "dlg": 0.0})


def L(s, t_abs):
    return round(t_abs - S0[s], 3)


# ------------------------------------------------------------------ musique : l'amapiano de la vidéo 1, à fond dès le début
SRC_MUSIC = os.path.join(D, "assets", "audio", "amapiano_7777523a.wav")   # catalogue HeyGen, 122 BPM
BPM, BEAT0, DROP_BAR = 122.0, 0.446, 4
BEAT, BAR = 60 / BPM, 240 / BPM
T_DROP_SRC = BEAT0 + DROP_BAR * BAR      # le drop du morceau : on part de là au début, et on y revient sur « Bakko »


def build_music():
    """0 -> CUT : le morceau depuis son drop ; silence ; DROP -> fin : de nouveau depuis son drop."""
    import numpy as np
    sr = 44100
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC_MUSIC, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2)
    out = np.zeros((int((TOTAL + 0.5) * sr), 2), np.float32)
    i0 = int(round(T_DROP_SRC * sr))
    a = x[i0:i0 + int(CUT * sr)].copy()
    f = int(0.03 * sr)
    a[-f:] *= np.linspace(1, 0, f)[:, None]
    out[:len(a)] += a
    n = len(out) - int(round(DROP * sr))
    b = x[i0:i0 + n].copy()
    out[int(round(DROP * sr)):int(round(DROP * sr)) + len(b)] += b
    dst = os.path.join(D, "assets", "audio", "musique.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", "-ar", "48000", dst],
                   input=out.tobytes(), check=True)
    return dst


def beats(t0, t1):
    k, out = 0, []
    while t0 + k * BEAT < t1:
        out.append(round(t0 + k * BEAT, 3))
        k += 1
    return out


BEATS = beats(0.0, CUT) + beats(DROP, TOTAL)


# ------------------------------------------------------------------ CSS et petits outils
def base_css(bg="transparent"):
    return f"""
  #root {{ position:absolute; inset:0; overflow:hidden; font-family: Outfit, sans-serif; color:{INK}; background:{bg}; }}
  .stage {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; }}
  .abs {{ position:absolute; }}
  .t {{ position:absolute; left:130px; font-weight:900; letter-spacing:-.045em; line-height:.92; white-space:nowrap; }}
  .k {{ position:absolute; left:130px; font-weight:800; letter-spacing:-.02em; white-space:nowrap; }}
  .card {{ position:absolute; background:#fff; border-radius:40px; box-shadow:0 24px 40px rgba(15,23,42,.18); }}
  .sticker {{ position:absolute; font-weight:900; letter-spacing:-.04em; line-height:1; white-space:nowrap; padding:14px 34px 22px;
              border-radius:28px; box-shadow:0 18px 30px rgba(15,23,42,.22); }}
  .receipt {{ position:absolute; background:linear-gradient(180deg,#FFFFFF 0%,#F4F4EF 100%); color:#1F2937;
              font-family:'JetBrains Mono', monospace; padding:30px 32px 40px; box-shadow:0 24px 40px rgba(15,23,42,.24); }}
  .receipt .hd {{ text-align:center; font-weight:800; font-size:38px; letter-spacing:.06em; }}
  .receipt .sub {{ text-align:center; font-size:27px; color:#6B7280; margin-top:4px; }}
  .receipt .rule {{ border-top:3px dashed #CBD5E1; margin:16px 0; }}
  .receipt .row {{ display:flex; justify-content:space-between; font-size:34px; line-height:1.5; }}
  .receipt .tot {{ display:flex; justify-content:space-between; font-size:38px; font-weight:800; }}
  .chip {{ position:absolute; background:#fff; color:{INK}; border-radius:18px; padding:10px 22px; font-size:36px; font-weight:800;
           letter-spacing:-.02em; white-space:nowrap; box-shadow:0 10px 22px rgba(15,23,42,.14); }}
  .coin {{ position:absolute; width:96px; height:96px; filter:drop-shadow(0 10px 14px rgba(15,23,42,.3)); }}
"""


def scene(sid, body, js, css="", bg="transparent", zoom=False):
    dur = [b - a for s, a, b in SCENES if s == sid]
    breathe = (f'  tl.fromTo("#{sid}-stage", {{ scale: 1 }}, {{ scale: 1.03, transformOrigin: "140px 620px", duration: {dur[0]:.3f}, ease: "none" }}, 0);\n'
               if zoom and dur else "")
    return f"""<template>
<style>{base_css(bg)}{css}</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
<div id="{sid}-stage" class="stage" data-layout-allow-overflow>
{body}
</div>
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
{breathe}{js}
  window.__timelines["{sid}"] = tl;
</script>
</template>
"""


def hide(sels):
    return f'  gsap.set({json.dumps(sels)}, {{ opacity: 0 }});\n'


def rise_in(sel, t, dist=40, dur=0.3):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, y: {dist} }}, '
            f'{{ opacity: 1, y: 0, duration: {dur}, ease: "expo.out" }}, {t:.3f});\n')


def pop_in(sel, t, dur=0.32, s0=0.4, ease="back.out(2.4)"):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, scale: {s0} }}, '
            f'{{ opacity: 1, scale: 1, duration: {dur}, ease: "{ease}" }}, {t:.3f});\n')


def slam(sel, t, s0=2.4, dur=0.12, rot=0):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, scale: {s0}, rotation: {rot} }}, '
            f'{{ opacity: 1, scale: 1, rotation: {rot}, duration: {dur}, ease: "power4.in" }}, {max(0.0, t - dur):.3f});\n')


def out(sel, t, dur=0.12):
    return f'  tl.to("{sel}", {{ opacity: 0, scale: 0.85, duration: {dur}, ease: "power2.in" }}, {t:.3f});\n'


def fly_up(sels, t, dur=0.42):
    return "".join(f'  tl.to("{s}", {{ y: -1500, rotation: {(-1) ** i * (6 + 3 * i)}, duration: {dur}, ease: "power3.in" }}, '
                   f'{t + i * 0.03:.3f});\n' for i, s in enumerate(sels))


def shake(sel, t, amp=12, dur=0.28):
    ks = [amp, -0.8 * amp, 0.55 * amp, -0.35 * amp, 0.15 * amp, 0]
    frames = ", ".join(f'{{ x: {k:.1f}, y: {(-k * 0.5 if i % 2 else k * 0.4):.1f}, duration: {dur / len(ks):.3f}, ease: "sine.inOut" }}'
                       for i, k in enumerate(ks))
    return f'  tl.to("{sel}", {{ keyframes: [{frames}] }}, {t:.3f});\n'


def punch(sel, t, k=1.07):
    k = min(k, 1.06)   # au-delà, les textes calés à gauche sortiraient de la zone sûre
    return (f'  tl.to("{sel}", {{ scale: {k}, transformOrigin: "300px 600px", duration: 0.07, ease: "power2.out" }}, {t:.3f});\n'
            f'  tl.to("{sel}", {{ scale: 1.0, duration: 0.25, ease: "power2.inOut" }}, {t + 0.07:.3f});\n')


def wobble(sel, t, deg=7, dur=0.5):
    ks = [deg, -0.8 * deg, 0.5 * deg, -0.25 * deg, 0]
    frames = ", ".join(f'{{ rotation: {k:.1f}, duration: {dur / len(ks):.3f}, ease: "sine.inOut" }}' for k in ks)
    return f'  tl.to("{sel}", {{ keyframes: [{frames}] }}, {t:.3f});\n'


def counter_js(sel, v0, v1, t0, dur, ease="power2.out", step=100):
    """Compteur en francs (espaces insécables), arrondi au pas, valeur finale exacte."""
    n = sel[1:].replace("-", "_")
    return (f'  const c_{n} = {{ v: {v0} }};\n'
            f'  tl.to(c_{n}, {{ v: {v1}, duration: {dur:.3f}, ease: "{ease}", onUpdate: () => {{\n'
            f'    const o = c_{n}.v, n = o >= {v1} - 0.5 ? {v1} : Math.round(o / {step}) * {step};\n'
            f'    document.querySelector("{sel}").textContent = String(n).replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, "\\u00a0") + "\\u00a0F";\n'
            f'  }} }}, {t0:.3f});\n')


def logo_tile(id_, left, top, size, extra=""):
    pad = round(size * 0.14)
    return (f'<div id="{id_}" class="abs" style="left:{left}px;top:{top}px;width:{size}px;height:{size}px;border-radius:{round(size * 0.27)}px;'
            f'background:#fff;box-shadow:0 20px 40px rgba(15,23,42,.2);{extra}">'
            f'<img src="assets/img/logo.svg" alt="Logo Bakko" style="position:absolute;left:{pad}px;top:{pad}px;width:{size - 2 * pad}px;height:{size - 2 * pad}px"></div>')


def coin(id_, left, top, size=96):
    return (f'<img id="{id_}" class="coin" data-layout-ignore src="assets/img/billets/piece-500.png" alt="Pièce de 500 F CFA" '
            f'style="left:{left}px;top:{top}px;width:{size}px;height:{size}px">')


def bill(id_, kind, left, top, wd, rot=0):
    """Un vrai billet (1 000 F en paysage ; 5 000 et 10 000 F en portrait)."""
    src = {"1000": "billet-1000.png", "5000": "billet-5000.png", "10000": "billet-10000.png"}[kind]
    ratio = 518 / 1005 if kind == "1000" else 1100 / 552
    return (f'<img id="{id_}" class="abs" data-layout-ignore src="assets/img/billets/{src}" alt="Billet de {kind} F CFA" '
            f'style="left:{left}px;top:{top}px;width:{wd}px;height:{round(wd * ratio)}px;filter:drop-shadow(0 16px 22px rgba(15,23,42,.28))">')


# ------------------------------------------------------------------ bg : couleur de fond par moment, motif qui pulse sur le temps
def bg():
    s = "bg"
    body = f"""
  <div id="bg-col" class="abs" style="left:0;top:0;width:{W}px;height:{H}px;background:{GROUND}"></div>
  <div id="bg-rose" class="abs" style="left:0;top:0;width:{W}px;height:{H}px;background:{ROSE}"></div>
  <div id="bg-ink" class="abs" style="left:0;top:0;width:{W}px;height:{H}px;background:{INK}"></div>
  <div id="bg-flood" class="abs" data-layout-allow-overflow style="left:{W // 2 - 1400}px;top:{620 - 1400}px;width:2800px;height:2800px;border-radius:50%;background:{GREEN}"></div>
  <div id="bg-dots" class="abs" style="left:-160px;top:-160px;width:{W + 320}px;height:{H + 320}px;
       background-image:radial-gradient(circle, rgba(15,23,42,.10) 0 5px, transparent 6px);background-size:64px 64px"></div>
"""
    js = '  gsap.set("#bg-flood", { scale: 0 });\n  gsap.set(["#bg-rose", "#bg-ink"], { opacity: 0 });\n'
    js += f'  tl.to("#bg-rose", {{ opacity: 1, duration: 0.12, ease: "none" }}, {ST["l07"] - 0.05:.3f});\n'
    js += f'  tl.to("#bg-ink", {{ opacity: 1, duration: 0.35, ease: "power2.inOut" }}, {ST["l09"] - 0.15:.3f});\n'
    js += f'  tl.to("#bg-dots", {{ opacity: 0.25, duration: 0.35 }}, {ST["l09"] - 0.15:.3f});\n'
    js += f'  tl.to("#bg-flood", {{ scale: 1, duration: 0.34, ease: "expo.out" }}, {DROP - 0.02:.3f});\n'
    js += f'  tl.to("#bg-dots", {{ opacity: 1, duration: 0.2 }}, {DROP:.3f});\n'
    # le motif dérive lentement, et « tape » sur chaque temps de la musique (plus fort sur le 1er temps de la mesure)
    js += '  gsap.set("#bg-dots", { x: 0, y: 0, scale: 1 });\n'
    js += f'  tl.to("#bg-dots", {{ x: 64, y: 128, duration: {TOTAL:.3f}, ease: "none" }}, 0);\n'
    for i, b in enumerate(BEATS):
        down = (i if b < CUT else round((b - DROP) / BEAT)) % 4 == 0
        js += (f'  tl.fromTo("#bg-dots", {{ scale: {1.045 if down else 1.02} }}, {{ scale: 1, duration: 0.32, ease: "power2.out", immediateRender: false }}, '
               f'{b:.3f});\n')
    return scene(s, body, js, bg=GROUND, zoom=False)


# ------------------------------------------------------------------ p1 : « Woézon ! » et presque un million dépensé
def p1():
    s = "p1"
    t_woe, t_tu, t_dep = L(s, w("l01", 0)), L(s, w("l01", 3)), L(s, w("l01", 7))
    t_mil, t_hein = L(s, w("l03", 2)), L(s, w("l04", 0))
    end = L(s, ST["l05"])
    body = f"""
  <div id="p1-woe" class="sticker" style="left:130px;top:300px;font-size:124px;background:{GREEN};transform:rotate(-5deg)">Woézon&nbsp;!</div>
  <div id="p1-woe-s" class="k" style="top:470px;font-size:34px;color:{MUTED};font-weight:700">« bienvenue », en éwé</div>
  <div id="p1-k" class="k" style="top:540px;font-size:52px;color:{MUTED}">Cette année, t'as dépensé :</div>
  <div id="p1-n" class="t" style="top:610px;font-size:160px;letter-spacing:-.05em">0&nbsp;F</div>
  <div id="p1-ex" class="chip" style="left:130px;top:790px;font-size:32px;font-weight:700;color:{MUTED}">exemple : {fr(PAR_JOUR)} F par jour</div>
  <div id="p1-hein" class="sticker" style="left:360px;top:330px;font-size:132px;background:{YEL};transform:rotate(7deg)">HEIN&nbsp;?!</div>
"""
    js = hide(["#p1-woe", "#p1-woe-s", "#p1-ex", "#p1-hein"])
    js += slam("#p1-woe", 0.13, 2.3, 0.13, -5)
    js += shake("#p1-stage", t_woe + 0.04, 12, 0.26)
    js += punch("#p1-stage", t_woe + 0.04, 1.06)
    js += rise_in("#p1-woe-s", t_woe + 0.35, 16, 0.3)
    js += f'  tl.to("#p1-woe", {{ rotation: -2, scale: 1.04, duration: {BEAT:.3f}, yoyo: true, repeat: 3, ease: "sine.inOut" }}, {t_woe + 0.2:.3f});\n'
    js += out("#p1-woe", L(s, ST["l02"]) - 0.1) + out("#p1-woe-s", L(s, ST["l02"]) - 0.1)
    js += f'  tl.to("#p1-k", {{ scale: 1.05, transformOrigin: "0% 50%", duration: 0.1, yoyo: true, repeat: 1 }}, {t_tu:.3f});\n'
    js += counter_js("#p1-n", 0, PAR_AN, t_dep - 0.1, t_mil - t_dep + 0.35, "power2.inOut", 500)
    js += f'  tl.to("#p1-n", {{ scale: 1.08, transformOrigin: "0% 50%", duration: 0.1, yoyo: true, repeat: 1, ease: "power1.out" }}, {t_mil + 0.25:.3f});\n'
    js += rise_in("#p1-ex", t_dep + 0.1, 16, 0.3)
    js += punch("#p1-stage", t_mil, 1.07)
    js += slam("#p1-hein", t_hein + 0.02, 2.0, 0.12, 7)
    js += shake("#p1-stage", t_hein + 0.02, 18, 0.32)
    js += punch("#p1-stage", t_hein + 0.4, 1.05)
    js += f'  tl.to("#p1-n", {{ color: "{RED}", duration: 0.1 }}, {t_hein:.3f});\n'
    js += wobble("#p1-hein", t_hein + 0.15, 6, 0.6)
    js += f'  tl.to(["#p1-hein", "#p1-k", "#p1-n", "#p1-ex"], {{ opacity: 0, x: -60, duration: 0.12, ease: "power2.in" }}, {end - 0.12:.3f});\n'
    return scene(s, body, js)


# ------------------------------------------------------------------ p2 : le calcul, « Zéro. », « Aïe aïe aïe… parti ! »
def p2():
    s = "p2"
    t_items = [L(s, w("l05", i)) for i in (0, 1, 2)]
    t_tot, t_fois, t_365 = L(s, w("l05", 3)), L(s, w("l05", 9)), L(s, w("l05", 10))
    t_neuf, t_rec, t_zero = L(s, ST["l06"]), L(s, w("l06", 5)), L(s, w("l07", 0))
    t_aie = [L(s, w("l08", i)) for i in (0, 1, 2)]
    t_parti = L(s, w("l08", 5))
    rows = "".join(f'<div id="p2-r{i}" class="row"><span>{a}</span><span>{fr(v)} F</span></div>' for i, (a, v) in enumerate(JOUR))
    body = f"""
  <div id="p2-rec" class="receipt" data-layout-ignore style="left:130px;top:300px;width:560px;transform:rotate(-2deg)">
    <div class="hd">TA JOURNÉE</div><div class="sub">exemple · Lomé</div>
    <div class="rule"></div>
    {rows}
    <div class="rule"></div>
    <div id="p2-tot" class="tot"><span>PAR JOUR</span><span>{fr(PAR_JOUR)} F</span></div>
  </div>
  <div id="p2-x" class="t" style="top:780px;font-size:130px">×&nbsp;365</div>
  <div id="p2-xl" class="k" style="left:520px;top:840px;font-size:48px;color:{MUTED}">jours</div>
  <div id="p2-cash" class="abs" data-layout-ignore style="left:590px;top:660px;width:300px;height:200px">
    {bill("p2-c0", "10000", 20, -150, 120, 0)}{bill("p2-c1", "5000", 150, -160, 120, 0)}{bill("p2-c2", "1000", 0, 60, 280, 0)}
  </div>
  <div id="p2-n" class="t" style="top:320px;font-size:150px;color:{RED};letter-spacing:-.05em">{fr(PAR_JOUR)}&nbsp;F</div>
  <div id="p2-nl" class="k" style="top:480px;font-size:50px">partis en un an.</div>
  <div id="p2-r" class="k" style="top:600px;font-size:60px">Récupéré :</div>
  <div id="p2-z" class="t" style="left:160px;top:680px;font-size:210px;color:{RED};letter-spacing:-.06em">0&nbsp;F</div>
"""
    js = hide(["#p2-tot", "#p2-x", "#p2-xl", "#p2-cash", "#p2-n", "#p2-nl", "#p2-r", "#p2-z"] + [f"#p2-r{i}" for i in range(len(JOUR))])
    js += '  gsap.set("#p2-rec", { clipPath: "inset(0% 0% 100% 0%)" });\n'
    js += '  tl.to("#p2-rec", { clipPath: "inset(0% 0% 0% 0%)", duration: 0.3, ease: "steps(10)" }, 0.0);\n'
    for i, ti in enumerate(t_items):
        js += f'  tl.fromTo("#p2-r{i}", {{ opacity: 0, x: -16 }}, {{ opacity: 1, x: 0, duration: 0.14, ease: "power2.out" }}, {max(0.1, ti - 0.04):.3f});\n'
    js += f'  tl.fromTo("#p2-tot", {{ opacity: 0, scale: 1.3 }}, {{ opacity: 1, scale: 1, duration: 0.18, ease: "power3.out" }}, {t_tot - 0.04:.3f});\n'
    js += f'  tl.to("#p2-rec", {{ scale: 1.04, duration: 0.09, yoyo: true, repeat: 1 }}, {t_tot:.3f});\n'
    js += slam("#p2-x", t_fois + 0.05, 2.0, 0.12)
    js += rise_in("#p2-xl", t_365, 16, 0.3)
    # « Neuf cent mille ?! » : le ticket et le × 365 s'écrasent en haut à gauche, le total tombe
    js += f'  tl.to(["#p2-rec", "#p2-x", "#p2-xl"], {{ opacity: 0, scale: 0.6, x: -200, y: -260, duration: 0.18, ease: "power3.in" }}, {t_neuf - 0.12:.3f});\n'
    js += slam("#p2-n", t_neuf + 0.04, 1.9, 0.12)
    js += counter_js("#p2-n", PAR_JOUR, PAR_AN, t_neuf - 0.08, 0.5, "power2.out", 500)
    js += shake("#p2-stage", t_neuf + 0.04, 16, 0.3)
    js += punch("#p2-stage", t_neuf + 0.04, 1.07)
    js += rise_in("#p2-nl", t_neuf + 0.4, 18, 0.3)
    js += f'  tl.set("#p2-cash", {{ opacity: 1 }}, {t_neuf + 0.1:.3f});\n'
    js += f'  tl.fromTo("#p2-cash", {{ y: -500, rotation: -20 }}, {{ y: 0, rotation: 0, duration: 0.4, ease: "bounce.out" }}, {t_neuf + 0.1:.3f});\n'
    js += rise_in("#p2-r", t_rec - 0.05, 20, 0.28)
    js += slam("#p2-z", t_zero + 0.02, 2.6, 0.13, -3)
    js += shake("#p2-stage", t_zero + 0.02, 22, 0.36)
    js += punch("#p2-stage", t_zero + 0.02, 1.1)
    for i, ta in enumerate(t_aie):   # chaque « aïe » fait vaciller le 0 F
        js += f'  tl.to("#p2-z", {{ rotation: {(-1) ** i * 7 - 3}, scale: {1.06 + 0.04 * i}, duration: 0.1, ease: "power2.out" }}, {ta:.3f});\n'
    js += f'  tl.to("#p2-z", {{ rotation: -3, scale: 1, duration: 0.2, ease: "power2.inOut" }}, {t_aie[2] + 0.2:.3f});\n'
    js += fly_up(["#p2-n", "#p2-nl", "#p2-cash", "#p2-r", "#p2-z"], t_parti - 0.28)
    return scene(s, body, js)


# ------------------------------------------------------------------ p3 : « Et si une partie te revenait ? » les billets reviennent
BACK = [("10000", 220, 430, 140, -14), ("5000", 380, 410, 140, 6), ("10000", 540, 430, 140, 18), ("1000", 210, 690, 320, -8),
        ("1000", 470, 670, 320, 9)]


def p3():
    s = "p3"
    end = L(s, DROP)
    bills = "".join(bill(f"p3-b{i}", k, x, y, wd) for i, (k, x, y, wd, r) in enumerate(BACK))
    body = f"""
  <div id="p3-glow" class="abs" data-layout-ignore style="left:{540 - 420}px;top:{620 - 420}px;width:840px;height:840px;border-radius:50%;
       background:radial-gradient(circle, rgba(0,210,106,.55) 0%, rgba(0,210,106,0) 70%)"></div>
  {bills}
"""
    js = '  gsap.set("#p3-glow", { scale: 0.2, opacity: 0 });\n'
    js += f'  tl.to("#p3-glow", {{ scale: 1, opacity: 1, duration: {end:.3f}, ease: "power2.in" }}, 0);\n'
    for i, (k, x, y, wd, r) in enumerate(BACK):   # rembobinage : les billets remontent du bas et se posent sur le drop
        dx = (-1) ** i * (160 + 60 * i)
        js += (f'  tl.fromTo("#p3-b{i}", {{ x: {dx}, y: {900 + 120 * i}, rotation: {r + (-1) ** i * 160}, opacity: 1 }}, '
               f'{{ x: 0, y: 0, rotation: {r}, duration: {end - 0.04 - 0.05 * i:.3f}, ease: "power3.inOut" }}, {0.05 * i:.3f});\n')
    return scene(s, body, js)


# ------------------------------------------------------------------ p4 : DROP « Avec Bakko ! », comme d'habitude, une partie te revient
def p4():
    s = "p4"
    t_paies, t_comme, t_esp = L(s, w("l11", 3)), L(s, w("l11", 4)), L(s, w("l11", 8))
    t_et, t_rev = L(s, w("l11", 9)), L(s, w("l11", 13))
    bills = "".join(bill(f"p4-b{i}", k, x, y, wd) for i, (k, x, y, wd, r) in enumerate(BACK))
    body = f"""
  <div id="p4-burst" class="abs" data-layout-ignore style="left:0;top:0;width:{W}px;height:{H}px">{bills}</div>
  {logo_tile("p4-logo", 130, 300, 150)}
  <div id="p4-wm" class="t" style="left:304px;top:318px;font-size:124px">bakko</div>
  <div id="p4-chips" class="abs" style="left:130px;top:490px;display:flex;gap:14px">
    <div id="p4-k1" class="chip" style="position:relative">Espèces</div>
    <div id="p4-k2" class="chip" style="position:relative">Mixx by Yas</div>
    <div id="p4-k3" class="chip" style="position:relative">Flooz</div>
  </div>
  <div id="p4-lb" class="k" style="top:578px;font-size:34px;color:{DEEP};font-weight:700">chez les commerçants partenaires Bakko</div>
  <div id="p4-notif" class="card" style="left:120px;top:650px;width:660px;height:220px;border-radius:44px">
    <div style="position:absolute;left:34px;top:30px;display:flex;align-items:center;gap:16px;font-size:30px;font-weight:700;color:{MUTED}">
      <img src="assets/img/logo.svg" alt="" style="width:54px;height:54px">bakko · maintenant</div>
    <div style="position:absolute;left:34px;top:106px;font-size:50px;font-weight:900;letter-spacing:-.03em">Cashback reçu</div>
    <div id="p4-amt" style="position:absolute;right:34px;top:92px;font-size:76px;font-weight:900;letter-spacing:-.04em;background:{GREEN};border-radius:20px;padding:0 18px">+75 F</div>
    <div style="position:absolute;left:34px;top:170px;font-size:28px;font-weight:600;color:{MUTED}">montant d'exemple</div>
  </div>
  {coin("p4-p0", 560, 470, 110)}{coin("p4-p1", 650, 420, 96)}
"""
    js = hide(["#p4-k1", "#p4-k2", "#p4-k3", "#p4-lb", "#p4-notif", "#p4-amt", "#p4-p0", "#p4-p1"])
    for i, (k, x, y, wd, r) in enumerate(BACK):   # les billets explosent vers l'extérieur sur le drop
        ang = math.radians(-90 + (i - 2) * 50)
        js += (f'  tl.fromTo("#p4-b{i}", {{ x: 0, y: 0, rotation: {r}, opacity: 1 }}, {{ x: {round(1100 * math.cos(ang))}, '
               f'y: {round(1100 * math.sin(ang)) + 300}, rotation: {r + (-1) ** i * 220}, duration: 0.7, ease: "power2.out" }}, 0);\n')
    js += slam("#p4-logo", 0.12, 2.0, 0.12)
    js += f'  tl.fromTo("#p4-wm", {{ opacity: 0, x: -40 }}, {{ opacity: 1, x: 0, duration: 0.22, ease: "power3.out" }}, 0.12);\n'
    js += shake("#p4-stage", 0.0, 20, 0.34)
    js += punch("#p4-stage", 0.0, 1.08)
    for i in range(3):
        js += pop_in(f"#p4-k{i + 1}", t_paies + i * 0.1, 0.3, 0.5)
    js += f'  tl.to("#p4-k1", {{ scale: 1.18, duration: 0.1, yoyo: true, repeat: 1, ease: "power1.out" }}, {t_esp:.3f});\n'
    js += rise_in("#p4-lb", t_comme + 0.3, 14, 0.3)
    js += f'  tl.fromTo("#p4-notif", {{ opacity: 0, y: -50 }}, {{ opacity: 1, y: 0, duration: 0.32, ease: "expo.out" }}, {t_et - 0.1:.3f});\n'
    for i in range(2):   # deux pièces tombent dans la notification
        ti = t_et + 0.12 + i * 0.12
        js += f'  tl.set("#p4-p{i}", {{ opacity: 1 }}, {ti:.3f});\n'
        js += (f'  tl.fromTo("#p4-p{i}", {{ y: -700, rotation: 0 }}, {{ keyframes: [{{ y: {280 - i * 20}, rotation: {300 + i * 60}, duration: 0.4, ease: "power2.in" }}, '
               f'{{ opacity: 0, scale: 0.6, duration: 0.08 }}] }}, {ti:.3f});\n')
    js += pop_in("#p4-amt", t_rev - 0.1, 0.35, 0.3)
    js += f'  tl.to("#p4-notif", {{ scale: 1.05, duration: {BEAT / 2:.3f}, yoyo: true, repeat: 3, ease: "sine.inOut" }}, {t_rev:.3f});\n'
    return scene(s, body, js)


# ------------------------------------------------------------------ p5 : « Faut déposer de l'argent ? » « Jamais ! » gratuit, bakko.win
def p5():
    s = "p5"
    t_dep, t_jam = L(s, w("l12", 1)), L(s, w("l13", 0))
    t_grat, t_bk, t_win = L(s, w("l13", 3)), L(s, w("l13", 4)), L(s, w("l13", 6))
    body = f"""
  <div id="p5-d" class="t" style="left:145px;top:330px;font-size:150px">Dépôt&nbsp;?</div>
  <div id="p5-strike" class="abs" style="left:135px;top:395px;width:560px;height:18px;border-radius:9px;background:{RED};transform-origin:0% 50%"></div>
  <div id="p5-j" class="abs" data-layout-allow-overlap style="left:330px;top:440px;padding:6px 30px 14px;border:10px solid {RED};border-radius:24px;
       color:{RED};background:#fff;font-size:110px;font-weight:900;letter-spacing:-.03em;line-height:1;white-space:nowrap;transform:rotate(-9deg)">JAMAIS</div>
  <div id="p5-g" class="chip" style="left:130px;top:610px;font-size:56px;padding:10px 30px 16px">C'est gratuit</div>
  <div id="p5-url" class="abs" style="left:130px;top:720px;padding:14px 38px 22px;background:{INK};color:#fff;border-radius:34px;
       font-size:124px;font-weight:900;letter-spacing:-.045em;line-height:1;white-space:nowrap"><span>bakko</span><span id="p5-u2" style="color:{GREEN}">.win</span></div>
"""
    js = hide(["#p5-d", "#p5-j", "#p5-g", "#p5-url", "#p5-u2"])
    js += '  gsap.set("#p5-strike", { scaleX: 0 });\n'
    js += pop_in("#p5-d", t_dep - 0.08, 0.3, 0.5)
    js += wobble("#p5-d", t_dep + 0.2, 6, 0.55)
    js += slam("#p5-j", t_jam + 0.03, 2.4, 0.13, -9)
    js += f'  tl.to("#p5-strike", {{ scaleX: 1, duration: 0.16, ease: "power3.out" }}, {t_jam + 0.06:.3f});\n'
    js += f'  tl.to("#p5-d", {{ opacity: 0.45, duration: 0.15 }}, {t_jam + 0.06:.3f});\n'
    js += shake("#p5-stage", t_jam + 0.03, 20, 0.32)
    js += punch("#p5-stage", t_jam + 0.03, 1.08)
    js += pop_in("#p5-g", t_grat - 0.06, 0.3, 0.5)
    js += pop_in("#p5-url", t_bk - 0.06, 0.32, 0.7, "back.out(2)")
    js += f'  tl.set("#p5-u2", {{ opacity: 1 }}, {t_win - 0.06:.3f});\n'
    js += f'  tl.to("#p5-url", {{ scale: 1.06, duration: {BEAT / 2:.3f}, yoyo: true, repeat: 1, ease: "sine.inOut" }}, {t_win + 0.1:.3f});\n'
    return scene(s, body, js)


# ------------------------------------------------------------------ p6 : « Je m'inscris direct ! » la question, « Akpé ! »
def p6():
    s = "p6"
    t_ins, t_dir, t_toi = L(s, w("l14", 1)), L(s, w("l14", 2)), L(s, w("l14", 3))
    t_comb, t_dis, t_com = L(s, w("l14", 7)), L(s, w("l14", 10)), L(s, w("l14", 12))
    t_akpe = L(s, ST["l15"])
    body = f"""
  <div id="p6-card" class="card" style="left:130px;top:310px;width:620px;height:200px">
    <div style="position:absolute;left:40px;top:34px;font-size:60px;font-weight:900;letter-spacing:-.03em">Inscription gratuite</div>
    <div id="p6-pl" style="position:absolute;left:40px;top:120px;font-size:40px;font-weight:800;color:{DEEP}">500 places seulement</div>
  </div>
  <div id="p6-q" class="t" style="top:310px;font-size:96px;line-height:1.02">Et toi, tu dépenses<br><span style="background:#fff;border-radius:.12em;padding:0 .1em">combien</span> par jour&nbsp;?</div>
  <div id="p6-cm" class="abs" style="left:130px;top:560px;width:620px;height:110px;background:#fff;border-radius:55px;box-shadow:0 14px 28px rgba(15,23,42,.16)">
    <div style="position:absolute;left:44px;top:26px;font-size:46px;font-weight:800;letter-spacing:-.02em">Dis-le en commentaire&nbsp;↓</div>
  </div>
  <div id="p6-ak" class="sticker" style="left:130px;top:300px;font-size:200px;background:{INK};color:#fff;transform:rotate(-4deg)">Akpé&nbsp;!</div>
  <div id="p6-ak-s" class="k" style="top:560px;font-size:40px;color:{DEEP}">« merci », en éwé</div>
  <div id="p6-url" class="abs" style="left:130px;top:640px;padding:12px 34px 20px;background:#fff;color:{INK};border-radius:30px;
       font-size:100px;font-weight:900;letter-spacing:-.045em;line-height:1;white-space:nowrap">bakko.win</div>
"""
    js = hide(["#p6-card", "#p6-pl", "#p6-q", "#p6-cm", "#p6-ak", "#p6-ak-s", "#p6-url"])
    js += f'  tl.fromTo("#p6-card", {{ opacity: 0, y: 60, rotation: 3 }}, {{ opacity: 1, y: 0, rotation: 0, duration: 0.3, ease: "back.out(2)" }}, {t_ins - 0.08:.3f});\n'
    js += pop_in("#p6-pl", t_ins + 0.1, 0.3, 0.5)
    js += out("#p6-card", t_toi - 0.18)
    js += f'  tl.fromTo("#p6-q", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.25, ease: "expo.out" }}, {t_toi - 0.04:.3f});\n'
    js += f'  tl.to("#p6-q", {{ scale: 1.04, transformOrigin: "0% 50%", duration: 0.1, yoyo: true, repeat: 1 }}, {t_comb:.3f});\n'
    js += pop_in("#p6-cm", t_dis - 0.05, 0.32, 0.6)
    js += f'  tl.to("#p6-q", {{ opacity: 0, y: -80, duration: 0.14, ease: "power2.in" }}, {t_akpe - 0.14:.3f});\n'
    js += f'  tl.to("#p6-cm", {{ y: 250, duration: 0.3, ease: "power3.inOut" }}, {t_akpe - 0.1:.3f});\n'
    js += slam("#p6-ak", t_akpe + 0.03, 2.2, 0.13, -4)
    js += shake("#p6-stage", t_akpe + 0.03, 14, 0.28)
    js += punch("#p6-stage", t_akpe + 0.03, 1.07)
    js += rise_in("#p6-ak-s", t_akpe + 0.15, 16, 0.3)
    js += pop_in("#p6-url", t_akpe + 0.25, 0.32, 0.7, "back.out(2)")
    js += f'  tl.to("#p6-ak", {{ rotation: -1, scale: 1.04, duration: {BEAT:.3f}, yoyo: true, repeat: 3, ease: "sine.inOut" }}, {t_akpe + 0.3:.3f});\n'
    return scene(s, body, js)


# ------------------------------------------------------------------ dlg : bulles de dialogue, chaque mot apparaît quand il est dit
# (texte affiché, index du mot prononcé qui le déclenche, mis en avant ?) ; une page = une bulle
DISPLAY = {
    "l01": [[("Woézon,", 0, 1), ("mon", 1), ("frère&nbsp;!", 2)],
            [("Tu", 3), ("sais", 4), ("combien", 5), ("t'as", 6), ("dépensé", 7), ("cette", 8), ("année&nbsp;?", 9)]],
    "l02": [[("Euh…", 0), ("pas", 1), ("beaucoup&nbsp;?", 2)]],
    "l03": [[("Presque", 0), ("un&nbsp;million&nbsp;!", 1, 1)]],
    "l04": [[("Hein&nbsp;?!", 0, 1), ("Un", 1), ("million&nbsp;?!", 2)]],
    "l05": [[("Zém,", 0), ("shawarma,", 1), ("crédit…", 2)],
            [("2&nbsp;500&nbsp;F", 3, 1), ("par", 7), ("jour,", 8), ("×", 9), ("365&nbsp;!", 10, 1)]],
    "l06": [[("900&nbsp;000&nbsp;?!", 0, 1)], [("Et", 3), ("j'ai", 4), ("récupéré", 5), ("combien&nbsp;?", 6)]],
    "l07": [[("Zéro.", 0, 1)]],
    "l08": [[("Aïe", 0), ("aïe", 1), ("aïe…", 2), ("tout", 3), ("ça,", 4), ("parti&nbsp;!", 5, 1)]],
    "l09": [[("Et", 0), ("si", 1), ("une", 2), ("partie", 3), ("te", 4), ("revenait&nbsp;?", 5, 1)]],
    "l10": [[("Comment", 0), ("ça&nbsp;?", 1)]],
    "l11": [[("Avec", 0), ("Bakko&nbsp;!", 1, 1)],
            [("Tu", 2), ("paies", 3), ("comme", 4), ("d'habitude,", 5), ("même", 6), ("en", 7), ("espèces…", 8, 1)],
            [("et", 9), ("une", 10), ("partie", 11), ("te", 12), ("revient&nbsp;!", 13, 1)]],
    "l12": [[("Faut", 0), ("déposer", 1, 1), ("de", 2), ("l'argent&nbsp;?", 3)]],
    "l13": [[("Jamais&nbsp;!", 0, 1)], [("Et", 1), ("c'est", 2), ("gratuit&nbsp;:", 3, 1), ("bakko.win&nbsp;!", 4, 1)]],
    "l14": [[("Je", 0), ("m'inscris", 1), ("direct&nbsp;!", 2, 1)],
            [("Et", 3), ("toi,", 4), ("tu", 5), ("dépenses", 6), ("combien", 7, 1), ("par", 8), ("jour&nbsp;?", 9)],
            [("Dis-le", 10), ("en", 11), ("commentaire&nbsp;!", 12, 1)]],
    "l15": [[("Akpé&nbsp;!", 0, 1)]],
}


def dlg():
    s = "dlg"
    css = f"""
  .bub {{ position:absolute; bottom:690px; max-width:620px; background:#fff; border-radius:40px; padding:20px 34px 28px;
          box-shadow:0 18px 36px rgba(15,23,42,.24); }}
  .bub.ama {{ left:120px; border-bottom-left-radius:10px; }}
  .bub.kos {{ right:300px; border-bottom-right-radius:10px; background:#FEF3C7; }}
  .who {{ display:flex; align-items:center; gap:12px; font-size:34px; font-weight:800; margin-bottom:6px; white-space:nowrap; }}
  .av {{ width:56px; height:56px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:31px; font-weight:900; color:{INK}; }}
  .ama .av {{ background:{GREEN}; }} .kos .av {{ background:{YEL}; }}
  .ama .nm {{ color:{DEEP}; }} .kos .nm {{ color:{YEL_INK}; }}
  .txt {{ font-size:56px; font-weight:800; line-height:1.14; letter-spacing:-.02em; color:{INK}; }}
  .txt span {{ display:inline-block; margin-right:.24em; }}
  .ama .em {{ background:{GREEN}; border-radius:.14em; padding:0 .1em; }}
  .kos .em {{ background:{YEL}; border-radius:.14em; padding:0 .1em; }}
"""
    pages = []   # (id, lid, k, t_show)
    body = ""
    for lid, pgs in DISPLAY.items():
        spk = SPEAKER[lid]
        cls = SPK[spk]["cls"]
        for k, toks in enumerate(pgs):
            pid = f"d-{lid}-{k}"
            spans = "".join(f'<span id="{pid}-w{j}"{" class=\"em\"" if len(tk) > 2 and tk[2] else ""}>{tk[0]}</span>'
                            for j, tk in enumerate(toks))
            body += (f'  <div id="{pid}" class="bub {cls}"><div class="who"><span class="av">{spk[0]}</span>'
                     f'<span class="nm">{spk}</span></div><div class="txt">{spans}</div></div>\n')
            t_first = w(lid, toks[0][1]) if k else ST[lid]
            pages.append((pid, lid, k, toks, round(t_first - 0.06, 3)))
    js = hide(["#" + p[0] for p in pages])
    for i, (pid, lid, k, toks, t_show) in enumerate(pages):
        if k == 0:   # nouvelle réplique : la bulle saute
            js += (f'  tl.fromTo("#{pid}", {{ opacity: 0, scale: 0.86, y: 30 }}, {{ opacity: 1, scale: 1, y: 0, duration: 0.18, '
                   f'ease: "back.out(2.2)", transformOrigin: "{"0%" if SPK[SPEAKER[lid]]["cls"] == "ama" else "100%"} 100%" }}, {max(0.0, t_show):.3f});\n')
        else:        # suite de la même réplique : on change juste le texte
            js += f'  tl.set("#{pid}", {{ opacity: 1 }}, {t_show:.3f});\n'
        if i + 1 < len(pages):
            js += f'  tl.set("#{pid}", {{ opacity: 0 }}, {pages[i + 1][4]:.3f});\n'
        for j, tk in enumerate(toks):
            tw = max(t_show + 0.02, w(lid, tk[1]) - 0.03)
            js += (f'  tl.fromTo("#{pid}-w{j}", {{ opacity: 0, y: 16, scale: 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.14, '
                   f'ease: "back.out(2.4)" }}, {tw:.3f});\n')
    return scene(s, body, js, css=css, zoom=False)


# ------------------------------------------------------------------ index.html : couches, voix, musique, bruitages
def index():
    layers = [("bg", 0.0, TOTAL, 0)] + [(s, a, b, i + 1) for i, (s, a, b) in enumerate(SCENES)] + [("dlg", 0.0, TOTAL, 20)]
    hosts = ""
    for s, a, b, z in layers:
        kind = "captions" if s == "dlg" else "graphics"
        track = 0 if s == "bg" else (2 if s == "dlg" else 1)
        hosts += (f'      <div id="{s}" class="clip" data-composition-id="{s}" data-composition-src="compositions/{s}.html" '
                  f'data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="{track}" data-track-kind="{kind}" '
                  f'data-width="{W}" data-height="{H}" style="z-index:{z}"></div>\n')
    voices = "".join(f'      <audio id="vo{v[1:]}" class="clip" src="assets/voice/{v}.wav" data-start="{ST[v]:.3f}" '
                     f'data-duration="{DUR[v]:.3f}" data-track-index="{4 if SPEAKER[v] == "Ama" else 5}" data-volume="1"></audio>\n'
                     for v in ST)
    fx = []

    def sfx(name, f, t, vol, dur, mstart=None):
        ms = f' data-media-start="{mstart}"' if mstart is not None else ""
        fx.append(f'      <audio id="fx-{name}" class="clip" src="assets/audio/{f}" data-start="{max(0.0, t):.3f}" data-duration="{dur:.3f}"{ms} '
                  f'data-track-index="{7 + len(fx) % 8}" data-volume="{vol}"></audio>\n')

    sfx("woe", "sfx_005.mp3", w("l01", 0) + 0.02, 0.5, 1.4)
    sfx("cash1", "sfx_003.mp3", w("l03", 2) + 0.2, 0.5, 1.2)
    sfx("hein", "boing.mp3", w("l04", 0) + 0.02, 0.45, 1.0)
    for i in range(3):
        sfx(f"it{i}", "sfx_004.mp3", w("l05", i), 0.3, 0.55)
    sfx("tot", "sfx_003.mp3", w("l05", 3), 0.4, 1.2)
    sfx("x365", "sfx_006.mp3", w("l05", 9) - 0.02, 0.55, 0.95)
    sfx("an", "sfx_005.mp3", ST["l06"] + 0.04, 0.6, 1.5)
    sfx("scratch", "scratch.mp3", CUT - 0.06, 0.55, 0.5)
    sfx("zero", "sfx_005.mp3", w("l07", 0) + 0.02, 0.9, 1.8)
    sfx("parti", "sfx_007.mp3", w("l08", 5) - 0.28, 0.65, 0.28)
    sfx("riser", "riser.mp3", ST["l09"], 0.4, DROP - ST["l09"], round(4.97 - (DROP - ST["l09"]), 3))
    sfx("drop", "impact.mp3", DROP, 0.8, 3.05)
    sfx("chips", "sfx_004.mp3", w("l11", 3), 0.3, 0.55)
    sfx("coin", "sfx_003.mp3", w("l11", 13) - 0.1, 0.5, 1.2)
    sfx("depot", "boing.mp3", w("l12", 1) + 0.1, 0.35, 1.0)
    sfx("jamais", "sfx_006.mp3", w("l13", 0) + 0.01, 0.7, 0.95)
    sfx("url", "sfx_004.mp3", w("l13", 4) - 0.06, 0.45, 0.55)
    sfx("card", "sfx_004.mp3", w("l14", 1) - 0.08, 0.35, 0.55)
    sfx("cm", "sfx_004.mp3", w("l14", 10) - 0.05, 0.35, 0.55)
    sfx("akpe", "sfx_003.mp3", ST["l15"] + 0.03, 0.45, 1.2)
    # petit « pop » de message quand l'autre prend la parole (très bas)
    for lid in ST:
        if lid not in ("l01", "l07", "l11", "l13", "l15"):
            fx.append(f'      <audio id="fx-msg{lid[1:]}" class="clip" src="assets/audio/sfx_001.mp3" data-start="{ST[lid] - 0.05:.3f}" '
                      f'data-duration="0.26" data-track-index="16" data-volume="0.12"></audio>\n')

    fxchain = {"version": 1, "nodes": [
        {"type": "peaking", "id": "bas", "label": "Moins de bas-médiums sous la voix", "params": {"frequency": 300, "gain": -2.5, "q": 1}},
        {"type": "peaking", "id": "voix", "label": "Place pour la voix", "params": {"frequency": 2600, "gain": -4, "q": 0.8}},
        {"type": "limiter", "id": "lim", "label": "Pas de saturation", "params": {"limit": -2}}]}
    auto = {"version": 1, "lanes": [
        {"target": "volume", "points": [{"t": 0, "v": 0.5}, {"t": CUT, "v": 0.5}, {"t": CUT + 0.03, "v": 0},
                                        {"t": DROP - 0.01, "v": 0}, {"t": DROP, "v": 0.58}, {"t": VOICE_END, "v": 0.58},
                                        {"t": VOICE_END + 0.3, "v": 0.95}, {"t": TOTAL, "v": 0.95}]}]}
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
      <!-- Dialogue : Ama (Laomedeia, la voix de la vidéo 1) et Kossi (Puck), une seule prise Gemini à deux voix -->
{voices}
      <!-- Musique : l'amapiano de la vidéo 1 depuis son drop ; scratch et silence sur « Zéro », retour du drop sur « Bakko » ({DROP} s) -->
{music}
      <!-- Bruitages -->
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
    for fn in (bg, p1, p2, p3, p4, p5, p6, dlg):
        open(os.path.join(D, "compositions", fn.__name__ + ".html"), "w", encoding="utf-8").write(fn())
    open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(index())
    if "--sans-musique" not in sys.argv:
        build_music()
    for s, a, b in SCENES:
        print(f"{s} {a:6.2f} -> {b:6.2f}  ({b - a:.2f} s)")
    print("voix :", " ".join(f"{k}@{v:.2f}" for k, v in ST.items()), f"fin {VOICE_END:.2f}", f"coupure {CUT}", f"drop {DROP}", f"total {TOTAL}")
