"""Pub BAKKO, version Reels (9:16, 1080x1920) : écrit reels/compositions/*.html et reels/index.html.

Même voix, même minutage et mêmes écrans de téléphone que la version 16:9 (generer_scenes.py) ;
seuls les plans sont recomposés à la verticale. Relancer après chaque nouvelle voix :
    python generer_scenes.py && python generer_reels.py

Zone sûre (TikTok, Reels, Shorts) : textes entre y 288 et 1248, x 120 et 888.
"""
import os
import shutil

import generer_scenes as G
from generer_scenes import (A, BONUS, GOLD, GREEN, GROUND, INK, L, LAST, MUTED, START, bill, cash, hide, receipt,
                            rise_in, scene, swap_in, swap_out)

D = G.D
R = os.path.join(D, "reels")
G.W, G.H = 1080, 1920
G.OUT = R
# Téléphone centré, sous le bloc de texte : centre vers (540, 1130) px, environ 820 px de haut.
G.PH = {"x": 0.0, "y": -0.7, "below": -6.8, "exit_x": 4.2, "out_y": -7.6, "cam_z": 14.8, "cam_y": 0.25,
        "coin_vx": "(rnd() - 0.5) * 3.2", "coin_vy": "1.8 + rnd() * 1.8"}
PX, PY = 540, 1130
X0 = 150  # bord gauche de la colonne de texte (les entrées glissent de 30 px depuis la gauche)

_base = G.base_css


def reels_css():
    return _base() + f"""
  .kicker, .big, .mid {{ left:{X0}px; }}
  .big {{ font-size:150px; }}
  .mid {{ font-size:50px; }}
  .center {{ left:0; width:{G.W}px; text-align:center; }}
  .receipt {{ width:360px; padding:30px 30px 52px; }}
  .receipt .hd {{ font-size:30px; }}
  .receipt .sub {{ font-size:22px; }}
  .receipt .rule {{ margin:16px 0; }}
  .receipt .row {{ font-size:24px; }}
  .receipt .tot {{ font-size:30px; }}
  .chip {{ font-size:40px; font-weight:800; letter-spacing:-.02em; padding:12px 26px; border-radius:999px; background:#fff;
           border:3px solid #E2E8F0; box-shadow:0 10px 24px rgba(15,23,42,.10); white-space:nowrap; }}
  .row2 {{ display:flex; align-items:center; gap:20px; }}
"""


G.base_css = reels_css


# ------------------------------------------------------------------ S1 : l'argent part (tickets de caisse)
def s1():
    s = "s1"
    t_dep = L(s, A("l01", "depenses", 0.68))
    t_p = [L(s, A("l02", "shawarma", 0.0)), L(s, A("l02", "barbier", 0.32)), L(s, A("l02", "baskets", 0.78))]
    t_l03 = L(s, START["l03"])
    t_part = L(s, A("l03", "part", 0.72))
    t_arg = L(s, A("l03", "argent", 0.3))
    items = ["Shawarma.", "Barbier.", "Baskets."]
    rec = [("SHAWARMA", "Lomé · comptoir", "1 x Shawarma", "1 500", "Payé en espèces", -3, 250, 905),
           ("BARBIER", "Lomé · salon", "1 x Coupe homme", "1 000", "Payé par Flooz", 4, 410, 935),
           ("BOUTIQUE", "Lomé · chaussures", "1 x Baskets", "15 000", "Payé par Mixx", -2, 330, 965)]
    body = f"""
  <div id="s1-kicker" class="kicker" style="top:320px">Chaque jour</div>
  <div id="s1-w0" class="big" style="top:385px;font-size:140px">Lomé.</div>
  {''.join(f'<div id="s1-w{i + 1}" class="big" style="top:{380 + i * 108}px;font-size:112px">{w}</div>' for i, w in enumerate(items))}
  <div id="s1-spent" class="mid" style="top:722px;color:{MUTED};font-weight:600;font-size:40px">Dépensé aujourd'hui</div>
  <div id="s1-n3" class="big" style="top:772px;font-size:96px">− 17 500 F</div>
  {''.join(receipt(f"s1-r{i}", x, y, a, b, c, d, e) for i, (a, b, c, d, e, r, x, y) in enumerate(rec))}
  {bill("s1-hero", 330, 860)}
  <div id="s1-gone" class="big" style="top:640px;font-size:190px">Parti.</div>
"""
    js = hide(["#s1-w1", "#s1-w2", "#s1-w3", "#s1-n3", "#s1-spent", "#s1-gone"])
    js += '  tl.set(["#s1-r0-p", "#s1-r1-p", "#s1-r2-p"], { clipPath: "inset(0% 0% 100% 0%)" }, 0);\n'
    # image 0 = vignette : « Chaque jour / Lomé. » + un vrai billet de 1 000 F
    js += f'  tl.fromTo("#s1-hero", {{ rotation: -9, scale: 1.42, y: 14 }}, {{ rotation: -3, scale: 1.34, y: -10, duration: {t_dep:.3f}, ease: "sine.inOut" }}, 0);\n'
    js += f'  tl.fromTo("#s1-w0", {{ x: 0, scale: 1.02, transformOrigin: "0% 50%" }}, {{ x: -8, scale: 1, duration: {t_p[0]:.3f}, ease: "sine.inOut" }}, 0);\n'
    js += f'  tl.fromTo("#s1-kicker", {{ x: 0 }}, {{ x: -6, duration: {t_p[0]:.3f}, ease: "sine.inOut" }}, 0);\n'
    js += f'  tl.to("#s1-hero", {{ x: 760, y: -260, rotation: 18, scale: 0.7, filter: "blur(8px)", duration: 0.5, ease: "power3.in" }}, {t_dep:.3f});\n'
    js += swap_out("#s1-w0", t_p[0] - 0.08, 0.12)
    for i, tp in enumerate(t_p):
        r = rec[i][5]
        js += (f'  tl.fromTo("#s1-r{i}", {{ y: -240, rotation: 0 }}, {{ y: 0, rotation: {r}, duration: 0.6, ease: "power3.out" }}, {tp - 0.05:.3f});\n'
               f'  tl.fromTo("#s1-r{i}-p", {{ clipPath: "inset(0% 0% 100% 0%)" }}, {{ clipPath: "inset(0% 0% 0% 0%)", duration: 0.5, ease: "power2.out" }}, {tp - 0.05:.3f});\n')
        js += swap_in(f"#s1-w{i + 1}", tp + 0.02)
    js += rise_in("#s1-spent", t_p[2] + 0.15, 20, 0.3)
    js += f'  tl.fromTo("#s1-n3", {{ opacity: 0, y: -24 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)" }}, {t_p[2] + 0.25:.3f});\n'
    for i in range(3):
        js += (f'  tl.to("#s1-r{i}", {{ y: 1050, rotation: {12 - i * 9}, filter: "blur(6px)", duration: 0.45, '
               f'ease: "power3.in" }}, {t_l03 + i * 0.05:.3f});\n')
    for sel in ["#s1-w1", "#s1-w2", "#s1-w3", "#s1-kicker", "#s1-spent", "#s1-n3"]:
        js += swap_out(sel, t_arg, 0.2)
    # le billet revient au centre de l'image, puis s'envole
    js += (f'  tl.fromTo("#s1-hero", {{ x: 0, y: -120, rotation: -14, scale: 0.9, filter: "blur(10px)" }}, '
           f'{{ x: 0, y: -120, rotation: -6, scale: 1.45, filter: "blur(0px)", duration: 0.45, ease: "back.out(1.6)", immediateRender: false }}, {t_arg + 0.08:.3f});\n')
    js += (f'  tl.to("#s1-hero", {{ x: 450, y: -1260, scale: 0.35, rotation: 38, filter: "blur(10px)", '
           f'duration: 0.5, ease: "power2.in" }}, {t_part - 0.1:.3f});\n')
    js += swap_in("#s1-gone", t_part - 0.05, 0.25)
    return scene(s, body, js)


# ------------------------------------------------------------------ logo empilé (vertical)
def vlockup(prefix, top, tile=260, word=220):
    img = round(tile * 0.85)
    return f"""<div id="{prefix}-logo" class="tile" style="left:{(G.W - tile) // 2}px;top:{top}px;width:{tile}px;height:{tile}px;border-radius:{round(tile * 0.25)}px"><img src="assets/img/logo.svg" style="width:{img}px;height:{img}px" alt="Bakko"></div>
  <div id="{prefix}-word" class="abs center" style="top:{top + tile + 10}px;font-size:{word}px;font-weight:900;letter-spacing:-.05em;color:{INK};line-height:1">bakko</div>"""


def vlockup_js(prefix, t):
    return (f'  tl.fromTo("#{prefix}-logo", {{ scale: 0, rotation: -20 }}, {{ scale: 1, rotation: 0, duration: 0.5, ease: "back.out(1.7)" }}, {t:.3f});\n'
            f'  tl.fromTo("#{prefix}-word", {{ opacity: 0, y: 60, filter: "blur(12px)" }}, {{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }}, {t + 0.3:.3f});\n')


# ------------------------------------------------------------------ S2 : et s'il revenait ? → Bakko
def s2():
    s = "s2"
    t_q = L(s, START["l04"])
    t_b = L(s, START["l05"])
    body = f"""
  <div id="s2-gone" class="big" style="top:640px;font-size:190px">Parti.</div>
  <div id="s2-q" class="big" style="top:330px;font-size:170px">Et si…</div>
  {bill("s2-bill", 330, 780)}
  <div id="s2-flood" class="full" style="background:{GREEN}"></div>
  {vlockup("s2", 520)}
"""
    js = hide(["#s2-q"]) + swap_out("#s2-gone", max(0.3, t_q + 0.25), 0.2)
    js += (f'  tl.fromTo("#s2-bill", {{ x: 450, y: -1180, scale: 0.35, rotation: 38, filter: "blur(10px)" }}, '
           f'{{ x: 0, y: 0, scale: 1.4, rotation: -6, filter: "blur(0px)", duration: 0.8, ease: "power3.out" }}, {max(0.1, t_q - 0.05):.3f});\n')
    js += swap_in("#s2-q", t_q + 0.2, 0.25)
    js += swap_out("#s2-q", t_b - 0.15, 0.15)
    js += f'  tl.to("#s2-bill", {{ scale: 0, rotation: -120, duration: 0.25, ease: "power2.in" }}, {t_b - 0.2:.3f});\n'
    js += f'  tl.fromTo("#s2-flood", {{ clipPath: "circle(0% at 50% 50%)" }}, {{ clipPath: "circle(75% at 50% 50%)", duration: 0.55, ease: "power2.inOut" }}, {t_b - 0.1:.3f});\n'
    js += vlockup_js("s2", t_b - 0.1)
    return scene(s, body, js)


# ------------------------------------------------------------------ S3 : payer, scanner, valider (téléphone 3D en dessous)
def s3():
    s = "s3"
    t_es, t_mx, t_fl = (L(s, A("l06", "especes", 0.5)), L(s, A("l06", "mixx", 0.72)), L(s, A("l06", "flooz", 0.88)))
    t_sc = L(s, START["l07"])
    t_va = L(s, A("l07", "vendeur", 0.53))
    body = f"""
  <div class="full" style="background:{GREEN}"></div>
  <div id="s3-sheet" class="full" style="background:{GROUND}">
    <div id="s3-v1" class="big" style="top:320px">Paie.</div>
    <div id="s3-s1" class="kicker" style="top:485px">comme d'habitude</div>
    <div class="abs row2" style="left:{X0}px;top:570px;gap:14px">
      <div id="s3-m0" class="chip">Espèces</div><div id="s3-m1" class="chip">Mixx by Yas</div><div id="s3-m2" class="chip">Flooz</div>
    </div>
    <div id="s3-v2" class="big" style="top:330px">Scanne.</div>
    <div id="s3-s2" class="kicker" style="top:500px">le QR posé à la caisse</div>
    <div id="s3-v3" class="big" style="top:330px">Validé.</div>
    <div id="s3-s3" class="kicker" style="top:500px">en 2 secondes</div>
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
    js += swap_out("#s3-v2", t_va - 0.3) + swap_out("#s3-s2", t_va - 0.3)
    js += swap_in("#s3-v3", t_va - 0.2) + rise_in("#s3-s3", t_va - 0.1, 20, 0.35)
    return scene(s, body, js)


# ------------------------------------------------------------------ S4 : l'argent revient (pièces au-dessus du titre)
def s4():
    s = "s4"
    t_rev = L(s, A("l08", "revient", 0.6))
    body = f"""
  <div class="full" style="background:{GROUND}"></div>
  <div id="s4-flood" class="full" style="background:{GREEN}"></div>
  <div id="s4-h1" class="big" style="top:330px;font-size:136px">Ton argent</div>
  <div id="s4-h2" class="big" style="top:462px;font-size:136px">revient.</div>
  <div id="s4-note" class="abs" style="left:{X0}px;top:640px;font-size:30px;font-weight:600;color:{INK};opacity:.7">montant d'exemple</div>
  {bill("s4-bill", -500, -300)}
"""
    js = hide(["#s4-h1", "#s4-h2", "#s4-note"])
    js += f'  tl.fromTo("#s4-flood", {{ clipPath: "circle(0% at {PX}px {PY}px)" }}, {{ clipPath: "circle(140% at {PX}px {PY}px)", duration: 0.5, ease: "power2.inOut" }}, 0.05);\n'
    js += ('  tl.fromTo("#s4-bill", { x: 0, y: 0, rotation: -30, scale: 1.2, filter: "blur(10px)" }, '
           f'{{ x: {PX - 210 + 500}, y: {PY - 105 + 300}, rotation: 8, scale: 0.2, filter: "blur(0px)", duration: 0.95, ease: "power3.in" }}, 0.35);\n')
    js += '  tl.set("#s4-bill", { opacity: 0 }, 1.3);\n'
    js += swap_in("#s4-h1", max(1.35, t_rev - 0.35), 0.25) + swap_in("#s4-h2", max(1.55, t_rev - 0.1), 0.25)
    js += swap_in("#s4-note", 1.5, 0.25)
    return scene(s, body, js)


# ------------------------------------------------------------------ S5 : encaisser
def s5():
    s = "s5"

    def icon(path):
        return f'<svg viewBox="0 0 48 48" width="50" height="50">{path}</svg>'
    WIFI = icon(f'<path d="M6 18c10-9 26-9 36 0M12 25c7-6 17-6 24 0M18 32c4-3 8-3 12 0" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/><circle cx="24" cy="39" r="3.5" fill="{INK}"/>')
    CALL = icon(f'<path d="M14 6l7 9-4 5c2 5 6 9 11 11l5-4 9 7-4 7C24 41 7 24 7 10z" fill="none" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>')
    WALLET = icon(f'<rect x="5" y="12" width="38" height="28" rx="6" fill="none" stroke="{INK}" stroke-width="4.5"/><path d="M31 22h12v10H31a5 5 0 010-10z" fill="none" stroke="{INK}" stroke-width="4.5"/>')
    t_in, t_ap = L(s, A("l09", "forfait", 0.55)), L(s, A("l09", "internet", 0.65)) + 0.25
    t_10 = L(s, START["l10"]) + 0.25
    t_mx, t_fl = L(s, A("l10", "retire", 0.35)) - 0.1, L(s, A("l10", "mixx", 0.6)) - 0.1
    row = 'class="mid row2" style="top:{}px;font-size:46px"'
    body = f"""
  <div class="full" style="background:{GREEN}"></div>
  <div id="s5-old" class="full">
    <div class="big" style="top:330px;font-size:136px">Ton argent</div>
    <div class="big" style="top:462px;font-size:136px">revient.</div>
  </div>
  <div id="s5-sheet" class="full" style="background:{GROUND}"></div>
  <div id="s5-k" class="kicker" style="top:300px">Dès</div>
  <div id="s5-n1" class="big" style="top:350px;font-size:180px">200 F</div>
  <div id="s5-n2" class="big" style="top:350px;font-size:180px">2 000 F</div>
  <div id="s5-a1" {row.format(548)}>{WIFI}<span>Forfait internet</span></div>
  <div id="s5-a2" {row.format(618)}>{CALL}<span>Forfait appel</span></div>
  <div id="s5-b1" {row.format(548)}>{WALLET}<span>Retrait Mixx by Yas</span></div>
  <div id="s5-b2" {row.format(618)}>{WALLET}<span>Retrait Flooz</span></div>
"""
    js = hide(["#s5-n2", "#s5-b1", "#s5-b2", "#s5-k", "#s5-n1", "#s5-a1", "#s5-a2"])
    js += '  tl.to("#s5-old", { opacity: 0, filter: "blur(10px)", duration: 0.2, ease: "power2.in" }, 0);\n'
    js += '  tl.fromTo("#s5-sheet", { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.55, ease: "power3.inOut" }, 0.05);\n'
    js += rise_in("#s5-k", 0.35, 20, 0.35)
    js += '  tl.fromTo("#s5-n1", { opacity: 0, scale: 1.25, filter: "blur(12px)", transformOrigin: "0% 50%" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }, 0.45);\n'
    js += rise_in("#s5-a1", t_in, 24, 0.35) + rise_in("#s5-a2", t_ap, 24, 0.35)
    js += swap_out("#s5-n1", t_10 - 0.05) + swap_out("#s5-a1", t_10 - 0.05) + swap_out("#s5-a2", t_10 - 0.05)
    js += f'  tl.fromTo("#s5-n2", {{ opacity: 0, scale: 1.25, filter: "blur(12px)", transformOrigin: "0% 50%" }}, {{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.4, ease: "expo.out" }}, {t_10 + 0.05:.3f});\n'
    js += rise_in("#s5-b1", t_mx, 24, 0.35) + rise_in("#s5-b2", t_fl, 24, 0.35)
    return scene(s, body, js)


# ------------------------------------------------------------------ S6 : gratuit, même en espèces
def s6():
    s = "s6"
    t_esp = L(s, A("l11", "et", 0.4))
    body = f"""
  <div class="full" style="background:{GROUND}"></div>
  <div id="s6-layer" class="full" style="background:{GREEN}">
    <div id="s6-t1" class="big" style="top:322px;font-size:150px">100&nbsp;%<br>gratuit.</div>
    <div id="s6-t2" class="mid" style="top:625px;font-size:46px;line-height:1.25">Zéro abonnement.<br>Zéro carte bancaire.</div>
    <div id="s6-t3" class="big" style="top:770px;font-size:120px">Même en<br>espèces.</div>
    {cash("s6-bill", 340, 1310, 420)}
  </div>
"""
    js = hide(["#s6-t1", "#s6-t2", "#s6-t3"])
    js += f'  tl.fromTo("#s6-layer", {{ x: {G.W}, filter: "blur(18px)" }}, {{ x: 0, filter: "blur(0px)", duration: 0.34, ease: "power3.out" }}, 0);\n'
    js += swap_in("#s6-t1", 0.3, 0.25) + rise_in("#s6-t2", 0.65, 20, 0.35)
    js += swap_in("#s6-t3", t_esp, 0.25)
    js += (f'  tl.fromTo("#s6-bill", {{ x: 500, y: 300, rotation: 30, scale: 0.8, filter: "blur(10px)" }}, '
           f'{{ x: 0, y: 0, rotation: -8, scale: 1, filter: "blur(0px)", duration: 0.55, ease: "back.out(1.4)" }}, {t_esp + 0.15:.3f});\n')
    return scene(s, body, js)


# ------------------------------------------------------------------ S7 : liste d'attente (téléphone 3D en dessous)
def s7():
    s = "s7"
    t_places = L(s, A("l12", "cinq", 0.6))
    t_offer = L(s, A(BONUS, "cinq", 0.4))
    t_cond = L(s, A(BONUS, "debloques", 0.75))
    body = f"""
  <div class="full" style="background:{GREEN}"></div>
  <div id="s7-layer" class="full" style="background:{GROUND}">
    <div id="s7-k" class="kicker" style="top:300px;font-size:38px">Liste d'attente · lancement à Lomé</div>
    <div id="s7-t1" class="big" style="top:358px;font-size:104px">L'app arrive.</div>
    <div id="s7-n" class="big" style="top:350px;font-size:120px">500 places.</div>
    <img id="s7-coin" class="abs" src="assets/img/billets/piece-500.png" alt="Pièce de 500 F CFA" style="left:{X0 - 6}px;top:478px;width:104px;height:106px;filter:drop-shadow(0 10px 16px rgba(15,23,42,.3))">
    <div id="s7-stamp" class="abs" style="left:{X0 + 112}px;top:492px;background:{GOLD};color:{INK};font-size:42px;font-weight:900;letter-spacing:-.03em;
         padding:9px 22px;border-radius:18px;box-shadow:0 14px 28px rgba(15,23,42,.2)">+500 F de bonus de départ</div>
    <div id="s7-s" class="mid" style="top:604px;color:{MUTED};font-weight:600;font-size:32px;line-height:1.3">Pour chaque inscrit, débloqués dès ton<br>1er achat chez un partenaire.</div>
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


# ------------------------------------------------------------------ S8 : carte de fin (tout dans la zone sûre)
def s8():
    s = "s8"
    t_tag = L(s, A(LAST, "ton", 0.2))
    t_url = L(s, A(LAST, "inscris", 0.55))
    body = f"""
  <div id="s8-flood" class="full" style="background:{GREEN}"></div>
  {vlockup("s8", 320, 220, 200)}
  <div id="s8-tag" class="abs center" style="top:810px;font-size:92px;font-weight:900;letter-spacing:-.035em;line-height:.98;color:{INK}">Ton argent<br>revient.</div>
  <div id="s8-cta" class="abs" style="left:200px;top:1020px;width:680px;height:108px;border-radius:30px;background:{INK};color:#fff;
       display:flex;align-items:center;justify-content:center;font-size:42px;font-weight:900;box-shadow:0 20px 40px rgba(15,23,42,.25)">Rejoins la liste d'attente</div>
  <div id="s8-url" class="abs center" style="top:1152px;font-size:54px;font-weight:900;letter-spacing:-.02em;color:{INK}">bakko.win</div>
"""
    js = hide(["#s8-tag", "#s8-cta", "#s8-url"])
    js += f'  tl.fromTo("#s8-flood", {{ clipPath: "circle(0% at {PX}px {PY}px)" }}, {{ clipPath: "circle(140% at {PX}px {PY}px)", duration: 0.6, ease: "power2.inOut" }}, 0);\n'
    js += vlockup_js("s8", 0.45)
    js += rise_in("#s8-tag", max(1.3, t_tag), 30, 0.5)
    js += f'  tl.fromTo("#s8-cta", {{ opacity: 0, y: 30, scale: 0.9 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.6)" }}, {max(1.9, t_url):.3f});\n'
    js += rise_in("#s8-url", max(2.2, t_url + 0.3), 16, 0.4)
    return scene(s, body, js)


# ------------------------------------------------------------------ fichiers partagés avec la version 16:9
def sync_assets():
    vdir = f"{R}/assets/voice"
    if os.path.isdir(vdir):  # anciennes lignes (la voix a pu changer de nombre de lignes)
        for f in os.listdir(vdir):
            if f.endswith(".wav") and f[:-4] not in G.ORDER:
                os.remove(f"{vdir}/{f}")
    files = [f"assets/voice/{i}.wav" for i in G.ORDER] + [f"assets/audio/{f}" for f in os.listdir(f"{D}/assets/audio")]
    files += ["assets/img/logo.svg", "models/iphone.glb"]
    files += [f"assets/img/billets/{f}" for f in os.listdir(f"{D}/assets/img/billets") if f.endswith(".png")]
    for rel in files:
        src, dst = os.path.join(D, rel), os.path.join(R, rel)
        if os.path.exists(dst) and os.path.getsize(dst) == os.path.getsize(src) and os.path.getmtime(dst) >= os.path.getmtime(src):
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)


if __name__ == "__main__":
    sync_assets()
    G.write_all([("s1", s1), ("s2", s2), ("s3", s3), ("s4", s4), ("s5", s5), ("s6", s6), ("s7", s7), ("s8", s8)])
