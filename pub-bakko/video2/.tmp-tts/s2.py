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


