"""Pub BAKKO v2 (16:9, 1920x1080) : écrit compositions/*.html et index.html.

Le minutage est calculé à partir des vraies durées de la voix off (assets/voice/lXX.wav)
et, si audio_meta.json existe, des temps de chaque mot. Relancer après chaque nouvelle voix :
    python generer_scenes.py
"""
import json
import math
import os
import re
import subprocess
import unicodedata

D = os.path.dirname(os.path.abspath(__file__))
os.makedirs(f"{D}/compositions", exist_ok=True)

INK, GREEN, GREEN_D, GOLD, GROUND, MUTED = "#0F172A", "#00D26A", "#00A957", "#FACC15", "#F8FAFC", "#64748B"

# Format (generer_reels.py les remplace pour le 9:16)
W, H = 1920, 1080
OUT = D
# téléphone 3D : pose de repos (unités 3D), sorties, caméra, gerbe de pièces
PH = {"x": 1.9, "y": 0.0, "below": -5.5, "exit_x": 6.5, "out_y": -6.0, "cam_z": 8.2, "cam_y": 0.25,
      "coin_vx": "-0.6 - rnd() * 3.4", "coin_vy": "1.6 + rnd() * 2.6"}

# ------------------------------------------------------------------ minutage
_meta = json.load(open(f"{D}/audio_meta.json", encoding="utf-8")) if os.path.exists(f"{D}/audio_meta.json") else {}
# une voix en une seule prise (voix_prise_unique.py) donne ses lignes et ses écarts ; sinon les 13 lignes séparées
ORDER = [v["id"] for v in _meta.get("voices", [])] or [f"l{i:02d}" for i in range(1, 14)]
GAPS = _meta.get("gaps") or {"l01": 0.35, "l02": 0.35, "l03": 0.35, "l04": 0.6, "l05": 0.9, "l06": 0.75, "l07": 0.3,
                             "l08": 0.55, "l09": 0.6, "l10": 0.3, "l11": 0.55, "l12": 0.55, "l13": 0.6}
LAST = ORDER[-1]
BONUS = "l13" if LAST == "l14" else "l12"   # ligne qui annonce le bonus de départ


def duration(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


DUR = {i: duration(f"{D}/assets/voice/{i}.wav") for i in ORDER}
START, t = {}, 0.0
for i in ORDER:
    t += GAPS[i]
    START[i] = round(t, 3)
    t += DUR[i]
END_VO = t

WORDS = {}
meta_path = f"{D}/audio_meta.json"
if os.path.exists(meta_path):
    meta = json.load(open(meta_path, encoding="utf-8"))
    for v in meta.get("voices", []):
        vid = v.get("id") or os.path.splitext(os.path.basename(v.get("path", "")))[0]
        if v.get("words"):
            WORDS[vid] = v["words"]


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def A(line, word, frac):
    """Temps global d'un mot : timings réels si connus, sinon fraction de la ligne."""
    for w in WORDS.get(line, []):
        if norm(w.get("text", "")).startswith(norm(word)):
            return round(START[line] + float(w["start"]), 3)
    return round(START[line] + frac * DUR[line], 3)


B = {
    "s1": 0.0,
    "s2": START["l04"] - 0.05,
    "s3": START["l06"] + 0.05,
    "s4": START["l08"] - 0.1,
    "s5": START["l09"] - 0.25,
    "s6": START["l11"] - 0.2,
    "s7": START["l12"] - 0.25,
    "s8": START[LAST] - 0.55,
}
TOTAL = round(START[LAST] + DUR[LAST] + 2.6, 2)
SCENES = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8"]
SPAN = {s: round((B[SCENES[k + 1]] if k + 1 < len(SCENES) else TOTAL) - B[s], 3) for k, s in enumerate(SCENES)}


def L(scene, t_global):
    return round(t_global - B[scene], 3)


# ------------------------------------------------------------------ styles communs
def base_css():
    return f"""
  #root {{ position:absolute; inset:0; overflow:hidden; font-family: Outfit, sans-serif; color:{INK}; background:{GROUND}; }}
  .abs {{ position:absolute; }}
  .full {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; }}
  .kicker {{ position:absolute; left:140px; font-size:44px; font-weight:600; color:{MUTED}; letter-spacing:-.01em; white-space:nowrap; }}
  .big {{ position:absolute; left:140px; font-size:168px; font-weight:900; letter-spacing:-.045em; line-height:.95; white-space:nowrap; }}
  .mid {{ position:absolute; left:140px; font-size:56px; font-weight:700; letter-spacing:-.02em; white-space:nowrap; }}
  .bill {{ position:absolute; width:420px; height:210px; filter: drop-shadow(0 22px 30px rgba(15,23,42,.28)); }}
  .tile {{ position:absolute; background:#fff; border-radius:64px; display:flex; align-items:center; justify-content:center;
           box-shadow:0 24px 50px rgba(15,23,42,.22); }}
  .receipt {{ position:absolute; width:470px; background:linear-gradient(180deg,#FFFFFF 0%,#F6F6F2 100%); color:#1F2937;
              font-family:'JetBrains Mono', monospace; padding:44px 40px 70px; filter: drop-shadow(0 24px 34px rgba(15,23,42,.22)); }}
  .receipt .hd {{ text-align:center; font-weight:800; font-size:40px; letter-spacing:.06em; }}
  .receipt .sub {{ text-align:center; font-size:28px; color:#6B7280; margin-top:6px; }}
  .receipt .rule {{ border-top:3px dashed #CBD5E1; margin:26px 0; }}
  .receipt .row {{ display:flex; justify-content:space-between; font-size:30px; line-height:1.5; }}
  .receipt .tot {{ display:flex; justify-content:space-between; font-size:40px; font-weight:800; }}
"""


def bill_svg(uid):
    return f"""<svg viewBox="0 0 420 210" width="420" height="210">
  <defs>
    <linearGradient id="{uid}g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E4F4E8"/><stop offset=".55" stop-color="#C9E9D2"/><stop offset="1" stop-color="#A9DDBA"/></linearGradient>
    <linearGradient id="{uid}h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F8E7A1"/><stop offset=".35" stop-color="#E9EEF5"/><stop offset=".65" stop-color="#C7F0D8"/><stop offset="1" stop-color="#F3D774"/></linearGradient>
    <pattern id="{uid}p" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M0 5 Q2.5 0 5 5 T10 5" fill="none" stroke="#0F5132" stroke-opacity=".10" stroke-width="1"/></pattern>
  </defs>
  <rect x="1" y="1" width="418" height="208" rx="14" fill="url(#{uid}g)"/>
  <rect x="1" y="1" width="418" height="208" rx="14" fill="url(#{uid}p)"/>
  <rect x="12" y="12" width="396" height="186" rx="9" fill="none" stroke="#0F5132" stroke-opacity=".45" stroke-width="2"/>
  <g fill="none" stroke="#0F5132" stroke-opacity=".22" stroke-width="1.2">
    <ellipse cx="318" cy="105" rx="70" ry="70"/><ellipse cx="318" cy="105" rx="58" ry="66"/><ellipse cx="318" cy="105" rx="46" ry="62"/>
    <ellipse cx="318" cy="105" rx="34" ry="58"/><ellipse cx="318" cy="105" rx="70" ry="44"/><ellipse cx="318" cy="105" rx="70" ry="28"/>
  </g>
  <rect x="236" y="12" width="22" height="186" fill="url(#{uid}h)" opacity=".9"/>
  <text x="32" y="92" font-family="Outfit" font-weight="900" font-size="78" fill="#0F5132" letter-spacing="-2">1000</text>
  <text x="34" y="128" font-family="Outfit" font-weight="800" font-size="22" fill="#0F5132" letter-spacing="5">MILLE FRANCS</text>
  <text x="34" y="176" font-family="Outfit" font-weight="700" font-size="24" fill="#0F5132" letter-spacing="7" opacity=".8">FCFA</text>
  <text x="318" y="124" text-anchor="middle" font-family="Outfit" font-weight="900" font-size="58" fill="#0F5132" opacity=".85">F</text>
  <text x="392" y="44" text-anchor="end" font-family="Outfit" font-weight="900" font-size="26" fill="#0F5132">1000</text>
</svg>"""


def bill(id_, left, top, extra="", src="assets/img/billets/billet-1000.png"):
    """Vrai billet de 1 000 F CFA (photo détourée, voir assets/img/billets/CREDITS.md)."""
    return (f'<div id="{id_}" class="bill" data-layout-ignore style="left:{left}px;top:{top}px;{extra}">'
            f'<img src="{src}" alt="Billet de 1 000 F CFA" style="width:100%;height:100%;object-fit:contain"></div>')


def cash(id_, left, top, w=460):
    """Éventail de vrais billets (10 000 et 5 000 F debout derrière, 1 000 F devant) pour « même en espèces ».
    (left, top) = coin du billet de 1 000 F ; les deux autres dépassent au-dessus, leur bas blanc caché derrière."""
    h, ph = round(w * 0.5), round(w * 0.85)
    return f"""<div id="{id_}" class="abs" data-layout-ignore style="left:{left}px;top:{top}px;width:{w}px;height:{h}px;filter:drop-shadow(0 22px 30px rgba(15,23,42,.3))">
      <img src="assets/img/billets/billet-10000.png" alt="" style="position:absolute;left:{round(w * 0.06)}px;top:{-round(w * 0.55)}px;height:{ph}px;transform:rotate(-12deg)">
      <img src="assets/img/billets/billet-5000.png" alt="" style="position:absolute;left:{round(w * 0.47)}px;top:{-round(w * 0.58)}px;height:{ph}px;transform:rotate(9deg)">
      <img src="assets/img/billets/billet-1000.png" alt="Billets en francs CFA" style="position:absolute;left:0;top:0;width:{w}px;transform:rotate(-3deg)">
    </div>"""


def zigzag(teeth=16, depth=18):
    pts = ["0% 0%", "100% 0%"]
    step = 100 / teeth
    for k in range(teeth, -1, -1):
        pts.append(f"{k * step:.2f}% calc(100% - {0 if k % 2 == 0 else depth}px)")
    return "polygon(" + ",".join(pts) + ")"


def receipt(id_, left, top, title, sub, item, price, pay):
    return f"""<div id="{id_}" class="abs" data-layout-ignore style="left:{left}px;top:{top}px">
    <div id="{id_}-p" class="receipt" style="position:relative;clip-path:{zigzag()}">
      <div class="hd">{title}</div><div class="sub">{sub}</div>
      <div class="rule"></div>
      <div class="row"><span>{item}</span><span>{price}</span></div>
      <div class="rule"></div>
      <div class="tot"><span>TOTAL</span><span>{price} F</span></div>
      <div class="sub" style="text-align:left;margin-top:14px">{pay}</div>
    </div></div>"""


def scene(sid, body, js, css=""):
    return f"""<template>
<style>{base_css()}{css}</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
{body}
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
{js}
  window.__timelines["{sid}"] = tl;
</script>
</template>
"""


def swap_in(sel, t, dur=0.22):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, x: -30, filter: "blur(10px)" }}, '
            f'{{ opacity: 1, x: 0, filter: "blur(0px)", duration: {dur}, ease: "power3.out" }}, {t:.3f});\n')


def swap_out(sel, t, dur=0.15):
    return f'  tl.to("{sel}", {{ opacity: 0, filter: "blur(10px)", duration: {dur}, ease: "power2.in" }}, {t:.3f});\n'


def rise_in(sel, t, dist=30, dur=0.4):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, y: {dist}, filter: "blur(8px)" }}, '
            f'{{ opacity: 1, y: 0, filter: "blur(0px)", duration: {dur}, ease: "expo.out" }}, {t:.3f});\n')


def hide(sels):
    # état de départ posé hors timeline : visible dès l'image 0 de la scène
    return f'  gsap.set({json.dumps(sels)}, {{ opacity: 0 }});\n'


# ------------------------------------------------------------------ S1 : l'argent part (tickets de caisse)
def s1():
    s = "s1"
    t_dep = L(s, A("l01", "depenses", 0.68))
    t_p = [L(s, A("l02", "shawarma", 0.0)), L(s, A("l02", "barbier", 0.32)), L(s, A("l02", "baskets", 0.78))]
    t_l03 = L(s, START["l03"])
    t_part = L(s, A("l03", "part", 0.72))
    t_arg = L(s, A("l03", "argent", 0.3))
    items = ["Shawarma.", "Barbier.", "Baskets."]
    rec = [("SHAWARMA", "Lomé · comptoir", "1 x Shawarma", "1 500", "Payé en espèces", -3, 1150, 130),
           ("BARBIER", "Lomé · salon", "1 x Coupe homme", "1 000", "Payé par Flooz", 4, 1290, 190),
           ("BOUTIQUE", "Lomé · chaussures", "1 x Baskets", "15 000", "Payé par Mixx", -2, 1210, 250)]
    body = f"""
  <div id="s1-kicker" class="kicker" style="top:230px">Chaque jour</div>
  <div id="s1-w0" class="big" style="top:300px">Lomé.</div>
  {''.join(f'<div id="s1-w{i + 1}" class="big" style="top:{290 + i * 128}px;font-size:124px">{w}</div>' for i, w in enumerate(items))}
  <div id="s1-spent" class="mid" style="top:720px;color:{MUTED};font-weight:600;font-size:44px">Dépensé aujourd'hui</div>
  <div id="s1-n3" class="big" style="top:780px;font-size:110px">− 17 500 F</div>
  {''.join(receipt(f"s1-r{i}", x, y, a, b, c, d, e) for i, (a, b, c, d, e, r, x, y) in enumerate(rec))}
  {bill("s1-hero", 1180, 420)}
  <div id="s1-gone" class="big" style="top:400px">Parti.</div>
"""
    js = hide(["#s1-w1", "#s1-w2", "#s1-w3", "#s1-n3", "#s1-spent", "#s1-gone"])
    js += '  tl.set(["#s1-r0-p", "#s1-r1-p", "#s1-r2-p"], { clipPath: "inset(0% 0% 100% 0%)" }, 0);\n'
    # vignette : « Chaque jour / Lomé. » + un vrai billet, présents dès l'image 0
    js += f'  tl.fromTo("#s1-hero", {{ rotation: -9, scale: 1.5, y: 14 }}, {{ rotation: -3, scale: 1.42, y: -10, duration: {t_dep:.3f}, ease: "sine.inOut" }}, 0);\n'
    js += f'  tl.fromTo("#s1-w0", {{ x: 0, scale: 1.02, transformOrigin: "0% 50%" }}, {{ x: -10, scale: 1, duration: {t_p[0]:.3f}, ease: "sine.inOut" }}, 0);\n'
    js += f'  tl.fromTo("#s1-kicker", {{ x: 0 }}, {{ x: -8, duration: {t_p[0]:.3f}, ease: "sine.inOut" }}, 0);\n'
    js += f'  tl.to("#s1-hero", {{ x: 900, y: 120, rotation: 18, scale: 0.7, filter: "blur(8px)", duration: 0.5, ease: "power3.in" }}, {t_dep:.3f});\n'
    js += swap_out("#s1-w0", t_p[0] - 0.08, 0.12)
    for i, tp in enumerate(t_p):
        r = rec[i][5]
        js += (f'  tl.fromTo("#s1-r{i}", {{ y: -260, rotation: 0 }}, {{ y: 0, rotation: {r}, duration: 0.6, ease: "power3.out" }}, {tp - 0.05:.3f});\n'
               f'  tl.fromTo("#s1-r{i}-p", {{ clipPath: "inset(0% 0% 100% 0%)" }}, {{ clipPath: "inset(0% 0% 0% 0%)", duration: 0.5, ease: "power2.out" }}, {tp - 0.05:.3f});\n')
        js += swap_in(f"#s1-w{i + 1}", tp + 0.02)
    js += rise_in("#s1-spent", t_p[2] + 0.15, 20, 0.3)
    js += f'  tl.fromTo("#s1-n3", {{ opacity: 0, y: -24 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }}, {t_p[2] + 0.25:.3f});\n'
    for i in range(3):
        js += (f'  tl.to("#s1-r{i}", {{ y: 1000, rotation: {12 - i * 9}, filter: "blur(6px)", duration: 0.45, '
               f'ease: "power3.in" }}, {t_l03 + i * 0.05:.3f});\n')
    for sel in ["#s1-w1", "#s1-w2", "#s1-w3", "#s1-kicker", "#s1-spent", "#s1-n3"]:
        js += swap_out(sel, t_arg, 0.2)
    js += (f'  tl.fromTo("#s1-hero", {{ x: -380, y: 0, rotation: -14, scale: 0.9, filter: "blur(10px)" }}, '
           f'{{ x: -380, y: 0, rotation: -6, scale: 1.35, filter: "blur(0px)", duration: 0.45, ease: "back.out(1.6)", immediateRender: false }}, {t_arg + 0.08:.3f});\n')
    js += (f'  tl.to("#s1-hero", {{ x: 700, y: -760, scale: 0.35, rotation: 38, filter: "blur(10px)", '
           f'duration: 0.5, ease: "power2.in" }}, {t_part - 0.1:.3f});\n')
    js += swap_in("#s1-gone", t_part - 0.05, 0.25)
    return scene(s, body, js)


# ------------------------------------------------------------------ logo
def lockup(prefix, top):
    return f"""<div id="{prefix}-logo" class="tile" style="left:830px;top:{top}px;width:260px;height:260px"><img src="assets/img/logo.svg" style="width:220px;height:220px" alt="Bakko"></div>
  <div id="{prefix}-word" class="abs" style="left:880px;top:{top - 40}px;font-size:280px;font-weight:900;letter-spacing:-.05em;color:{INK};line-height:1">bakko</div>"""


def lockup_js(prefix, t):
    return (f'  tl.fromTo("#{prefix}-logo", {{ scale: 0, rotation: -20 }}, {{ scale: 1, rotation: 0, duration: 0.5, ease: "back.out(1.7)" }}, {t:.3f});\n'
            f'  tl.to("#{prefix}-logo", {{ x: -380, duration: 0.45, ease: "power3.inOut" }}, {t + 0.35:.3f});\n'
            f'  tl.fromTo("#{prefix}-word", {{ clipPath: "inset(0% 100% 0% 0%)", x: -200 }}, {{ clipPath: "inset(0% 0% 0% 0%)", x: -140, duration: 0.5, ease: "power3.out" }}, {t + 0.45:.3f});\n')


# ------------------------------------------------------------------ S2 : et s'il revenait ? → Bakko
def s2():
    s = "s2"
    t_q = L(s, START["l04"])
    t_b = L(s, START["l05"])
    body = f"""
  <div id="s2-gone" class="big" style="top:400px">Parti.</div>
  <div id="s2-q" class="big" style="top:200px">Et si…</div>
  {bill("s2-bill", 750, 435)}
  <div id="s2-flood" class="full" style="background:{GREEN}"></div>
  {lockup("s2", 410)}
"""
    js = hide(["#s2-q"]) + swap_out("#s2-gone", max(0.3, t_q + 0.25), 0.2)
    js += (f'  tl.fromTo("#s2-bill", {{ x: 1250, y: -720, scale: 0.35, rotation: 38, filter: "blur(10px)" }}, '
           f'{{ x: 0, y: 0, scale: 1.4, rotation: -6, filter: "blur(0px)", duration: 0.8, ease: "power3.out" }}, {max(0.1, t_q - 0.05):.3f});\n')
    js += swap_in("#s2-q", t_q + 0.2, 0.25)
    js += swap_out("#s2-q", t_b - 0.15, 0.15)
    js += f'  tl.to("#s2-bill", {{ scale: 0, rotation: -120, duration: 0.25, ease: "power2.in" }}, {t_b - 0.2:.3f});\n'
    js += f'  tl.fromTo("#s2-flood", {{ clipPath: "circle(0% at 50% 50%)" }}, {{ clipPath: "circle(75% at 50% 50%)", duration: 0.55, ease: "power2.inOut" }}, {t_b - 0.1:.3f});\n'
    js += lockup_js("s2", t_b - 0.1)
    return scene(s, body, js)


# ------------------------------------------------------------------ S3 : payer, scanner, valider (téléphone 3D au-dessus)
def s3():
    s = "s3"
    t_es, t_mx, t_fl = (L(s, A("l06", "especes", 0.5)), L(s, A("l06", "mix", 0.72)), L(s, A("l06", "flooz", 0.88)))
    t_sc = L(s, START["l07"])
    t_va = L(s, A("l07", "vendeur", 0.53))
    body = f"""
  <div class="full" style="background:{GREEN}"></div>
  <div id="s3-sheet" class="full" style="background:{GROUND}">
    <div id="s3-v1" class="big" style="top:230px">Paie.</div>
    <div id="s3-s1" class="kicker" style="top:420px">comme d'habitude</div>
    <div id="s3-m0" class="mid" style="top:540px">Espèces</div>
    <div id="s3-m1" class="mid" style="top:630px">Mixx by Yas</div>
    <div id="s3-m2" class="mid" style="top:720px">Flooz</div>
    <div id="s3-v2" class="big" style="top:330px">Scanne.</div>
    <div id="s3-s2" class="kicker" style="top:520px">le QR posé à la caisse</div>
    <div id="s3-v3" class="big" style="top:330px">Validé.</div>
    <div id="s3-s3" class="kicker" style="top:520px">en 2 secondes</div>
  </div>
"""
    js = hide(["#s3-v2", "#s3-s2", "#s3-v3", "#s3-s3"])
    js += '  tl.fromTo("#s3-sheet", { yPercent: 100 }, { yPercent: 0, duration: 0.45, ease: "power3.inOut" }, 0);\n'
    js += swap_in("#s3-v1", 0.35) + rise_in("#s3-s1", 0.5, 20, 0.35)
    for i, tm in enumerate([t_es, t_mx, t_fl]):
        js += rise_in(f"#s3-m{i}", tm, 24, 0.35)
    for sel in ["#s3-v1", "#s3-s1", "#s3-m0", "#s3-m1", "#s3-m2"]:
        js += swap_out(sel, t_sc - 0.05)
    js += swap_in("#s3-v2", t_sc + 0.05) + rise_in("#s3-s2", t_sc + 0.15, 20, 0.35)
    js += swap_out("#s3-v2", t_va - 0.18) + swap_out("#s3-s2", t_va - 0.18)
    js += swap_in("#s3-v3", t_va - 0.08) + rise_in("#s3-s3", t_va + 0.02, 20, 0.35)
    return scene(s, body, js)


# ------------------------------------------------------------------ S4 : l'argent revient
PHONE_X = 1440  # centre (px) du téléphone quand il est à droite


def s4():
    s = "s4"
    t_rev = L(s, A("l08", "revient", 0.6))
    body = f"""
  <div class="full" style="background:{GROUND}"></div>
  <div id="s4-flood" class="full" style="background:{GREEN}"></div>
  <div id="s4-h1" class="big" style="top:330px">Ton argent</div>
  <div id="s4-h2" class="big" style="top:490px">revient.</div>
  <div id="s4-note" class="abs" style="left:{PHONE_X - 250}px;top:1010px;width:500px;text-align:center;font-size:28px;font-weight:600;color:{INK};opacity:.7">montant d'exemple</div>
  {bill("s4-bill", -620, -320)}
"""
    js = hide(["#s4-h1", "#s4-h2", "#s4-note"])
    js += f'  tl.fromTo("#s4-flood", {{ clipPath: "circle(0% at {PHONE_X}px 540px)" }}, {{ clipPath: "circle(140% at {PHONE_X}px 540px)", duration: 0.5, ease: "power2.inOut" }}, 0.05);\n'
    js += ('  tl.fromTo("#s4-bill", { x: 0, y: 0, rotation: -30, scale: 1.2, filter: "blur(10px)" }, '
           f'{{ x: {PHONE_X - 210 + 620}, y: {540 - 105 + 320}, rotation: 8, scale: 0.2, filter: "blur(0px)", duration: 0.95, ease: "power3.in" }}, 0.35);\n')
    js += '  tl.set("#s4-bill", { opacity: 0 }, 1.3);\n'
    js += swap_in("#s4-h1", max(1.35, t_rev - 0.35), 0.25) + swap_in("#s4-h2", max(1.55, t_rev - 0.1), 0.25)
    js += swap_in("#s4-note", 1.6, 0.25)
    return scene(s, body, js)


# ------------------------------------------------------------------ S5 : encaisser
def s5_solde(lay):
    """« Ton solde Bakko » : le compteur grimpe à chaque achat, la jauge se remplit et chaque palier débloque sa
    récompense (200 F : forfait internet ou appel ; 10 000 F : retrait Mixx by Yas ou Flooz)."""
    s = "s5"
    ic, X, BW = lay["icon"], lay["x"], lay["bar_w"]

    def svg(path, c=INK, size=ic):
        return f'<svg viewBox="0 0 48 48" width="{size}" height="{size}">{path.format(c=c)}</svg>'
    WIFI = svg('<path d="M6 18c10-9 26-9 36 0M12 25c7-6 17-6 24 0M18 32c4-3 8-3 12 0" fill="none" stroke="{c}" stroke-width="4.5" stroke-linecap="round"/><circle cx="24" cy="39" r="3.5" fill="{c}"/>')
    CALL = svg('<path d="M14 6l7 9-4 5c2 5 6 9 11 11l5-4 9 7-4 7C24 41 7 24 7 10z" fill="none" stroke="{c}" stroke-width="4.5" stroke-linejoin="round"/>')
    WALLET = svg('<rect x="5" y="12" width="38" height="28" rx="6" fill="none" stroke="{c}" stroke-width="4.5"/><path d="M31 22h12v10H31a5 5 0 010-10z" fill="none" stroke="{c}" stroke-width="4.5"/>')
    LOCK = svg('<rect x="9" y="21" width="30" height="22" rx="5" fill="none" stroke="{c}" stroke-width="4.5"/><path d="M16 21v-6a8 8 0 0116 0v6" fill="none" stroke="{c}" stroke-width="4.5"/>', MUTED, lay["st_icon"])
    CHECK = svg('<circle cx="24" cy="24" r="21" fill="{c}"/><path d="M14 24l7 7 13-14" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>', GREEN, lay["st_icon"])
    P1 = 0.3   # place du palier 200 F sur la jauge
    t_up = L(s, START["l09"]) + 0.2
    t_200 = L(s, A("l09", "deux", 0.35))
    t_2000 = L(s, A("l10", "dix", 0.2))
    steps = [(t_up + 0.3, 50), (t_up + 0.3 + (t_200 - t_up - 0.35) / 2, 120), (t_200 - 0.05, 200)]
    bh, mk, ch = lay["bar_h"], lay["mark"], lay["card_h"]

    def card(id_, icons, title, cond, top):
        st = (f"position:absolute;inset:0;display:flex;align-items:center;justify-content:flex-end;gap:8px;"
              f"font-size:{lay['st_fs']}px;font-weight:700;white-space:nowrap")
        return f"""<div id="{id_}" class="abs" style="left:{X}px;top:{top}px;width:{BW}px;height:{ch}px;border-radius:{lay['card_r']}px;background:#fff;
         border:3px solid #E2E8F0;box-shadow:0 10px 24px rgba(15,23,42,.06);display:flex;align-items:center;gap:{lay['gap']}px;padding:0 {lay['pad']}px">
      <div id="{id_}-on" style="position:absolute;inset:-3px;border-radius:{lay['card_r']}px;background:#E6FBF0;border:3px solid {GREEN};opacity:0"></div>
      <div style="position:relative;display:flex;gap:6px">{icons}</div>
      <div style="position:relative;flex:1;font-size:{lay['title_fs']}px;font-weight:800;letter-spacing:-.02em;white-space:nowrap">{title}</div>
      <div style="position:relative;width:{lay['st_w']}px;height:{ch}px">
        <div id="{id_}-lock" style="{st};color:{MUTED}">{LOCK}<span>{cond}</span></div>
        <div id="{id_}-ok" style="{st};color:{INK};opacity:0">{CHECK}<span>Débloqué</span></div>
      </div>
    </div>"""

    def mark(id_, cx, label, right=False):
        lab = (f'left:{cx - 260}px;width:{260 + mk // 2}px;text-align:right' if right else f'left:{cx - 130}px;width:260px;text-align:center')
        return (f'<div id="{id_}" class="abs" style="left:{cx - mk // 2}px;top:{lay["bar_top"] + bh // 2 - mk // 2}px;width:{mk}px;height:{mk}px;'
                f'border-radius:50%;background:#fff;border:{lay["mark_b"]}px solid #CBD5E1">'
                f'<div id="{id_}-on" style="position:absolute;inset:-{lay["mark_b"]}px;border-radius:50%;background:{GREEN};opacity:0"></div></div>'
                f'<div id="{id_}-t" class="abs" style="{lab};top:{lay["bar_top"] + bh + lay["lab_dy"]}px;font-size:{lay["lab_fs"]}px;font-weight:800">{label}</div>')
    chips = "".join(f'<div id="s5-p{i}" class="abs" style="left:{X + lay["chip_dx"]}px;top:{lay["chip_top"]}px;background:{GREEN};color:{INK};'
                    f'font-size:{lay["chip_fs"]}px;font-weight:900;padding:6px 18px;border-radius:999px">{txt}</div>'
                    for i, txt in enumerate(["+50 F", "+70 F", "+80 F"]))
    body = f"""
  <div class="full" style="background:{GREEN}"></div>
  <div id="s5-old" class="full">{lay["old"]}</div>
  <div id="s5-sheet" class="full" style="background:{GROUND}"></div>
  <div id="s5-k" class="kicker" style="top:{lay["k_top"]}px;font-size:{lay["k_fs"]}px">Ton solde Bakko</div>
  <div id="s5-n" class="big" style="top:{lay["n_top"]}px;font-size:{lay["n_fs"]}px">0&nbsp;F</div>
  {chips}
  <div id="s5-track" class="abs" style="left:{X}px;top:{lay["bar_top"]}px;width:{BW}px;height:{bh}px;border-radius:{bh}px;background:#E2E8F0;overflow:hidden">
    <div id="s5-fill" style="width:100%;height:100%;background:{GREEN};transform-origin:0 50%;transform:scaleX(0)"></div>
  </div>
  {mark("s5-m1", X + round(P1 * BW), "200 F")}
  {mark("s5-m2", X + BW - mk // 2, "10 000 F", right=True)}
  {card("s5-c1", WIFI + CALL, lay["t1"], "dès 200 F", lay["c1_top"])}
  {card("s5-c2", WALLET, lay["t2"], "dès 10 000 F", lay["c2_top"])}
"""
    js = hide(["#s5-k", "#s5-n", "#s5-track", "#s5-m1", "#s5-m2", "#s5-m1-t", "#s5-m2-t", "#s5-c1", "#s5-c2",
               "#s5-p0", "#s5-p1", "#s5-p2"])
    js += '  tl.to("#s5-old", { opacity: 0, filter: "blur(10px)", duration: 0.2, ease: "power2.in" }, 0);\n'
    js += '  tl.fromTo("#s5-sheet", { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.5, ease: "power3.inOut" }, 0.05);\n'
    js += rise_in("#s5-k", 0.3, 20, 0.35) + rise_in("#s5-n", 0.36, 24, 0.4)
    for k, sel in enumerate(["#s5-track", "#s5-m1", "#s5-m2", "#s5-m1-t", "#s5-m2-t"]):
        js += rise_in(sel, 0.45 + 0.03 * k, 16, 0.35)
    js += rise_in("#s5-c1", 0.6, 24, 0.4) + rise_in("#s5-c2", 0.7, 24, 0.4)
    js += f"""  const s5v = {{ v: 0 }};
  const s5n = document.getElementById("s5-n"), s5f = document.getElementById("s5-fill");
  function s5draw() {{
    const v = s5v.v, r = v <= 200 ? Math.round(v) : Math.round(v / 50) * 50;
    s5n.textContent = (r >= 1000 ? Math.floor(r / 1000) + "\u00a0" + String(r % 1000).padStart(3, "0") : String(r)) + "\u00a0F";
    s5f.style.transform = "scaleX(" + (v <= 200 ? {P1} * v / 200 : {P1} + {1 - P1} * (v - 200) / 9800).toFixed(4) + ")";
  }}
  s5draw();
"""
    for i, (t, v) in enumerate(steps):
        js += f'  tl.to(s5v, {{ v: {v}, duration: 0.35, ease: "power2.out", onUpdate: s5draw }}, {t:.3f});\n'
        js += (f'  tl.fromTo("#s5-p{i}", {{ opacity: 0, y: 20, scale: 0.7 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.25, ease: "back.out(2)" }}, {t - 0.05:.3f});\n'
               f'  tl.to("#s5-p{i}", {{ opacity: 0, y: -40, duration: 0.3, ease: "power2.in" }}, {t + 0.45:.3f});\n')

    def unlock(m, c, t):
        return (f'  tl.fromTo("#{m}-on", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.15 }}, {t:.3f});\n'
                f'  tl.fromTo("#{m}", {{ scale: 1 }}, {{ scale: 1.5, duration: 0.14, ease: "power2.out", yoyo: true, repeat: 1 }}, {t:.3f});\n'
                f'  tl.fromTo("#{c}-on", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.25 }}, {t + 0.05:.3f});\n'
                f'  tl.to("#{c}-lock", {{ opacity: 0, duration: 0.12 }}, {t + 0.05:.3f});\n'
                f'  tl.fromTo("#{c}-ok", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)" }}, {t + 0.1:.3f});\n'
                f'  tl.fromTo("#{c}", {{ scale: 1 }}, {{ scale: 1.04, duration: 0.15, ease: "power2.out", yoyo: true, repeat: 1 }}, {t + 0.05:.3f});\n')
    js += unlock("s5-m1", "s5-c1", t_200 + 0.28)
    js += f'  tl.to(s5v, {{ v: 10000, duration: 0.7, ease: "power2.inOut", onUpdate: s5draw }}, {t_2000:.3f});\n'
    js += unlock("s5-m2", "s5-c2", t_2000 + 0.72)
    return scene(s, body, js)


S5_LAYOUT = {
    "x": 140, "bar_w": 1000, "icon": 52, "st_icon": 40, "k_top": 220, "k_fs": 44, "n_top": 268, "n_fs": 200,
    "chip_dx": 600, "chip_top": 300, "chip_fs": 44, "bar_top": 520, "bar_h": 26, "mark": 50, "mark_b": 6, "lab_dy": 22, "lab_fs": 38,
    "c1_top": 640, "c2_top": 778, "card_h": 116, "card_r": 30, "pad": 30, "gap": 22, "title_fs": 46, "st_w": 260, "st_fs": 34,
    "t1": "Forfait internet ou appel", "t2": "Retrait Mixx by Yas ou Flooz",
    "old": '<div class="big" style="top:330px">Ton argent</div><div class="big" style="top:490px">revient.</div>',
}


def s5():
    return s5_solde(S5_LAYOUT)


# ------------------------------------------------------------------ S6 : gratuit, même en espèces
def s6():
    s = "s6"
    t_esp = L(s, A("l11", "et", 0.4))
    body = f"""
  <div class="full" style="background:{GROUND}"></div>
  <div id="s6-layer" class="full" style="background:{GREEN}">
    <div id="s6-t1" class="big" style="top:200px;font-size:200px">100 % gratuit.</div>
    <div id="s6-t2" class="mid" style="top:430px;font-size:60px">Zéro abonnement. Zéro carte bancaire.</div>
    <div id="s6-t3" class="big" style="top:640px;font-size:140px">Même en espèces.</div>
    {cash("s6-bill", 1330, 720)}
  </div>
"""
    js = hide(["#s6-t1", "#s6-t2", "#s6-t3"])
    js += '  tl.fromTo("#s6-layer", { x: 1920, filter: "blur(18px)" }, { x: 0, filter: "blur(0px)", duration: 0.34, ease: "power3.out" }, 0);\n'
    js += swap_in("#s6-t1", 0.3, 0.25) + rise_in("#s6-t2", 0.65, 20, 0.35)
    js += swap_in("#s6-t3", t_esp, 0.25)
    js += (f'  tl.fromTo("#s6-bill", {{ x: 700, y: -200, rotation: 30, scale: 0.8, filter: "blur(10px)" }}, '
           f'{{ x: 0, y: 0, rotation: -8, scale: 1.15, filter: "blur(0px)", duration: 0.55, ease: "back.out(1.4)" }}, {t_esp + 0.15:.3f});\n')
    return scene(s, body, js)


# ------------------------------------------------------------------ S7 : liste d'attente (téléphone 3D à droite)
def s7():
    s = "s7"
    t_places = L(s, A("l12", "cinq", 0.6))
    t_offer = L(s, A(BONUS, "cinq", 0.4))
    t_cond = L(s, A(BONUS, "debloques", 0.75))
    body = f"""
  <div class="full" style="background:{GREEN}"></div>
  <div id="s7-layer" class="full" style="background:{GROUND}">
    <div id="s7-k" class="kicker" style="top:250px">Liste d'attente · lancement à Lomé</div>
    <div id="s7-t1" class="big" style="top:320px;font-size:150px">L'app arrive.</div>
    <div id="s7-n" class="big" style="top:320px;font-size:200px">500 places.</div>
    <img id="s7-coin" class="abs" src="assets/img/billets/piece-500.png" alt="Pièce de 500 F CFA" style="left:138px;top:572px;width:150px;height:153px;filter:drop-shadow(0 14px 22px rgba(15,23,42,.3))">
    <div id="s7-stamp" class="abs" style="left:312px;top:598px;background:{GOLD};color:{INK};font-size:56px;font-weight:900;letter-spacing:-.03em;
         padding:12px 30px;border-radius:22px;box-shadow:0 18px 36px rgba(15,23,42,.2)">+500 F de bonus de départ</div>
    <div id="s7-s" class="mid" style="top:752px;color:{MUTED};font-weight:600;font-size:40px;line-height:1.3">Pour chaque inscrit, débloqués dès ton<br>1er achat chez un partenaire.</div>
  </div>
"""
    js = hide(["#s7-k", "#s7-t1", "#s7-n", "#s7-stamp", "#s7-s", "#s7-coin"])
    js += '  tl.fromTo("#s7-layer", { clipPath: "circle(0% at 50% 50%)" }, { clipPath: "circle(75% at 50% 50%)", duration: 0.4, ease: "power2.in" }, 0);\n'
    js += rise_in("#s7-k", 0.35, 20, 0.35) + swap_in("#s7-t1", 0.45, 0.25)
    js += swap_out("#s7-t1", t_places - 0.1)
    js += f'  tl.fromTo("#s7-n", {{ opacity: 0, scale: 1.3, filter: "blur(12px)", transformOrigin: "0% 50%" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }}, {t_places:.3f});\n'
    js += f'  tl.fromTo("#s7-coin", {{ opacity: 0, scale: 0.2, rotation: -200 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.55, ease: "back.out(1.6)" }}, {t_offer - 0.15:.3f});\n'
    js += f'  tl.fromTo("#s7-stamp", {{ scale: 1.8, rotation: -14, opacity: 0 }}, {{ scale: 1, rotation: -3, opacity: 1, duration: 0.4, ease: "back.out(2)" }}, {t_offer:.3f});\n'
    js += rise_in("#s7-s", t_cond - 0.1, 16, 0.35)
    return scene(s, body, js)


# ------------------------------------------------------------------ S8 : carte de fin
def s8():
    s = "s8"
    t_tag = L(s, A(LAST, "ton", 0.2))
    t_url = L(s, A(LAST, "reserve", 0.55))
    body = f"""
  <div id="s8-flood" class="full" style="background:{GREEN}"></div>
  {lockup("s8", 250)}
  <div id="s8-tag" class="abs" style="left:0;top:590px;width:1920px;text-align:center;font-size:96px;font-weight:900;letter-spacing:-.035em;color:{INK}">Ton argent revient.</div>
  <div id="s8-cta" class="abs" style="left:585px;top:770px;width:750px;height:116px;border-radius:30px;background:{INK};color:#fff;
       display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:900;box-shadow:0 20px 40px rgba(15,23,42,.25)">Rejoins la liste d'attente</div>
  <div id="s8-url" class="abs" style="left:0;top:915px;width:1920px;text-align:center;font-size:52px;font-weight:900;letter-spacing:-.02em;color:{INK}">bakko.win</div>
"""
    js = hide(["#s8-tag", "#s8-cta", "#s8-url"])
    js += f'  tl.fromTo("#s8-flood", {{ clipPath: "circle(0% at {PHONE_X}px 540px)" }}, {{ clipPath: "circle(140% at {PHONE_X}px 540px)", duration: 0.6, ease: "power2.inOut" }}, 0);\n'
    js += lockup_js("s8", 0.45)
    js += rise_in("#s8-tag", max(1.3, t_tag), 30, 0.5)
    js += f'  tl.fromTo("#s8-cta", {{ opacity: 0, y: 30, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.6)" }}, {max(1.9, t_url):.3f});\n'
    js += rise_in("#s8-url", max(2.2, t_url + 0.3), 16, 0.4)
    return scene(s, body, js)


# ------------------------------------------------------------------ Téléphone 3D (modèle glTF réel + écran HTML vivant)
def phone3d():
    s0 = B["s3"]
    END = B["s8"] + 0.9

    def P(tg):
        return round(tg - s0, 3)

    T = {
        "enter": P(B["s3"] + 0.25),
        "scan": P(START["l07"]),
        "valid": P(A("l07", "vendeur", 0.53)),
        "cash": P(B["s4"] + 1.3),
        "spin": P(B["s5"] + 0.05),
        "r1": P(A("l09", "internet", 0.6)),
        "r2": P(A("l09", "appel", 0.88)),
        "wd": P(START["l10"]),
        "btn": P(A("l10", "flooz", 0.88)),
        "exit": P(B["s6"]),
        "back": P(B["s7"] + 0.3),
        "type": P(START["l12"] + 0.2),
        "press": P(START[BONUS] + 0.15) if BONUS != "l12" else P(A("l12", "seulement", 0.5) - 0.35),
        "out": P(B["s8"]),
    }
    dur = round(END - s0, 3)
    W2, H2 = 780, 1688
    LOGO = '<img src="assets/img/logo.svg" style="width:72px;height:72px" alt="">'
    HEAD = f'<div style="position:absolute;left:48px;top:150px;display:flex;align-items:center;gap:18px;font-size:56px;font-weight:900;letter-spacing:-.03em">{LOGO}bakko</div>'
    STATUS = f"""<div id="sb" drawable style="position:absolute;left:0;top:0;width:{W2}px;height:120px">
        <div id="sb-time" style="position:absolute;left:84px;top:44px;font-size:36px;font-weight:700;color:{INK}">9:41</div>
        <div style="position:absolute;left:265px;top:22px;width:250px;height:74px;border-radius:37px;background:#000"></div>
        <div id="sb-bat" style="position:absolute;right:80px;top:48px;width:56px;height:28px;border-radius:9px;border:3px solid {INK};padding:3px">
          <div style="width:78%;height:100%;border-radius:4px;background:{INK}"></div></div></div>"""

    def rowp(id_, label, sub, top, icon_bg="#E6FBF0"):
        return (f'<div style="position:absolute;left:40px;top:{top}px;width:700px;height:200px;border-radius:44px;background:#F1F5F9;overflow:hidden">'
                f'<div id="{id_}" style="position:absolute;left:0;top:0;width:700px;height:200px;background:rgba(0,210,106,0)"></div>'
                f'<div style="position:absolute;left:36px;top:46px;width:108px;height:108px;border-radius:30px;background:{icon_bg}"></div>'
                f'<div style="position:absolute;left:176px;top:44px;font-size:52px;font-weight:800">{label}</div>'
                f'<div style="position:absolute;left:176px;top:110px;font-size:40px;font-weight:600;color:{MUTED}">{sub}</div></div>')

    def field(label, id_, top, prefix=""):
        pre = (f'<span style="color:{MUTED};margin-right:22px">{prefix}</span>' if prefix else "")
        return (f'<div style="position:absolute;left:40px;top:{top}px;font-size:36px;font-weight:700">{label}</div>'
                f'<div style="position:absolute;left:40px;top:{top + 54}px;width:700px;height:124px;border-radius:32px;border:4px solid #E2E8F0;background:#F8FAFC;'
                f'display:flex;align-items:center;padding:0 34px;font-size:50px;font-weight:700">{pre}<span id="{id_}"></span>'
                f'<span id="{id_}-c" style="display:inline-block;width:4px;height:58px;background:{GREEN_D};margin-left:4px;visibility:hidden"></span></div>')

    qr = []
    for r in range(21):
        for c in range(21):
            if (r < 8 and c < 8) or (r < 8 and c > 12) or (r > 12 and c < 8):
                continue
            if ((r * 7 + c * 13 + r * c) % 5) < 2:
                qr.append(f'<rect x="{c}" y="{r}" width="1" height="1"/>')
    finder = "".join(f'<rect x="{x}" y="{y}" width="7" height="7"/><rect x="{x+1}" y="{y+1}" width="5" height="5" fill="#fff"/><rect x="{x+2}" y="{y+2}" width="3" height="3"/>'
                     for x, y in [(0, 0), (14, 0), (0, 14)])
    QR = f'<svg viewBox="-1 -1 23 23" width="250" height="250" fill="{INK}"><rect x="-1" y="-1" width="23" height="23" fill="#fff"/>{finder}{"".join(qr)}</svg>'
    corner = "position:absolute;width:90px;height:90px;border:0 solid #fff"

    screens = f"""
      <div class="scr" drawable id="sc-home" style="background:{GROUND}">
        {HEAD}
        <div style="position:absolute;left:48px;top:270px;font-size:44px;font-weight:600;color:{MUTED}">Salut Koffi</div>
        <div style="position:absolute;left:40px;top:350px;width:700px;height:380px;border-radius:52px;background:{GREEN};padding:48px">
          <div style="font-size:42px;font-weight:700">Ton cashback</div>
          <div style="font-size:170px;font-weight:900;letter-spacing:-.05em;line-height:1.1">0 F</div>
          <div style="font-size:34px;font-weight:600;opacity:.75">Scanne chez un partenaire</div></div>
        <div style="position:absolute;left:48px;top:800px;font-size:40px;font-weight:800">Partenaires près de toi</div>
        {rowp("hx1", "Shawarma", "Tokoin · 400 m", 870)}
        {rowp("hx2", "Barbier", "Bè · 650 m", 1090)}
        <div style="position:absolute;left:40px;top:1430px;width:700px;height:150px;border-radius:44px;background:{INK};color:#fff;display:flex;align-items:center;justify-content:center;font-size:52px;font-weight:900">Scanner un QR</div>
      </div>
      <div class="scr" drawable id="sc-scan" style="background:radial-gradient(circle at 30% 30%,#7C5A3A 0%,#3B2A1E 45%,#17110C 100%)">
        <div style="position:absolute;left:-60px;top:1060px;width:900px;height:700px;background:linear-gradient(180deg,#8B6A44,#5A3F27)"></div>
        <div style="position:absolute;left:190px;top:400px;width:400px;height:560px;border-radius:34px;background:{GREEN};box-shadow:0 30px 60px rgba(0,0,0,.45);text-align:center;padding-top:44px">
          <div style="display:inline-block;background:#fff;border-radius:24px;padding:20px;line-height:0">{QR}</div>
          <div style="margin-top:26px;font-size:52px;font-weight:900;letter-spacing:-.03em;color:{INK}">bakko</div>
          <div style="font-size:30px;font-weight:700;color:{INK};opacity:.75">Code : 4821</div></div>
        <div style="position:absolute;left:150px;top:360px;width:480px;height:640px">
          <div style="{corner};left:0;top:0;border-left-width:12px;border-top-width:12px;border-radius:30px 0 0 0"></div>
          <div style="{corner};right:0;top:0;border-right-width:12px;border-top-width:12px;border-radius:0 30px 0 0"></div>
          <div style="{corner};left:0;bottom:0;border-left-width:12px;border-bottom-width:12px;border-radius:0 0 0 30px"></div>
          <div style="{corner};right:0;bottom:0;border-right-width:12px;border-bottom-width:12px;border-radius:0 0 30px 0"></div>
          <div id="scanline" style="position:absolute;left:30px;top:40px;width:420px;height:10px;border-radius:5px;background:{GREEN};box-shadow:0 0 24px 6px rgba(0,210,106,.6)"></div></div>
        <div style="position:absolute;left:0;top:1330px;width:{W2}px;height:400px;border-radius:60px 60px 0 0;background:#fff;text-align:center;padding-top:60px">
          <div style="font-size:52px;font-weight:900">Scanne le QR Bakko</div>
          <div style="font-size:38px;font-weight:600;color:{MUTED};margin-top:14px">ou tape le code à 4 chiffres</div></div>
      </div>
      <div class="scr" drawable id="sc-ok" style="background:#fff">
        {HEAD}
        <div style="position:absolute;left:0;top:330px;width:{W2}px;text-align:center;font-size:42px;font-weight:600;color:{MUTED}">Montant payé</div>
        <div style="position:absolute;left:0;top:390px;width:{W2}px;text-align:center;font-size:180px;font-weight:900;letter-spacing:-.05em">1 000 F</div>
        <div style="position:absolute;left:0;top:600px;width:{W2}px;text-align:center;font-size:40px;font-weight:600;color:{MUTED}">Shawarma · Tokoin</div>
        <svg style="position:absolute;left:230px;top:760px" viewBox="0 0 200 200" width="320" height="320">
          <circle cx="100" cy="100" r="86" fill="none" stroke="#E6FBF0" stroke-width="14"/>
          <circle id="ring" cx="100" cy="100" r="86" fill="none" stroke="{GREEN}" stroke-width="14" stroke-linecap="round" stroke-dasharray="541" stroke-dashoffset="541" transform="rotate(-90 100 100)"/>
          <path id="tick" d="M62 102 L90 130 L142 74" fill="none" stroke="{GREEN}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="130" stroke-dashoffset="130"/></svg>
        <div id="oktxt" style="position:absolute;left:0;top:1140px;width:{W2}px;text-align:center;font-size:58px;font-weight:900;color:rgba(0,169,87,0)">Validé par le vendeur</div>
      </div>
      <div class="scr" drawable id="sc-cash" style="background:{GREEN}">
        {HEAD}
        <div style="position:absolute;left:0;top:520px;width:{W2}px;text-align:center;font-size:50px;font-weight:700">Cashback reçu</div>
        <div style="position:absolute;left:0;top:590px;width:{W2}px;text-align:center;font-size:250px;font-weight:900;letter-spacing:-.06em">+50 F</div>
        <div style="position:absolute;left:160px;top:960px;width:460px;height:120px;border-radius:60px;background:rgba(255,255,255,.3);display:flex;align-items:center;justify-content:center;font-size:44px;font-weight:800">Solde : 50 F</div>
      </div>
      <div class="scr" drawable id="sc-conv" style="background:#fff">
        {HEAD}
        <div style="position:absolute;left:48px;top:300px;font-size:40px;font-weight:700;color:{MUTED}">Solde : 200 F</div>
        <div style="position:absolute;left:44px;top:350px;font-size:130px;font-weight:900;letter-spacing:-.05em">Convertir</div>
        {rowp("hr1", "Forfait internet", "dès 200 F", 580)}
        {rowp("hr2", "Forfait appel", "dès 200 F", 810)}
      </div>
      <div class="scr" drawable id="sc-wd" style="background:#fff">
        {HEAD}
        <div style="position:absolute;left:48px;top:300px;font-size:40px;font-weight:700;color:{MUTED}">Solde : 10 000 F</div>
        <div style="position:absolute;left:44px;top:350px;font-size:130px;font-weight:900;letter-spacing:-.05em">Retirer</div>
        {rowp("hr3", "Mixx by Yas", "dès 10 000 F", 580, "#FEF3C7")}
        {rowp("hr4", "Flooz", "dès 10 000 F", 810, "#DBEAFE")}
        <div id="wdbtn" style="position:absolute;left:40px;top:1430px;width:700px;height:150px;border-radius:44px;background:{GREEN};display:flex;align-items:center;justify-content:center;font-size:52px;font-weight:900">Retirer 10 000 F</div>
      </div>
      <div class="scr" drawable id="sc-wait" style="background:#fff">
        {HEAD}
        <div style="position:absolute;left:44px;top:280px;font-size:96px;font-weight:900;letter-spacing:-.045em">Liste d'attente</div>
        <div style="position:absolute;left:48px;top:400px;font-size:40px;font-weight:600;color:{MUTED}">Réserve ton Pass VIP gratuit</div>
        <div style="position:absolute;left:48px;top:470px;background:{GOLD};font-size:36px;font-weight:900;padding:10px 24px;border-radius:18px">+500 F offerts</div>
        {field("Ton prénom", "f1", 600)}
        {field("Ton numéro WhatsApp", "f2", 830, "+228")}
        {field("Ton quartier à Lomé", "f3", 1060)}
        <div id="waitbtn" style="position:absolute;left:40px;top:1400px;width:700px;height:150px;border-radius:44px;background:{GREEN};display:flex;align-items:center;justify-content:center;font-size:50px;font-weight:900">Réserver ma place</div>
      </div>
      <div class="scr" drawable id="sc-done" style="background:{GROUND}">
        {HEAD}
        <div style="position:absolute;left:44px;top:290px;width:700px;font-size:84px;font-weight:900;letter-spacing:-.04em;line-height:1">Ta place est réservée</div>
        <div style="position:absolute;left:40px;top:520px;width:700px;height:470px;border-radius:48px;color:#fff;overflow:hidden;
             background:radial-gradient(circle at 85% 15%,rgba(0,210,106,.35) 0%,transparent 45%),radial-gradient(circle at 12% 88%,rgba(250,204,21,.25) 0%,transparent 45%),linear-gradient(135deg,#0F172A 0%,#111C35 55%,#0B2B1E 100%)">
          <div style="position:absolute;left:44px;top:40px;font-size:48px;font-weight:900">bakko</div>
          <div style="position:absolute;right:40px;top:44px;background:{GREEN};color:{INK};font-size:30px;font-weight:900;padding:8px 20px;border-radius:14px">Pass VIP</div>
          <div style="position:absolute;left:44px;top:120px;font-size:34px;font-weight:600;color:#A7B4C6">Membre Fondateur · Lomé</div>
          <div style="position:absolute;left:44px;top:200px;font-size:150px;font-weight:900;letter-spacing:-.04em">#0225</div>
          <div style="position:absolute;left:44px;top:390px;font-size:38px;font-weight:900;color:{GOLD}">+500 FCFA VERROUILLÉS</div></div>
        <div style="position:absolute;left:48px;top:1050px;width:690px;font-size:40px;font-weight:600;color:{MUTED};line-height:1.35">On t'envoie le lien sur WhatsApp le jour du lancement.</div>
      </div>"""

    html = f"""<template>
<style>
  #root {{ position:absolute; inset:0; overflow:hidden; }}
  .scr, #sb {{ position:absolute; left:0; top:0; width:{W2}px; height:{H2}px; overflow:hidden; font-family: Outfit, sans-serif; color:{INK}; }}
  #sb {{ height:120px; }}
</style>
<div id="root" data-composition-id="phone3d" data-width="{W}" data-height="{H}">
  <canvas id="cap-phone" layoutsubtree content="drawable" width="{W2}" height="{H2}" data-layout-ignore
          style="position:absolute;left:0;top:0;width:{W2}px;height:{H2}px;pointer-events:none;opacity:0">
      {screens}
      {STATUS}
  </canvas>
  <canvas id="theater" width="{W}" height="{H}" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px"></canvas>
</div>
<script src="https://cdn.jsdelivr.net/npm/three@0.147.0/build/three.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/three@0.147.0/examples/js/loaders/GLTFLoader.js"></script>
<script>
(function () {{
  var W = {W}, H = {H}, PI = Math.PI;
  var T = {json.dumps(T)};
  var DUR = {dur};

  var renderer = new THREE.WebGLRenderer({{ canvas: document.getElementById("theater"), antialias: true, alpha: true, preserveDrawingBuffer: true }});
  renderer.setSize(W, H, false);
  renderer.setPixelRatio(1);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.1;
  renderer.outputEncoding = THREE.sRGBEncoding;
  renderer.setClearColor(0x000000, 0);
  var scene = new THREE.Scene();
  var camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);

  // environnement studio : les bandes claires font briller le métal
  var eC = document.createElement("canvas"); eC.width = 1024; eC.height = 512;
  var ec = eC.getContext("2d");
  var eg = ec.createLinearGradient(0, 0, 0, 512);
  eg.addColorStop(0, "#ffffff"); eg.addColorStop(0.35, "#d9e2ec"); eg.addColorStop(0.5, "#5b6676"); eg.addColorStop(1, "#1a2230");
  ec.fillStyle = eg; ec.fillRect(0, 0, 1024, 512);
  ec.fillStyle = "rgba(255,255,255,0.95)";
  ec.fillRect(120, 140, 260, 40); ec.fillRect(640, 120, 220, 60); ec.fillRect(420, 300, 500, 18);
  var eT = new THREE.CanvasTexture(eC); eT.mapping = THREE.EquirectangularReflectionMapping;
  var pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromEquirectangular(eT).texture; eT.dispose(); pm.dispose();

  scene.add(new THREE.AmbientLight(0xffffff, 0.35));
  var key = new THREE.DirectionalLight(0xffffff, 2.0); key.position.set(-4, 5, 6); scene.add(key);
  var rim = new THREE.DirectionalLight(0xffffff, 1.4); rim.position.set(5, 2, -3); scene.add(rim);
  var fill = new THREE.PointLight(0xd9fbe8, 0.8, 20); fill.position.set(2, -2, 5); scene.add(fill);

  // écran : HTML vivant → texture
  var cap = document.getElementById("cap-phone");
  var capCtx = cap.getContext("2d");
  var SCREENS = ["home", "scan", "ok", "cash", "conv", "wd", "wait", "done"];
  var apiOk = !!capCtx && typeof capCtx.drawElementImage === "function";
  window.__phoneApiOk = apiOk;
  var paintReady = false;
  // Pendant un seek, on attend que le navigateur ait repeint l'écran HTML avant de le copier dans la texture.
  var seekMode = false, hostEl = null;
  function onScreen() {{
    if (!hostEl) hostEl = document.getElementById("root").closest("[data-composition-id='phone3d']") || document.getElementById("root");
    for (var n = cap; n && n.nodeType === 1; n = n.parentElement) {{
      var cs = getComputedStyle(n);
      if (cs.display === "none" || cs.visibility === "hidden") return false;
    }}
    return cap.getClientRects().length > 0;
  }}
  window.addEventListener("hf-seek", function (e) {{
    if (!paintReady || !apiOk || typeof cap.requestPaint !== "function") return;
    seekMode = true;
    // la visibilité du clip est mise à jour juste après l'événement : on la lit dans une microtâche
    e.detail.waitUntil(Promise.resolve().then(function () {{
      if (!onScreen()) {{ capture(); draw3d(); return; }}
      return new Promise(function (res) {{
        cap.onpaint = function () {{ cap.onpaint = null; capture(); draw3d(); res(); }};
        cap.requestPaint();
      }});
    }}));
  }});
  var scr = document.createElement("canvas"); scr.width = {W2}; scr.height = {H2};
  var scrCtx = scr.getContext("2d");
  var tex = new THREE.CanvasTexture(scr);
  tex.encoding = THREE.sRGBEncoding; tex.minFilter = THREE.LinearFilter; tex.magFilter = THREE.LinearFilter;
  tex.generateMipmaps = false; tex.anisotropy = 8;
  function capture() {{
    if (!apiOk || !paintReady) return;
    try {{
      // chaque écran est dessiné à part : fondu et glissement se font ici, en 2D
      // verre noir + bordure fine, comme un vrai écran d'iPhone
      var BZ = 17, SW = {W2} - 2 * BZ, SH = {H2} - 2 * BZ, k2 = SW / {W2};
      capCtx.setTransform(1, 0, 0, 1, 0, 0); capCtx.globalAlpha = 1;
      capCtx.fillStyle = "#050608"; capCtx.fillRect(0, 0, {W2}, {H2});
      capCtx.save();
      capCtx.beginPath(); capCtx.roundRect(BZ, BZ, SW, SH, 92); capCtx.clip();
      capCtx.fillStyle = "#ffffff"; capCtx.fillRect(BZ, BZ, SW, SH);
      SCREENS.forEach(function (k) {{
        var o = Math.max(0, Math.min(1, S[k])); if (o <= 0.001) return;
        capCtx.globalAlpha = o;
        capCtx.drawElementImage(el("sc-" + k), BZ + (1 - o) * 60, BZ, SW, SH);
      }});
      capCtx.globalAlpha = 1;
      capCtx.drawElementImage(el("sb"), BZ, BZ, SW, 120 * k2);
      // reflet du verre : se déplace avec la rotation du téléphone
      var off = (S.ry % (2 * PI) - PI) * 900;
      var g = capCtx.createLinearGradient(off - 200, 0, off + 700, {H2});
      g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(0.45, "rgba(255,255,255,0.07)");
      g.addColorStop(0.55, "rgba(255,255,255,0.02)"); g.addColorStop(1, "rgba(255,255,255,0)");
      capCtx.fillStyle = g; capCtx.fillRect(0, 0, {W2}, {H2});
      capCtx.restore();
      scrCtx.clearRect(0, 0, {W2}, {H2}); scrCtx.drawImage(cap, 0, 0);
      tex.needsUpdate = true;
    }} catch (e) {{ window.__phoneErr = String(e); }}
  }}

  // ombre portée douce derrière le téléphone
  var sC = document.createElement("canvas"); sC.width = 256; sC.height = 256;
  var sx = sC.getContext("2d");
  var sg = sx.createRadialGradient(128, 128, 10, 128, 128, 128);
  sg.addColorStop(0, "rgba(15,23,42,0.55)"); sg.addColorStop(1, "rgba(15,23,42,0)");
  sx.fillStyle = sg; sx.fillRect(0, 0, 256, 256);
  var shadow = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 3.8), new THREE.MeshBasicMaterial({{ map: new THREE.CanvasTexture(sC), transparent: true, depthWrite: false, opacity: 0.5 }}));
  scene.add(shadow);

  // pièces d'or 3D
  var cC = document.createElement("canvas"); cC.width = 256; cC.height = 256;
  var faceTex = new THREE.CanvasTexture(cC); faceTex.encoding = THREE.sRGBEncoding;
  function drawCoinFace() {{
    var cx = cC.getContext("2d");
    var cg = cx.createRadialGradient(110, 100, 10, 128, 128, 128);
    cg.addColorStop(0, "#FFF3B0"); cg.addColorStop(0.6, "#F5C531"); cg.addColorStop(1, "#C99212");
    cx.fillStyle = cg; cx.beginPath(); cx.arc(128, 128, 128, 0, 7); cx.fill();
    cx.strokeStyle = "rgba(140,95,10,0.55)"; cx.lineWidth = 10; cx.beginPath(); cx.arc(128, 128, 104, 0, 7); cx.stroke();
    cx.fillStyle = "rgba(120,80,5,0.85)"; cx.font = "900 120px Outfit, sans-serif"; cx.textAlign = "center"; cx.textBaseline = "middle"; cx.fillText("F", 128, 136);
    faceTex.needsUpdate = true;
  }}
  var goldSide = new THREE.MeshStandardMaterial({{ color: 0xE9B526, metalness: 1, roughness: 0.28 }});
  var goldFace = new THREE.MeshStandardMaterial({{ map: faceTex, metalness: 0.85, roughness: 0.3 }});
  var coinGeo = new THREE.CylinderGeometry(0.2, 0.2, 0.035, 48);
  var coins = [], seed = 7;
  function rnd() {{ seed = (seed * 16807) % 2147483647; return (seed - 1) / 2147483646; }}
  for (var i = 0; i < 18; i++) {{
    var cm = new THREE.Mesh(coinGeo, [goldSide, goldFace, goldFace]);
    cm.userData = {{ vx: {PH["coin_vx"]}, vy: {PH["coin_vy"]}, vz: 0.6 + rnd() * 1.8, sx: 2 + rnd() * 6, sy: 1 + rnd() * 5, delay: rnd() * 0.35, s: 0.75 + rnd() * 0.5 }};
    cm.visible = false; scene.add(cm); coins.push(cm);
  }}

  var phone = new THREE.Group(); scene.add(phone);
  var loader = new THREE.GLTFLoader();
  var resolveBuild;
  window.__hf = window.__hf || {{}};
  window.__hf.buildReady = window.__hf.buildReady || {{}};
  window.__hf.buildReady["phone3d"] = new Promise(function (r) {{ resolveBuild = r; }});
  function planarUv(mesh) {{
    var g = mesh.geometry; g.computeBoundingBox(); var bb = g.boundingBox; var p = g.attributes.position;
    var w = bb.max.x - bb.min.x || 1, h = bb.max.y - bb.min.y || 1, uv = new Float32Array(p.count * 2);
    for (var k = 0; k < p.count; k++) {{ uv[k * 2] = (p.getX(k) - bb.min.x) / w; uv[k * 2 + 1] = (p.getY(k) - bb.min.y) / h; }}
    g.setAttribute("uv", new THREE.BufferAttribute(uv, 2));
  }}
  function alignFront(root) {{
    var f = root.getObjectByName("front-glass"), b = root.getObjectByName("rear-window");
    if (!f || !b) return; root.updateWorldMatrix(true, true);
    var fp = new THREE.Vector3(), bp = new THREE.Vector3(); f.getWorldPosition(fp); b.getWorldPosition(bp);
    if (fp.z > bp.z) root.rotation.y += Math.PI;
  }}

  var S = {{ x: {PH["x"]}, y: {PH["below"]}, z: 0, rx: 0.35, ry: PI - 0.35, rz: 0.05, sc: 1,
            home: 1, scan: 0, ok: 0, cash: 0, conv: 0, wd: 0, wait: 0, done: 0,
            line: 0, ring: 0, tick: 0, okTxt: 0, coinT: 0, r1: 0, r2: 0, btn: 0, wbtn: 0, typed: 0, drift: 0 }};
  var vals = {{ f1: "Koffi", f2: "90 12 34 56", f3: "Tokoin" }};

  function el(id) {{ return document.getElementById(id); }}
  function render() {{
    var dark = S.scan > 0.5;
    el("sb-time").style.color = dark ? "#fff" : "{INK}";
    el("sb-bat").style.borderColor = dark ? "#fff" : "{INK}";
    el("sb-bat").firstElementChild.style.background = dark ? "#fff" : "{INK}";
    el("scanline").style.top = (40 + S.line * 540).toFixed(1) + "px";
    el("ring").setAttribute("stroke-dashoffset", (541 * (1 - S.ring)).toFixed(1));
    el("tick").setAttribute("stroke-dashoffset", (130 * (1 - S.tick)).toFixed(1));
    el("oktxt").style.color = "rgba(0,169,87," + S.okTxt.toFixed(3) + ")";
    el("hr1").style.background = "rgba(0,210,106," + (0.35 * S.r1).toFixed(3) + ")";
    el("hr2").style.background = "rgba(0,210,106," + (0.35 * S.r2).toFixed(3) + ")";
    function press(id, v) {{ var p = Math.sin(Math.PI * Math.min(1, v)); el(id).style.background = p > 0.02 ? "{GREEN_D}" : "{GREEN}"; el(id).style.boxShadow = p > 0.02 ? "inset 0 8px 18px rgba(15,23,42,.25)" : "none"; }}
    press("wdbtn", S.btn); press("waitbtn", S.wbtn);
    // saisie du formulaire de la liste d'attente
    var total = vals.f1.length + vals.f2.length + vals.f3.length, n = Math.round(S.typed * total);
    var a = Math.min(n, vals.f1.length), b = Math.min(Math.max(n - vals.f1.length, 0), vals.f2.length), c = Math.max(n - vals.f1.length - vals.f2.length, 0);
    el("f1").textContent = vals.f1.slice(0, a); el("f2").textContent = vals.f2.slice(0, b); el("f3").textContent = vals.f3.slice(0, c);
    var active = S.typed <= 0 || S.typed >= 1 ? "" : (a < vals.f1.length ? "f1" : (b < vals.f2.length ? "f2" : "f3"));
    ["f1", "f2", "f3"].forEach(function (f) {{ el(f + "-c").style.visibility = f === active ? "visible" : "hidden"; }});
    if (!seekMode) {{ capture(); draw3d(); }}
  }}
  function draw3d() {{

    var d = S.drift;
    phone.position.set(S.x, S.y + Math.sin(d * 0.6) * 0.02, S.z);
    phone.rotation.set(S.rx + Math.sin(d * 0.5) * 0.01, S.ry + Math.sin(d * 0.4) * 0.015, S.rz);
    phone.scale.setScalar(S.sc);
    shadow.position.set(S.x + 0.18, S.y - 0.22, S.z - 0.9);
    shadow.material.opacity = 0.45 * Math.max(0, 1 - Math.abs(S.y - ({PH["y"]})) / 3);

    var tt = S.coinT * 2.0;
    coins.forEach(function (m) {{
      var u = m.userData, tc = tt - u.delay;
      if (S.coinT <= 0 || S.coinT >= 1 || tc <= 0) {{ m.visible = false; return; }}
      m.visible = true;
      m.position.set(S.x + u.vx * tc, S.y + 0.2 + u.vy * tc - 2.6 * tc * tc, S.z + 0.3 + u.vz * tc);
      m.rotation.set(PI / 2 + u.sx * tc, u.sy * tc, 0.3);
      m.scale.setScalar(u.s * Math.min(1, tc * 8));
    }});

    camera.position.set(0, {PH["cam_y"]}, {PH["cam_z"]});
    camera.lookAt(0, 0, 0);
    renderer.render(scene, camera);
  }}

  // render() après TOUS les tweens de la timeline (sinon l'écran reçoit des valeurs d'un seek en retard)
  var tl = gsap.timeline({{ paused: true, onUpdate: render }});
  tl.to(S, {{ drift: DUR, duration: DUR, ease: "none" }}, 0);
  // entrée (S3)
  tl.to(S, {{ y: {PH["y"]}, rx: 0.04, ry: PI - 0.22, rz: 0, duration: 0.9, ease: "power3.out" }}, T.enter);
  // scan
  tl.to(S, {{ home: 0, duration: 0.2 }}, T.scan); tl.to(S, {{ scan: 1, duration: 0.25, ease: "power2.out" }}, T.scan + 0.05);
  tl.to(S, {{ ry: PI - 0.08, z: 0.6, duration: 0.7, ease: "power2.inOut" }}, T.scan);
  tl.to(S, {{ line: 1, duration: 0.7, ease: "sine.inOut" }}, T.scan + 0.35);
  tl.to(S, {{ line: 0, duration: 0.6, ease: "sine.inOut" }}, T.scan + 1.05);
  // validé
  tl.to(S, {{ scan: 0, duration: 0.15 }}, T.valid); tl.to(S, {{ ok: 1, duration: 0.25, ease: "power2.out" }}, T.valid + 0.05);
  tl.to(S, {{ ring: 1, duration: 0.8, ease: "power2.inOut" }}, T.valid + 0.3);
  tl.to(S, {{ tick: 1, duration: 0.3, ease: "power3.out" }}, T.valid + 0.95);
  tl.to(S, {{ okTxt: 1, duration: 0.25 }}, T.valid + 1.05);
  tl.to(S, {{ z: 0, ry: PI - 0.15, duration: 0.8, ease: "power2.inOut" }}, T.valid + 0.6);
  // l'argent revient : pièces d'or
  tl.to(S, {{ ok: 0, duration: 0.15 }}, T.cash); tl.to(S, {{ cash: 1, duration: 0.2 }}, T.cash + 0.02);
  tl.to(S, {{ sc: 1.05, duration: 0.12, ease: "power2.out" }}, T.cash); tl.to(S, {{ sc: 1, duration: 0.3, ease: "power2.inOut" }}, T.cash + 0.12);
  tl.fromTo(S, {{ coinT: 0 }}, {{ coinT: 1, duration: 2.0, ease: "none", immediateRender: false }}, T.cash + 0.05);
  tl.to(S, {{ ry: PI - 0.3, rx: 0.06, duration: 1.4, ease: "power2.out" }}, T.cash + 0.1);
  // tour complet : on voit le dos (finition métal), puis « Convertir »
  tl.to(S, {{ ry: 3 * PI - 0.15, rx: 0.02, duration: 1.15, ease: "power3.inOut" }}, T.spin);
  tl.to(S, {{ cash: 0, conv: 1, duration: 0.05 }}, T.spin + 0.55);
  tl.to(S, {{ r1: 1, duration: 0.25 }}, T.r1); tl.to(S, {{ r1: 0, duration: 0.25 }}, T.r2); tl.to(S, {{ r2: 1, duration: 0.25 }}, T.r2);
  // retirer
  tl.to(S, {{ conv: 0, duration: 0.15 }}, T.wd); tl.to(S, {{ wd: 1, duration: 0.25, ease: "power2.out" }}, T.wd + 0.05);
  tl.to(S, {{ ry: 3 * PI - 0.28, duration: 0.8, ease: "power2.inOut" }}, T.wd);
  tl.to(S, {{ btn: 1, duration: 0.3 }}, T.btn);
  // sortie (S6)
  tl.to(S, {{ x: {PH["exit_x"]}, ry: 3 * PI - 0.9, rz: -0.15, duration: 0.45, ease: "power3.in" }}, T.exit);
  // retour avec la liste d'attente (S7)
  tl.set(S, {{ wd: 0, wait: 1, x: {PH["x"]}, y: {PH["below"]}, rx: 0.35, ry: 3 * PI - 0.35, rz: 0.05 }}, T.back - 0.01);
  tl.to(S, {{ y: {PH["y"]}, rx: 0.03, ry: 3 * PI - 0.2, rz: 0, duration: 0.9, ease: "power3.out" }}, T.back);
  tl.to(S, {{ typed: 1, duration: Math.max(1.2, Math.min(3.0, T.press - 0.35 - T.type)), ease: "none" }}, T.type);
  tl.to(S, {{ wbtn: 1, duration: 0.3 }}, T.press);
  tl.to(S, {{ wait: 0, duration: 0.15 }}, T.press + 0.3); tl.to(S, {{ done: 1, duration: 0.3, ease: "power2.out" }}, T.press + 0.35);
  tl.to(S, {{ ry: 3 * PI - 0.1, z: 0.4, duration: 1.2, ease: "power2.inOut" }}, T.press + 0.3);
  // fin : le téléphone part pendant que le vert recouvre l'image
  tl.to(S, {{ y: {PH["out_y"]}, rx: 0.4, duration: 0.7, ease: "power3.in" }}, T.out);

  document.fonts.ready.then(function () {{
  drawCoinFace();
  var FINISH = {{
    "iphone-anodised-aluminium": [0x3a3e46, 0.92, 0.3], "iphone-anodised-aluminium-plateau": [0x3a3e46, 0.92, 0.28],
    "iphone-antenna-band": [0x202328, 0, 0.4], "iphone-ceramic-shield-back": [0x2a2e35, 0, 0.5],
    "iphone-lens-ring": [0x50545c, 0.9, 0.3]
  }};
  loader.load("models/iphone.glb", function (gltf) {{
    var m = gltf.scene;
    var box = new THREE.Box3().setFromObject(m), sz = box.getSize(new THREE.Vector3());
    m.scale.setScalar(3.4 / sz.y); box.setFromObject(m); m.position.sub(box.getCenter(new THREE.Vector3()));
    m.traverse(function (c) {{
      if (!c.isMesh) return;
      if (c.name.indexOf("apple-logo") === 0) {{ c.visible = false; return; }}
      // finition graphite (le modèle d'origine est orange)
      var fin = FINISH[c.material && c.material.name];
      if (fin) {{ c.material = c.material.clone(); c.material.color.setHex(fin[0]); c.material.metalness = fin[1]; c.material.roughness = fin[2]; }}
      if (c.name.indexOf("front-glass") === 0) {{
        planarUv(c);
        c.material = new THREE.MeshBasicMaterial({{ map: tex, toneMapped: false }});
      }}
    }});
    alignFront(m);
    phone.add(m);
    paintReady = true;
    window.__timelines = window.__timelines || {{}};
    window.__timelines["phone3d"] = tl;
    render();
    resolveBuild();
  }}, undefined, function (err) {{ window.__phoneErr = String(err); resolveBuild(); }});
  }});
}})();
</script>
</template>
"""
    return html, s0, dur


# ------------------------------------------------------------------ musique : le drop tombe sur « Voici Bakko ! »
SRC_MUSIC = f"{D}/assets/audio/amapiano_7777523a.wav"  # catalogue HeyGen (amapiano, 122 BPM)
BPM, BEAT0, DROP_BAR, OUTRO_BAR = 122.0, 0.446, 4, 20      # 1er temps, mesure du drop (8,3 s), début de la fin (39,8 s)
BAR = 240 / BPM
MUSIC = "assets/audio/musique_v4.wav"


def reveal_time():
    return A("l05", "voici", 0.0)


def build_music():
    """Monte le lit musical à partir du morceau, coupé sur les mesures :
    - l'intro est allongée (mesure 1 répétée) pour que le drop du morceau tombe pile sur « Voici Bakko ! » ;
    - la musique reste pleine jusqu'à la carte finale (2e phrase reprise), puis un fondu court la termine.
    Renvoie le volume à donner à la piste pour que son niveau « plein » soit d'environ -14 LUFS."""
    import numpy as np
    sr, xf = 44100, 441
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC_MUSIC, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2)

    def b(k):
        return BEAT0 + k * BAR

    R, drop = reveal_time(), b(DROP_BAR)
    intro = drop - b(0)
    segs = []
    m = max(0, math.ceil((R - intro) / BAR))
    if m == 0:
        segs.append((drop - R, drop))
    else:
        segs.append((b(0) + m * BAR + intro - R, b(1)))
        segs += [(b(0), b(1))] * (m - 1)
        segs.append((b(0), drop))
    need = TOTAL + 0.3 - R
    # après le drop : les deux phrases pleines du morceau, puis la 2e phrase reprise jusqu'à la fin (pas l'outro, trop calme)
    end_body = b(OUTRO_BAR)
    segs.append((drop, end_body))
    left = need - (end_body - drop)
    while left > 0.01:
        take = min(left, end_body - b(12))
        segs.append((b(12), b(12) + take))
        left -= take
    total = sum(e - s for s, e in segs)
    out = np.zeros((int(total * sr) + xf + 10, 2), np.float32)
    pos = 0
    for i, (s0, e0) in enumerate(segs):
        a0, a1 = int(round(s0 * sr)), int(round(e0 * sr))
        seg = x[a0:min(len(x), a1 + xf)].copy()
        if i:  # fondu enchaîné de 10 ms sur chaque raccord
            seg[:xf] *= np.linspace(0, 1, xf)[:, None]
        if i < len(segs) - 1:
            seg[a1 - a0:] *= np.linspace(1, 0, len(seg) - (a1 - a0))[:, None]
        out[pos:pos + len(seg)] += seg
        pos += a1 - a0
    out = out[:pos]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le",
                    f"{D}/{MUSIC}"], input=out.tobytes(), check=True)
    loud = subprocess.run(["ffmpeg", "-nostats", "-i", f"{D}/{MUSIC}", "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    lufs_ = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", loud)[-1])
    return round(min(1.0, 10 ** ((-14 - lufs_) / 20)), 3), [round(s, 3) for seg in segs for s in seg], lufs_


def music_tag(vol):
    """Piste musique : étouffée (passe-bas) pendant « l'argent part », grande ouverte au drop, plus basse sous la voix,
    pleine sur la carte finale. Un creux à 2,6 kHz laisse passer la voix."""
    R = reveal_time()
    end_vo = START[LAST] + DUR[LAST] - 0.1
    q = "&quot;"
    lanes = {"version": 1, "lanes": [
        {"target": "volume", "points": [
            {"t": 0, "v": 0.55}, {"t": round(R - 0.08, 3), "v": 0.62}, {"t": round(R + 0.02, 3), "v": 0.9},
            {"t": round(R + 1.4, 3), "v": 0.42}, {"t": round(end_vo, 3), "v": 0.42}, {"t": round(end_vo + 0.45, 3), "v": 1},
            {"t": TOTAL, "v": 1}]},
        {"target": "fx.lp.frequency", "points": [
            {"t": 0, "v": 520}, {"t": round(R - 2.0, 3), "v": 620, "curve": 0.7}, {"t": round(R - 0.06, 3), "v": 3600},
            {"t": round(R, 3), "v": 20000}, {"t": TOTAL, "v": 20000}]}]}
    chain = {"version": 1, "nodes": [
        {"type": "lowpass", "id": "lp", "label": "Musique étouffée avant le drop", "params": {"frequency": 20000}},
        {"type": "peaking", "id": "bas", "label": "Moins de bas-médiums sous la voix", "params": {"frequency": 300, "gain": -2.5, "q": 1}},
        {"type": "peaking", "id": "voix", "label": "Place pour la voix", "params": {"frequency": 2600, "gain": -4, "q": 0.8}},
        {"type": "limiter", "id": "lim", "label": "Pas de saturation", "params": {"limit": -2}}]}
    a = json.dumps(lanes, separators=(",", ":")).replace('"', q)
    c = json.dumps(chain, separators=(",", ":"), ensure_ascii=False).replace('"', q)
    return (f'      <audio id="music" class="clip" src="{MUSIC}" data-start="0" data-duration="{TOTAL}" data-track-index="6" '
            f'data-volume="{vol}" data-fade-out="1.3" data-fx-chain="{c}" data-automation="{a}"></audio>')


# ------------------------------------------------------------------ index.html (scènes + son)
def index(phone_start, phone_dur, music_vol=0.3):
    hosts = []
    for k, s in enumerate(SCENES):
        hosts.append(f'      <div id="{s}" class="clip" data-composition-id="{s}" data-composition-src="compositions/{s}.html" '
                     f'data-start="{B[s]:.3f}" data-duration="{SPAN[s]:.3f}" data-track-index="1" data-track-kind="graphics" '
                     f'data-width="{W}" data-height="{H}" style="z-index:{30 if s == "s8" else k + 1}"></div>')
    hosts.append(f'      <div id="phone" class="clip" data-composition-id="phone3d" data-composition-src="compositions/phone3d.html" '
                 f'data-start="{phone_start:.3f}" data-duration="{phone_dur:.3f}" data-track-index="2" data-track-kind="graphics" '
                 f'data-width="{W}" data-height="{H}" style="z-index:20"></div>')
    vo = [f'      <audio id="vo{i[1:]}" class="clip" src="assets/voice/{i}.wav" data-start="{START[i]:.3f}" '
          f'data-duration="{DUR[i]:.3f}" data-track-index="5" data-volume="1"></audio>' for i in ORDER]
    fx_list = [
        ("w1", "sfx_001", A("l02", "shawarma", 0.0) - 0.05, 0.3), ("w2", "sfx_002", A("l02", "barbier", 0.32) - 0.05, 0.3),
        ("w3", "sfx_001", A("l02", "baskets", 0.78) - 0.05, 0.3), ("w4", "sfx_002", A("l03", "part", 0.72), 0.45),
        ("w5", "sfx_001", START["l04"] - 0.05, 0.25),
        ("riser", "riser", reveal_time() - 2.16, 0.32), ("boom", "impact", reveal_time() - 0.42, 0.75),
        ("w6", "sfx_002", B["s3"], 0.35),
        ("p2", "sfx_003", A("l07", "vendeur", 0.53) + 0.95, 0.55), ("w8", "sfx_002", B["s4"] + 0.4, 0.4),
        ("ching", "sfx_004", B["s4"] + 1.32, 0.5), ("w9", "sfx_001", B["s5"] + 0.1, 0.35),
        ("w10", "sfx_002", B["s6"], 0.35), ("w11", "sfx_001", B["s7"] + 0.3, 0.3),
        ("p3", "sfx_003", A(BONUS, "cinq", 0.4) - 0.08, 0.55), ("p4", "sfx_003", B["s8"] + 0.47, 0.6),
    ]
    fxd = {f: round(duration(f"{D}/assets/audio/{f}.mp3") - 0.01, 2) for f in {x[1] for x in fx_list}}
    fx = [f'      <audio id="fx-{n}" class="clip" src="assets/audio/{f}.mp3" data-start="{max(0, t):.3f}" '
          f'data-duration="{fxd[f] if f in ("riser", "impact") else min(1.6, fxd[f])}" '
          f'data-track-index="{9 if f == "riser" else 10 if f == "impact" else 7 + k % 2}" '
          f'data-volume="{v}"></audio>' for k, (n, f, t, v) in enumerate(fx_list)]
    return f"""<!doctype html>
<html lang="fr">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{ --ground: {GROUND}; --ink: {INK}; --font-display: Outfit, sans-serif; }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: var(--ground); }}
      #root {{ width: 100%; height: 100%; position: relative; font-family: var(--font-display); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}

      <!-- Voix off -->
{chr(10).join(vo)}

      <!-- Musique -->
{music_tag(music_vol)}

      <!-- Effets -->
{chr(10).join(fx)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


MUSIC_VOL = None


def write_all(scenes):
    os.makedirs(f"{OUT}/compositions", exist_ok=True)
    for name, fn in scenes:
        with open(f"{OUT}/compositions/{name}.html", "w", encoding="utf-8") as f:
            f.write(fn())
    ph, ps, pd = phone3d()
    with open(f"{OUT}/compositions/phone3d.html", "w", encoding="utf-8") as f:
        f.write(ph)
    vol = MUSIC_VOL
    if OUT == D or vol is None:
        vol, segs, lufs_ = build_music()
        print(f"musique : {lufs_:.1f} LUFS, volume {vol}, segments {segs}")
    with open(f"{OUT}/index.html", "w", encoding="utf-8") as f:
        f.write(index(ps, pd, vol))
    print(f"{W}x{H} | durée totale", TOTAL, "s | scènes", {k: round(v, 2) for k, v in B.items()})


if __name__ == "__main__":
    write_all([("s1", s1), ("s2", s2), ("s3", s3), ("s4", s4), ("s5", s5), ("s6", s6), ("s7", s7), ("s8", s8)])
