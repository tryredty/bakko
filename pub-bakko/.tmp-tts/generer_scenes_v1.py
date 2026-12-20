"""Écrit les scènes HyperFrames de la pub BAKKO (16:9, 1920x1080).
Lancer : python generer_scenes.py  (depuis le dossier pub-bakko)"""
import os

D = os.path.dirname(os.path.abspath(__file__))
os.makedirs(f"{D}/compositions", exist_ok=True)

INK, GREEN, GOLD, GROUND, MUTED = "#0F172A", "#00D26A", "#FACC15", "#F8FAFC", "#64748B"

BASE = f"""
  #root {{ position:absolute; inset:0; overflow:hidden; font-family: Outfit, sans-serif; color:{INK}; background:{GROUND}; }}
  .abs {{ position:absolute; }}
  .full {{ position:absolute; left:0; top:0; width:1920px; height:1080px; }}
  .kicker {{ position:absolute; left:140px; font-size:44px; font-weight:600; color:{MUTED}; letter-spacing:-.01em; }}
  .big {{ position:absolute; left:140px; font-size:168px; font-weight:900; letter-spacing:-.045em; line-height:.95; white-space:nowrap; }}
  .mid {{ position:absolute; left:140px; font-size:56px; font-weight:700; letter-spacing:-.02em; white-space:nowrap; }}
  .panel {{ position:absolute; overflow:hidden; border-radius:44px; box-shadow:0 30px 60px rgba(15,23,42,.22); }}
  .panel .cam {{ position:absolute; inset:0; }}
  .panel img {{ position:absolute; left:0; top:0; width:100%; height:100%; object-fit:cover; }}
  .bill {{ position:absolute; width:360px; height:180px; filter: drop-shadow(0 18px 28px rgba(15,23,42,.25)); }}
  .phone {{ position:absolute; width:420px; height:860px; border-radius:66px; background:#0B1220; padding:14px;
            box-shadow:0 30px 60px rgba(15,23,42,.30), inset 0 0 0 2px #2A3447; }}
  .screen {{ position:absolute; left:14px; top:14px; width:392px; height:832px; border-radius:52px; overflow:hidden; background:#fff; }}
  .notch {{ position:absolute; left:146px; top:14px; width:100px; height:30px; border-radius:16px; background:#0B1220; z-index:5; }}
  .view {{ position:absolute; inset:0; }}
  .app-top {{ position:absolute; left:28px; top:70px; display:flex; align-items:center; gap:12px; font-size:30px; font-weight:900; letter-spacing:-.02em; }}
  .app-top img {{ width:44px; height:44px; }}
  .tile {{ position:absolute; background:#fff; border-radius:64px; display:flex; align-items:center; justify-content:center;
           box-shadow:0 24px 50px rgba(15,23,42,.22); }}
"""

BILL = """<svg viewBox="0 0 360 180" width="360" height="180">
  <rect x="2" y="2" width="356" height="176" rx="16" fill="#D3EBD9" stroke="#0F5132" stroke-width="3"/>
  <rect x="14" y="14" width="332" height="152" rx="10" fill="none" stroke="#0F5132" stroke-opacity=".35" stroke-width="2" stroke-dasharray="4 5"/>
  <circle cx="272" cy="90" r="58" fill="#0F5132" fill-opacity=".10"/>
  <circle cx="272" cy="90" r="40" fill="none" stroke="#0F5132" stroke-opacity=".3" stroke-width="2"/>
  <text x="30" y="88" font-family="Outfit" font-weight="900" font-size="70" fill="#0F5132">1000</text>
  <text x="33" y="128" font-family="Outfit" font-weight="700" font-size="26" fill="#0F5132" letter-spacing="5">FCFA</text>
  <text x="272" y="106" text-anchor="middle" font-family="Outfit" font-weight="900" font-size="46" fill="#0F5132">F</text>
</svg>"""


def bill(id_, left, top, extra=""):
    return f'<div id="{id_}" class="bill" data-layout-ignore style="left:{left}px;top:{top}px;{extra}">{BILL}</div>'


def qr_svg(size=220):
    # motif QR déterministe (décoratif)
    cells, n = [], 21
    def finder(x, y):
        return (f'<rect x="{x}" y="{y}" width="7" height="7" fill="{INK}"/><rect x="{x+1}" y="{y+1}" width="5" height="5" fill="#fff"/>'
                f'<rect x="{x+2}" y="{y+2}" width="3" height="3" fill="{INK}"/>')
    for r in range(n):
        for c in range(n):
            if (r < 8 and c < 8) or (r < 8 and c > 12) or (r > 12 and c < 8):
                continue
            if ((r * 7 + c * 13 + r * c) % 5) < 2:
                cells.append(f'<rect x="{c}" y="{r}" width="1" height="1" fill="{INK}"/>')
    return (f'<svg viewBox="-1 -1 23 23" width="{size}" height="{size}"><rect x="-1" y="-1" width="23" height="23" fill="#fff"/>'
            + finder(0, 0) + finder(14, 0) + finder(0, 14) + "".join(cells) + "</svg>")


CHECK = f"""<svg viewBox="0 0 200 200" width="200" height="200">
  <circle cx="100" cy="100" r="88" fill="none" stroke="#E6FBF0" stroke-width="14"/>
  <circle id="RING" cx="100" cy="100" r="88" fill="none" stroke="{GREEN}" stroke-width="14" stroke-linecap="round"
          stroke-dasharray="553" stroke-dashoffset="553" transform="rotate(-90 100 100)"/>
  <path id="TICK" d="M62 102 L90 130 L142 74" fill="none" stroke="{GREEN}" stroke-width="16" stroke-linecap="round"
        stroke-linejoin="round" stroke-dasharray="130" stroke-dashoffset="130"/>
</svg>"""

WIFI = f'<svg viewBox="0 0 48 48" width="56" height="56"><path d="M6 18c10-9 26-9 36 0M12 25c7-6 17-6 24 0M18 32c4-3 8-3 12 0" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/><circle cx="24" cy="39" r="3.5" fill="{INK}"/></svg>'
CALL = f'<svg viewBox="0 0 48 48" width="56" height="56"><path d="M14 6l7 9-4 5c2 5 6 9 11 11l5-4 9 7-4 7C24 41 7 24 7 10z" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/></svg>'
WALLET = f'<svg viewBox="0 0 48 48" width="56" height="56"><rect x="5" y="12" width="38" height="28" rx="6" fill="none" stroke="{INK}" stroke-width="4.5"/><path d="M31 22h12v10H31a5 5 0 010-10z" fill="none" stroke="{INK}" stroke-width="4.5"/><path d="M10 12l20-7 3 7" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/></svg>'


def scene(sid, css, body, js):
    return f"""<template>
<style>{BASE}{css}</style>
<div id="root" data-composition-id="{sid}" data-width="1920" data-height="1080">
{body}
</div>
<script>
  const tl = gsap.timeline({{ paused: true }});
{js}
  window.__timelines["{sid}"] = tl;
</script>
</template>
"""


def swap_in(sel, t, dur=0.2, extra_from="", extra_to=""):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, filter: "blur(10px)"{extra_from} }}, '
            f'{{ opacity: 1, filter: "blur(0px)"{extra_to}, duration: {dur}, ease: "power3.out" }}, {t});\n')


def swap_out(sel, t, dur=0.15):
    return (f'  tl.to("{sel}", {{ opacity: 0, filter: "blur(10px)", duration: {dur}, ease: "power2.in" }}, {t});\n')


def rise_in(sel, t, dist=40, dur=0.45):
    return (f'  tl.fromTo("{sel}", {{ opacity: 0, y: {dist}, filter: "blur(8px)" }}, '
            f'{{ opacity: 1, y: 0, filter: "blur(0px)", duration: {dur}, ease: "expo.out" }}, {t});\n')


# ---------------------------------------------------------------- S1 : l'argent part
def s1():
    places = [("1-monument.jpg", "50% 30%", "Lomé."), ("2-shawarma-qr.jpg", "50% 40%", "Shawarma."),
              ("4-barbier.jpg", "50% 35%", "Barbier."), ("5-commercante.jpg", "50% 35%", "Boutique.")]
    imgs = "".join(f'<div id="s1-p{i}" class="cam"><img src="assets/img/{f}" style="object-position:{pos}" alt=""></div>'
                   for i, (f, pos, _) in enumerate(places))
    words = "".join(f'<div id="s1-w{i}" class="big" style="top:400px">{w}</div>' for i, (_, _, w) in enumerate(places))
    bills = "".join(bill(f"s1-b{i}", 140, 660) for i in range(4))
    body = f"""
  <div id="s1-kicker" class="kicker" style="top:320px">Tous les jours, à Lomé</div>
  {words}
  <div id="s1-panel" class="panel" style="left:1080px;top:60px;width:700px;height:960px">{imgs}</div>
  {bills}
  {bill("s1-hero", 780, 450)}
  <div id="s1-gone" class="big" style="top:420px">Parti.</div>
"""
    js = ""
    swaps = [3.1, 4.5, 6.6]
    # photos : whip vertical (la nouvelle couvre l'ancienne)
    js += '  tl.fromTo("#s1-panel", { scale: 1.06 }, { scale: 1, duration: 3.0, ease: "power1.out" }, 0);\n'
    for i, t in enumerate(swaps, start=1):
        js += (f'  tl.fromTo("#s1-p{i}", {{ yPercent: 100, filter: "blur(16px)" }}, {{ yPercent: 0, filter: "blur(0px)", '
               f'duration: 0.32, ease: "power3.out" }}, {t});\n')
        js += swap_out(f"#s1-w{i-1}", t - 0.02, 0.12)
        js += swap_in(f"#s1-w{i}", t + 0.08, 0.2, ", x: -30", ", x: 0")
    for i in range(1, 4):
        js += f'  tl.set("#s1-w{i}", {{ opacity: 0 }}, 0);\n'
    # billets : un par lieu, qui part vers le commerçant
    for i, t in enumerate([1.45, 3.55, 5.15, 7.05]):
        js += (f'  tl.fromTo("#s1-b{i}", {{ opacity: 0, x: -80, rotation: -4 }}, {{ opacity: 1, x: 0, rotation: -4, duration: 0.3, ease: "expo.out" }}, {t});\n'
               f'  tl.to("#s1-b{i}", {{ x: 1120, y: -220, scale: 0.45, rotation: 14, opacity: 0, filter: "blur(6px)", duration: 0.55, ease: "power2.in" }}, {t + 0.55:.2f});\n')
    # « Et cet argent… il part. »
    js += '  tl.to("#s1-panel", { scale: 0.9, opacity: 0, filter: "blur(14px)", duration: 0.4, ease: "power2.in" }, 8.0);\n'
    js += swap_out("#s1-w3", 8.0, 0.2) + swap_out("#s1-kicker", 8.0, 0.2)
    js += ('  tl.fromTo("#s1-hero", { opacity: 0, scale: 0.6, rotation: 0 }, { opacity: 1, scale: 1.5, rotation: -6, duration: 0.45, ease: "back.out(1.6)" }, 8.1);\n'
           '  tl.to("#s1-hero", { x: 1250, y: -720, scale: 0.35, rotation: 38, filter: "blur(8px)", duration: 0.6, ease: "power3.in" }, 8.85);\n')
    js += swap_in("#s1-gone", 9.05, 0.25, ", x: -30", ", x: 0")
    return scene("s1", "", body, js)


# ---------------------------------------------------------------- S2 : et s'il revenait ? → Bakko
def s2():
    body = f"""
  <div id="s2-gone" class="big" style="top:420px">Parti.</div>
  <div id="s2-q" class="big" style="top:200px">Et si…</div>
  {bill("s2-bill", 780, 450)}
  <div id="s2-flood" class="full" style="background:{GREEN}"></div>
  <div id="s2-lock" class="abs" style="left:0;top:0;width:1920px;height:1080px">
    <div id="s2-logo" class="tile" style="left:830px;top:410px;width:260px;height:260px"><img src="assets/img/logo.svg" style="width:220px;height:220px" alt="Bakko"></div>
    <div id="s2-word" class="abs" style="left:880px;top:370px;font-size:280px;font-weight:900;letter-spacing:-.05em;color:{INK};line-height:1">bakko</div>
  </div>
"""
    js = swap_out("#s2-gone", 0.1, 0.2)
    js += ('  tl.fromTo("#s2-bill", { x: 1250, y: -720, scale: 0.35, rotation: 38, filter: "blur(8px)" }, '
           '{ x: 0, y: 0, scale: 1.5, rotation: -6, filter: "blur(0px)", duration: 0.75, ease: "power3.out" }, 0.25);\n')
    js += swap_in("#s2-q", 0.45, 0.25, ", x: -30", ", x: 0")
    js += swap_out("#s2-q", 1.75, 0.15)
    js += '  tl.to("#s2-bill", { scale: 0, rotation: -120, duration: 0.25, ease: "power2.in" }, 1.8);\n'
    js += '  tl.fromTo("#s2-flood", { clipPath: "circle(0% at 50% 50%)" }, { clipPath: "circle(75% at 50% 50%)", duration: 0.55, ease: "power2.inOut" }, 1.95);\n'
    js += '  tl.fromTo("#s2-logo", { scale: 0, rotation: -20 }, { scale: 1, rotation: 0, duration: 0.5, ease: "back.out(1.7)" }, 1.95);\n'
    js += '  tl.to("#s2-logo", { x: -380, duration: 0.5, ease: "power3.inOut" }, 2.45);\n'
    js += '  tl.fromTo("#s2-word", { clipPath: "inset(0% 100% 0% 0%)", x: -200 }, { clipPath: "inset(0% 0% 0% 0%)", x: -140, duration: 0.55, ease: "power3.out" }, 2.6);\n'
    return scene("s2", "", body, js)


# ---------------------------------------------------------------- téléphone : vues d'écran
def phone_scan():
    return f"""<div class="view" id="VID-cam" style="background:#1B2433">
      <div class="abs" style="left:86px;top:250px;width:220px;height:220px;opacity:.92">{qr_svg(220)}</div>
      <div class="abs" style="left:66px;top:230px;width:260px;height:260px;border:6px solid {GREEN};border-radius:28px"></div>
      <div id="VID-line" class="abs" style="left:76px;top:240px;width:240px;height:6px;background:{GREEN};border-radius:3px;box-shadow:0 0 0 3px rgba(0,210,106,.25)"></div>
      <div class="abs" style="left:0;top:560px;width:392px;text-align:center;color:#fff;font-size:30px;font-weight:700">Scanne le QR Bakko</div>
      <div class="abs" style="left:0;top:606px;width:392px;text-align:center;color:#9FB3C8;font-size:28px;font-weight:600">ou tape le code à 4 chiffres</div>
    </div>"""


def phone_ok():
    return f"""<div class="view" id="VID-ok" style="background:#fff">
      <div class="app-top"><img src="assets/img/logo.svg" alt="">bakko</div>
      <div class="abs" style="left:0;top:190px;width:392px;text-align:center;color:{MUTED};font-size:28px;font-weight:600">Montant payé</div>
      <div class="abs" style="left:0;top:232px;width:392px;text-align:center;font-size:84px;font-weight:900;letter-spacing:-.04em">1 000 F</div>
      <div class="abs" style="left:96px;top:380px">{CHECK.replace('RING', 'VID-ring').replace('TICK', 'VID-tick')}</div>
      <div id="VID-oktxt" class="abs" style="left:0;top:610px;width:392px;text-align:center;font-size:34px;font-weight:900;color:#00A957">Validé par le vendeur</div>
    </div>"""


def phone_cash():
    return f"""<div class="view" id="VID-cash" style="background:{GREEN}">
      <div class="app-top"><img src="assets/img/logo.svg" alt="">bakko</div>
      <div class="abs" style="left:0;top:250px;width:392px;text-align:center;color:{INK};font-size:30px;font-weight:700">Cashback reçu</div>
      <div class="abs" style="left:0;top:300px;width:392px;text-align:center;color:{INK};font-size:120px;font-weight:900;letter-spacing:-.05em">+50 F</div>
      <div class="abs" style="left:40px;top:640px;width:312px;height:96px;border-radius:24px;background:rgba(255,255,255,.22);color:{INK};
           display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:800">Solde : 50 F</div>
    </div>"""


def row(id_, icon, label, sub, top):
    return (f'<div id="{id_}" class="abs" style="left:28px;top:{top}px;width:336px;height:118px;border-radius:26px;background:#F1F5F9;'
            f'display:flex;align-items:center;gap:16px;padding:0 22px">{icon}<div><div style="font-size:28px;font-weight:800">{label}</div>'
            f'<div style="font-size:28px;font-weight:600;color:{MUTED}">{sub}</div></div></div>')


def phone_convert():
    return f"""<div class="view" id="VID-conv" style="background:#fff">
      <div class="app-top"><img src="assets/img/logo.svg" alt="">bakko</div>
      <div class="abs" style="left:28px;top:156px;font-size:28px;font-weight:700;color:{MUTED}">Ton solde</div>
      <div class="abs" style="left:28px;top:196px;font-size:76px;font-weight:900;letter-spacing:-.04em">Convertir</div>
      {row("VID-r1", WIFI, "Forfait internet", "dès 200 F", 330)}
      {row("VID-r2", CALL, "Forfait appel", "dès 200 F", 470)}
    </div>"""


def phone_withdraw():
    return f"""<div class="view" id="VID-wd" style="background:#fff">
      <div class="app-top"><img src="assets/img/logo.svg" alt="">bakko</div>
      <div class="abs" style="left:28px;top:156px;font-size:28px;font-weight:700;color:{MUTED}">Ton solde</div>
      <div class="abs" style="left:28px;top:196px;font-size:76px;font-weight:900;letter-spacing:-.04em">Retirer</div>
      {row("VID-r3", WALLET, "Mixx by Yas", "dès 2 000 F", 330)}
      {row("VID-r4", WALLET, "Flooz", "dès 2 000 F", 470)}
      <div id="VID-btn" class="abs" style="left:28px;top:690px;width:336px;height:96px;border-radius:24px;background:{GREEN};
           display:flex;align-items:center;justify-content:center;font-size:32px;font-weight:900">Retirer 2 000 F</div>
    </div>"""


def phone(pid, left, top, views):
    inner = "".join(v.replace("VID", pid) for v in views)
    return f'<div id="{pid}" class="phone" style="left:{left}px;top:{top}px"><div class="screen" data-layout-allow-overlap>{inner}</div><div class="notch"></div></div>'


# ---------------------------------------------------------------- S3 : payer, scanner, valider
def s3():
    body = f"""
  <div class="full" style="background:{GREEN}"></div>
  <div id="s3-sheet" class="full" style="background:{GROUND}">
    <div id="s3-v1" class="big" style="top:230px">Paie.</div>
    <div id="s3-s1" class="kicker" style="top:420px">comme d'habitude</div>
    <div id="s3-m0" class="mid" style="top:540px">Espèces</div>
    <div id="s3-m1" class="mid" style="top:630px">Mixx by Yas</div>
    <div id="s3-m2" class="mid" style="top:720px">Flooz</div>
    <div id="s3-v2" class="big" style="top:330px">Scanne.</div>
    <div id="s3-s2" class="kicker" style="top:520px">le QR vert posé à la caisse</div>
    <div id="s3-v3" class="big" style="top:330px">Validé.</div>
    <div id="s3-s3" class="kicker" style="top:520px">par le vendeur, en 2 secondes</div>
    <div id="s3-panel" class="panel" style="left:1080px;top:60px;width:700px;height:960px">
      <div id="s3-cam" class="cam"><img src="assets/img/2-shawarma-qr.jpg" style="object-position:50% 50%" alt=""></div>
    </div>
    {phone("s3-ph", 1220, 110, [phone_scan(), phone_ok()])}
  </div>
"""
    js = '  tl.fromTo("#s3-sheet", { yPercent: 100 }, { yPercent: 0, duration: 0.45, ease: "power3.inOut" }, 0);\n'
    js += swap_in("#s3-v1", 0.35, 0.25, ", x: -30", ", x: 0") + rise_in("#s3-s1", 0.5, 20, 0.35)
    js += '  tl.fromTo("#s3-panel", { x: 160, opacity: 0, filter: "blur(10px)" }, { x: 0, opacity: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }, 0.4);\n'
    for i, t in enumerate([1.65, 2.25, 2.75]):
        js += rise_in(f"#s3-m{i}", t, 24, 0.35)
    # Scanne
    for s in ["#s3-v1", "#s3-s1", "#s3-m0", "#s3-m1", "#s3-m2"]:
        js += swap_out(s, 3.55, 0.15)
    js += f'  tl.set(["#s3-v2", "#s3-s2", "#s3-v3", "#s3-s3"], {{ opacity: 0 }}, 0);\n'
    js += swap_in("#s3-v2", 3.7, 0.22, ", x: -30", ", x: 0") + rise_in("#s3-s2", 3.85, 20, 0.35)
    js += '  tl.fromTo("#s3-cam", { scale: 1, transformOrigin: "73% 71%" }, { scale: 1.9, duration: 0.9, ease: "power2.inOut" }, 3.65);\n'
    js += '  tl.fromTo("#s3-ph", { y: 1000 }, { y: 0, duration: 0.6, ease: "power3.out" }, 4.35);\n'
    js += '  tl.to("#s3-panel", { x: -220, filter: "blur(4px)", duration: 0.6, ease: "power3.out" }, 4.35);\n'
    js += '  tl.fromTo("#s3-ph-line", { y: 0 }, { y: 240, duration: 0.6, ease: "sine.inOut" }, 4.95);\n'
    js += '  tl.to("#s3-ph-line", { y: 0, duration: 0.5, ease: "sine.inOut" }, 5.55);\n'
    # Validé
    js += swap_out("#s3-v2", 5.95, 0.15) + swap_out("#s3-s2", 5.95, 0.15)
    js += swap_in("#s3-v3", 6.05, 0.22, ", x: -30", ", x: 0") + rise_in("#s3-s3", 6.2, 20, 0.35)
    js += '  tl.fromTo("#s3-ph-ok", { clipPath: "circle(0% at 50% 45%)" }, { clipPath: "circle(100% at 50% 45%)", duration: 0.35, ease: "power2.in" }, 6.05);\n'
    js += '  tl.fromTo("#s3-ph-ring", { strokeDashoffset: 553 }, { strokeDashoffset: 0, duration: 0.8, ease: "power2.inOut" }, 6.35);\n'
    js += '  tl.fromTo("#s3-ph-tick", { strokeDashoffset: 130 }, { strokeDashoffset: 0, duration: 0.3, ease: "power3.out" }, 7.0);\n'
    js += rise_in("#s3-ph-oktxt", 7.1, 16, 0.3)
    return scene("s3", "", body, js)


# ---------------------------------------------------------------- S4 : l'argent revient (payoff)
def s4():
    body = f"""
  <div id="s4-flood" class="full" style="background:{GREEN}"></div>
  <div id="s4-h1" class="big" style="top:540px;color:{INK}">Ton argent</div>
  <div id="s4-h2" class="big" style="top:700px;color:{INK}">revient.</div>
  {phone("s4-ph", 1220, 110, [phone_ok(), phone_cash()])}
  <div id="s4-coin" class="abs" style="left:850px;top:120px;width:340px;height:340px;border-radius:50%;background:{GOLD};
       box-shadow:0 24px 50px rgba(15,23,42,.25), inset 0 0 0 10px rgba(255,255,255,.35);display:flex;flex-direction:column;align-items:center;justify-content:center">
    <div style="font-size:112px;font-weight:900;letter-spacing:-.05em;line-height:1">+50 F</div>
  </div>
  <div id="s4-note" class="abs" style="left:850px;top:480px;width:340px;text-align:center;font-size:28px;font-weight:600;color:{INK};opacity:.7">montant d'exemple</div>
  {bill("s4-bill", -600, -300)}
"""
    js = '  tl.fromTo("#s4-flood", { clipPath: "circle(0% at 1430px 540px)" }, { clipPath: "circle(140% at 1430px 540px)", duration: 0.5, ease: "power2.inOut" }, 0.05);\n'
    js += '  tl.set("#s4-ph-ring", { strokeDashoffset: 0 }, 0);\n  tl.set("#s4-ph-tick", { strokeDashoffset: 0 }, 0);\n'
    js += ('  tl.fromTo("#s4-bill", { x: 0, y: 0, rotation: -30, scale: 1.2, filter: "blur(10px)" }, '
           '{ x: 1850, y: 760, rotation: 8, scale: 0.25, filter: "blur(0px)", duration: 0.95, ease: "power3.in" }, 0.35);\n')
    js += '  tl.set("#s4-bill", { opacity: 0 }, 1.3);\n'
    js += '  tl.fromTo("#s4-ph", { scale: 1 }, { scale: 1.05, duration: 0.12, ease: "power2.out", yoyo: true, repeat: 1 }, 1.28);\n'
    js += '  tl.fromTo("#s4-ph-cash", { clipPath: "circle(0% at 50% 50%)" }, { clipPath: "circle(100% at 50% 50%)", duration: 0.3, ease: "power2.out" }, 1.3);\n'
    js += '  tl.fromTo("#s4-coin", { scale: 0, rotation: -90, x: 260, y: 220 }, { scale: 1, rotation: 0, x: 0, y: 0, duration: 0.6, ease: "back.out(1.5)" }, 1.45);\n'
    js += swap_in("#s4-note", 1.9, 0.25)
    js += swap_in("#s4-h1", 1.5, 0.25, ", x: -30", ", x: 0") + swap_in("#s4-h2", 1.7, 0.25, ", x: -30", ", x: 0")
    return scene("s4", "", body, js)


# ---------------------------------------------------------------- S5 : encaisser
def s5():
    body = f"""
  <div class="full" style="background:{GREEN}"></div>
  <div id="s5-old" class="abs" style="left:0;top:0;width:1920px;height:1080px">
    <div class="big" style="top:540px;color:{INK}">Ton argent</div>
    <div class="big" style="top:700px;color:{INK}">revient.</div>
  </div>
  <div id="s5-sheet" class="full" style="background:{GROUND}"></div>
  <div id="s5-k" class="kicker" style="top:250px">Dès</div>
  <div id="s5-n1" class="big" style="top:310px;font-size:240px">200 F</div>
  <div id="s5-n2" class="big" style="top:310px;font-size:240px">2 000 F</div>
  <div id="s5-a1" class="mid" style="top:600px;display:flex;align-items:center;gap:22px">{WIFI}<span>Forfait internet</span></div>
  <div id="s5-a2" class="mid" style="top:700px;display:flex;align-items:center;gap:22px">{CALL}<span>Forfait appel</span></div>
  <div id="s5-b1" class="mid" style="top:600px;display:flex;align-items:center;gap:22px">{WALLET}<span>Retrait Mixx by Yas</span></div>
  <div id="s5-b2" class="mid" style="top:700px;display:flex;align-items:center;gap:22px">{WALLET}<span>Retrait Flooz</span></div>
  {phone("s5-ph", 1220, 110, [phone_cash(), phone_convert(), phone_withdraw()])}
"""
    js = '  tl.to("#s5-old", { opacity: 0, filter: "blur(10px)", duration: 0.2, ease: "power2.in" }, 0.0);\n'
    js += '  tl.fromTo("#s5-sheet", { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.5, ease: "power3.inOut" }, 0.05);\n'
    js += '  tl.set(["#s5-n2", "#s5-b1", "#s5-b2"], { opacity: 0 }, 0);\n'
    js += rise_in("#s5-k", 0.35, 20, 0.35)
    js += '  tl.fromTo("#s5-n1", { opacity: 0, scale: 1.25, filter: "blur(12px)", transformOrigin: "0% 50%" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }, 0.45);\n'
    js += '  tl.fromTo("#s5-ph-conv", { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.45, ease: "power3.inOut" }, 0.5);\n'
    js += rise_in("#s5-a1", 1.85, 24, 0.35) + rise_in("#s5-a2", 2.75, 24, 0.35)
    js += f'  tl.fromTo("#s5-ph-r1", {{ backgroundColor: "#F1F5F9" }}, {{ backgroundColor: "{GREEN}", duration: 0.25 }}, 1.9);\n'
    js += f'  tl.fromTo("#s5-ph-r2", {{ backgroundColor: "#F1F5F9" }}, {{ backgroundColor: "{GREEN}", duration: 0.25 }}, 2.8);\n'
    # 2 000 F
    js += swap_out("#s5-n1", 3.9, 0.15) + swap_out("#s5-a1", 3.9, 0.15) + swap_out("#s5-a2", 3.9, 0.15)
    js += '  tl.fromTo("#s5-n2", { opacity: 0, scale: 1.25, filter: "blur(12px)", transformOrigin: "0% 50%" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }, 4.0);\n'
    js += '  tl.fromTo("#s5-ph-wd", { clipPath: "inset(0% 0% 0% 100%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.45, ease: "power3.inOut" }, 4.0);\n'
    js += rise_in("#s5-b1", 5.0, 24, 0.35) + rise_in("#s5-b2", 5.5, 24, 0.35)
    js += f'  tl.fromTo("#s5-ph-btn", {{ scale: 1 }}, {{ scale: 0.94, duration: 0.1, ease: "power2.out", yoyo: true, repeat: 1 }}, 5.9);\n'
    return scene("s5", "", body, js)


# ---------------------------------------------------------------- S6 : gratuit, même en espèces
def s6():
    body = f"""
  <div class="full" style="background:{GROUND}"></div>
  <div id="s6-layer" class="full" style="background:{GREEN}">
    <div id="s6-t1" class="big" style="top:250px;color:{INK};font-size:150px">100 % gratuit.</div>
    <div id="s6-t2" class="mid" style="top:420px;color:{INK}">Zéro abonnement. Zéro carte bancaire.</div>
    <div id="s6-t3" class="big" style="top:600px;color:{INK};font-size:120px">Même en espèces.</div>
    {bill("s6-bill", 150, 780, "transform-origin:50% 50%")}
    <div id="s6-panel" class="panel" style="left:1260px;top:60px;width:560px;height:960px">
      <div class="cam"><img src="assets/img/3-amis-campus.jpg" style="object-position:50% 50%" alt=""></div>
    </div>
  </div>
"""
    js = '  tl.fromTo("#s6-layer", { x: 1920, filter: "blur(18px)" }, { x: 0, filter: "blur(0px)", duration: 0.32, ease: "power3.out" }, 0);\n'
    js += swap_in("#s6-t1", 0.3, 0.25, ", x: -30", ", x: 0") + rise_in("#s6-t2", 0.7, 20, 0.35)
    js += '  tl.fromTo("#s6-panel", { y: 120, opacity: 0 }, { y: 0, opacity: 1, duration: 0.55, ease: "expo.out" }, 0.35);\n'
    js += swap_in("#s6-t3", 1.75, 0.25, ", x: -30", ", x: 0")
    js += '  tl.fromTo("#s6-bill", { opacity: 0, scale: 0.4, rotation: -20 }, { opacity: 1, scale: 0.7, rotation: -6, duration: 0.45, ease: "back.out(1.7)" }, 2.2);\n'
    return scene("s6", "", body, js)


# ---------------------------------------------------------------- Carte VIP (reprise du site)
def vip_card(cid, left, top):
    return f"""<div id="{cid}" class="abs" style="left:{left}px;top:{top}px;width:820px;height:500px;border-radius:40px;overflow:hidden;color:#fff;
      background: radial-gradient(circle at 85% 15%, rgba(0,210,106,.32) 0%, transparent 45%), radial-gradient(circle at 12% 88%, rgba(250,204,21,.22) 0%, transparent 45%), linear-gradient(135deg,#0F172A 0%,#111C35 55%,#0B2B1E 100%);
      box-shadow:0 30px 60px rgba(15,23,42,.35)">
    <div class="abs" style="left:44px;top:40px;display:flex;align-items:center;gap:16px"><img src="assets/img/logo.svg" style="width:64px;height:64px" alt="">
      <div><div style="font-size:40px;font-weight:900;letter-spacing:-.03em;line-height:1">bakko</div><div style="font-size:28px;font-weight:600;color:#A7B4C6">Membre Fondateur • Lomé</div></div></div>
    <div class="abs" style="right:44px;top:48px;background:{GREEN};color:{INK};font-size:28px;font-weight:900;padding:10px 22px;border-radius:14px">Pass VIP Actif</div>
    <div class="abs" style="left:44px;top:196px;font-size:28px;font-weight:600;color:#A7B4C6">Numéro de Membre</div>
    <div class="abs" style="left:44px;top:236px;font-size:92px;font-weight:900;letter-spacing:-.03em">#0225</div>
    <div class="abs" style="left:44px;top:400px;font-size:30px;font-weight:900;color:{GOLD}">+500 FCFA VERROUILLÉS</div>
    <div class="abs" style="right:44px;top:250px;font-size:28px;font-weight:600;color:#A7B4C6">Lomé, Togo • Lancement 2026</div>
  </div>"""


def s7():
    body = f"""
  <div class="full" style="background:{GREEN}"></div>
  <div id="s7-layer" class="full" style="background:{GROUND}">
    <div id="s7-k" class="kicker" style="top:250px">Membres fondateurs</div>
    <div id="s7-n" class="big" style="top:300px;font-size:300px">500</div>
    <div id="s7-s" class="mid" style="top:600px">Pass VIP seulement.</div>
    <div id="s7-wrap" class="abs" style="left:960px;top:290px;width:820px;height:500px;perspective:1600px">{vip_card("s7-card", 0, 0)}</div>
    <div id="s7-stamp" class="abs" style="left:150px;top:720px;background:{GOLD};color:{INK};font-size:72px;font-weight:900;letter-spacing:-.03em;
         padding:14px 34px;border-radius:22px;box-shadow:0 18px 36px rgba(15,23,42,.2)">+500 F offerts</div>
  </div>
"""
    js = '  tl.fromTo("#s7-layer", { clipPath: "circle(0% at 50% 50%)" }, { clipPath: "circle(75% at 50% 50%)", duration: 0.4, ease: "power2.in" }, 0);\n'
    js += rise_in("#s7-k", 0.3, 20, 0.35)
    js += '  tl.fromTo("#s7-n", { opacity: 0, scale: 1.3, filter: "blur(12px)", transformOrigin: "0% 50%" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }, 0.5);\n'
    js += rise_in("#s7-s", 1.1, 20, 0.35)
    js += '  tl.fromTo("#s7-card", { rotationY: -80, x: 300, opacity: 0 }, { rotationY: 0, x: 0, opacity: 1, duration: 0.8, ease: "power3.out" }, 0.45);\n'
    js += '  tl.fromTo("#s7-stamp", { scale: 1.8, rotation: -14, opacity: 0 }, { scale: 1, rotation: -4, opacity: 1, duration: 0.4, ease: "back.out(2)" }, 2.5);\n'
    return scene("s7", "", body, js)


# ---------------------------------------------------------------- S8 : carte de fin
def s8():
    body = f"""
  <div class="full" style="background:{GROUND}"></div>
  {vip_card("s8-card", 960, 290)}
  <div id="s8-flood" class="full" style="background:{GREEN}"></div>
  <div id="s8-logo" class="tile" style="left:830px;top:250px;width:260px;height:260px"><img src="assets/img/logo.svg" style="width:220px;height:220px" alt="Bakko"></div>
  <div id="s8-word" class="abs" style="left:880px;top:210px;font-size:280px;font-weight:900;letter-spacing:-.05em;color:{INK};line-height:1">bakko</div>
  <div id="s8-tag" class="abs" style="left:0;top:600px;width:1920px;text-align:center;font-size:96px;font-weight:900;letter-spacing:-.035em;color:{INK}">Ton argent revient.</div>
  <div id="s8-cta" class="abs" style="left:610px;top:780px;width:700px;height:110px;border-radius:30px;background:#fff;color:{INK};
       display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:900;box-shadow:0 20px 40px rgba(15,23,42,.18)">Réserve ton Pass VIP gratuit</div>
  <div id="s8-url" class="abs" style="left:0;top:920px;width:1920px;text-align:center;font-size:44px;font-weight:800;color:{INK}">bakko.win</div>
"""
    js = '  tl.to("#s8-card", { x: -510, y: -60, scale: 0.3, opacity: 0, duration: 0.5, ease: "power3.in" }, 0);\n'
    js += '  tl.fromTo("#s8-flood", { clipPath: "circle(0% at 960px 380px)" }, { clipPath: "circle(130% at 960px 380px)", duration: 0.55, ease: "power2.inOut" }, 0.35);\n'
    js += '  tl.fromTo("#s8-logo", { scale: 0, rotation: -20 }, { scale: 1, rotation: 0, duration: 0.5, ease: "back.out(1.7)" }, 0.4);\n'
    js += '  tl.to("#s8-logo", { x: -380, duration: 0.5, ease: "power3.inOut" }, 0.85);\n'
    js += '  tl.fromTo("#s8-word", { clipPath: "inset(0% 100% 0% 0%)", x: -200 }, { clipPath: "inset(0% 0% 0% 0%)", x: -140, duration: 0.55, ease: "power3.out" }, 1.0);\n'
    js += rise_in("#s8-tag", 1.45, 30, 0.5)
    js += '  tl.fromTo("#s8-cta", { opacity: 0, y: 30, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.6)" }, 2.7);\n'
    js += rise_in("#s8-url", 3.0, 16, 0.4)
    return scene("s8", "", body, js)


for name, fn in [("s1", s1), ("s2", s2), ("s3", s3), ("s4", s4), ("s5", s5), ("s6", s6), ("s7", s7), ("s8", s8)]:
    with open(f"{D}/compositions/{name}.html", "w", encoding="utf-8") as f:
        f.write(fn())
print("ok")
