

def counter_js(sel, v0, v1, t0, dur, ease="power2.out", step=100):
    """Compteur en francs (espaces insécables), arrondi au pas, valeur finale exacte."""
    return (f'  const c_{sel[1:].replace("-", "_")} = {{ v: {v0} }};\n'
            f'  tl.to(c_{sel[1:].replace("-", "_")}, {{ v: {v1}, duration: {dur:.3f}, ease: "{ease}", onUpdate: () => {{\n'
            f'    const o = c_{sel[1:].replace("-", "_")}.v, n = o >= {v1} - 0.5 ? {v1} : Math.round(o / {step}) * {step};\n'
            f'    document.querySelector("{sel}").textContent = String(n).replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, "\\u00a0") + "\\u00a0F";\n'
            f'  }} }}, {t0:.3f});\n')


def bill(id_, kind, left, top, wd):
    """Un vrai billet (1 000 F en paysage ; 5 000 et 10 000 F sont en portrait et tournés par GSAP)."""
    src = {"1000": "billet-1000.png", "5000": "billet-5000.png", "10000": "billet-10000.png"}[kind]
    ratio = 518 / 1005 if kind == "1000" else 1100 / 552
    return (f'<img id="{id_}" class="abs" data-layout-ignore src="assets/img/billets/{src}" alt="Billet de {kind} F CFA" '
            f'style="left:{left}px;top:{top}px;width:{wd}px;height:{round(wd * ratio)}px;filter:drop-shadow(0 16px 22px rgba(15,23,42,.28))">')


# pluie de billets : (type, x, y de départ, rotation de départ, vitesse de rotation) ; déterministe
RAIN = [("1000", 140, -420, -18, 40), ("10000", 640, 40, 74, -30), ("1000", 520, -900, 12, -50), ("5000", 260, 260, -96, 35),
        ("1000", 700, -1500, 22, 45), ("10000", 120, -1250, 100, -40), ("1000", 380, -1900, -8, 30), ("5000", 620, -2300, 80, -45),
        ("1000", 200, -2700, 16, 50), ("1000", 560, -3100, -20, -35)]


# ------------------------------------------------------------------ s1 : le choc (presque 1 million dépensé, 0 F récupéré)
def s1():
    s = "s1"
    t_mil, t_rec, t_zero = L(s, w("l01", 6)), L(s, w("l02", 2)), L(s, w("l02", 3))
    end = L(s, ST["l03"])
    bills = "".join(bill(f"s1-b{i}", k, x, 0, 300 if k == "1000" else 150) for i, (k, x, y, r, vr) in enumerate(RAIN))
    body = f"""
  <div id="s1-rain" class="abs" data-layout-ignore style="left:0;top:0;width:{W}px;height:{H}px">{bills}</div>
  <div id="s1-k" class="k" style="top:300px;font-size:56px;color:{MUTED}">Cette année, t'as dépensé</div>
  <div id="s1-n" class="t" style="top:380px;font-size:176px;letter-spacing:-.05em">0&nbsp;F</div>
  <div id="s1-ex" class="k" style="top:568px;font-size:34px;color:{MUTED};font-weight:600">exemple : {fr(PAR_JOUR)} F par jour</div>
  <div id="s1-r" class="k" style="top:700px;font-size:64px">Récupéré :</div>
  <div id="s1-z" class="t" style="top:780px;font-size:250px;color:{RED};letter-spacing:-.06em">0&nbsp;F</div>
"""
    js = hide(["#s1-ex", "#s1-r", "#s1-z"])
    for i, (k, x, y, r, vr) in enumerate(RAIN):   # chute régulière, 700 px/s, du début à la fin de la scène
        js += (f'  tl.fromTo("#s1-b{i}", {{ y: {y}, rotation: {r} }}, '
               f'{{ y: {y + round(700 * end)}, rotation: {r + round(vr * end)}, duration: {end:.3f}, ease: "none" }}, 0);\n')
    js += counter_js("#s1-n", 0, PAR_AN, 0.0, t_mil + 0.25)
    js += f'  tl.to("#s1-n", {{ scale: 1.06, transformOrigin: "0% 50%", duration: 0.1, yoyo: true, repeat: 1, ease: "power1.out" }}, {t_mil + 0.25:.3f});\n'
    js += rise_in("#s1-ex", 0.5, 16, 0.3)
    js += rise_in("#s1-r", t_rec - 0.05, 24, 0.3)
    js += slam("#s1-z", t_zero, 2.2, 0.12, -4)
    js += shake("#s1-stage", t_zero, 14, 0.3)
    return scene(s, GROUND, body, js)


# ------------------------------------------------------------------ s2 : le calcul (exemple), puis « Tout ça… parti. »
def s2():
    s = "s2"
    t_items = [L(s, w("l03", i)) for i in (0, 1, 2)]
    t_tot = L(s, w("l03", 3))
    t_fois, t_365, t_plus, t_fr = L(s, w("l04", 0)), L(s, w("l04", 1)), L(s, w("l04", 4)), L(s, w("l04", 9))
    t_tout, t_parti = L(s, w("l05", 0)), L(s, w("l05", 2))
    rows = "".join(f'<div id="s2-r{i}" class="row"><span>{a}</span><span>{fr(v)} F</span></div>' for i, (a, v) in enumerate(JOUR))
    body = f"""
  <div id="s2-k" class="k" style="top:300px;font-size:56px">Le calcul <span style="font-size:34px;color:{MUTED};font-weight:600;vertical-align:8px">(exemple)</span></div>
  <div id="s2-rec" class="receipt" data-layout-ignore style="left:130px;top:396px;width:560px">
    <div class="hd">TA JOURNÉE</div><div class="sub">Lomé</div>
    <div class="rule"></div>
    {rows}
    <div class="rule"></div>
    <div id="s2-tot" class="tot"><span>PAR JOUR</span><span>{fr(PAR_JOUR)} F</span></div>
  </div>
  <div id="s2-x" class="t" style="top:860px;font-size:150px">×&nbsp;365</div>
  <div id="s2-xl" class="k" style="left:560px;top:930px;font-size:52px;color:{MUTED}">jours</div>
  <div id="s2-n" class="t" style="top:1030px;font-size:140px;color:{RED};letter-spacing:-.05em">{fr(PAR_JOUR)}&nbsp;F</div>
  <div id="s2-nl" class="k" style="top:1170px;font-size:52px">partis en un an.</div>
  <div id="s2-p" class="t" style="top:700px;font-size:120px;color:{MUTED}">parti.</div>
"""
    js = hide(["#s2-rec", "#s2-tot", "#s2-x", "#s2-xl", "#s2-n", "#s2-nl", "#s2-p"] + [f"#s2-r{i}" for i in range(len(JOUR))])
    js += '  tl.set("#s2-k", { opacity: 1 }, 0);\n'
    js += '  gsap.set("#s2-rec", { clipPath: "inset(0% 0% 100% 0%)" });\n'
    js += '  tl.set("#s2-rec", { opacity: 1 }, 0);\n'
    js += '  tl.to("#s2-rec", { clipPath: "inset(0% 0% 0% 0%)", duration: 0.35, ease: "steps(10)" }, 0.0);\n'
    for i, ti in enumerate(t_items):
        js += f'  tl.fromTo("#s2-r{i}", {{ opacity: 0, x: -16 }}, {{ opacity: 1, x: 0, duration: 0.14, ease: "power2.out" }}, {max(0.12, ti - 0.04):.3f});\n'
    js += f'  tl.fromTo("#s2-tot", {{ opacity: 0, scale: 1.25 }}, {{ opacity: 1, scale: 1, duration: 0.18, ease: "power3.out" }}, {t_tot - 0.04:.3f});\n'
    js += slam("#s2-x", t_365, 2.0, 0.12)
    js += rise_in("#s2-xl", t_365 + 0.15, 16, 0.3)
    js += f'  tl.fromTo("#s2-n", {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: 0.2, ease: "power3.out" }}, {t_plus - 0.1:.3f});\n'
    js += counter_js("#s2-n", PAR_JOUR, PAR_AN, t_plus - 0.1, t_fr - t_plus + 0.35, "power1.inOut", 500)
    js += shake("#s2-stage", t_fr + 0.25, 10, 0.25)
    js += rise_in("#s2-nl", t_fr + 0.2, 20, 0.3)
    # « Tout ça… parti. » : tout s'envole vers le haut, il ne reste que le mot
    for i, sel in enumerate(["#s2-nl", "#s2-n", "#s2-xl", "#s2-x", "#s2-rec", "#s2-k"]):
        js += (f'  tl.to("{sel}", {{ y: -1500, rotation: {(-1) ** i * (6 + 3 * i)}, duration: 0.42, ease: "power3.in" }}, '
               f'{t_parti - 0.38 + i * 0.03:.3f});\n')
    js += f'  tl.fromTo("#s2-p", {{ opacity: 0, scale: 0.9 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "power2.out" }}, {t_parti + 0.08:.3f});\n'
    return scene(s, GROUND, body, js)


# ------------------------------------------------------------------ s3 : « Et si une partie revenait ? » DROP : les billets reviennent
BACK = [("10000", 190, 760, 150, -14), ("5000", 330, 740, 150, 6), ("10000", 470, 760, 150, 18), ("1000", 210, 1010, 330, -8),
        ("1000", 470, 990, 330, 9)]


def s3():
    s = "s3"
    t_words = [L(s, w("l06", i)) for i in range(4)]
    t_drop = L(s, DROP)
    bills = "".join(bill(f"s3-b{i}", k, x, y, wd) for i, (k, x, y, wd, r) in enumerate(BACK))
    body = f"""
  <div id="s3-flood" class="abs" data-layout-ignore style="left:{W // 2 - 1300}px;top:{900 - 1300}px;width:2600px;height:2600px;border-radius:50%;background:{GREEN}"></div>
  <div id="s3-q" class="t" style="top:300px;font-size:112px"><span id="s3-w0">Et</span> <span id="s3-w1">si</span> <span id="s3-w2">une</span> <span id="s3-w3">partie</span></div>
  <div id="s3-rv" class="t" style="top:420px;font-size:176px">revenait&nbsp;?</div>
  {bills}
"""
    js = hide(["#s3-rv"] + [f"#s3-w{i}" for i in range(4)])
    js += '  gsap.set("#s3-flood", { scale: 0 });\n'
    for i, ti in enumerate(t_words):
        js += f'  tl.fromTo("#s3-w{i}", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.16, ease: "power3.out" }}, {max(0.0, ti - 0.04):.3f});\n'
    # les billets reviennent « en arrière » depuis les bords (rembobinage), et se posent pile sur le drop
    for i, (k, x, y, wd, r) in enumerate(BACK):
        dx, dy = (-700 if i % 2 == 0 else 700), (-1100 if i < 3 else 1100)
        js += (f'  tl.fromTo("#s3-b{i}", {{ x: {dx}, y: {dy}, rotation: {r + (-200 if i % 2 else 200)}, opacity: 1 }}, '
               f'{{ x: 0, y: 0, rotation: {r}, duration: {t_drop - 0.05:.3f}, ease: "power2.inOut" }}, 0.05);\n')
    js += f'  tl.to("#s3-flood", {{ scale: 1, duration: 0.32, ease: "expo.out" }}, {t_drop - 0.02:.3f});\n'
    js += slam("#s3-rv", t_drop, 1.8, 0.1)
    js += shake("#s3-stage", t_drop, 16, 0.3)
    for i in range(len(BACK)):
        js += f'  tl.to("#s3-b{i}", {{ y: -26, duration: 0.12, yoyo: true, repeat: 1, ease: "power2.out" }}, {t_drop + 0.02 + i * 0.03:.3f});\n'
    return scene(s, GROUND, body, js)


# ------------------------------------------------------------------ s4 : Bakko en une phrase
def s4():
    s = "s4"
    t_bk, t_tu, t_comme, t_meme, t_esp = (L(s, w("l07", 1)), L(s, w("l07", 2)), L(s, w("l07", 4)),
                                          L(s, w("l07", 6)), L(s, w("l07", 8)))
    t_et, t_rev = L(s, w("l07", 9)), L(s, w("l07", 13))
    body = f"""
  {logo_tile("s4-logo", 130, 300, 150)}
  <div id="s4-wm" class="t" style="left:304px;top:318px;font-size:120px">bakko</div>
  <div id="s4-c1" class="t" style="top:500px;font-size:86px">Tu paies comme<br>d'habitude,</div>
  <div id="s4-c2" class="t" style="top:500px;font-size:100px">même<br>en espèces…</div>
  <div id="s4-c3" class="t" style="top:500px;font-size:96px">et une partie<br><span class="hl" style="background:#fff">te revient.</span></div>
  <div id="s4-chips" class="abs" style="left:130px;top:720px;display:flex;gap:14px">
    <div id="s4-k1" class="chip" style="position:relative">Espèces</div>
    <div id="s4-k2" class="chip" style="position:relative">Mixx by Yas</div>
    <div id="s4-k3" class="chip" style="position:relative">Flooz</div>
  </div>
  <div id="s4-lb" class="k" style="top:808px;font-size:34px;color:{DEEP};font-weight:700">chez les commerçants partenaires Bakko</div>
  <div id="s4-notif" class="card" style="left:120px;top:920px;width:660px;height:230px;border-radius:44px">
    <div style="position:absolute;left:34px;top:32px;display:flex;align-items:center;gap:16px;font-size:30px;font-weight:700;color:{MUTED}">
      <img src="assets/img/logo.svg" alt="" style="width:56px;height:56px">bakko · maintenant</div>
    <div style="position:absolute;left:34px;top:112px;font-size:50px;font-weight:900;letter-spacing:-.03em">Cashback reçu</div>
    <div id="s4-amt" style="position:absolute;right:34px;top:96px;font-size:76px;font-weight:900;letter-spacing:-.04em;background:{GREEN};border-radius:20px;padding:0 18px">+75 F</div>
    <div style="position:absolute;left:34px;top:178px;font-size:28px;font-weight:600;color:{MUTED}">montant d'exemple</div>
  </div>
  {coin("s4-p0", 560, 700, 110)}{coin("s4-p1", 640, 640, 96)}
"""
    js = hide(["#s4-logo", "#s4-wm", "#s4-c1", "#s4-c2", "#s4-c3", "#s4-k1", "#s4-k2", "#s4-k3", "#s4-lb", "#s4-notif", "#s4-amt",
               "#s4-p0", "#s4-p1"])
    js += pop_in("#s4-logo", max(0.0, t_bk - 0.2), 0.4, 0.4)
    js += '  tl.fromTo("#s4-wm", { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.25, ease: "power3.out" }, ' + f'{max(0.05, t_bk - 0.1):.3f});\n'
    js += captions([("#s4-c1", t_tu - 0.05), ("#s4-c2", t_meme - 0.05), ("#s4-c3", t_et - 0.05)])
    for i in range(3):
        js += pop_in(f"#s4-k{i + 1}", t_comme + i * 0.09, 0.3, 0.5)
    js += f'  tl.to("#s4-k1", {{ scale: 1.15, duration: 0.1, yoyo: true, repeat: 1, ease: "power1.out" }}, {t_esp:.3f});\n'
    js += rise_in("#s4-lb", t_comme + 0.35, 14, 0.3)
    js += f'  tl.fromTo("#s4-notif", {{ opacity: 0, y: -50 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "expo.out" }}, {t_et - 0.1:.3f});\n'
    for i in range(2):   # deux pièces tombent dans la notification
        ti = t_et + 0.15 + i * 0.12
        js += f'  tl.set("#s4-p{i}", {{ opacity: 1 }}, {ti:.3f});\n'
        js += (f'  tl.fromTo("#s4-p{i}", {{ y: -700, rotation: 0 }}, {{ keyframes: [{{ y: {330 - i * 20}, rotation: {300 + i * 60}, duration: 0.4, ease: "power2.in" }}, '
               f'{{ opacity: 0, scale: 0.6, duration: 0.08 }}] }}, {ti:.3f});\n')
    js += pop_in("#s4-amt", t_rev - 0.1, 0.35, 0.3)
    js += f'  tl.to("#s4-notif", {{ scale: 1.045, duration: 0.09, yoyo: true, repeat: 3, ease: "sine.inOut" }}, {t_rev:.3f});\n'
    return scene(s, GREEN, body, js)


# ------------------------------------------------------------------ s5 : jamais de dépôt, gratuit, bakko.win, et la question
def s5():
    s = "s5"
    t_grat, t_bk, t_win = L(s, w("l08", 4)), L(s, w("l08", 5)), L(s, w("l08", 7))
    t_q, t_comb = L(s, ST["l09"]), L(s, w("l09", 4))
    body = f"""
  <div id="s5-j" class="t" style="top:300px;font-size:132px">Jamais<br>de dépôt.</div>
  <div id="s5-q" class="t" style="top:300px;font-size:92px">Et toi, tu dépenses<br>combien par jour&nbsp;?</div>
  <div id="s5-url" class="abs" style="left:130px;top:600px;padding:14px 38px 22px;background:{INK};color:#fff;border-radius:34px;
       font-size:124px;font-weight:900;letter-spacing:-.045em;line-height:1;white-space:nowrap"><span id="s5-u1">bakko</span><span id="s5-u2">.win</span></div>
  <div id="s5-g" class="k" style="top:790px;font-size:48px">Gratuit · jamais de dépôt</div>
  <div id="s5-pl" class="k" style="top:860px;font-size:40px;color:{DEEP}">500 places seulement</div>
  <div id="s5-cm" class="abs" style="left:130px;top:960px;padding:12px 26px 16px;background:#fff;border-radius:22px;font-size:44px;font-weight:800;
       letter-spacing:-.02em;white-space:nowrap;box-shadow:0 10px 22px rgba(15,23,42,.14)">Dis-le en commentaire ↓</div>
"""
    js = hide(["#s5-q", "#s5-url", "#s5-u2", "#s5-g", "#s5-pl", "#s5-cm"])
    js += slam("#s5-j", 0.1, 1.7, 0.1)
    js += shake("#s5-stage", 0.1, 9, 0.22)
    js += rise_in("#s5-g", t_grat - 0.05, 18, 0.3)
    js += pop_in("#s5-url", t_bk - 0.06, 0.32, 0.7, "back.out(2)")
    js += f'  tl.set("#s5-u2", {{ opacity: 1 }}, {t_win - 0.1:.3f});\n'
    js += swap_out("#s5-j", t_q - 0.07) + swap_in("#s5-q", t_q)
    js += rise_in("#s5-pl", t_win + 0.25, 16, 0.3)
    js += pop_in("#s5-cm", t_comb - 0.05, 0.35, 0.6)
    js += f'  tl.to("#s5-cm", {{ y: 10, duration: 0.35, yoyo: true, repeat: 3, ease: "sine.inOut" }}, {t_comb + 0.4:.3f});\n'
    return scene(s, GREEN, body, js)


# ------------------------------------------------------------------ index.html : scènes, voix, musique, bruitages
def index():
    hosts = ""
    for i, (s, a, b) in enumerate(SCENES):
        hosts += (f'      <div id="{s}" class="clip" data-composition-id="{s}" data-composition-src="compositions/{s}.html" '
                  f'data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="1" data-track-kind="graphics" '
                  f'data-width="{W}" data-height="{H}" style="z-index:{i + 1}"></div>\n')
    voices = "".join(f'      <audio id="vo{v[1:]}" class="clip" src="assets/voice/{v}.wav" data-start="{ST[v]:.3f}" '
                     f'data-duration="{DUR[v]:.3f}" data-track-index="{4 + int(v[1:]) % 2}" data-volume="1"></audio>\n' for v in ST)
    fx = []

    def sfx(name, f, t, vol, dur, mstart=None):
        ms = f' data-media-start="{mstart}"' if mstart is not None else ""
        fx.append(f'      <audio id="fx-{name}" class="clip" src="assets/audio/{f}" data-start="{max(0.0, t):.3f}" data-duration="{dur:.3f}"{ms} '
                  f'data-track-index="{7 + len(fx) % 8}" data-volume="{vol}"></audio>\n')

    sfx("rain", "sfx_007.mp3", 0.0, 0.35, 0.3)
    sfx("cash1", "sfx_003.mp3", w("l01", 6) + 0.25, 0.5, 1.2)
    sfx("zero", "sfx_005.mp3", w("l02", 3), 0.85, 1.6)
    for i in range(3):
        sfx(f"it{i}", "sfx_004.mp3", w("l03", i), 0.35, 0.6)
    sfx("tot", "sfx_003.mp3", w("l03", 3), 0.45, 1.2)
    sfx("x365", "sfx_006.mp3", w("l04", 1) - 0.05, 0.6, 1.0)
    sfx("an", "sfx_005.mp3", w("l04", 9) + 0.25, 0.6, 1.4)
    sfx("parti", "sfx_007.mp3", w("l05", 2) - 0.3, 0.6, 0.3)
    sfx("riser", "riser.mp3", CUT, 0.32, DROP - CUT, round(4.97 - (DROP - CUT), 3))
    sfx("drop", "impact.mp3", DROP, 0.8, 3.05)
    sfx("logo", "sfx_004.mp3", w("l07", 1) - 0.15, 0.45, 0.6)
    sfx("chips", "sfx_004.mp3", w("l07", 4), 0.3, 0.6)
    sfx("coin", "sfx_003.mp3", w("l07", 13) - 0.1, 0.5, 1.2)
    sfx("jamais", "sfx_005.mp3", ST["l08"] + 0.1, 0.55, 1.4)
    sfx("url", "sfx_004.mp3", w("l08", 5) - 0.06, 0.45, 0.6)
    sfx("cm", "sfx_004.mp3", w("l09", 4) - 0.05, 0.35, 0.6)

    fxchain = {"version": 1, "nodes": [
        {"type": "lowpass", "id": "lp", "label": "Musique étouffée avant le drop", "params": {"frequency": 20000}},
        {"type": "peaking", "id": "bas", "label": "Moins de bas-médiums sous la voix", "params": {"frequency": 300, "gain": -2.5, "q": 1}},
        {"type": "peaking", "id": "voix", "label": "Place pour la voix", "params": {"frequency": 2600, "gain": -4, "q": 0.8}},
        {"type": "limiter", "id": "lim", "label": "Pas de saturation", "params": {"limit": -2}}]}
    auto = {"version": 1, "lanes": [
        {"target": "volume", "points": [{"t": 0, "v": 0.6}, {"t": CUT - 0.01, "v": 0.6}, {"t": CUT + 0.06, "v": 0},
                                        {"t": DROP - 0.01, "v": 0}, {"t": DROP, "v": 0.62}, {"t": VOICE_END, "v": 0.62},
                                        {"t": VOICE_END + 0.3, "v": 0.95}, {"t": TOTAL, "v": 0.95}]},
        {"target": "fx.lp.frequency", "points": [{"t": 0, "v": 1400}, {"t": DROP - 0.01, "v": 1400},
                                                 {"t": DROP, "v": 20000}, {"t": TOTAL, "v": 20000}]}]}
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
      <!-- Voix off (Gemini, Laomedeia comme la vidéo 1, une seule prise, tempo ajusté ligne par ligne) -->
{voices}
      <!-- Musique : l'amapiano de la vidéo 1, coupée sur « parti », drop sur « revenait » ({DROP} s) -->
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
    import sys
    os.makedirs(os.path.join(D, "compositions"), exist_ok=True)
    for f in glob.glob(os.path.join(D, "compositions", "s*.html")):
        os.remove(f)
    for fn in (s1, s2, s3, s4, s5):
        open(os.path.join(D, "compositions", fn.__name__ + ".html"), "w", encoding="utf-8").write(fn())
    open(os.path.join(D, "index.html"), "w", encoding="utf-8").write(index())
    if "--sans-musique" not in sys.argv:
        build_music()
    for s, a, b in SCENES:
        print(f"{s} {a:6.2f} -> {b:6.2f}  ({b - a:.2f} s)")
    print("voix :", " ".join(f"{k}@{v:.2f}" for k, v in ST.items()), f"fin {VOICE_END:.2f}", f"coupure {CUT}", f"drop {DROP}", f"total {TOTAL}")
