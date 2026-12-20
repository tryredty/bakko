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


