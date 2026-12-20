"""Écrit les scènes HyperFrames de la vidéo BAKKO (verticale 1080x1920)."""
import os, sys
D = sys.argv[1]
os.makedirs(f"{D}/compositions", exist_ok=True)

BAR = 2.18  # 110 BPM, 4 temps
CUTS = [0, 2.195, 4.375, 6.555, 10.925, 13.105, 15.285]
END = 19.0
OV = 0.35  # chevauchement : la scène suivante recouvre la précédente

BASE_CSS = """
  #root { position:absolute; inset:0; overflow:hidden; font-family: Outfit, sans-serif; background:#063D27; }
  .layer { position:absolute; inset:0; }
  .cam { position:absolute; inset:0; }
  .cam img { position:absolute; left:0; top:0; width:1080px; height:1920px; object-fit:cover; }
  .scrim { position:absolute; inset:0; background:
      linear-gradient(to bottom, rgba(6,61,39,0) 26%, rgba(6,61,39,.6) 44%, rgba(6,61,39,.88) 60%, rgba(6,61,39,.97) 76%, #063D27 100%); }
  .wave { position:absolute; left:-40px; top:-30px; width:620px; }
  .botwave { position:absolute; left:0; top:1500px; width:1080px; height:260px; }
  .bottom { position:absolute; left:0; top:1760px; width:1080px; height:160px; background:#0A4F33; }
  .tile { position:absolute; left:744px; top:300px; width:144px; height:144px; background:#fff; border-radius:34px;
          box-shadow:0 14px 40px rgba(0,0,0,.25); display:flex; align-items:center; justify-content:center; }
  .tile img { width:112px; height:112px; }
  .copy { position:absolute; left:120px; top:820px; width:660px; color:#fff; }
  .step { display:inline-block; background:#FACC15; color:#063D27; font-weight:900; font-size:32px; letter-spacing:.06em;
          padding:8px 22px; border-radius:999px; margin-bottom:22px; }
  .t1 { font-weight:900; font-style:italic; font-size:92px; line-height:1.02; letter-spacing:-.02em;
        text-shadow:0 6px 24px rgba(0,0,0,.35); }
  .t1 span, .sub span { display:inline-block; }
  .pillwrap { margin-top:14px; }
  .pill { display:inline-block; background:#00A04F; color:#fff; font-weight:900; font-style:italic; font-size:84px;
          line-height:1.1; letter-spacing:-.02em; padding:4px 36px 14px; border-radius:999px;
          box-shadow:0 12px 30px rgba(0,0,0,.25); }
  .gold { width:340px; height:12px; border-radius:6px; background:#FACC15; margin:18px 0 0 40px; }
  .sub { margin-top:28px; font-size:36px; font-weight:600; line-height:1.3; color:#E8FFF2; }
"""

WAVE = """<svg class="wave" viewBox="0 0 620 300"><path fill="#00D26A" d="M0 0H620C560 40 520 110 430 150C320 200 230 150 140 210C80 250 40 290 0 300Z"/></svg>"""

def words(text, cls=""):
    return " ".join(f'<span class="w{cls}">{w}</span>' for w in text.split(" "))

def photo_scene(sid, img, pos, step, t1, t2, sub, enter, title_fx, pill_px, dur):
    p = sid  # préfixe d'ids
    step_html = f'<div id="{p}-step" class="step">{step}</div><br>' if step else ""
    # entrée de la scène (transition causée par la coupe)
    if enter == "none":
        enter_js = ""
    elif enter == "whipR":
        enter_js = f"""tl.fromTo("#{p}-layer", {{ x: 1080, filter: "blur(18px)" }}, {{ x: 0, filter: "blur(0px)", duration: {OV}, ease: "power3.out" }}, 0);"""
    elif enter == "whipL":
        enter_js = f"""tl.fromTo("#{p}-layer", {{ x: -1080, filter: "blur(18px)" }}, {{ x: 0, filter: "blur(0px)", duration: {OV}, ease: "power3.out" }}, 0);"""
    elif enter == "whipUp":
        enter_js = f"""tl.fromTo("#{p}-layer", {{ y: 1920, filter: "blur(18px)" }}, {{ y: 0, filter: "blur(0px)", duration: {OV}, ease: "power3.out" }}, 0);"""
    elif enter == "iris":
        enter_js = f"""tl.fromTo("#{p}-layer", {{ clipPath: "circle(0% at 62% 58%)" }}, {{ clipPath: "circle(120% at 62% 58%)", duration: 0.42, ease: "power2.in" }}, 0);"""
    # caméra : léger recul (le monde bouge, pas le titre)
    cam_js = f"""tl.fromTo("#{p}-cam", {{ scale: 1.22, y: -260, transformOrigin: "50% 0%" }}, {{ scale: 1.15, y: -220, duration: {dur:.2f}, ease: "power1.out" }}, 0);"""
    t0 = 0 if enter == "none" else 0.22
    if title_fx == "static":   # crochet : visible dès l'image 0
        t1_js = ""
    elif title_fx == "words":
        t1_js = f"""tl.fromTo("#{p}-t1 .w", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.13, stagger: 0.08, ease: "power2.out" }}, {t0});"""
    elif title_fx == "line":
        t1_js = f"""tl.fromTo("#{p}-t1", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }}, {t0});"""
    elif title_fx == "ink":
        t1_js = f"""tl.fromTo("#{p}-t1 .w", {{ color: "#6B8F7C" }}, {{ color: "#FFFFFF", duration: 0.12, stagger: 0.09, ease: "none" }}, {t0});
    tl.fromTo("#{p}-t1", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.08 }}, {t0});"""
    step_js = f"""tl.fromTo("#{p}-step", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }}, {t0});""" if step else ""
    pill_t = (0.05 if enter == "none" else t0 + 0.3)
    pill_js = f"""tl.fromTo("#{p}-pill", {{ scale: 0.4, rotation: -9, opacity: 0 }}, {{ scale: 1, rotation: -3, opacity: 1, duration: 0.5, ease: "back.out(1.6)" }}, {pill_t:.2f});
    tl.fromTo("#{p}-gold", {{ scaleX: 0, transformOrigin: "0% 50%" }}, {{ scaleX: 1, duration: 0.3, ease: "expo.out" }}, {pill_t + 0.25:.2f});
    tl.fromTo("#{p}-sub", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power2.out" }}, {pill_t + 0.3:.2f});"""
    tile_js = f"""tl.fromTo("#{p}-tile", {{ scale: 0.6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "back.out(1.7)" }}, {t0 + 0.1:.2f});"""
    return f"""<template>
<style>{BASE_CSS}</style>
<div id="root" data-composition-id="{sid}" data-width="1080" data-height="1920">
  <div id="{p}-layer" class="layer" data-layout-allow-overflow>
    <div id="{p}-cam" class="cam"><img id="{p}-img" src="assets/{img}" style="object-position:{pos}" alt=""></div>
    <div class="scrim"></div>
    {WAVE}
    <svg class="botwave" data-layout-ignore viewBox="0 0 1080 260" preserveAspectRatio="none"><path fill="#00D26A" d="M0 90C240 10 470 0 700 60C860 100 980 90 1080 50V260H0Z"/><path fill="#0A4F33" d="M0 150C250 80 480 80 700 120C870 150 980 140 1080 110V260H0Z"/></svg>
    <div class="bottom"></div>
    <div id="{p}-tile" class="tile"><img src="assets/logo.svg" alt="BAKKO"></div>
    <div class="copy" data-layout-allow-overlap>
      {step_html}<div id="{p}-t1" class="t1">{words(t1)}</div>
      <div class="pillwrap"><span id="{p}-pill" class="pill" style="font-size:{pill_px}px">{t2}</span></div>
      <div id="{p}-gold" class="gold"></div>
      <div id="{p}-sub" class="sub">{sub}</div>
    </div>
  </div>
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
  {enter_js}
  {cam_js}
  {tile_js}
  {step_js}
  {t1_js}
  {pill_js}
  window.__timelines["{sid}"] = tl;
</script>
</template>
"""

# ---------- scène 4 : le cashback tombe (motion graphique) ----------
def cash_scene(dur):
    return f"""<template>
<style>
  #root {{ position:absolute; inset:0; overflow:hidden; font-family: Outfit, sans-serif; }}
  #cash-ground {{ position:absolute; inset:0; background:#00D26A; }}
  #cash-rings {{ position:absolute; left:540px; top:900px; width:0; height:0; }}
  .ring {{ position:absolute; left:-500px; top:-500px; width:1000px; height:1000px; border-radius:50%;
          border:3px solid rgba(255,255,255,.22); }}
  #cash-step {{ position:absolute; left:120px; top:300px; display:inline-block; background:#063D27; color:#FACC15;
               font-weight:900; font-size:32px; letter-spacing:.06em; padding:8px 22px; border-radius:999px; }}
  #cash-title {{ position:absolute; left:120px; top:380px; width:760px; color:#063D27; font-weight:900; font-style:italic;
                font-size:96px; line-height:1.02; letter-spacing:-.02em; }}
  #cash-title span {{ display:inline-block; }}
  #cash-card {{ position:absolute; left:120px; top:610px; width:660px; background:#fff; border-radius:44px;
               padding:38px 44px; box-shadow:0 30px 80px rgba(6,61,39,.35); }}
  .cc-head {{ display:flex; align-items:center; gap:22px; }}
  .cc-head img {{ width:84px; height:84px; }}
  .cc-name {{ font-size:34px; font-weight:800; color:#0F172A; }}
  .cc-time {{ font-size:28px; color:#64748B; font-weight:500; }}
  .cc-label {{ margin-top:30px; font-size:34px; color:#334155; font-weight:600; }}
  .cc-amount {{ font-size:150px; font-weight:900; color:#00A04F; line-height:1; letter-spacing:-.03em; margin-top:6px; }}
  .cc-note {{ font-size:28px; color:#64748B; font-weight:500; margin-top:10px; }}
  #cash-chips {{ position:absolute; left:120px; top:1070px; width:660px; display:flex; flex-wrap:wrap; gap:18px; }}
  .chip {{ background:#063D27; color:#fff; font-size:34px; font-weight:800; padding:16px 30px; border-radius:999px; }}
  .chip b {{ color:#FACC15; }}
</style>
<div id="root" data-composition-id="cash" data-width="1080" data-height="1920">
  <div id="cash-ground"></div>
  <div id="cash-rings" data-layout-ignore><div id="cash-r1" class="ring"></div><div id="cash-r2" class="ring"></div></div>
  <div id="cash-step">ÉTAPE 3</div>
  <div id="cash-title"><span class="w">Ton</span> <span class="w">cashback</span> <span class="w">tombe.</span></div>
  <div id="cash-card">
    <div class="cc-head"><img src="assets/logo.svg" alt=""><div><div class="cc-name">BAKKO</div><div class="cc-time">à l'instant</div></div></div>
    <div class="cc-label">Cashback reçu</div>
    <div class="cc-amount">+<span id="cash-num">0</span> F</div>
    <div class="cc-note">Ex. : 5 000 F d'achats</div>
  </div>
  <div id="cash-chips">
    <span id="cash-c1" class="chip"><b>→</b> Forfait internet</span>
    <span id="cash-c2" class="chip"><b>→</b> Mixx by Yas</span>
    <span id="cash-c3" class="chip"><b>→</b> Flooz</span>
  </div>
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
  // inondation de couleur depuis le bas
  tl.fromTo("#cash-ground", {{ clipPath: "inset(100% 0% 0% 0%)" }}, {{ clipPath: "inset(0% 0% 0% 0%)", duration: {OV}, ease: "power2.inOut" }}, 0);
  tl.fromTo("#cash-step", {{ opacity: 0, x: -30 }}, {{ opacity: 1, x: 0, duration: 0.3, ease: "expo.out" }}, 0.25);
  tl.fromTo("#cash-title .w", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.13, stagger: 0.09, ease: "power2.out" }}, 0.3);
  tl.fromTo("#cash-card", {{ y: 260, opacity: 0, scale: 0.92 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.6, ease: "expo.out" }}, 0.6);
  const n = {{ v: 0 }};
  tl.fromTo(n, {{ v: 0 }}, {{ v: 200, duration: 0.9, ease: "power3.out",
      onUpdate: () => {{ document.querySelector("#cash-num").textContent = Math.round(n.v); }} }}, 0.95);
  tl.fromTo("#cash-card .cc-amount", {{ scale: 1 }}, {{ scale: 1.08, duration: 0.12, ease: "power2.out", yoyo: true, repeat: 1, transformOrigin: "0% 50%" }}, 1.85);
  tl.fromTo("#cash-r1", {{ scale: 0.2, opacity: 0.9 }}, {{ scale: 1.6, opacity: 0, duration: 1.1, ease: "power2.out" }}, 1.85);
  tl.fromTo("#cash-r2", {{ scale: 0.2, opacity: 0.9 }}, {{ scale: 1.6, opacity: 0, duration: 1.1, ease: "power2.out" }}, 2.05);
  tl.fromTo(["#cash-c1", "#cash-c2", "#cash-c3"], {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.4, stagger: 0.12, ease: "back.out(1.5)" }}, 2.4);
  window.__timelines["cash"] = tl;
</script>
</template>
"""

# ---------- scène 7 : carte de fin ----------
def end_scene(dur):
    return f"""<template>
<style>
  #root {{ position:absolute; inset:0; overflow:hidden; font-family: Outfit, sans-serif; }}
  #end-ground {{ position:absolute; inset:0; background:#063D27; }}
  .botwave {{ position:absolute; left:0; top:1500px; width:1080px; height:260px; }}
  .bottom {{ position:absolute; left:0; top:1760px; width:1080px; height:160px; background:#0A4F33; }}
  #end-glow {{ position:absolute; left:-160px; top:160px; width:900px; height:900px; border-radius:50%;
              background: radial-gradient(circle, rgba(0,210,106,.35), rgba(0,210,106,0) 65%); }}
  #end-logo {{ position:absolute; left:120px; top:330px; width:200px; height:200px; }}
  #end-name {{ position:absolute; left:120px; top:560px; color:#fff; font-weight:900; font-size:120px; line-height:1;
              letter-spacing:-.03em; }}
  #end-name i {{ color:#00D26A; font-style:normal; }}
  #end-line {{ position:absolute; left:120px; width:700px; top:720px; color:#E8FFF2; font-weight:600; font-size:44px; line-height:1.25; }}
  #end-line span {{ display:inline-block; }}
  #end-cta {{ position:absolute; left:120px; width:660px; top:880px; }}
  #end-btn {{ display:inline-block; background:#FACC15; color:#063D27; font-weight:900; font-size:52px;
             padding:22px 50px; border-radius:999px; box-shadow:0 16px 40px rgba(250,204,21,.3); }}
  #end-url {{ margin-top:34px; color:#fff; font-weight:800; font-size:56px; letter-spacing:.01em; }}
</style>
<div id="root" data-composition-id="end" data-width="1080" data-height="1920">
 <div id="end-all" style="position:absolute;inset:0">
  <div id="end-ground"></div>
  <div id="end-glow" data-layout-ignore></div>
  <img id="end-logo" src="assets/logo.svg" alt="BAKKO">
  <div id="end-name">bakko<i>.</i></div>
  <div id="end-line"><span class="w">500</span> <span class="w">Pass</span> <span class="w">Fondateurs</span> <span class="w">à</span> <span class="w">Lomé.</span></div>
  <div id="end-cta"><span id="end-btn">Réserve ta place →</span><div id="end-url">bakko.win</div></div>
  <svg class="botwave" data-layout-ignore viewBox="0 0 1080 260" preserveAspectRatio="none"><path fill="#00D26A" d="M0 90C240 10 470 0 700 60C860 100 980 90 1080 50V260H0Z"/><path fill="#0A4F33" d="M0 150C250 80 480 80 700 120C870 150 980 140 1080 110V260H0Z"/></svg>
  <div class="bottom"></div>
 </div>
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
  tl.fromTo("#end-all", {{ clipPath: "circle(0% at 50% 50%)" }}, {{ clipPath: "circle(130% at 50% 50%)", duration: 0.45, ease: "power2.in" }}, 0);
  tl.fromTo("#end-glow", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.8, ease: "power2.out" }}, 0.25);
  tl.fromTo("#end-logo", {{ scale: 0.3, opacity: 0, rotation: -12 }}, {{ scale: 1, opacity: 1, rotation: 0, duration: 0.7, ease: "elastic.out(1, 0.6)" }}, 0.2);
  tl.fromTo("#end-name", {{ opacity: 0, filter: "blur(8px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.2, ease: "power4.out" }}, 0.4);
  tl.fromTo("#end-line .w", {{ opacity: 0, filter: "blur(6px)" }}, {{ opacity: 1, filter: "blur(0px)", duration: 0.13, stagger: 0.06, ease: "power2.out" }}, 0.5);
  tl.fromTo("#end-btn", {{ scale: 0.5, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.5, ease: "back.out(1.8)" }}, 0.7);
  tl.fromTo("#end-url", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }}, 0.85);
  window.__timelines["end"] = tl;
</script>
</template>
"""

def slot(i):
    start = CUTS[i]
    stop = CUTS[i + 1] if i + 1 < len(CUTS) else END
    return start, round(stop - start + (OV if i + 1 < len(CUTS) else 0), 3)

SCENES = [
    # id, image, cadrage, étape, t1, t2, sous-titre, entrée, effet titre
    ("hook",  "1-monument.jpg",   "50% 22%", "", "Ton argent", "revient !", "Le cashback local de Lomé.", "none", "static", 84),
    ("buy",   "4-barbier.jpg",    "50% 22%", "ÉTAPE 1", "Tu paies chez", "un partenaire.", "Barbier, resto, boutique…", "whipR", "words", 76),
    ("scan",  "2-shawarma-qr.jpg","50% 30%", "ÉTAPE 2", "Tu scannes", "le QR.", "Même en espèces.", "iris", "line", 84),
    ("cash",),
    ("vip",   "3-amis-campus.jpg","50% 25%", "", "500 Pass", "Fondateurs", "+500 F offerts au lancement.", "whipUp", "words", 84),
    ("pro",   "5-commercante.jpg","50% 18%", "COMMERÇANTS", "Des clients", "qui reviennent.", "Zéro abonnement, QR offert.", "whipL", "ink", 70),
    ("end",),
]

hosts = []
for i, s in enumerate(SCENES):
    sid = s[0]
    start, dur = slot(i)
    if sid == "cash":
        html = cash_scene(dur)
    elif sid == "end":
        html = end_scene(dur)
    else:
        html = photo_scene(sid, *s[1:], dur=dur)
    open(f"{D}/compositions/{sid}.html", "w", encoding="utf-8").write(html)
    hosts.append(f"""      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html"
        data-start="{start}" data-duration="{dur}" data-track-index="{1 + (i % 2)}" data-track-kind="graphics"
        data-width="1080" data-height="1920" style="z-index:{i + 1}"></div>""")

# bruitages : whoosh sur les coupes (en alternant 2 prises), pop sur la carte, ching sur le montant
sfx = []
whoosh = ["sfx_001.mp3", "sfx_002.mp3"]
k = 0
for i, c in enumerate(CUTS[1:], start=1):
    f = whoosh[k % 2]; k += 1
    sfx.append(f'      <audio id="sfx-cut{i}" class="clip" src="assets/audio/{f}" data-start="{max(0, c - 0.05):.3f}" data-duration="0.9" data-track-index="9" data-volume="0.55"></audio>')
cash0 = CUTS[3]
sfx.append(f'      <audio id="sfx-card" class="clip" src="assets/audio/sfx_003.mp3" data-start="{cash0 + 0.62:.3f}" data-duration="0.6" data-track-index="10" data-volume="0.7"></audio>')
sfx.append(f'      <audio id="sfx-ching" class="clip" src="assets/audio/sfx_004.mp3" data-start="{cash0 + 1.85:.3f}" data-duration="1.4" data-track-index="10" data-volume="0.7"></audio>')
sfx.append(f'      <audio id="sfx-end" class="clip" src="assets/audio/sfx_003.mp3" data-start="{CUTS[6] + 0.72:.3f}" data-duration="0.6" data-track-index="10" data-volume="0.7"></audio>')

index = f"""<!doctype html>
<html lang="fr">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #063D27; }}
      #root {{ width: 100%; height: 100%; position: relative; font-family: Outfit, sans-serif; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-width="1080" data-height="1920">
{chr(10).join(hosts)}
      <audio id="music" class="clip" src="assets/audio/musique.wav" data-start="0" data-duration="{END}" data-track-index="8" data-volume="0.8" data-fade-out="1.2"></audio>
{chr(10).join(sfx)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open(f"{D}/index.html", "w", encoding="utf-8").write(index)
print("ok", END)
