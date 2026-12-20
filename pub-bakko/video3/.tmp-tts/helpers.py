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
    """items : (sel, t_in) ; chaque lÃ©gende sort juste avant l'entrÃ©e de la suivante."""
    js = ""
    for i, (sel, t_in) in enumerate(items):
        js += swap_in(sel, t_in)
        if i + 1 < len(items):
            js += swap_out(sel, items[i + 1][1] - 0.07)
    return js


# ------------------------------------------------------------------ objets
def logo_tile(id_, left, top, size, extra=""):
    pad = round(size * 0.14)
    return (f'<div id="{id_}" class="abs" style="left:{left}px;top:{top}px;width:{size}px;height:{size}px;border-radius:{round(size * 0.27)}px;'
            f'background:#fff;box-shadow:0 20px 40px rgba(15,23,42,.2);{extra}">'
            f'<img src="assets/img/logo.svg" alt="Logo Bakko" style="position:absolute;left:{pad}px;top:{pad}px;width:{size - 2 * pad}px;height:{size - 2 * pad}px"></div>')


def coin(id_, left, top, size=96):
    return (f'<img id="{id_}" class="coin" data-layout-ignore src="assets/img/billets/piece-500.png" alt="PiÃ¨ce de 500 F CFA" '
            f'style="left:{left}px;top:{top}px;width:{size}px;height:{size}px">')


def cash(id_, left, top, w=380):
    """Ã‰ventail de vrais billets : 10 000 et 5 000 F debout derriÃ¨re, 1 000 F devant."""
    h, ph = round(w * 0.5), round(w * 0.85)
    return f"""<div id="{id_}" class="abs" data-layout-ignore style="left:{left}px;top:{top}px;width:{w}px;height:{h}px;filter:drop-shadow(0 22px 30px rgba(15,23,42,.3))">
      <img src="assets/img/billets/billet-10000.png" alt="" style="position:absolute;left:{round(w * 0.06)}px;top:{-round(w * 0.55)}px;height:{ph}px;transform:rotate(-12deg)">
      <img src="assets/img/billets/billet-5000.png" alt="" style="position:absolute;left:{round(w * 0.47)}px;top:{-round(w * 0.58)}px;height:{ph}px;transform:rotate(9deg)">
      <img src="assets/img/billets/billet-1000.png" alt="Billets en francs CFA" style="position:absolute;left:0;top:0;width:{w}px;transform:rotate(-3deg)">
    </div>"""


