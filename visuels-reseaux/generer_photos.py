"""
Visuels BAKKO à partir de VRAIES photos (style : photo plein cadre, vagues vertes, logo, slogan).

1. Mets tes photos (JPG/PNG/WEBP) dans  visuels-reseaux/photos/
2. (optionnel) règle le texte et le cadrage de chaque photo dans  visuels-reseaux/photos.json
3. Lance :  python visuels-reseaux/generer_photos.py
Résultat : visuels-reseaux/png-photos/<photo>-carre.png et <photo>-story.png

photos.json (exemple) :
{
  "amie-tel.jpg": { "message": "argent", "cadrage": "40% 30%" },
  "commercant.jpg": { "message": "commercants" }
}
"cadrage" = position de la partie gardée (horizontal vertical) : "50% 50%" centre,
"30% 20%" garde plutôt la gauche et le haut. Messages possibles : voir MESSAGES ci-dessous.
"""
import base64
import json
import mimetypes
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generer import LOGO, EDGE, icone  # même logo et mêmes icônes que les autres visuels

ICI = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(ICI, "photos")
SORTIE = os.path.join(ICI, "png-photos")
HTML_DIR = os.path.join(ICI, "html-photos")
FORMATS = {"carre": (1080, 1080), "story": (1080, 1920)}

# Titre en 2 temps : la 1re ligne en noir, la 2e dans le bandeau vert. Puis une phrase et le bouton.
MESSAGES = {
    "argent": ("Ton argent", "revient !", "Achète chez nos partenaires à Lomé, récupère du forfait ou du Mixx / Flooz.", "Réserve ta place"),
    "fondateurs": ("500 Pass", "Fondateurs", "+500 F offerts au lancement. Après, c'est fini.", "Réserve ta place"),
    "scan": ("Tu scannes,", "tu gagnes.", "Au resto, chez le barbier, en boutique. Même en espèces.", "Réserve ta place"),
    "forfait": ("Ton shawarma", "paie ton forfait.", "Chaque achat chez un partenaire te rend une partie de ton argent.", "Réserve ta place"),
    "coupe": ("Ta coupe", "te rapporte !", "Chez le barbier, au resto, en boutique : une partie de ton argent revient.", "Réserve ta place"),
    "commercants": ("Des clients", "qui reviennent.", "Commerçants de Lomé : zéro abonnement, chevalet QR offert.", "Deviens partenaire"),
}
ORDRE = ["argent", "scan", "fondateurs", "forfait"]

CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
html, body { width: var(--w); height: var(--h); overflow: hidden; }
body { font-family: 'Plus Jakarta Sans', sans-serif; background: #0F172A; -webkit-font-smoothing: antialiased; }
.photo { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; object-position: var(--pos); }
/* légère retouche : un peu plus de vie, comme une pub */
.photo { filter: saturate(1.12) contrast(1.04); }
.scrim { position:absolute; inset:0;
  background: linear-gradient(180deg, rgba(15,23,42,.0) 40%, rgba(6,40,26,.55) 68%, rgba(6,40,26,.92) 100%); }

/* vague verte en haut à gauche */
.wave-top { position:absolute; left:-2px; top:-2px; width: 46%; }
/* vague vert foncé en bas */
.wave-bot { position:absolute; left:0; right:0; bottom:-2px; width:100%; }

.logo { position:absolute; right: 56px; top: 56px; display:flex; flex-direction:column; align-items:center; gap: 10px;
        background: rgba(255,255,255,.94); border-radius: 34px; padding: 22px 26px 16px;
        box-shadow: 0 24px 50px -20px rgba(0,0,0,.45); }
.logo svg { width: 120px; height: 120px; }
.logo b { font-family:'Outfit'; font-weight:900; font-size: 46px; color:#0F172A; letter-spacing:-1.5px; line-height:1; }
.logo b i { font-style:normal; color:#00D26A; }
body.story .logo { top: 150px; right: 60px; }

.foot { position:absolute; left:0; right:0; bottom:0; color:#fff; }
.head { position:relative; z-index:2; padding: 0 60px 10px; }
.panel { position:relative; z-index:1; background:#063D27; padding: 30px 60px var(--txt-b); }
.panel .wv { position:absolute; left:0; right:0; bottom: calc(100% - 2px); width:100%; height: var(--wave-h); }
.t1 { font-family:'Outfit'; font-weight:900; font-style: italic; font-size: var(--t1); line-height: 1; letter-spacing: -2px;
      color:#fff; text-shadow: 0 6px 30px rgba(0,0,0,.45); }
.t2 { display:inline-block; margin-top: 14px; background:#00D26A; color:#fff; font-family:'Outfit'; font-weight:900;
      font-style: italic; font-size: var(--t2); line-height: 1; letter-spacing:-2px; padding: 14px 34px 20px;
      border-radius: 999px; transform: rotate(-3deg); box-shadow: 0 20px 40px -16px rgba(0,0,0,.5);
      text-shadow: 0 3px 0 rgba(0,90,45,.45); position: relative; }
.t2::after { content:""; position:absolute; left: 18%; right: 14%; bottom: -16px; height: 10px; border-radius: 999px;
             background:#FACC15; transform: rotate(-2deg); }
.sub { margin-top: 0; font-size: var(--sub); font-weight: 600; line-height: 1.35; color: #E2E8F0; max-width: 820px;
       text-shadow: 0 2px 14px rgba(0,0,0,.5); }
.row { margin-top: 30px; display:flex; align-items:center; gap: 22px; }
.cta { background:#FACC15; color:#0F172A; font-family:'Outfit'; font-weight:900; font-size: var(--cta); border-radius: 22px;
       padding: 20px 30px; display:inline-flex; align-items:center; gap: 14px; white-space:nowrap;
       box-shadow: 0 18px 40px -16px rgba(0,0,0,.55); }
.cta .ico { width: 1em; height: 1em; stroke-width: 2.8; }
.url { font-family:'Outfit'; font-weight:800; font-size: var(--cta); color:#fff; }
.cash { position:absolute; right: 60px; bottom: var(--cash-b); width: var(--cash-w); filter: drop-shadow(0 18px 24px rgba(0,0,0,.35)); }
"""

WAVE_TOP = """<svg class="wave-top" viewBox="0 0 500 260" preserveAspectRatio="none"><path fill="#00D26A"
d="M0 0H500C455 40 410 58 350 70C270 86 230 120 190 170C150 220 90 250 0 260Z"/></svg>"""
WAVE_BOT = """<svg class="wv" viewBox="0 0 1080 120" preserveAspectRatio="none">
<path fill="#00D26A" d="M0 50C220 0 430 -6 640 34C820 68 960 60 1080 20V120H0Z"/>
<path fill="#063D27" d="M0 82C230 30 450 30 660 66C840 96 970 90 1080 58V120H0Z"/></svg>"""

# Billet vert avec flèche de retour (dessiné, pas une image : net à toutes les tailles)
CASH = """<svg viewBox="0 0 220 200" class="cash"><g transform="rotate(-14 110 100)">
<rect x="22" y="52" width="170" height="100" rx="14" fill="#16A34A"/>
<rect x="34" y="62" width="170" height="100" rx="14" fill="#22C55E"/>
<rect x="46" y="74" width="146" height="76" rx="10" fill="none" stroke="#BBF7D0" stroke-width="4"/>
<circle cx="119" cy="112" r="22" fill="#15803D"/><circle cx="119" cy="112" r="12" fill="#22C55E"/></g>
<path d="M40 150C30 110 50 60 100 42" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round"/>
<path d="M88 22L108 42L84 58" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M178 18L196 6M188 40L208 36" stroke="#FACC15" stroke-width="8" stroke-linecap="round"/></svg>"""

PAGE = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Outfit:ital,wght@0,800;0,900;1,800;1,900&family=Plus+Jakarta+Sans:wght@600;700&display=block" rel="stylesheet">
<style>:root{{{vars}}}{css}</style></head><body class="{fmt}">
<img class="photo" src="{src}" alt="">
<div class="scrim"></div>
{wave_top}
<div class="logo">{logo}<b>bakko<i>.</i></b></div>
<div class="foot">
  <div class="head">{cash}<div class="t1">{t1}</div><div class="t2">{t2}</div></div>
  <div class="panel">{wave_bot}
    <p class="sub">{sub}</p>
    <div class="row"><span class="cta">{cta} {fleche}</span><span class="url">bakko.win</span></div>
  </div>
</div>
</body></html>"""

VARS = {
    "carre": "--t1:84px;--t2:88px;--sub:26px;--cta:30px;--txt-b:52px;--wave-h:90px;--cash-b:150px;--cash-w:150px",
    "story": "--t1:118px;--t2:122px;--sub:34px;--cta:40px;--txt-b:190px;--wave-h:130px;--cash-b:210px;--cash-w:210px",
}


def data_uri(chemin):
    mime = mimetypes.guess_type(chemin)[0] or "image/jpeg"
    with open(chemin, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def main():
    if not os.path.exists(EDGE):
        sys.exit("Microsoft Edge introuvable : " + EDGE)
    os.makedirs(SORTIE, exist_ok=True)
    os.makedirs(HTML_DIR, exist_ok=True)
    reglages = {}
    cfg = os.path.join(ICI, "photos.json")
    if os.path.exists(cfg):
        with open(cfg, encoding="utf-8") as f:
            reglages = json.load(f)
    photos = sorted(p for p in os.listdir(PHOTOS) if p.lower().endswith((".jpg", ".jpeg", ".png", ".webp")))
    if not photos:
        sys.exit("Aucune photo dans " + PHOTOS)
    for i, nom in enumerate(photos):
        r = reglages.get(nom, {})
        cle = r.get("message", ORDRE[i % len(ORDRE)])
        t1, t2, sub, cta = MESSAGES[cle]
        src = data_uri(os.path.join(PHOTOS, nom))
        base = os.path.splitext(nom)[0]
        for fmt, (w, h) in FORMATS.items():
            pos = r.get("cadrage_" + fmt, r.get("cadrage", "50% 35%"))
            html = PAGE.format(vars=f"--w:{w}px;--h:{h}px;--pos:{pos};" + VARS[fmt], css=CSS, fmt=fmt, src=src,
                               wave_top=WAVE_TOP, wave_bot=WAVE_BOT, logo=LOGO, cash=CASH,
                               t1=t1, t2=t2, sub=sub, cta=cta, fleche=icone("fleche"))
            page = os.path.join(HTML_DIR, f"{base}-{fmt}.html")
            with open(page, "w", encoding="utf-8") as f:
                f.write(html)
            png = os.path.join(SORTIE, f"bakko-{base}-{fmt}.png")
            subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=1",
                            "--virtual-time-budget=6000", f"--window-size={w},{h}", f"--screenshot={png}",
                            "file:///" + page.replace("\\", "/")],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            print(("ok  " if os.path.exists(png) else "ERR ") + png + f"  [{cle}]")


if __name__ == "__main__":
    main()
