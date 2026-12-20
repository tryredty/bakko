"""
Génère les visuels réseaux sociaux BAKKO (PNG) à partir de gabarits HTML.

Formats :
  - carre  : 1080 x 1080  (fil Facebook / Instagram)
  - story  : 1080 x 1920  (statut WhatsApp, story Instagram, TikTok)

Usage :  python visuels-reseaux/generer.py
Les PNG sont écrits dans visuels-reseaux/png/. Nécessite Microsoft Edge (rendu sans fenêtre)
et une connexion internet (polices Google Fonts Outfit + Plus Jakarta Sans).
"""
import os
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
HTML_DIR = os.path.join(ICI, "html")
PNG_DIR = os.path.join(ICI, "png")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

FORMATS = {"carre": (1080, 1080), "story": (1080, 1920)}

LOGO = """<svg viewBox="0 0 120 120" fill="none" xmlns="http://www.w3.org/2000/svg">
<rect x="4" y="4" width="112" height="112" rx="30" fill="#00D26A"/>
<path d="M90 27L96 20" stroke="#FACC15" stroke-width="6" stroke-linecap="round"/>
<path d="M97 39L105 36" stroke="#FACC15" stroke-width="6" stroke-linecap="round"/>
<path d="M95 51L103 54" stroke="#FACC15" stroke-width="6" stroke-linecap="round"/>
<circle cx="58" cy="43" r="10" fill="#FACC15"/>
<path d="M40 78V36C40 25 48 18 59 18C71 18 80 26 80 38C80 47 74 54 65 56C77 58 86 67 86 80C86 95 73 104 57 104C45 104 35 98 30 89" stroke="#0F172A" stroke-width="22" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M40 78V36C40 25 48 18 59 18C71 18 80 26 80 38C80 47 74 54 65 56C77 58 86 67 86 80C86 95 73 104 57 104C45 104 35 98 30 89" stroke="#FFFFFF" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M23 79L29 94L45 88" stroke="#0F172A" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M23 79L29 94L45 88" stroke="#FFFFFF" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>"""

ICONES = {
    "sac": '<path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/>',
    "qr": '<rect width="5" height="5" x="3" y="3" rx="1"/><rect width="5" height="5" x="16" y="3" rx="1"/><rect width="5" height="5" x="3" y="16" rx="1"/><path d="M21 16h-3a2 2 0 0 0-2 2v3"/><path d="M21 21v.01"/><path d="M12 7v3a2 2 0 0 1-2 2H7"/><path d="M3 12h.01"/><path d="M12 3h.01"/><path d="M12 16v.01"/><path d="M16 12h1"/><path d="M21 12v.01"/><path d="M12 21v-1"/>',
    "wallet": '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
    "wifi": '<path d="M5 13a10 10 0 0 1 14 0"/><path d="M8.5 16.5a5 5 0 0 1 7 0"/><path d="M2 8.82a15 15 0 0 1 20 0"/><line x1="12" y1="20" x2="12.01" y2="20"/>',
    "check": '<polyline points="20 6 9 17 4 12"/>',
    "fleche": '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
    "bas": '<line x1="12" y1="5" x2="12" y2="19"/><polyline points="19 12 12 19 5 12"/>',
}


def icone(nom, cls=""):
    return (f'<svg class="ico {cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONES[nom]}</svg>')


CSS = """
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: var(--w); height: var(--h); overflow: hidden; }
body {
  font-family: 'Plus Jakarta Sans', sans-serif; color: #fff;
  background:
    radial-gradient(circle at 88% 8%, rgba(0,210,106,.30) 0, transparent 38%),
    radial-gradient(circle at 6% 94%, rgba(250,204,21,.20) 0, transparent 40%),
    linear-gradient(150deg, #0F172A 0%, #0E1A30 55%, #08261A 100%);
  -webkit-font-smoothing: antialiased;
}
.page { position: relative; width: 100%; height: 100%; padding: var(--pad-t) 84px var(--pad-b);
        display: flex; flex-direction: column; justify-content: space-between; gap: 40px; }
/* fine trame de points, très discrète */
.page::before { content: ""; position: absolute; inset: 0; pointer-events: none;
  background-image: radial-gradient(rgba(255,255,255,.07) 1.4px, transparent 1.6px);
  background-size: 36px 36px;
  -webkit-mask-image: linear-gradient(180deg, transparent 0%, #000 30%, #000 70%, transparent 100%);
          mask-image: linear-gradient(180deg, transparent 0%, #000 30%, #000 70%, transparent 100%); }
.page > * { position: relative; }
.display { font-family: 'Outfit', sans-serif; }

.top { display: flex; align-items: center; justify-content: space-between; }
.brand { display: flex; align-items: center; gap: 18px; }
.brand svg { width: 76px; height: 76px; }
.brand b { font-family: 'Outfit'; font-weight: 900; font-size: 50px; letter-spacing: -1.5px; }
.brand b i { font-style: normal; color: #00D26A; }
.tag { font-size: 20px; font-weight: 800; letter-spacing: 3px; text-transform: uppercase;
       border: 2px solid rgba(255,255,255,.18); border-radius: 999px; padding: 12px 22px;
       display: inline-flex; align-items: center; gap: 12px; color: #E2E8F0; }
.tag .dot { width: 12px; height: 12px; border-radius: 50%; background: #00D26A;
            box-shadow: 0 0 0 6px rgba(0,210,106,.22); }

.main { flex: 1; display: flex; flex-direction: column; justify-content: center; gap: var(--gap); }
.eyebrow { font-size: 22px; font-weight: 800; letter-spacing: 4px; text-transform: uppercase; color: #00D26A; }
h1 { font-family: 'Outfit'; font-weight: 900; letter-spacing: -3px; line-height: .98; }
.g { color: #00D26A; } .o { color: #FACC15; } .muted { color: #94A3B8; }
.lead { font-size: 32px; line-height: 1.4; font-weight: 500; color: #CBD5E1; }
.lead b { color: #fff; font-weight: 800; }

.bottom { display: flex; align-items: center; justify-content: space-between; gap: 24px; }
.cta { background: #00D26A; color: #0F172A; font-family: 'Outfit'; font-weight: 900; font-size: 36px;
       border-radius: 26px; padding: 26px 36px; display: inline-flex; align-items: center; gap: 18px;
       box-shadow: 0 22px 48px -16px rgba(0,210,106,.6); white-space: nowrap; }
.cta .ico { width: 34px; height: 34px; stroke-width: 2.8; }
.cta small { font-size: 24px; font-weight: 800; opacity: .75; }
.note { font-size: 20px; font-weight: 700; color: #94A3B8; text-align: right; line-height: 1.45; }
.ico { width: 1em; height: 1em; }

.card { background: rgba(255,255,255,.07); border: 2px solid rgba(255,255,255,.12); border-radius: 32px; }
.chip { display: inline-flex; align-items: center; gap: 14px; background: #FACC15; color: #0F172A;
        font-family: 'Outfit'; font-weight: 900; border-radius: 20px; padding: 14px 24px; }
"""

PAGE = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;700;800;900&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=block" rel="stylesheet">
<style>:root{{--w:{w}px;--h:{h}px;--pad-t:{pt}px;--pad-b:{pb}px;--gap:{gap}px}}{css}{extra}</style></head>
<body class="{fmt}"><div class="page">
  <div class="top"><div class="brand">{logo}<b>bakko<i>.</i></b></div>
  <span class="tag"><span class="dot"></span>{tag}</span></div>
  <div class="main">{main}</div>
  <div class="bottom">{bottom}</div>
</div></body></html>"""


def bas(cta="Réserve ta place", note="Gratuit<br>500 places seulement"):
    return (f'<span class="cta">{cta} {icone("fleche")} <small>bakko.win</small></span>'
            f'<span class="note">{note}</span>')


# ---------------------------------------------------------------- visuels
def v1_argent(fmt):
    story = fmt == "story"
    extra = """
.hero { display: flex; align-items: center; gap: 40px; }
.hero > div:first-child { flex: 1; min-width: 0; }
body.story .hero { flex-direction: column; align-items: flex-start; gap: 80px; }
h1 { font-size: 96px; letter-spacing: -2.5px; } body.story h1 { font-size: 150px; }
.phone { flex-shrink: 0; width: 360px; background: #0B1120; border-radius: 48px; padding: 16px;
         border: 2px solid rgba(255,255,255,.14); box-shadow: 0 40px 90px -30px rgba(0,0,0,.8), 0 0 0 10px rgba(0,210,106,.07); }
body.story .phone { width: 100%; padding: 22px; }
.screen { border-radius: 36px; padding: 28px; background: linear-gradient(160deg,#13213D,#0B2A1D); }
.rec { display: flex; align-items: center; gap: 16px; padding: 20px; }
.rec .i { width: 60px; height: 60px; border-radius: 18px; background: #fff; color: #0F172A;
          display: flex; align-items: center; justify-content: center; font-size: 30px; flex-shrink: 0; }
.rec p { font-size: 21px; font-weight: 800; line-height: 1.2; } .rec span { font-size: 16px; color: #94A3B8; font-weight: 600; }
body.carre .rec { flex-wrap: wrap; } body.carre .rec .px { margin-left: 76px; font-size: 24px; }
.rec .px { margin-left: auto; font-family: 'Outfit'; font-weight: 900; font-size: 26px; white-space: nowrap; }
.arrow { display: flex; justify-content: center; color: #00D26A; font-size: 40px; margin: 12px 0; }
.win { background: #00D26A; color: #0F172A; border-radius: 26px; padding: 22px; text-align: center; }
.win small { font-size: 16px; font-weight: 800; letter-spacing: 3px; }
.win div { font-family: 'Outfit'; font-weight: 900; font-size: 76px; line-height: 1; margin-top: 6px; }
.use { margin-top: 14px; display: flex; gap: 10px; }
.use span { flex: 1; text-align: center; background: rgba(255,255,255,.08); border-radius: 16px; padding: 14px 6px;
            font-size: 17px; font-weight: 800; }
body.story .rec p { font-size: 30px; } body.story .rec span { font-size: 22px; } body.story .rec .px { font-size: 38px; }
body.story .rec .i { width: 84px; height: 84px; font-size: 42px; }
body.story .win div { font-size: 120px; } body.story .win small { font-size: 22px; }
body.story .use span { font-size: 24px; padding: 20px 8px; } body.story .screen { padding: 36px; }
.ill { font-size: 15px; color: #64748B; text-align: center; margin-top: 14px; font-weight: 600; }
body.story .ill { font-size: 20px; }
"""
    main = f"""
<div class="hero">
  <div>
    <p class="eyebrow">Cashback local à Lomé</p>
    <h1 style="margin-top:22px">Tu achètes.<br>Ton argent<br><span class="g">revient.</span></h1>
    {'<p class="lead" style="margin-top:36px">Au resto, chez le barbier, en boutique :<br><b>tu scannes, tu récupères.</b></p>' if story else ''}
  </div>
  <div class="phone"><div class="screen">
    <div class="rec card"><span class="i">{icone('sac')}</span><div><p>Shawarma</p><span>Payé en espèces</span></div><span class="px">3&nbsp;000&nbsp;F</span></div>
    <div class="arrow">{icone('bas')}</div>
    <div class="win"><small>CASHBACK REÇU</small><div>+120&nbsp;F</div></div>
    <div class="use"><span>Forfait internet</span><span>Appel</span><span>Mixx / Flooz</span></div>
  </div><p class="ill">Exemple · taux selon le partenaire</p></div>
</div>"""
    return extra, main, bas()


def v2_500(fmt):
    extra = """
.big { font-family: 'Outfit'; font-weight: 900; font-size: 360px; line-height: .8; letter-spacing: -14px;
       background: linear-gradient(180deg, #FDE68A 0%, #FACC15 55%, #CA8A04 100%);
       -webkit-background-clip: text; background-clip: text; color: transparent; }
body.story .big { font-size: 470px; }
h1 { font-size: 86px; } body.story h1 { font-size: 110px; }
.chip { font-size: 40px; } body.story .chip { font-size: 52px; padding: 20px 32px; }
.chip .ico { width: 40px; height: 40px; stroke-width: 2.6; }
.rule { height: 2px; background: linear-gradient(90deg, rgba(255,255,255,.25), transparent); }
"""
    main = f"""
<p class="eyebrow">Vague 1 · Membres Fondateurs</p>
<div class="big">500</div>
<h1>Pass Fondateurs.<br><span class="muted">Après, c'est fini.</span></h1>
<div class="rule"></div>
<div><span class="chip">{icone('check')} +500&nbsp;F offerts au lancement</span></div>"""
    return extra, main, bas(note="100 % gratuit<br>Inscription en 15 s")


def v3_etapes(fmt):
    extra = """
h1 { font-size: 92px; } body.story h1 { font-size: 118px; }
.steps { display: flex; flex-direction: column; gap: 22px; }
body.story .steps { gap: 34px; }
.step { display: flex; align-items: center; gap: 30px; padding: 26px 30px; }
body.story .step { padding: 42px 36px; }
.n { font-family: 'Outfit'; font-weight: 900; font-size: 30px; color: #64748B; width: 44px; }
.ic { width: 92px; height: 92px; border-radius: 26px; display: flex; align-items: center; justify-content: center;
      font-size: 46px; flex-shrink: 0; }
body.story .ic { width: 120px; height: 120px; font-size: 58px; }
.ic.a { background: #fff; color: #0F172A; } .ic.b { background: #00D26A; color: #0F172A; } .ic.c { background: #FACC15; color: #0F172A; }
.step h3 { font-family: 'Outfit'; font-weight: 800; font-size: 40px; line-height: 1.1; }
.step p { font-size: 24px; color: #94A3B8; font-weight: 600; margin-top: 6px; }
body.story .step h3 { font-size: 50px; } body.story .step p { font-size: 30px; }
"""
    main = f"""
<p class="eyebrow">Simple comme un scan</p>
<h1>Comment ça <span class="g">marche</span> ?</h1>
<div class="steps">
  <div class="step card"><span class="n">01</span><span class="ic a">{icone('sac')}</span>
    <div><h3>Achète comme d'habitude</h3><p>Chez un commerçant partenaire. Même en espèces.</p></div></div>
  <div class="step card"><span class="n">02</span><span class="ic b">{icone('qr')}</span>
    <div><h3>Scanne le QR Bakko</h3><p>À la caisse. Le vendeur valide en 2 secondes.</p></div></div>
  <div class="step card"><span class="n">03</span><span class="ic c">{icone('wallet')}</span>
    <div><h3>Récupère ton cashback</h3><p>En forfait dès 200 F, ou sur Mixx / Flooz.</p></div></div>
</div>"""
    return extra, main, bas()


def v4_calcul(fmt):
    extra = """
h1 { font-size: 68px; } body.story h1 { font-size: 104px; }
.calc { display: flex; flex-direction: column; gap: 12px; }
body.story .calc { gap: 30px; }
.line { display: flex; align-items: center; justify-content: space-between; padding: 16px 32px; }
body.story .line { padding: 44px 40px; }
.line span { font-size: 28px; font-weight: 700; color: #CBD5E1; }
.line b { font-family: 'Outfit'; font-weight: 900; font-size: 54px; white-space: nowrap; }
body.story .line span { font-size: 34px; } body.story .line b { font-size: 84px; }
.line.hl { background: #00D26A; border-color: #00D26A; } .line.hl span, .line.hl b { color: #0F172A; }
.line.hl b { font-size: 72px; } body.story .line.hl b { font-size: 112px; }
.eq { text-align: center; color: #00D26A; font-size: 34px; line-height: 0; }
.fine { font-size: 19px; color: #64748B; font-weight: 600; } body.story .fine { font-size: 24px; }
"""
    main = f"""
<p class="eyebrow">Fais le calcul</p>
<h1>Ce que tu dépenses<br>déjà <span class="g">te rapporte.</span></h1>
<div class="calc">
  <div class="line card"><span>Tu dépenses / mois</span><b>30&nbsp;000&nbsp;F</b></div>
  <div class="eq">{icone('bas')}</div>
  <div class="line card hl"><span>Tu récupères</span><b>≈ 1&nbsp;200&nbsp;F</b></div>
  <div class="line card"><span>Soit, en forfaits internet</span><b class="o">6 forfaits</b></div>
</div>
<p class="fine">Estimation calculée à 4 % · le taux réel dépend de chaque partenaire.</p>"""
    return extra, main, bas()


def v5_commercants(fmt):
    extra = """
h1 { font-size: 66px; } body.story h1 { font-size: 100px; }
.list { display: flex; flex-direction: column; gap: 12px; }
body.story .list { gap: 26px; }
.it { display: flex; align-items: center; gap: 22px; padding: 15px 26px; font-size: 27px; font-weight: 700; }
body.story .it { padding: 36px 32px; font-size: 38px; }
.it .k { width: 52px; height: 52px; border-radius: 50%; background: #00D26A; color: #0F172A; flex-shrink: 0;
         display: flex; align-items: center; justify-content: center; font-size: 28px; }
.it .k .ico { stroke-width: 3; }
body.story .it .k { width: 64px; height: 64px; font-size: 34px; }
.it b { color: #FACC15; }
"""
    main = f"""
<p class="eyebrow">Commerçants de Lomé</p>
<h1>Des clients qui <span class="g">reviennent.</span><br><span class="muted">Pas de pub<br>à l'aveugle.</span></h1>
<div class="list">
  <div class="it card"><span class="k">{icone('check')}</span>Tu paies seulement sur les ventes Bakko</div>
  <div class="it card"><span class="k">{icone('check')}</span>Chevalet QR offert, zéro abonnement</div>
  <div class="it card"><span class="k">{icone('check')}</span>Ta boutique dans nos vidéos TikTok</div>
  <div class="it card"><span class="k">{icone('check')}</span><span><b>5&nbsp;000&nbsp;F</b> de budget fidélité offerts</span></div>
</div>"""
    return extra, main, bas(cta="Deviens partenaire", note="25 places pilotes<br>Réponse sous 24 h")


VISUELS = [
    ("01-ton-argent-revient", v1_argent, "Bientôt à Lomé"),
    ("02-500-pass-fondateurs", v2_500, "Liste VIP ouverte"),
    ("03-comment-ca-marche", v3_etapes, "Bientôt à Lomé"),
    ("04-fais-le-calcul", v4_calcul, "Bientôt à Lomé"),
    ("05-commercants", v5_commercants, "Partenaires pilotes"),
]


def main():
    if not os.path.exists(EDGE):
        sys.exit("Microsoft Edge introuvable : " + EDGE)
    os.makedirs(HTML_DIR, exist_ok=True)
    os.makedirs(PNG_DIR, exist_ok=True)
    for nom, fn, tag in VISUELS:
        for fmt, (w, h) in FORMATS.items():
            extra, contenu, pied = fn(fmt)
            story = fmt == "story"
            html = PAGE.format(w=w, h=h, pt=150 if story else 76, pb=190 if story else 76,
                               gap=56 if story else 30, css=CSS, extra=extra, fmt=fmt, logo=LOGO,
                               tag=tag, main=contenu, bottom=pied)
            chemin_html = os.path.join(HTML_DIR, f"{nom}-{fmt}.html")
            with open(chemin_html, "w", encoding="utf-8") as f:
                f.write(html)
            png = os.path.join(PNG_DIR, f"bakko-{nom}-{fmt}.png")
            subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                            "--force-device-scale-factor=1", "--virtual-time-budget=6000",
                            f"--window-size={w},{h}", f"--screenshot={png}",
                            "file:///" + chemin_html.replace("\\", "/")],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            print(("ok  " if os.path.exists(png) else "ERR ") + png)


if __name__ == "__main__":
    main()
