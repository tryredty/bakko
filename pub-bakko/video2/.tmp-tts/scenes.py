

# ------------------------------------------------------------------ s1 : le commentaire + la tapette (image 0 = vignette) + boucle ouverte
def s1():
    s = "s1"
    t_snap = L(s, w("l01", 3))
    t_bq, t_vp, t_je = L(s, ST["l02"]), L(s, w("l02", 2)), L(s, w("l02", 5))
    body = f"""
  {trap("s1-trap", 130, 960)}
  <div id="s1-bub" class="abs" style="left:110px;top:300px;width:860px;padding:38px 52px 46px;background:#fff;border-radius:48px;box-shadow:0 24px 40px rgba(15,23,42,.18)">
    <svg class="abs" width="80" height="48" style="left:72px;bottom:-40px"><path d="M0 0 H80 L10 48 Z" fill="#fff"/></svg>
    <div style="display:flex;align-items:center;gap:18px;font-size:34px;font-weight:700;color:{MUTED};letter-spacing:-.01em">
      <svg width="58" height="58" viewBox="0 0 58 58"><circle cx="29" cy="29" r="29" fill="#E2E8F0"/><circle cx="29" cy="23" r="10" fill="#94A3B8"/><path d="M11 49 C14 37 44 37 47 49" fill="#94A3B8"/></svg>
      Un commentaire</div>
    <div style="margin-top:18px;font-size:124px;font-weight:900;letter-spacing:-.045em;line-height:.92;white-space:nowrap">C'est quoi<br>le piège ?</div>
  </div>
  <div id="s1-c1" class="t" style="top:772px;font-size:88px">Bonne question.</div>
  <div id="s1-c2" class="t" style="top:760px;font-size:88px">Le vrai piège ?</div>
  <div id="s1-k" class="k" style="top:862px;font-size:50px">Je te le montre <span class="hl" style="background:#fff">à la fin.</span></div>
"""
    js = hide(["#s1-c1", "#s1-c2", "#s1-k"])
    js += f'  tl.fromTo("#s1-bub", {{ scale: 0.97, transformOrigin: "20% 100%" }}, {{ scale: 1, duration: 0.5, ease: "power2.out" }}, 0);\n'
    js += f'  tl.fromTo("#s1-trap", {{ scale: 1 }}, {{ scale: 1.035, duration: {t_snap:.3f}, ease: "sine.in" }}, 0);\n'
    js += trap_js("s1-trap", t_snap)
    js += shake("#s1-stage", t_snap, 12)
    js += captions([("#s1-c1", t_bq), ("#s1-c2", t_vp)])
    js += rise_in("#s1-k", t_je - 0.05, 24, 0.3)
    js += f'  tl.to("#s1-trap", {{ scale: 1.1, y: 40, duration: {L(s, ST["l03"]) - t_vp:.3f}, ease: "sine.inOut" }}, {t_vp:.3f});\n'
    return scene(s, GREEN, body, js)


# ------------------------------------------------------------------ s3 : comme d'habitude, même en espèces
def s3():
    s = "s3"
    t_com, t_meme, t_esp = L(s, w("l04", 2)), L(s, w("l04", 4)), L(s, w("l04", 6))
    body = f"""
  <div id="s3-c1" class="t" style="top:300px;font-size:150px">Tu paies</div>
  <div id="s3-c2" class="t" style="top:316px;font-size:92px">comme d'habitude,</div>
  <div id="s3-c3" class="t" style="top:300px;font-size:96px">même<br>en espèces.</div>
  <div id="s3-rec" class="receipt" data-layout-ignore style="left:130px;top:540px;width:470px">
    <div class="hd">SHAWARMA</div><div class="sub">Lomé · comptoir</div>
    <div class="rule"></div>
    <div class="row"><span>1 x Shawarma</span><span>1 500</span></div>
    <div class="row"><span>1 x Sucrerie</span><span>300</span></div>
    <div class="rule"></div>
    <div class="tot"><span>TOTAL</span><span>1 800 F</span></div>
    <div class="sub" style="margin-top:14px">Prix normal</div>
  </div>
  {cash("s3-cash", 628, 760, 320)}
  <div id="s3-chips" class="abs" style="left:130px;top:1110px;display:flex;gap:14px">
    <div id="s3-k1" class="chip" style="position:relative">Espèces</div>
    <div id="s3-k2" class="chip" style="position:relative">Mixx by Yas</div>
    <div id="s3-k3" class="chip" style="position:relative">Flooz</div>
  </div>
"""
    js = hide(["#s3-c2", "#s3-c3", "#s3-cash", "#s3-k1", "#s3-k2", "#s3-k3"])
    js += '  gsap.set("#s3-rec", { clipPath: "inset(0% 0% 100% 0%)" });\n'
    js += '  tl.to("#s3-rec", { clipPath: "inset(0% 0% 0% 0%)", duration: 0.5, ease: "steps(12)" }, 0.02);\n'
    js += '  tl.set("#s3-c1", { opacity: 1 }, 0);\n'
    js += swap_out("#s3-c1", t_com - 0.07) + swap_in("#s3-c2", t_com)
    js += swap_out("#s3-c2", t_meme - 0.07) + swap_in("#s3-c3", t_meme)
    for i in range(3):
        js += pop_in(f"#s3-k{i + 1}", t_com + 0.05 + i * 0.1, 0.3, 0.5)
    js += (f'  tl.fromTo("#s3-cash", {{ opacity: 0, y: 260, rotation: -14 }}, '
           f'{{ opacity: 1, y: 0, rotation: 0, duration: 0.32, ease: "back.out(1.6)" }}, {t_esp - 0.2:.3f});\n')
    js += f'  tl.to("#s3-k1", {{ scale: 1.14, duration: 0.1, yoyo: true, repeat: 1, ease: "power1.out" }}, {t_esp:.3f});\n'
    return scene(s, GREEN, body, js)


# ------------------------------------------------------------------ s4 : le vendeur paie Bakko, Bakko t'en reverse une grande partie
def s4():
    s = "s4"
    t_paie, t_et, t_rev, t_gp = L(s, w("l05", 4)), L(s, w("l05", 6)), L(s, w("l05", 9)), L(s, w("l05", 10))
    body = f"""
  <div id="s4-c1" class="t" style="top:300px;font-size:150px">Le vendeur</div>
  <div id="s4-c2" class="t" style="top:300px;font-size:150px">paie Bakko.</div>
  <div id="s4-c4" class="t" style="top:300px;font-size:84px">Bakko t'en reverse<br><span id="s4-c5" class="hl">une grande partie</span></div>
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
    js = hide(["#s4-c2", "#s4-c4", "#s4-c5", "#s4-shop", "#s4-l1", "#s4-tile", "#s4-l2", "#s4-arrow",
               "#s4-com", "#s4-p0", "#s4-p1", "#s4-p2", "#s4-notif", "#s4-amt"])
    js += captions([("#s4-c1", 0.02), ("#s4-c2", t_paie), ("#s4-c4", t_et - 0.05)])
    js += f'  tl.fromTo("#s4-c5", {{ opacity: 0, y: 24 }}, {{ opacity: 1, y: 0, duration: 0.22, ease: "power3.out" }}, {t_gp - 0.05:.3f});\n'
    js += pop_in("#s4-shop", 0.0, 0.4, 0.6) + rise_in("#s4-l1", 0.1, 20, 0.3)
    js += pop_in("#s4-tile", t_paie - 0.3, 0.4, 0.5) + rise_in("#s4-l2", t_paie - 0.2, 20, 0.3)
    js += rise_in("#s4-arrow", t_paie, 0, 0.25) + rise_in("#s4-com", t_paie + 0.05, 10, 0.25)
    for i in range(3):  # la commission : boutique -> Bakko
        ti = t_paie + 0.05 + i * 0.09
        js += f'  tl.set("#s4-p{i}", {{ opacity: 1 }}, {ti:.3f});\n'
        js += (f'  tl.fromTo("#s4-p{i}", {{ x: 0, y: 0, rotation: 0 }}, {{ keyframes: [{{ x: 160, y: -110, duration: 0.22, ease: "power1.out" }}, '
               f'{{ x: {452 + i * 20}, y: {14 + i * 12}, rotation: {200 + i * 40}, duration: 0.24, ease: "power1.in" }}] }}, {ti:.3f});\n')
    js += f'  tl.to("#s4-tile", {{ scale: 1.08, duration: 0.08, yoyo: true, repeat: 1, ease: "power1.out" }}, {t_paie + 0.5:.3f});\n'
    js += f'  tl.fromTo("#s4-notif", {{ opacity: 0, y: -60 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }}, {t_rev - 0.3:.3f});\n'
    for i in range(2):  # deux pièces sur trois descendent vers toi : une grande partie
        ti = t_rev + i * 0.1
        js += (f'  tl.to("#s4-p{i}", {{ keyframes: [{{ x: {300 + i * 40}, y: 140, duration: 0.2, ease: "power1.out" }}, '
               f'{{ x: {380 + i * 50}, y: 360, rotation: 520, scale: 0.8, duration: 0.25, ease: "power2.in" }}, '
               f'{{ opacity: 0, duration: 0.05 }}] }}, {ti:.3f});\n')
    js += pop_in("#s4-amt", t_rev + 0.5, 0.35, 0.3)
    js += f'  tl.to("#s4-notif", {{ scale: 1.045, duration: 0.09, yoyo: true, repeat: 3, ease: "sine.inOut" }}, {t_rev + 0.55:.3f});\n'
    return scene(s, GROUND, body, js)


# ------------------------------------------------------------------ s5 : DROP 1, plus de 200 inscrits en 24 h, ton quartier
def s5():
    s = "s5"
    t_ins, t_lome, t_24, t_tes, t_qu = (L(s, w("l06", 5)), L(s, w("l06", 7)), L(s, w("l06", 9)),
                                         L(s, w("l06", 11)), L(s, w("l06", 14)))
    chips, k = "", 0
    for r, row in enumerate(QUARTIERS):
        chips += f'<div class="abs" style="left:130px;top:{836 + r * 62}px;display:flex;gap:12px">'
        for q in row:
            name, _, rank = q.partition("|")
            badge = (f'<span style="background:{GOLD};border-radius:9px;padding:0 9px;margin-left:8px;font-size:26px;'
                     f'vertical-align:3px">{rank}</span>') if rank else ""
            chips += f'<div id="s5-z{k}" class="chip" style="position:relative;font-size:32px;padding:6px 18px;border-radius:14px">{name}{badge}</div>'
            k += 1
        chips += "</div>"
    body = f"""
  <div id="s5-n" class="t" style="top:300px;font-size:300px;letter-spacing:-.06em">+0</div>
  <div id="s5-sub" class="t" style="top:592px;font-size:92px">inscrits à Lomé</div>
  <div id="s5-24" class="abs" style="left:130px;top:700px;padding:8px 26px 14px;background:{INK};color:#fff;border-radius:24px;
       font-size:84px;font-weight:900;letter-spacing:-.04em;line-height:1;white-space:nowrap">en 24 heures.</div>
  {chips}
  <div id="s5-q" class="t" style="top:1040px;font-size:72px">T'es de quel<br>quartier ?</div>
  <div id="s5-cm" class="k" style="top:1190px;font-size:40px">Dis-le en commentaire ↓</div>
"""
    js = hide(["#s5-sub", "#s5-24", "#s5-q", "#s5-cm"] + [f"#s5-z{i}" for i in range(k)])
    js += f'  tl.fromTo("#s5-stage", {{ scale: 1.14, transformOrigin: "50% 30%" }}, {{ scale: 1, duration: 0.42, ease: "expo.out" }}, 0);\n'
    js += ('  const cnt = { v: 0 };\n'
           f'  tl.to(cnt, {{ v: 200, duration: {L(s, w("l06", 4, 1.0)):.3f}, ease: "power2.out", '
           'onUpdate: () => { document.querySelector("#s5-n").textContent = "+" + Math.round(cnt.v); } }, 0.0);\n')
    js += rise_in("#s5-sub", t_ins - 0.05, 24, 0.3)
    js += slam("#s5-24", t_24, 1.9, 0.12, -3)
    js += shake("#s5-stage", t_24, 9, 0.22)
    for i in range(k):
        js += pop_in(f"#s5-z{i}", t_lome - 0.05 + i * 0.07, 0.3, 0.3)
        js += f'  tl.set("#s5-z{i}", {{ rotation: {(-2.5 if i % 2 else 2.5)} }}, 0);\n'
    js += rise_in("#s5-q", t_tes - 0.15, 24, 0.3)
    js += rise_in("#s5-cm", t_qu, 16, 0.3)
    return scene(s, GREEN, body, js)


# ------------------------------------------------------------------ s6 : le bonus de 500 F, expliqué (cadenas qui s'ouvre au 1er achat)
LOCK = f"""<svg width="120" height="150" viewBox="0 0 120 150" style="overflow:visible">
  <g id="s6-shk"><path d="M30 70 V42 a30 30 0 0 1 60 0 V70" fill="none" stroke="#94A3B8" stroke-width="14" stroke-linecap="round"/></g>
  <rect id="s6-lb" x="10" y="64" width="100" height="82" rx="18" fill="{INK}"/>
  <circle cx="60" cy="98" r="10" fill="#fff"/><rect x="55" y="100" width="10" height="22" rx="4" fill="#fff"/>
</svg>"""


def s6():
    s = "s6"
    (t_prem, t_500, t_bonus, t_deb, t_apres, t_achat, t_chez) = (
        L(s, w("l07", 6)), L(s, w("l07", 11)), L(s, w("l07", 15)), L(s, w("l07", 16)),
        L(s, w("l07", 17)), L(s, w("l07", 19)), L(s, w("l07", 20)))
    body = f"""
  <div id="s6-k" class="k" style="top:300px;font-size:52px">Pour les <span id="s6-kh" class="hl">500 premiers</span> inscrits</div>
  <img id="s6-coin" class="abs" data-layout-ignore src="assets/img/billets/piece-500.png" alt="Pièce de 500 F CFA" style="left:122px;top:390px;width:190px;height:194px;filter:drop-shadow(0 18px 24px rgba(15,23,42,.3))">
  <div id="s6-p" class="t" style="left:334px;top:400px;font-size:150px">+500 F</div>
  <div id="s6-b" class="k" style="left:340px;top:540px;font-size:56px;color:{MUTED}">de bonus</div>
  <div id="s6-lock" class="abs" data-layout-ignore style="left:770px;top:420px;width:120px;height:150px">{LOCK}</div>
  <div id="s6-r1" class="k" style="top:650px;font-size:44px;display:flex;align-items:center;gap:18px">
    <span style="width:56px;height:56px;border-radius:16px;background:{GREEN};display:inline-flex;align-items:center;justify-content:center;font-size:34px">1</span>Crédités sur ton compte Bakko</div>
  <div id="s6-r2" class="k" style="top:740px;font-size:44px;display:flex;align-items:center;gap:18px">
    <span style="width:56px;height:56px;border-radius:16px;background:{GREEN};display:inline-flex;align-items:center;justify-content:center;font-size:34px">2</span>Débloqués après ton 1<sup>er</sup> achat</div>
  <div id="s6-r3" class="k" style="left:204px;top:818px;font-size:36px;color:{MUTED};line-height:1.25">dès 1 000 F d'achat,<br>chez un commerçant partenaire</div>
  <div id="s6-rec" class="receipt" data-layout-ignore style="left:150px;top:960px;width:480px">
    <div class="hd">BOUTIQUE PARTENAIRE</div><div class="sub">ton 1<sup>er</sup> achat · exemple</div>
    <div class="rule"></div>
    <div class="tot"><span>TOTAL</span><span>1 500 F</span></div>
  </div>
  <div id="s6-st" class="abs" data-layout-allow-overlap style="left:300px;top:1110px;padding:6px 24px 10px;border:10px solid #00A855;border-radius:22px;
       color:#00A855;background:rgba(255,255,255,.7);font-size:60px;font-weight:900;letter-spacing:-.02em;line-height:1;white-space:nowrap">+500 F débloqués</div>
"""
    js = hide(["#s6-k", "#s6-coin", "#s6-p", "#s6-b", "#s6-lock", "#s6-r1", "#s6-r2", "#s6-r3", "#s6-rec", "#s6-st"])
    js += rise_in("#s6-k", 0.05, 20, 0.3)
    js += f'  gsap.set("#s6-kh", {{ backgroundColor: "rgba(0,210,106,0)" }});\n'
    js += f'  tl.to("#s6-kh", {{ backgroundColor: "rgba(0,210,106,1)", duration: 0.2 }}, {t_prem - 0.3:.3f});\n'
    js += (f'  tl.fromTo("#s6-coin", {{ opacity: 0, rotationY: 540, scale: 0.4 }}, '
           f'{{ opacity: 1, rotationY: 0, scale: 1, duration: 0.6, ease: "expo.out" }}, {t_500 - 0.25:.3f});\n')
    js += pop_in("#s6-p", t_500, 0.35, 0.6)
    js += rise_in("#s6-b", t_bonus - 0.1, 16, 0.3)
    js += pop_in("#s6-lock", t_bonus, 0.3, 0.5)
    js += rise_in("#s6-r1", t_bonus + 0.1, 20, 0.3)
    js += rise_in("#s6-r2", t_deb - 0.05, 20, 0.3)
    js += rise_in("#s6-rec", t_apres - 0.1, 60, 0.4)
    # au mot « achat » : le cadenas s'ouvre, le tampon tombe sur le ticket
    js += '  gsap.set("#s6-shk", { transformOrigin: "90px 70px" });\n'
    js += f'  tl.to("#s6-shk", {{ y: -22, rotation: 28, duration: 0.18, ease: "back.out(3)" }}, {t_achat:.3f});\n'
    js += f'  tl.to("#s6-lb", {{ fill: "{GREEN}", duration: 0.15 }}, {t_achat:.3f});\n'
    js += slam("#s6-st", t_achat + 0.12, 2.2, 0.12, -6)
    js += shake("#s6-stage", t_achat + 0.12, 8, 0.2)
    js += rise_in("#s6-r3", t_chez - 0.1, 16, 0.3)
    return scene(s, GROUND, body, js)


# ------------------------------------------------------------------ s7 : alors, le vrai piège ? (fond encre)
def s7():
    s = "s7"
    t_le, t_snap = L(s, w("l08", 1)), L(s, w("l08", 3))
    t_l09, t_tous, t_sans, t_rien = L(s, ST["l09"]), L(s, w("l09", 3)), L(s, w("l09", 6)), L(s, w("l09", 8))
    rows = [("Shawarma", "−1 500"), ("Zém", "−500"), ("Crédit", "−1 000"), ("Pagne", "−6 000"), ("Coiffeur", "−1 500")]
    rows_html = "".join(f'<div id="s7-r{i}" class="row"><span>{a}</span><span>{b}</span></div>' for i, (a, b) in enumerate(rows))
    body = f"""
  <div id="s7-c0" class="t" style="top:300px;font-size:180px;color:#fff">Alors…</div>
  <div id="s7-c1" class="t" style="top:300px;font-size:180px;color:#fff">Le vrai<br>piège ?</div>
  <div id="s7-c2" class="t" style="top:300px;font-size:112px;color:#fff">Dépenser tous<br>les jours…</div>
  <div id="s7-c3" class="t" style="left:146px;top:300px;font-size:112px;color:#fff">…sans rien<br>récupérer.</div>
  {trap("s7-trap", 130, 700)}
  <div id="s7-rec" class="receipt" data-layout-ignore style="left:170px;top:560px;width:610px">
    <div class="hd">TA SEMAINE</div><div class="sub">exemple</div>
    <div class="rule"></div>
    {rows_html}
    <div class="rule"></div>
    <div id="s7-tot" class="tot"><span>Dépensé</span><span>−10 500 F</span></div>
    <div id="s7-zero" class="tot" style="margin-top:16px;color:{RED};font-size:54px"><span>Récupéré</span><span>0 F</span></div>
  </div>
"""
    js = hide(["#s7-c1", "#s7-c2", "#s7-c3", "#s7-rec", "#s7-tot", "#s7-zero"] + [f"#s7-r{i}" for i in range(len(rows))])
    js += '  tl.set("#s7-c0", { opacity: 1 }, 0);\n'
    js += swap_out("#s7-c0", t_le - 0.07) + swap_in("#s7-c1", t_le)
    js += trap_js("s7-trap", t_snap)
    js += shake("#s7-stage", t_snap, 12)
    js += swap_out("#s7-c1", t_l09 - 0.07) + swap_in("#s7-c2", t_l09)
    js += swap_out("#s7-c2", t_sans - 0.07) + swap_in("#s7-c3", t_sans)
    js += f'  tl.to("#s7-trap", {{ y: 700, opacity: 0, duration: 0.35, ease: "power3.in" }}, {t_l09 - 0.1:.3f});\n'
    js += f'  tl.fromTo("#s7-rec", {{ opacity: 0, y: 500 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "expo.out" }}, {t_l09 + 0.15:.3f});\n'
    step = (t_rien - 0.25 - (t_tous - 0.05)) / (len(rows) + 1)
    for i in range(len(rows)):
        js += f'  tl.fromTo("#s7-r{i}", {{ opacity: 0, x: -14 }}, {{ opacity: 1, x: 0, duration: 0.12, ease: "power2.out" }}, {t_tous - 0.05 + i * step:.3f});\n'
    js += f'  tl.fromTo("#s7-tot", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.12 }}, {t_tous - 0.05 + len(rows) * step:.3f});\n'
    js += slam("#s7-zero", t_rien, 1.7, 0.12)
    js += shake("#s7-rec", t_rien, 8, 0.22)
    return scene(s, INK, body, js, "#s7-rec .row { font-size:34px; } #s7-rec .hd { font-size:42px; } #s7-rec .tot { font-size:40px; } #s7-rec .sub { font-size:28px; }")


# ------------------------------------------------------------------ s8 : DROP 2, plus de la moitié des places déjà prises
def s8():
    s = "s8"
    t_moit = L(s, w("l10", 3))
    body = f"""
  <div id="s8-t" class="t" style="top:300px;font-size:156px">500 places</div>
  <div id="s8-s" class="k" style="top:456px;font-size:60px;color:#064E2B">seulement.</div>
  <div id="s8-bar" class="abs" style="left:130px;top:580px;width:756px;height:64px;border-radius:32px;background:rgba(255,255,255,.55);overflow:hidden">
    <div id="s8-fill" style="width:100%;height:100%;background:{INK};border-radius:32px"></div></div>
  <div id="s8-half" class="abs" data-layout-ignore style="left:504px;top:566px;width:6px;height:92px;border-radius:3px;background:#fff"></div>
  <div id="s8-l" class="t" style="top:690px;font-size:92px">Plus de la moitié</div>
  <div id="s8-l2" class="t" style="top:784px;font-size:92px">déjà prises.</div>
"""
    js = hide(["#s8-l", "#s8-l2"])
    js += slam("#s8-t", 0.12, 1.6, 0.12)
    js += '  gsap.set("#s8-fill", { transformOrigin: "0% 50%", scaleX: 0 });\n'
    js += f'  tl.to("#s8-fill", {{ scaleX: {REMPLI}, duration: 0.9, ease: "power2.out" }}, 0.15);\n'
    js += rise_in("#s8-l", t_moit - 0.1, 24, 0.3)
    js += rise_in("#s8-l2", t_moit + 0.35, 24, 0.3)
    return scene(s, GREEN, body, js)


# ------------------------------------------------------------------ s9 : réserve la tienne, c'est gratuit : bakko.win
def s9():
    s = "s9"
    t_la, t_grat, t_bk, t_win = L(s, w("l11", 1)), L(s, w("l11", 4)), L(s, w("l11", 5)), L(s, w("l11", 7))
    body = f"""
  {logo_tile("s9-logo", 130, 300, 190)}
  <div id="s9-a" class="t" style="top:530px;font-size:150px">Réserve</div>
  <div id="s9-b" class="t" style="top:668px;font-size:150px">la tienne.</div>
  <div id="s9-url" class="abs" style="left:130px;top:860px;padding:14px 38px 22px;background:{INK};color:#fff;border-radius:34px;
       font-size:120px;font-weight:900;letter-spacing:-.045em;line-height:1;white-space:nowrap"><span id="s9-u1">bakko</span><span id="s9-u2">.win</span></div>
  <div id="s9-g" class="k" style="top:1050px;font-size:50px">Gratuit · sans dépôt</div>
  <div id="s9-h" class="k" style="top:1120px;font-size:50px">+500 F pour les 500 premiers</div>
"""
    js = hide(["#s9-b", "#s9-url", "#s9-u2", "#s9-g", "#s9-h"])
    js += pop_in("#s9-logo", 0.0, 0.42, 0.5)
    js += '  tl.fromTo("#s9-a", { opacity: 0, x: -34 }, { opacity: 1, x: 0, duration: 0.22, ease: "power3.out" }, 0.02);\n'
    js += swap_in("#s9-b", t_la)
    js += rise_in("#s9-g", t_grat - 0.05, 20, 0.3)
    js += pop_in("#s9-url", t_bk - 0.05, 0.32, 0.7, "back.out(2)")
    js += f'  tl.set("#s9-u2", {{ opacity: 1 }}, {t_win - 0.12:.3f});\n'
    js += rise_in("#s9-h", t_grat + 0.25, 20, 0.3)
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

    def sfx(name, f, t, vol, dur, mstart=None):
        ms = f' data-media-start="{mstart}"' if mstart is not None else ""
        fx.append(f'      <audio id="fx-{name}" class="clip" src="assets/audio/{f}" data-start="{t:.3f}" data-duration="{dur:.3f}"{ms} '
                  f'data-track-index="{7 + len(fx) % 8}" data-volume="{vol}"></audio>\n')

    sfx("snap1", "sfx_006.mp3", w("l01", 3) - 0.07, 0.95, 1.0)
    sfx("wh1", "sfx_007.mp3", ST["l03"] - 0.1, 0.45, 0.3)
    sfx("logo", "sfx_004.mp3", w("l03", 1) - 0.1, 0.45, 0.6)
    sfx("stamp", "sfx_005.mp3", w("l03", 9), 0.85, 1.9)
    sfx("wh2", "sfx_007.mp3", ST["l04"] - 0.1, 0.4, 0.3)
    sfx("chip", "sfx_004.mp3", w("l04", 2) + 0.06, 0.35, 0.6)
    sfx("cash", "sfx_007.mp3", w("l04", 6) - 0.18, 0.5, 0.3)
    sfx("wh3", "sfx_007.mp3", ST["l05"] - 0.1, 0.4, 0.3)
    sfx("coins", "sfx_007.mp3", w("l05", 4) + 0.05, 0.5, 0.3)
    sfx("ding", "sfx_003.mp3", w("l05", 9) + 0.5, 0.55, 1.2)
    sfx("drop1", "impact.mp3", DROP1, 0.8, 3.05)
    sfx("h24", "sfx_005.mp3", w("l06", 9), 0.55, 1.5)
    for i in (0, 2, 4, 6):
        sfx(f"z{i}", "sfx_004.mp3", w("l06", 7) - 0.05 + i * 0.07, 0.28, 0.6)
    sfx("wh4", "sfx_007.mp3", ST["l07"] - 0.1, 0.4, 0.3)
    sfx("coin", "sfx_003.mp3", w("l07", 11), 0.5, 1.2)
    sfx("lock", "sfx_006.mp3", w("l07", 19), 0.55, 1.0)
    sfx("unlock", "sfx_005.mp3", w("l07", 19) + 0.12, 0.5, 1.5)
    sfx("snap2", "sfx_006.mp3", w("l08", 3) - 0.07, 0.95, 1.0)
    r0 = w("l09", 3)
    sfx("riser", "riser.mp3", r0, 0.3, DROP2 - r0, round(4.97 - (DROP2 - r0), 3))
    sfx("zero", "sfx_005.mp3", w("l09", 8), 0.6, 1.2)
    sfx("drop2", "impact.mp3", DROP2, 0.8, 3.05)
    sfx("url", "sfx_004.mp3", w("l11", 5) - 0.05, 0.45, 0.6)

    fxchain = {"version": 1, "nodes": [
        {"type": "lowpass", "id": "lp", "label": "Musique filtrée sur le vrai piège", "params": {"frequency": 20000}},
        {"type": "peaking", "id": "bas", "label": "Moins de bas-médiums sous la voix", "params": {"frequency": 300, "gain": -2.5, "q": 1}},
        {"type": "peaking", "id": "voix", "label": "Place pour la voix", "params": {"frequency": 2600, "gain": -4, "q": 0.8}},
        {"type": "limiter", "id": "lim", "label": "Pas de saturation", "params": {"limit": -2}}]}
    t_dip = ST["l08"] - 0.05
    auto = {"version": 1, "lanes": [
        {"target": "volume", "points": [{"t": 0, "v": 0.5}, {"t": DROP1 - 0.02, "v": 0.5}, {"t": DROP1, "v": 0.58},
                                        {"t": t_dip, "v": 0.58}, {"t": t_dip + 0.3, "v": 0.42},
                                        {"t": DROP2 - 0.02, "v": 0.42}, {"t": DROP2, "v": 0.62}, {"t": VOICE_END, "v": 0.62},
                                        {"t": VOICE_END + 0.3, "v": 0.95}, {"t": TOTAL, "v": 0.95}]},
        {"target": "fx.lp.frequency", "points": [{"t": 0, "v": 20000}, {"t": t_dip, "v": 20000},
                                                 {"t": t_dip + 0.35, "v": 520, "curve": 0.7}, {"t": DROP2 - 0.02, "v": 520},
                                                 {"t": DROP2, "v": 20000}, {"t": TOTAL, "v": 20000}]}]}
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
      <!-- Voix off (Gemini, Laomedeia, une seule prise, tempo ajusté ligne par ligne) -->
{voices}
      <!-- Musique (catalogue HeyGen, recoupée : drops à {DROP1} s et {DROP2} s) -->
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
    for f in glob.glob(os.path.join(D, "compositions", "s*.html")):
        os.remove(f)
    for fn in (s1, s2, s3, s4, s5, s6, s7, s8, s9):
        open(os.path.join(D, "compositions", fn.__name__ + ".html"), "w", encoding="utf-8").write(fn())
    open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(index())
    for s, a, b in SCENES:
        print(f"{s} {a:6.2f} -> {b:6.2f}  ({b - a:.2f} s)")
    print("voix :", " ".join(f"{k}@{v:.2f}" for k, v in ST.items()), f"fin {VOICE_END:.2f}")
