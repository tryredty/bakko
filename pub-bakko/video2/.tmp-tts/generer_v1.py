"""Vidéo 2 « C'est quoi le piège ? » : écrit index.html et compositions/*.html à partir de audio_meta.json.

Chaque texte tombe sur le mot prononcé (temps mot à mot de realigner.py).
    python generer.py
Chiffres réels (stats du site, relevés au moment du montage) : INSCRITS, ZONES ci-dessous.
"""
import json
import os
import subprocess

D = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
GREEN, INK, GROUND, MUTED, GOLD, RED = "#00D26A", "#0F172A", "#F8FAFC", "#64748B", "#FACC15", "#EF4444"

# Relevé du 15 déc. 2026 sur l'API stats du site (realSignups, remaining, zones).
INSCRITS, RESTANT, PLACES = 276, 224, 500
ZONES = [("Adidogomé", 41), ("Agoè", 39), ("Hédzranawoé", 18), ("Vakpossito", 14),
         ("Campus UL", 12), ("Avedji", 12), ("Tokoin", 10)]

GAP0 = 0.20     # la voix démarre à 0,20 s
DROP = 19.70    # le drop de la musique (musique.wav) : « Déjà » tombe dessus
TOTAL = 29.6


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout.strip())


meta = json.load(open(os.path.join(D, "audio_meta.json"), encoding="utf-8"))
VO = {v["id"]: v for v in meta["voices"]}
ST, DUR = {}, {}
t = GAP0
for v in meta["voices"]:
    DUR[v["id"]] = duration(os.path.join(D, v["path"]))
    if v["id"] == "l09":
        assert DROP >= t, (DROP, t)
        t = DROP
    ST[v["id"]] = t
    t += DUR[v["id"]]
VOICE_END = t


def w(lid, i, frac=0.0):
    """Temps absolu du mot i de la ligne lid (frac : fraction de sa durée)."""
    x = VO[lid]["words"][i]
    return ST[lid] + x["start"] + frac * (x["end"] - x["start"])


SCENES = [("s1", 0.0, ST["l03"]), ("s2", ST["l03"], ST["l04"]), ("s3", ST["l04"], ST["l05"]),
          ("s4", ST["l05"], ST["l07"]), ("s5", ST["l07"], ST["l09"]), ("s6", ST["l09"], ST["l10"]),
          ("s7", ST["l10"], ST["l11"]), ("s8", ST["l11"], TOTAL)]
S0 = {s: a for s, a, b in SCENES}


def L(s, t_abs):
    return round(t_abs - S0[s], 3)


# ------------------------------------------------------------------ CSS et petits outils
def base_css(bg):
    return f"""
  #root {{ position:absolute; inset:0; overflow:hidden; font-family: Outfit, sans-serif; color:{INK}; background:{bg}; }}
  .stage {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; }}
  .abs {{ position:absolute; }}
  .t {{ position:absolute; left:130px; font-weight:900; letter-spacing:-.045em; line-height:.92; white-space:nowrap; }}
  .k {{ position:absolute; left:130px; font-weight:800; letter-spacing:-.02em; white-space:nowrap; }}
  .hl {{ background:{GREEN}; padding:0 .12em; border-radius:.12em; box-decoration-break:clone; -webkit-box-decoration-break:clone; }}
  .card {{ position:absolute; background:#fff; border-radius:40px; box-shadow:0 24px 40px rgba(15,23,42,.18); }}
  .receipt {{ position:absolute; background:linear-gradient(180deg,#FFFFFF 0%,#F4F4EF 100%); color:#1F2937;
              font-family:'JetBrains Mono', monospace; padding:34px 34px 46px; box-shadow:0 24px 40px rgba(15,23,42,.24); }}
  .receipt .hd {{ text-align:center; font-weight:800; font-size:34px; letter-spacing:.06em; }}
  .receipt .sub {{ text-align:center; font-size:24px; color:#6B7280; margin-top:4px; }}
  .receipt .rule {{ border-top:3px dashed #CBD5E1; margin:18px 0; }}
  .receipt .row {{ display:flex; justify-content:space-between; font-size:28px; line-height:1.55; }}
  .receipt .tot {{ display:flex; justify-content:space-between; font-size:34px; font-weight:800; }}
  .chip {{ position:absolute; background:#fff; color:{INK}; border-radius:18px; padding:10px 22px; font-size:36px; font-weight:800;
           letter-spacing:-.02em; white-space:nowrap; box-shadow:0 10px 22px rgba(15,23,42,.14); }}
  .coin {{ position:absolute; width:96px; height:96px; filter:drop-shadow(0 10px 14px rgba(15,23,42,.3)); }}
"""


def scene(sid, bg, body, js, css=""):
    return f"""<template>
<style>{base_css(bg)}{css}</style>
<div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}">
<div id="{sid}-stage" class="stage">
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


def hide(sels):
    return f'  gsap.set({json.dumps(sels)}, {{ opacity: 0 }});\n'


def swap_in(sel, t, dur=0.2):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, x: -34, filter: "blur(10px)" }}, '
            f'{{ opacity: 1, x: 0, filter: "blur(0px)", duration: {dur}, ease: "power3.out" }}, {t:.3f});\n')


def swap_out(sel, t, dur=0.12):
    return f'  tl.to("{sel}", {{ opacity: 0, filter: "blur(10px)", duration: {dur}, ease: "power2.in" }}, {t:.3f});\n'


def rise_in(sel, t, dist=40, dur=0.4):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, y: {dist} }}, '
            f'{{ opacity: 1, y: 0, duration: {dur}, ease: "expo.out" }}, {t:.3f});\n')


def pop_in(sel, t, dur=0.38, s0=0.4, ease="back.out(2.4)"):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, scale: {s0} }}, '
            f'{{ opacity: 1, scale: 1, duration: {dur}, ease: "{ease}" }}, {t:.3f});\n')


def slam(sel, t, s0=2.4, dur=0.12, rot=0):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, scale: {s0}, rotation: {rot} }}, '
            f'{{ opacity: 1, scale: 1, rotation: {rot}, duration: {dur}, ease: "power4.in" }}, {t - dur:.3f});\n')


def shake(sel, t, amp=12, dur=0.28):
    ks = [amp, -0.8 * amp, 0.55 * amp, -0.35 * amp, 0.15 * amp, 0]
    frames = ", ".join(f'{{ x: {k:.1f}, y: {(-k * 0.5 if i % 2 else k * 0.4):.1f}, duration: {dur / len(ks):.3f}, ease: "sine.inOut" }}'
                       for i, k in enumerate(ks))
    return f'  tl.to("{sel}", {{ keyframes: [{frames}] }}, {t:.3f});\n'


def captions(items):
    """items : (sel, t_in) ; chaque légende sort juste avant l'entrée de la suivante."""
    js = ""
    for i, (sel, t_in) in enumerate(items):
        js += swap_in(sel, t_in)
        if i + 1 < len(items):
            js += swap_out(sel, items[i + 1][1] - 0.07)
    return js


# ------------------------------------------------------------------ objets
def trap(p, left, top, bait=True):
    """Tapette à souris en bois vue en 3D (base inclinée de 52°), armée : le marteau en acier est rabattu à gauche.
    Le marteau pivote vraiment autour de sa charnière (rotationY) quand elle se referme."""
    bill_html = (f'<img id="{p}-bill" src="assets/img/billets/billet-1000.png" alt="Billet de 1 000 F CFA" '
                 f'style="position:absolute;left:400px;top:96px;width:320px;height:165px">' if bait else "")
    coils = "".join(f'<ellipse cx="{22}" cy="{12 + i * 11}" rx="20" ry="7"/>' for i in range(6))
    return f"""<div id="{p}" class="abs" data-layout-ignore style="left:{left}px;top:{top}px;width:820px;height:560px;perspective:1500px;perspective-origin:50% -10%">
    <div id="{p}-shadow" class="abs" style="left:70px;top:330px;width:700px;height:160px;border-radius:50%;background:rgba(15,23,42,.30);filter:blur(28px)"></div>
    <div class="abs" style="left:30px;top:60px;width:760px;height:380px;transform-style:preserve-3d;transform:rotateX(52deg) rotateZ(-7deg)">
      <div class="abs" style="left:0;top:0;width:760px;height:380px;border-radius:16px;
           background:repeating-linear-gradient(180deg,rgba(133,77,14,.13) 0 2px,transparent 2px 17px),
                      repeating-linear-gradient(176deg,rgba(133,77,14,.07) 0 1px,transparent 1px 7px),
                      linear-gradient(180deg,#F3D3A0 0%,#E3B576 100%)"></div>
      <div class="abs" style="left:0;top:380px;width:760px;height:40px;border-radius:0 0 12px 12px;transform-origin:50% 0;transform:rotateX(-90deg);
           background:linear-gradient(180deg,#C98F4B,#A66E30)"></div>
      <div class="abs" style="left:470px;top:150px;width:130px;height:84px;border-radius:12px;transform:translateZ(2px);
           background:linear-gradient(135deg,#F1F5F9,#94A3B8);box-shadow:inset 0 -4px 0 rgba(15,23,42,.18)"></div>
      <div id="{p}-billw" class="abs" style="left:0;top:0;width:760px;height:380px;transform:translateZ(4px) rotateZ(-6deg)">{bill_html}</div>
      <div class="abs" style="left:372px;top:30px;width:16px;height:320px;border-radius:8px;transform:translateZ(3px);background:linear-gradient(90deg,#64748B,#CBD5E1,#64748B)"></div>
      <svg class="abs" width="44" height="90" style="left:358px;top:44px;transform:translateZ(6px)"><g fill="none" stroke="#94A3B8" stroke-width="5">{coils}</g></svg>
      <svg class="abs" width="44" height="90" style="left:358px;top:246px;transform:translateZ(6px)"><g fill="none" stroke="#94A3B8" stroke-width="5">{coils}</g></svg>
      <div id="{p}-ham" class="abs" style="left:50px;top:48px;width:330px;height:284px">
        <svg width="330" height="284" viewBox="0 0 330 284" style="overflow:visible">
          <defs><linearGradient id="{p}-st" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#F8FAFC"/><stop offset=".45" stop-color="#94A3B8"/><stop offset="1" stop-color="#334155"/></linearGradient></defs>
          <path d="M330 18 H20 V266 H330" fill="none" stroke="url(#{p}-st)" stroke-width="17" stroke-linejoin="round" stroke-linecap="round"/>
        </svg>
      </div>
      <div id="{p}-bar" class="abs" style="left:62px;top:186px;width:470px;height:9px;border-radius:5px;background:linear-gradient(180deg,#E2E8F0,#64748B)"></div>
    </div>
  </div>"""


def trap_js(p, t_snap):
    """Le marteau part 0,09 s avant le mot et claque dessus, rebondit, la tapette saute."""
    return (f'  gsap.set("#{p}-ham", {{ transformOrigin: "100% 50% 0", z: 6, rotationY: 0 }});\n'
            f'  gsap.set("#{p}-bar", {{ transformOrigin: "100% 50%", z: 9 }});\n'
            f'  tl.to("#{p}-bar", {{ rotation: -24, opacity: 0, duration: 0.08, ease: "power2.in" }}, {t_snap - 0.1:.3f});\n'
            f'  tl.to("#{p}-ham", {{ rotationY: 180, duration: 0.09, ease: "power4.in" }}, {t_snap - 0.09:.3f});\n'
            f'  tl.to("#{p}-ham", {{ rotationY: 166, duration: 0.07, ease: "power2.out" }}, {t_snap:.3f});\n'
            f'  tl.to("#{p}-ham", {{ rotationY: 180, duration: 0.16, ease: "bounce.out" }}, {t_snap + 0.07:.3f});\n'
            f'  tl.to("#{p}", {{ y: -30, duration: 0.07, ease: "power2.out" }}, {t_snap:.3f});\n'
            f'  tl.to("#{p}", {{ y: 0, duration: 0.3, ease: "bounce.out" }}, {t_snap + 0.07:.3f});\n'
            f'  tl.to("#{p}-bill", {{ rotation: 4, scale: 0.97, duration: 0.12, ease: "power2.out" }}, {t_snap:.3f});\n')


def logo_tile(id_, left, top, size, extra=""):
    pad = round(size * 0.14)
    return (f'<div id="{id_}" class="abs" style="left:{left}px;top:{top}px;width:{size}px;height:{size}px;border-radius:{round(size * 0.27)}px;'
            f'background:#fff;box-shadow:0 20px 40px rgba(15,23,42,.2);{extra}">'
            f'<img src="assets/img/logo.svg" alt="Logo Bakko" style="position:absolute;left:{pad}px;top:{pad}px;width:{size - 2 * pad}px;height:{size - 2 * pad}px"></div>')


def coin(id_, left, top, size=96):
    return (f'<img id="{id_}" class="coin" data-layout-ignore src="assets/img/billets/piece-500.png" alt="Pièce de 500 F CFA" '
            f'style="left:{left}px;top:{top}px;width:{size}px;height:{size}px">')


def cash(id_, left, top, w=380):
    """Éventail de vrais billets : 10 000 et 5 000 F debout derrière, 1 000 F devant."""
    h, ph = round(w * 0.5), round(w * 0.85)
    return f"""<div id="{id_}" class="abs" data-layout-ignore style="left:{left}px;top:{top}px;width:{w}px;height:{h}px;filter:drop-shadow(0 22px 30px rgba(15,23,42,.3))">
      <img src="assets/img/billets/billet-10000.png" alt="" style="position:absolute;left:{round(w * 0.06)}px;top:{-round(w * 0.55)}px;height:{ph}px;transform:rotate(-12deg)">
      <img src="assets/img/billets/billet-5000.png" alt="" style="position:absolute;left:{round(w * 0.47)}px;top:{-round(w * 0.58)}px;height:{ph}px;transform:rotate(9deg)">
      <img src="assets/img/billets/billet-1000.png" alt="Billets en francs CFA" style="position:absolute;left:0;top:0;width:{w}px;transform:rotate(-3deg)">
    </div>"""


SHOP = f"""<svg width="320" height="300" viewBox="0 0 320 300">
  <rect x="18" y="78" width="284" height="212" rx="8" fill="#FFF7ED"/>
  <g>{''.join(f'<rect x="{i * 40}" y="44" width="40" height="64" fill="{GREEN if i % 2 == 0 else "#FFFFFF"}"/>' for i in range(8))}</g>
  <g>{''.join(f'<circle cx="{20 + i * 40}" cy="108" r="20" fill="{GREEN if i % 2 == 0 else "#FFFFFF"}"/>' for i in range(8))}</g>
  <rect x="0" y="40" width="320" height="8" rx="4" fill="#0B9F52"/>
  <rect x="62" y="0" width="196" height="40" rx="10" fill="{INK}"/>
  <text x="160" y="29" text-anchor="middle" font-family="Outfit" font-weight="900" font-size="25" fill="#fff" letter-spacing="3">BOUTIQUE</text>
  <rect x="38" y="146" width="138" height="104" rx="8" fill="#DBEAFE"/>
  <rect x="38" y="196" width="138" height="5" fill="#93C5FD"/>
  <rect x="52" y="166" width="22" height="30" rx="3" fill="#F97316"/><rect x="82" y="172" width="18" height="24" rx="3" fill="{GREEN}"/>
  <rect x="108" y="160" width="26" height="36" rx="3" fill="#EF4444"/><rect x="142" y="170" width="20" height="26" rx="3" fill="#FACC15"/>
  <rect x="56" y="214" width="30" height="30" rx="3" fill="#A855F7"/><rect x="96" y="220" width="24" height="24" rx="3" fill="#0EA5E9"/>
  <rect x="130" y="212" width="32" height="32" rx="3" fill="#F97316"/>
  <rect x="196" y="146" width="88" height="144" rx="6" fill="{INK}"/>
  <circle cx="270" cy="222" r="6" fill="#FACC15"/>
  <rect x="18" y="282" width="284" height="10" rx="4" fill="#CBD5E1"/>
</svg>"""


# ------------------------------------------------------------------ s1 : la question + la tapette armée (image 0 = vignette)
def s1():
    s = "s1"
    t_snap = L(s, w("l01", 3))
    t_l02 = L(s, ST["l02"])
    body = f"""
  {trap("s1-trap", 130, 930)}
  <div id="s1-bub" class="abs" style="left:110px;top:300px;width:860px;padding:38px 52px 46px;background:#fff;border-radius:48px;box-shadow:0 24px 40px rgba(15,23,42,.18)">
    <svg class="abs" width="80" height="48" style="left:72px;bottom:-40px"><path d="M0 0 H80 L10 48 Z" fill="#fff"/></svg>
    <div style="display:flex;align-items:center;gap:18px;font-size:34px;font-weight:700;color:{MUTED};letter-spacing:-.01em">
      <svg width="58" height="58" viewBox="0 0 58 58"><circle cx="29" cy="29" r="29" fill="#E2E8F0"/><circle cx="29" cy="23" r="10" fill="#94A3B8"/><path d="M11 49 C14 37 44 37 47 49" fill="#94A3B8"/></svg>
      Un commentaire</div>
    <div style="margin-top:18px;font-size:124px;font-weight:900;letter-spacing:-.045em;line-height:.92;white-space:nowrap">C'est quoi<br>le piège ?</div>
  </div>
  <div id="s1-r" class="t" style="top:770px;font-size:84px">T'as raison<br>de te méfier.</div>
"""
    js = hide(["#s1-r"])
    js += f'  tl.fromTo("#s1-bub", {{ scale: 0.97, transformOrigin: "20% 100%" }}, {{ scale: 1, duration: 0.5, ease: "power2.out" }}, 0);\n'
    js += f'  tl.fromTo("#s1-trap", {{ scale: 1 }}, {{ scale: 1.035, duration: {t_snap:.3f}, ease: "sine.in" }}, 0);\n'
    js += trap_js("s1-trap", t_snap)
    js += shake("#s1-stage", t_snap, 12)
    js += rise_in("#s1-r", t_l02, 30, 0.35)
    return scene(s, GREEN, body, js)


# ------------------------------------------------------------------ s2 : jamais un seul franc (tampon JAMAIS)
def s2():
    s = "s2"
    t_logo = L(s, w("l03", 1)) - 0.12
    t_tu, t_jam, t_un, t_dep = L(s, w("l03", 2)), L(s, w("l03", 5)), L(s, w("l03", 6)), L(s, w("l03", 4))
    t_stamp = L(s, w("l03", 9))
    body = f"""
  <div id="s2-logo" class="abs" style="left:130px;top:296px;display:flex;align-items:center;gap:24px">
    <img src="assets/img/logo.svg" alt="Logo Bakko" style="width:132px;height:132px">
    <span style="font-size:136px;font-weight:900;letter-spacing:-.05em;line-height:1">bakko</span></div>
  <div id="s2-c1" class="t" style="top:500px;font-size:120px">Tu ne déposes</div>
  <div id="s2-c2" class="t" style="top:486px;font-size:156px"><span class="hl">jamais</span></div>
  <div id="s2-c3" class="t" style="top:500px;font-size:120px">un seul franc.</div>
  <div id="s2-card" class="card" style="left:130px;top:690px;width:650px;height:520px;border:3px solid #E2E8F0">
    <div style="position:absolute;left:52px;top:44px;font-size:44px;font-weight:700;color:{MUTED}">Dépôt à faire</div>
    <div style="position:absolute;left:46px;top:116px;font-size:300px;font-weight:900;letter-spacing:-.06em;line-height:1">0 F</div>
  </div>
  <div id="s2-stamp" class="abs" data-layout-allow-overlap style="left:214px;top:1062px;padding:6px 30px 10px;border:12px solid #00A855;border-radius:24px;
       color:#00A855;font-size:112px;font-weight:900;letter-spacing:.01em;line-height:1;background:rgba(255,255,255,.55)">JAMAIS</div>
"""
    js = hide(["#s2-logo", "#s2-c1", "#s2-c2", "#s2-c3", "#s2-card", "#s2-stamp"])
    js += pop_in("#s2-logo", max(0.0, t_logo), 0.42, 0.55)
    js += captions([("#s2-c1", t_tu), ("#s2-c2", t_jam), ("#s2-c3", t_un)])
    js += rise_in("#s2-card", 0.1, 80, 0.45)
    js += slam("#s2-stamp", t_stamp, 2.4, 0.12, -11)
    js += shake("#s2-stage", t_stamp, 14)
    return scene(s, GROUND, body, js)


# ------------------------------------------------------------------ s3 : même prix, même en espèces
def s3():
    s = "s3"
    t0 = 0.0
    t_hab, t_prix, t_esp = L(s, w("l04", 2)), L(s, w("l04", 5)), L(s, w("l04", 7))
    t_cash = L(s, w("l04", 9))
    body = f"""
  <div id="s3-c1" class="t" style="top:300px;font-size:150px">Tu paies</div>
  <div id="s3-c2" class="t" style="top:316px;font-size:92px">comme d'habitude.</div>
  <div id="s3-c3" class="t" style="top:300px;font-size:150px">Même prix.</div>
  <div id="s3-c4" class="t" style="top:300px;font-size:96px">Même<br>en espèces.</div>
  <div id="s3-rec" class="receipt" data-layout-ignore style="left:130px;top:540px;width:470px">
    <div class="hd">SHAWARMA</div><div class="sub">Lomé · comptoir</div>
    <div class="rule"></div>
    <div class="row"><span>1 x Shawarma</span><span>1 500</span></div>
    <div class="row"><span>1 x Sucrerie</span><span>300</span></div>
    <div class="rule"></div>
    <div class="tot"><span>TOTAL</span><span>1 800 F</span></div>
    <div class="sub" style="margin-top:14px">Merci, à bientôt !</div>
  </div>
  <div id="s3-tag" class="chip" style="left:440px;top:930px;background:{INK};color:#fff;font-size:40px">Prix normal ✓</div>
  {cash("s3-cash", 628, 760, 320)}
  <div id="s3-chips" class="abs" style="left:130px;top:1110px;display:flex;gap:14px">
    <div id="s3-k1" class="chip" style="position:relative">Espèces</div>
    <div id="s3-k2" class="chip" style="position:relative">Mixx by Yas</div>
    <div id="s3-k3" class="chip" style="position:relative">Flooz</div>
  </div>
"""
    js = hide(["#s3-c2", "#s3-c3", "#s3-c4", "#s3-tag", "#s3-cash", "#s3-k1", "#s3-k2", "#s3-k3"])
    js += '  gsap.set("#s3-rec", { clipPath: "inset(0% 0% 100% 0%)" });\n'
    js += f'  tl.to("#s3-rec", {{ clipPath: "inset(0% 0% 0% 0%)", duration: 0.7, ease: "steps(14)" }}, 0.05);\n'
    js += f'  tl.set("#s3-c1", {{ opacity: 1 }}, 0);\n'
    js += swap_out("#s3-c1", t_hab - 0.07) + swap_in("#s3-c2", t_hab)
    js += swap_out("#s3-c2", t_prix - 0.07) + swap_in("#s3-c3", t_prix)
    js += swap_out("#s3-c3", t_esp - 0.07) + swap_in("#s3-c4", t_esp)
    js += slam("#s3-tag", t_prix + 0.12, 1.8, 0.12, 6)
    js += (f'  tl.fromTo("#s3-cash", {{ opacity: 0, y: 260, rotation: -14 }}, '
           f'{{ opacity: 1, y: 0, rotation: 0, duration: 0.34, ease: "back.out(1.6)" }}, {t_cash - 0.2:.3f});\n')
    for i in range(3):
        js += pop_in(f"#s3-k{i + 1}", t_hab + 0.1 + i * 0.12, 0.32, 0.5)
    js += f'  tl.to("#s3-k1", {{ scale: 1.14, duration: 0.1, yoyo: true, repeat: 1, ease: "power1.out" }}, {t_cash:.3f});\n'
    return scene(s, GREEN, body, js)


# ------------------------------------------------------------------ s4 : le vendeur paie Bakko, Bakko t'en reverse une grande partie
def s4():
    s = "s4"
    t_vend, t_paie, t_pour = L(s, w("l05", 2)), L(s, w("l05", 4)), L(s, w("l05", 6))
    t_rev, t_gp, t_dir, t_tel = L(s, w("l06", 2)), L(s, w("l06", 4)), L(s, w("l06", 7)), L(s, w("l06", 10))
    body = f"""
  <div id="s4-c1" class="t" style="top:300px;font-size:150px">Le vendeur</div>
  <div id="s4-c2" class="t" style="top:300px;font-size:150px">paie Bakko.</div>
  <div id="s4-c3" class="t" style="top:300px;font-size:100px">pour t'avoir<br>comme client.</div>
  <div id="s4-c4" class="t" style="top:300px;font-size:84px">Bakko t'en reverse<br><span id="s4-c5" class="hl">une grande partie</span></div>
  <div id="s4-c6" class="t" style="top:300px;font-size:100px">direct sur ton<br>téléphone !</div>
  <div id="s4-shop" class="abs" data-layout-ignore style="left:120px;top:540px;width:320px;height:300px">{SHOP}</div>
  <div id="s4-l1" class="k" style="left:150px;top:858px;font-size:40px;color:{MUTED}">Le vendeur</div>
  {logo_tile("s4-tile", 572, 570, 230)}
  <div id="s4-l2" class="k" style="left:640px;top:808px;font-size:40px;color:{MUTED}">Bakko</div>
  <svg id="s4-arrow" class="abs" data-layout-ignore width="150" height="40" style="left:440px;top:668px"><path d="M4 20 H130" stroke="{INK}" stroke-width="6" stroke-dasharray="12 10" stroke-linecap="round"/><path d="M120 6 L144 20 L120 34" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>
  <div id="s4-com" class="k" style="left:430px;top:612px;font-size:32px;color:{MUTED}">commission</div>
  {coin("s4-p0", 300, 700)}{coin("s4-p1", 300, 700)}{coin("s4-p2", 300, 700)}
  <div id="s4-notif" class="card" style="left:120px;top:990px;width:660px;height:230px;border-radius:44px">
    <div style="position:absolute;left:34px;top:32px;display:flex;align-items:center;gap:16px;font-size:30px;font-weight:700;color:{MUTED}">
      <img src="assets/img/logo.svg" alt="" style="width:56px;height:56px">bakko · maintenant</div>
    <div style="position:absolute;left:34px;top:112px;font-size:50px;font-weight:900;letter-spacing:-.03em">Cashback reçu</div>
    <div id="s4-amt" style="position:absolute;right:34px;top:96px;font-size:76px;font-weight:900;letter-spacing:-.04em;background:{GREEN};border-radius:20px;padding:0 18px">+75 F</div>
    <div style="position:absolute;left:34px;top:178px;font-size:28px;font-weight:600;color:{MUTED}">montant d'exemple</div>
  </div>
"""
    js = hide(["#s4-c2", "#s4-c3", "#s4-c4", "#s4-c5", "#s4-c6", "#s4-shop", "#s4-l1", "#s4-tile", "#s4-l2", "#s4-arrow",
               "#s4-com", "#s4-p0", "#s4-p1", "#s4-p2", "#s4-notif", "#s4-amt"])
    js += captions([("#s4-c1", 0.02), ("#s4-c2", t_paie), ("#s4-c3", t_pour), ("#s4-c4", t_rev - 0.16), ("#s4-c6", t_dir)])
    js += f'  tl.fromTo("#s4-c5", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.22, ease: "power3.out" }}, {t_gp - 0.05:.3f});\n'
    js += pop_in("#s4-shop", 0.0, 0.4, 0.6) + rise_in("#s4-l1", 0.1, 20, 0.3)
    js += pop_in("#s4-tile", t_paie - 0.3, 0.4, 0.5) + rise_in("#s4-l2", t_paie - 0.2, 20, 0.3)
    js += rise_in("#s4-arrow", t_paie, 0, 0.25) + rise_in("#s4-com", t_paie + 0.05, 10, 0.25)
    # trois pièces : boutique -> Bakko (la commission)
    for i in range(3):
        ti = t_paie + 0.05 + i * 0.09
        js += f'  tl.set("#s4-p{i}", {{ opacity: 1 }}, {ti:.3f});\n'
        js += (f'  tl.fromTo("#s4-p{i}", {{ x: 0, y: 0, rotation: 0 }}, {{ keyframes: [{{ x: 160, y: -110, duration: 0.22, ease: "power1.out" }}, '
               f'{{ x: {452 + i * 20}, y: {14 + i * 12}, rotation: {200 + i * 40}, duration: 0.24, ease: "power1.in" }}] }}, {ti:.3f});\n')
    js += f'  tl.to("#s4-tile", {{ scale: 1.08, duration: 0.08, yoyo: true, repeat: 1, ease: "power1.out" }}, {t_paie + 0.5:.3f});\n'
    # notification puis deux pièces sur trois descendent vers toi (une grande partie), une reste chez Bakko
    js += f'  tl.fromTo("#s4-notif", {{ opacity: 0, y: -60 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }}, {t_rev - 0.3:.3f});\n'
    for i in range(2):
        ti = t_rev + i * 0.1
        js += (f'  tl.to("#s4-p{i}", {{ keyframes: [{{ x: {300 + i * 40}, y: 140, duration: 0.2, ease: "power1.out" }}, '
               f'{{ x: {380 + i * 50}, y: 360, rotation: 520, scale: 0.8, duration: 0.25, ease: "power2.in" }}, '
               f'{{ opacity: 0, duration: 0.05 }}] }}, {ti:.3f});\n')
    js += pop_in("#s4-amt", t_rev + 0.5, 0.35, 0.3)
    js += f'  tl.to("#s4-notif", {{ scale: 1.045, duration: 0.09, yoyo: true, repeat: 3, ease: "sine.inOut" }}, {t_tel:.3f});\n'
    return scene(s, GROUND, body, js)


# ------------------------------------------------------------------ s5 : le vrai piège (fond encre)
def s5():
    s = "s5"
    t_snap = L(s, w("l07", 2))
    t_l08, t_tous, t_sans, t_rien = L(s, ST["l08"]), L(s, w("l08", 3)), L(s, w("l08", 6)), L(s, w("l08", 8))
    rows = [("Shawarma", "−1 500"), ("Zém", "−500"), ("Crédit", "−1 000"), ("Pagne", "−6 000"), ("Coiffeur", "−1 500")]
    rows_html = "".join(f'<div id="s5-r{i}" class="row"><span>{a}</span><span>{b}</span></div>' for i, (a, b) in enumerate(rows))
    body = f"""
  <div id="s5-c1" class="t" style="top:300px;font-size:180px;color:#fff">Le vrai<br>piège ?</div>
  <div id="s5-c2" class="t" style="top:300px;font-size:112px;color:#fff">Dépenser tous<br>les jours…</div>
  <div id="s5-c3" class="t" style="left:146px;top:300px;font-size:112px;color:#fff">…sans rien<br>récupérer.</div>
  {trap("s5-trap", 130, 700)}
  <div id="s5-rec" class="receipt" data-layout-ignore style="left:170px;top:560px;width:610px">
    <div class="hd">TA SEMAINE</div><div class="sub">exemple</div>
    <div class="rule"></div>
    {rows_html}
    <div class="rule"></div>
    <div id="s5-tot" class="tot"><span>Dépensé</span><span>−10 500 F</span></div>
    <div id="s5-zero" class="tot" style="margin-top:16px;color:{RED};font-size:54px"><span>Récupéré</span><span>0 F</span></div>
  </div>
"""
    js = hide(["#s5-c2", "#s5-c3", "#s5-rec", "#s5-tot", "#s5-zero"] + [f"#s5-r{i}" for i in range(len(rows))])
    js += f'  tl.set("#s5-c1", {{ opacity: 1 }}, 0);\n'
    js += trap_js("s5-trap", t_snap)
    js += shake("#s5-stage", t_snap, 12)
    js += swap_out("#s5-c1", t_l08 - 0.07) + swap_in("#s5-c2", t_l08)
    js += swap_out("#s5-c2", t_sans - 0.07) + swap_in("#s5-c3", t_sans)
    js += f'  tl.to("#s5-trap", {{ y: 700, opacity: 0, duration: 0.35, ease: "power3.in" }}, {t_l08 - 0.1:.3f});\n'
    js += f'  tl.fromTo("#s5-rec", {{ opacity: 0, y: 500 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, {t_l08 + 0.15:.3f});\n'
    step = (t_rien - 0.25 - (t_tous - 0.05)) / (len(rows) + 1)
    for i in range(len(rows)):
        js += f'  tl.fromTo("#s5-r{i}", {{ opacity: 0, x: -14 }}, {{ opacity: 1, x: 0, duration: 0.12, ease: "power2.out" }}, {t_tous - 0.05 + i * step:.3f});\n'
    js += f'  tl.fromTo("#s5-tot", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12 }}, {t_tous - 0.05 + len(rows) * step:.3f});\n'
    js += slam("#s5-zero", t_rien, 1.7, 0.12)
    js += shake("#s5-rec", t_rien, 8, 0.22)
    return scene(s, INK, body, js, "#s5-rec .row { font-size:34px; } #s5-rec .hd { font-size:42px; } #s5-rec .tot { font-size:40px; } #s5-rec .sub { font-size:28px; }")


# ------------------------------------------------------------------ s6 : le drop, 276 inscrits, ton quartier
def s6():
    s = "s6"
    t_q = L(s, w("l09", 8))
    t_lome = L(s, w("l09", 7))
    chips_rows = [ZONES[0:2], ZONES[2:4], ZONES[4:7]]
    chips_html, k = "", 0
    for r, row in enumerate(chips_rows):
        chips_html += f'<div class="abs" style="left:130px;top:{990 + r * 86}px;display:flex;gap:14px">'
        for name, n in row:
            chips_html += (f'<div id="s6-z{k}" class="chip" style="position:relative;font-size:34px;padding:9px 20px">'
                           f'{name} <span style="background:{GREEN};border-radius:10px;padding:0 10px;margin-left:6px">{n}</span></div>')
            k += 1
        chips_html += "</div>"
    body = f"""
  <div id="s6-k" class="k" style="top:300px;font-size:64px">Déjà plus de</div>
  <div id="s6-n" class="t" style="top:368px;font-size:300px;letter-spacing:-.06em">0</div>
  <div id="s6-sub" class="t" style="top:660px;font-size:92px">inscrits à Lomé.</div>
  <div id="s6-q" class="t" style="top:800px;font-size:84px">T'es de quel<br>quartier ?</div>
  {chips_html}
"""
    js = hide(["#s6-q"] + [f"#s6-z{i}" for i in range(len(ZONES))])
    js += f'  tl.fromTo("#s6-stage", {{ scale: 1.14, transformOrigin: "50% 30%" }}, {{ scale: 1, duration: 0.42, ease: "expo.out" }}, 0);\n'
    js += ('  const cnt = { v: 0 };\n'
           f'  tl.to(cnt, {{ v: {INSCRITS}, duration: 0.9, ease: "power2.out", onUpdate: () => {{ document.querySelector("#s6-n").textContent = Math.round(cnt.v); }} }}, 0.0);\n')
    js += rise_in("#s6-q", L(s, w("l09", 8)) - 0.25, 30, 0.3)
    for i in range(len(ZONES)):
        js += pop_in(f"#s6-z{i}", t_lome - 0.1 + i * 0.085, 0.3, 0.3)
        js += f'  tl.set("#s6-z{i}", {{ rotation: {(-3 if i % 2 else 3)} }}, 0);\n'
    return scene(s, GREEN, body, js)


# ------------------------------------------------------------------ s7 : 500 places, 500 F offerts
def s7():
    s = "s7"
    t_seul, t_500f, t_off = L(s, w("l10", 3)), L(s, w("l10", 5)), L(s, w("l10", 8))
    pct = INSCRITS / PLACES
    body = f"""
  <div id="s7-t" class="t" style="top:300px;font-size:156px">500 places</div>
  <div id="s7-s" class="k" style="top:456px;font-size:60px;color:{MUTED}">seulement.</div>
  <div id="s7-bar" class="abs" style="left:130px;top:570px;width:756px;height:46px;border-radius:23px;background:#E2E8F0;overflow:hidden">
    <div id="s7-fill" style="width:100%;height:100%;background:{GREEN};border-radius:23px"></div></div>
  <div id="s7-l1" class="k" style="top:636px;font-size:36px">{INSCRITS} déjà prises</div>
  <div id="s7-l2" class="k" style="left:auto;right:194px;top:636px;font-size:36px;color:{MUTED}">{RESTANT} restantes</div>
  <img id="s7-coin" class="abs" data-layout-ignore src="assets/img/billets/piece-500.png" alt="Pièce de 500 F CFA" style="left:120px;top:730px;width:310px;height:316px;filter:drop-shadow(0 24px 30px rgba(15,23,42,.3))">
  <div id="s7-p" class="t" style="left:462px;top:760px;font-size:104px">+500 F</div>
  <div id="s7-o" class="t" style="left:462px;top:868px;font-size:84px">offerts</div>
  <div id="s7-u" class="k" style="top:1080px;font-size:40px;color:{MUTED}">débloqués à ton 1<sup>er</sup> achat</div>
"""
    js = hide(["#s7-s", "#s7-coin", "#s7-p", "#s7-o", "#s7-u"])
    js += slam("#s7-t", 0.12, 1.6, 0.12)
    js += f'  gsap.set("#s7-fill", {{ transformOrigin: "0% 50%", scaleX: 0 }});\n'
    js += f'  tl.to("#s7-fill", {{ scaleX: {pct:.3f}, duration: 0.8, ease: "power2.out" }}, 0.2);\n'
    js += rise_in("#s7-s", t_seul, 20, 0.3)
    js += (f'  tl.fromTo("#s7-coin", {{ opacity: 0, rotationY: 540, scale: 0.4 }}, '
           f'{{ opacity: 1, rotationY: 0, scale: 1, duration: 0.6, ease: "expo.out" }}, {t_500f - 0.25:.3f});\n')
    js += pop_in("#s7-p", t_500f, 0.35, 0.6)
    js += rise_in("#s7-o", t_off - 0.05, 20, 0.3)
    js += rise_in("#s7-u", t_500f + 0.1, 20, 0.3)
    return scene(s, GROUND, body, js)


# ------------------------------------------------------------------ s8 : réserve ta place sur bakko.win
def s8():
    s = "s8"
    t_ta, t_bk, t_win = L(s, w("l11", 1)), L(s, w("l11", 4)), L(s, w("l11", 6))
    body = f"""
  {logo_tile("s8-logo", 130, 300, 190)}
  <div id="s8-a" class="t" style="top:530px;font-size:150px">Réserve</div>
  <div id="s8-b" class="t" style="top:668px;font-size:150px">ta place.</div>
  <div id="s8-url" class="abs" style="left:130px;top:860px;padding:14px 38px 22px;background:{INK};color:#fff;border-radius:34px;
       font-size:120px;font-weight:900;letter-spacing:-.045em;line-height:1;white-space:nowrap"><span id="s8-u1">bakko</span><span id="s8-u2">.win</span></div>
  <div id="s8-g" class="k" style="top:1050px;font-size:50px">Gratuit · sans dépôt</div>
  <div id="s8-h" class="k" style="top:1120px;font-size:50px">+500 F à ton 1<sup>er</sup> achat</div>
  <div id="s8-c" class="k" style="top:1200px;font-size:38px;color:#064E2B">Ton quartier en commentaire ↓</div>
"""
    js = hide(["#s8-b", "#s8-url", "#s8-u2", "#s8-g", "#s8-h", "#s8-c"])
    js += pop_in("#s8-logo", 0.0, 0.42, 0.5)
    js += f'  tl.fromTo("#s8-a", {{ opacity: 0, x: -34 }}, {{ opacity: 1, x: 0, duration: 0.22, ease: "power3.out" }}, 0.02);\n'
    js += swap_in("#s8-b", t_ta)
    js += pop_in("#s8-url", t_bk - 0.05, 0.32, 0.7, "back.out(2)")
    js += f'  tl.set("#s8-u2", {{ opacity: 1 }}, {t_win - 0.12:.3f});\n'
    js += rise_in("#s8-g", t_win + 0.1, 20, 0.35)
    js += rise_in("#s8-h", t_win + 0.3, 20, 0.35)
    js += rise_in("#s8-c", t_win + 0.5, 20, 0.35)
    return scene(s, GREEN, body, js)


# ------------------------------------------------------------------ index.html : scènes, voix, musique, bruitages
def index():
    hosts = ""
    for i, (s, a, b) in enumerate(SCENES):
        hosts += (f'      <div id="{s}" class="clip" data-composition-id="{s}" data-composition-src="compositions/{s}.html" '
                  f'data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="1" data-track-kind="graphics" '
                  f'data-width="{W}" data-height="{H}" style="z-index:{i + 1}"></div>\n')
    voices = "".join(f'      <audio id="vo{v[1:]}" class="clip" src="assets/voice/{v}.wav" data-start="{ST[v]:.3f}" '
                     f'data-duration="{DUR[v]:.3f}" data-track-index="5" data-volume="1"></audio>\n' for v in ST)
    fx = []

    def sfx(name, f, t, vol, dur, track=7, mstart=None):
        ms = f' data-media-start="{mstart}"' if mstart is not None else ""
        fx.append(f'      <audio id="fx-{name}" class="clip" src="assets/audio/{f}" data-start="{t:.3f}" data-duration="{dur:.3f}"{ms} '
                  f'data-track-index="{track}" data-volume="{vol}"></audio>\n')

    sfx("snap1", "sfx_006.mp3", w("l01", 3) - 0.07, 0.95, 1.0)
    sfx("wh1", "sfx_007.mp3", ST["l03"] - 0.1, 0.45, 0.3, 8)
    sfx("logo", "sfx_004.mp3", w("l03", 1) - 0.1, 0.45, 0.6, 9)
    sfx("stamp", "sfx_005.mp3", w("l03", 9), 0.85, 1.9, 8)
    sfx("wh2", "sfx_007.mp3", ST["l04"] - 0.1, 0.4, 0.3, 9)
    sfx("tag", "sfx_004.mp3", w("l04", 5) + 0.12, 0.4, 0.6, 7)
    sfx("cash", "sfx_007.mp3", w("l04", 9) - 0.18, 0.5, 0.3, 8)
    sfx("chip", "sfx_004.mp3", w("l04", 9) + 0.06, 0.35, 0.6, 9)
    sfx("wh3", "sfx_007.mp3", ST["l05"] - 0.1, 0.4, 0.3, 7)
    sfx("coins", "sfx_007.mp3", w("l05", 4) + 0.05, 0.5, 0.3, 8)
    sfx("ding", "sfx_003.mp3", w("l06", 2) + 0.45, 0.55, 1.2, 9)
    sfx("snap2", "sfx_006.mp3", w("l07", 2) - 0.07, 0.95, 1.0, 7)
    sfx("riser", "riser.mp3", w("l08", 3), 0.3, DROP - w("l08", 3), 10, round(4.97 - (DROP - w("l08", 3)), 3))
    sfx("zero", "sfx_005.mp3", w("l08", 8), 0.6, 1.2, 8)
    sfx("drop", "impact.mp3", DROP, 0.8, 3.05, 11)
    for i in range(0, len(ZONES), 2):
        sfx(f"z{i}", "sfx_004.mp3", w("l09", 8) + 0.05 + i * 0.085, 0.3, 0.6, 7 + i // 2)
    sfx("500", "sfx_005.mp3", ST["l10"] + 0.12, 0.6, 1.5, 9)
    sfx("coin", "sfx_003.mp3", w("l10", 5), 0.5, 1.2, 10)
    sfx("url", "sfx_004.mp3", w("l11", 4) - 0.05, 0.45, 0.6, 7)

    fxchain = {"version": 1, "nodes": [
        {"type": "lowpass", "id": "lp", "label": "Musique filtrée sur le vrai piège", "params": {"frequency": 20000}},
        {"type": "peaking", "id": "bas", "label": "Moins de bas-médiums sous la voix", "params": {"frequency": 300, "gain": -2.5, "q": 1}},
        {"type": "peaking", "id": "voix", "label": "Place pour la voix", "params": {"frequency": 2600, "gain": -4, "q": 0.8}},
        {"type": "limiter", "id": "lim", "label": "Pas de saturation", "params": {"limit": -2}}]}
    t_dip = ST["l07"] - 0.05
    auto = {"version": 1, "lanes": [
        {"target": "volume", "points": [{"t": 0, "v": 0.5}, {"t": t_dip, "v": 0.5}, {"t": t_dip + 0.3, "v": 0.42},
                                        {"t": DROP - 0.02, "v": 0.42}, {"t": DROP, "v": 0.62}, {"t": VOICE_END, "v": 0.62},
                                        {"t": VOICE_END + 0.3, "v": 0.95}, {"t": TOTAL, "v": 0.95}]},
        {"target": "fx.lp.frequency", "points": [{"t": 0, "v": 20000}, {"t": t_dip, "v": 20000},
                                                 {"t": t_dip + 0.35, "v": 520, "curve": 0.7}, {"t": DROP - 0.02, "v": 520},
                                                 {"t": DROP, "v": 20000}, {"t": TOTAL, "v": 20000}]}]}
    esc = lambda o: json.dumps(o, ensure_ascii=False).replace('"', "&quot;")
    music = (f'      <audio id="music" class="clip" src="assets/audio/musique.wav" data-start="0" data-duration="{TOTAL}" '
             f'data-track-index="6" data-volume="0.9" data-fade-out="0.9" data-fx-chain="{esc(fxchain)}" '
             f'data-automation="{esc(auto)}"></audio>\n')
    return f"""<!doctype html>
<html lang="fr">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: {GREEN}; }}
      #root {{ width: 100%; height: 100%; position: relative; font-family: Outfit, sans-serif; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{hosts}
      <!-- Voix off (Gemini, Laomedeia, une seule prise) -->
{voices}
      <!-- Musique (catalogue HeyGen, recoupée : drop à {DROP} s) -->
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
    os.makedirs(os.path.join(D, "compositions"), exist_ok=True)
    for fn in (s1, s2, s3, s4, s5, s6, s7, s8):
        open(os.path.join(D, "compositions", fn.__name__ + ".html"), "w", encoding="utf-8").write(fn())
    open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(index())
    for s, a, b in SCENES:
        print(f"{s} {a:6.2f} -> {b:6.2f}  ({b - a:.2f} s)")
    print("voix :", " ".join(f"{k}@{v:.2f}" for k, v in ST.items()), f"fin {VOICE_END:.2f}")
