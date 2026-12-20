# -*- coding: utf-8 -*-
"""
Génère les deux formulaires Bakko à signer avant un tournage :
  - Bakko_Autorisation_droit_image.pdf  (toute personne filmée)
  - Bakko_Autorisation_tournage_commercant.pdf  (commerçants partenaires)

Lancer :  python generer_formulaires.py
Pour préremplir le WhatsApp de Bakko en bas de page, renseigner WHATSAPP ci-dessous.
"""
import os
import re

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import Flowable, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# --------------------------------------------------------------------------
# Réglages
# --------------------------------------------------------------------------
WHATSAPP = ""  # ex. "+228 90 00 00 00" ; vide = ligne à remplir à la main
EMAIL = "contact@bakko.tg"
PRIVACY = "privacy@bakko.tg"
OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

GREEN = HexColor("#00D26A")
GREEN_INK = HexColor("#037A42")
GREEN_SOFT = HexColor("#E8F8EF")
GOLD = HexColor("#FACC15")
INK = HexColor("#0F172A")
INK2 = HexColor("#1E293B")
MUTED = HexColor("#64748B")
LINE = HexColor("#CBD5E1")
SOFT = HexColor("#F4F5F7")

FONTS = "C:/Windows/Fonts/"
pdfmetrics.registerFont(TTFont("UI", FONTS + "segoeui.ttf"))
pdfmetrics.registerFont(TTFont("UI-Semi", FONTS + "seguisb.ttf"))
pdfmetrics.registerFont(TTFont("UI-Bold", FONTS + "segoeuib.ttf"))
pdfmetrics.registerFont(TTFont("UI-Italic", FONTS + "segoeuii.ttf"))
pdfmetrics.registerFont(TTFont("Sym", FONTS + "seguisym.ttf"))
pdfmetrics.registerFontFamily("UI", normal="UI", bold="UI-Bold", italic="UI-Italic", boldItalic="UI-Bold")

PAGE_W, PAGE_H = A4
MARGIN = 15 * mm
FRAME_W = PAGE_W - 2 * MARGIN


def fr(text: str) -> str:
    """Typographie française : espace insécable avant : ; ? ! et dans « ».
    Les deux-points des styles en ligne (color:…) ne sont pas touchés : on ne
    remplace que les espaces ordinaires déjà présents devant la ponctuation."""
    text = re.sub(r" ([:;?!»])", "\u00a0\\1", text)
    text = text.replace("« ", "«\u00a0")
    return text


# --------------------------------------------------------------------------
# Styles
# --------------------------------------------------------------------------
BODY = ParagraphStyle("body", fontName="UI", fontSize=8.6, leading=11.4, textColor=INK2)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=7.4, leading=9.4, textColor=MUTED)
LABEL = ParagraphStyle("label", parent=BODY, fontName="UI-Semi", fontSize=7.3, leading=9, textColor=MUTED)
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=9, bulletIndent=0, spaceAfter=2.2)
TITLE = ParagraphStyle("title", fontName="UI-Bold", fontSize=18, leading=22, textColor=INK)
SUB = ParagraphStyle("sub", parent=BODY, fontSize=9, leading=12, textColor=MUTED)

BOX = '<font name="Sym" size="10.5" color="#0F172A">\u2610</font>'


def P(text, style=BODY):
    return Paragraph(fr(text), style)


def blank(width_mm: float) -> str:
    """Ligne à remplir dans un texte (soulignement gris)."""
    n = max(4, int(width_mm * 1.15))
    return f'<font color="#94A3B8">{"_" * n}</font>'


# --------------------------------------------------------------------------
# Éléments
# --------------------------------------------------------------------------
class SectionHead(Flowable):
    """Pastille verte numérotée + titre de section."""

    def __init__(self, num, title, space_before=8):
        super().__init__()
        self.num, self.title, self.space_before = str(num), fr(title), space_before
        self.height = 19 + space_before

    def wrap(self, aw, ah):
        self.width = aw
        return aw, self.height

    def draw(self):
        c = self.canv
        c.translate(0, 4)
        c.setFillColor(GREEN)
        c.roundRect(0, 1, 13, 13, 3.5, stroke=0, fill=1)
        c.setFillColor(INK)
        c.setFont("UI-Bold", 8.5)
        c.drawCentredString(6.5, 4.6, self.num)
        c.setFont("UI-Bold", 10.5)
        c.drawString(19, 3.6, self.title)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.5)
        tw = pdfmetrics.stringWidth(self.title, "UI-Bold", 10.5)
        c.line(19 + tw + 8, 7.5, self.width, 7.5)


def fields(rows, row_h=25, weights=None):
    """Grille de champs à remplir : chaque ligne contient 1 à 3 libellés."""
    gap = 6 * mm
    data, style = [], [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]
    cols = max(len(r) for r in rows)
    weights = weights or [1] * cols
    usable = FRAME_W - gap * (cols - 1)
    widths = []
    for i in range(cols):
        widths += [usable * weights[i] / sum(weights)] + ([gap] if i < cols - 1 else [])
    for r, labels in enumerate(rows):
        line = []
        for i in range(cols):
            line += [P(labels[i], LABEL) if i < len(labels) else ""] + ([""] if i < cols - 1 else [])
        data.append(line)
        if len(labels) == 1:
            style += [("SPAN", (0, r), (-1, r)), ("LINEBELOW", (0, r), (-1, r), 0.7, LINE)]
        else:
            for i in range(len(labels)):
                style.append(("LINEBELOW", (i * 2, r), (i * 2, r), 0.7, LINE))
    t = Table(data, colWidths=widths, rowHeights=[row_h] * len(rows))
    t.setStyle(TableStyle(style))
    return t


def checks(items, cols=1, box_w=13):
    """Liste de cases à cocher, sur 1 ou plusieurs colonnes."""
    cells = [[Paragraph(BOX, BODY) if t else "", P(t) if t else ""] for t in items]
    while len(cells) % cols:
        cells.append(["", ""])
    rows = []
    per = len(cells) // cols
    for r in range(per):
        row = []
        for c in range(cols):
            row += cells[c * per + r]
        rows.append(row)
    col_w = FRAME_W / cols
    widths = [box_w, col_w - box_w] * cols
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 0.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.6),
    ]))
    return t


def bullets(items):
    return [Paragraph(fr(t), BULLET, bulletText="•") for t in items]


def signatures(boxes, height=30 * mm):
    """Cadres de signature côte à côte. boxes = [(titre, aide), …]"""
    gap = 5 * mm
    w = (FRAME_W - gap * (len(boxes) - 1)) / len(boxes)
    inner = []
    for title, hint in boxes:
        t = Table([[[P(f"<b>{title}</b>", ParagraphStyle("s", parent=BODY, fontSize=8, leading=10, textColor=INK)), P(hint, SMALL)]]],
                  colWidths=[w], rowHeights=[height], cornerRadii=[5, 5, 5, 5])
        t.setStyle(TableStyle([
            ("BOX", (0, 0), (-1, -1), 0.8, HexColor("#94A3B8")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
        ]))
        inner.append(t)
    row, widths = [], []
    for i, t in enumerate(inner):
        row.append(t)
        widths.append(w)
        if i < len(inner) - 1:
            row.append("")
            widths.append(gap)
    outer = Table([row], colWidths=widths)
    outer.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                               ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return outer


def note(text):
    """Encadré vert clair pour une consigne importante."""
    t = Table([[P(text, ParagraphStyle("n", parent=BODY, fontSize=8.2, leading=10.8, textColor=INK2))]],
              colWidths=[FRAME_W], cornerRadii=[5, 5, 5, 5])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), GREEN_SOFT),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    return t


# --------------------------------------------------------------------------
# Logo Bakko (tracé vectoriel du logo.svg de l'app)
# --------------------------------------------------------------------------
def draw_logo(c, x, y, size):
    s = size / 120.0
    c.saveState()
    c.translate(x, y + size)
    c.scale(s, -s)
    c.setFillColor(GREEN)
    c.roundRect(4, 4, 112, 112, 30, stroke=0, fill=1)
    c.setLineCap(1)
    c.setLineJoin(1)
    c.setStrokeColor(GOLD)
    c.setLineWidth(6)
    for x1, y1, x2, y2 in [(90, 27, 96, 20), (97, 39, 105, 36), (95, 51, 103, 54)]:
        c.line(x1, y1, x2, y2)
    c.setFillColor(GOLD)
    c.circle(58, 43, 10, stroke=0, fill=1)

    def b_path():
        p = c.beginPath()
        p.moveTo(40, 78)
        p.lineTo(40, 36)
        p.curveTo(40, 25, 48, 18, 59, 18)
        p.curveTo(71, 18, 80, 26, 80, 38)
        p.curveTo(80, 47, 74, 54, 65, 56)
        p.curveTo(77, 58, 86, 67, 86, 80)
        p.curveTo(86, 95, 73, 104, 57, 104)
        p.curveTo(45, 104, 35, 98, 30, 89)
        return p

    def tick_path():
        p = c.beginPath()
        p.moveTo(23, 79)
        p.lineTo(29, 94)
        p.lineTo(45, 88)
        return p

    for color, w_b, w_t in [(INK, 22, 17), (white, 11, 8)]:
        c.setStrokeColor(color)
        c.setLineWidth(w_b)
        c.drawPath(b_path(), stroke=1, fill=0)
        c.setLineWidth(w_t)
        c.drawPath(tick_path(), stroke=1, fill=0)
    c.restoreState()


# --------------------------------------------------------------------------
# Mise en page : en-tête, pied de page, numéros de page
# --------------------------------------------------------------------------
def make_canvas(doc_label, copies_label, initials=False):
    class FormCanvas(rl_canvas.Canvas):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            self._pages = []

        def showPage(self):
            self._pages.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._pages)
            for state in self._pages:
                self.__dict__.update(state)
                self._decorate(total)
                super().showPage()
            super().save()

        def _decorate(self, total):
            c = self
            # Filet vert en haut de page
            c.setFillColor(GREEN)
            c.rect(0, PAGE_H - 4, PAGE_W, 4, stroke=0, fill=1)
            # Logo et nom
            top = PAGE_H - 13 * mm
            draw_logo(c, MARGIN, top - 9 * mm, 9.5 * mm)
            c.setFillColor(INK)
            c.setFont("UI-Bold", 17)
            c.drawString(MARGIN + 12 * mm, top - 6.6 * mm, "bakko")
            # Repère du document + n° de fiche
            c.setFont("UI-Semi", 7.6)
            c.setFillColor(MUTED)
            c.drawRightString(PAGE_W - MARGIN, top - 2.6 * mm, fr(doc_label).upper())
            c.setFont("UI", 8.2)
            c.setFillColor(INK2)
            label = fr("Fiche n° :")
            c.drawRightString(PAGE_W - MARGIN - 30 * mm, top - 8.2 * mm, label)
            c.setStrokeColor(LINE)
            c.setLineWidth(0.7)
            c.line(PAGE_W - MARGIN - 28 * mm, top - 8.8 * mm, PAGE_W - MARGIN, top - 8.8 * mm)
            # Pied de page
            fy = 10 * mm
            c.setStrokeColor(LINE)
            c.setLineWidth(0.5)
            c.line(MARGIN, fy + 4.2 * mm, PAGE_W - MARGIN, fy + 4.2 * mm)
            c.setFont("UI", 7.2)
            c.setFillColor(MUTED)
            wa = WHATSAPP or "+228 ____________"
            c.drawString(MARGIN, fy + 1 * mm, fr(f"Bakko · Lomé, Togo · {EMAIL} · WhatsApp : {wa}"))
            c.drawRightString(PAGE_W - MARGIN, fy + 1 * mm, f"Page {self._pageNumber} / {total}")
            if initials:
                c.drawRightString(PAGE_W - MARGIN, fy - 3 * mm, fr("Paraphes : ________   ________"))
            x = MARGIN
            for lab in copies_label:
                c.setFont("Sym", 8.5)
                c.drawString(x, fy - 3.2 * mm, "\u2610")
                c.setFont("UI", 7.2)
                c.drawString(x + 4 * mm, fy - 3 * mm, fr(lab))
                x += 4 * mm + pdfmetrics.stringWidth(fr(lab), "UI", 7.2) + 7 * mm

    return FormCanvas


def build(filename, title, subtitle, story, doc_label, copies_label, initials=False):
    path = os.path.join(OUT, filename)
    doc = SimpleDocTemplate(
        path, pagesize=A4, leftMargin=MARGIN - 6, rightMargin=MARGIN - 6,
        topMargin=27 * mm, bottomMargin=19 * mm,
        title=fr(title), author="Bakko", subject=fr(subtitle), creator="Bakko",
    )
    head = [P(title, TITLE), Spacer(1, 2), P(subtitle, SUB), Spacer(1, 6)]
    doc.build(head + story, canvasmaker=make_canvas(doc_label, copies_label, initials))
    return path


# --------------------------------------------------------------------------
# 1. Autorisation de droit à l'image (personnes filmées)
# --------------------------------------------------------------------------
def form_image():
    supports = [
        "Comptes de Bakko sur les réseaux sociaux (TikTok, Instagram, Facebook, YouTube, WhatsApp…)",
        "Publicités payantes sur internet",
        "Site internet et application Bakko",
        "Affiches, flyers et écrans chez les commerçants partenaires",
        "Télévision, presse et événements",
    ]
    story = [
        fields([["Date du tournage", "Lieu du tournage (quartier, rue, commerce)", "Vidéo ou challenge"]]),

        SectionHead(1, "La personne filmée"),
        fields([["Nom", "Prénom(s)", "Date de naissance"],
                ["Téléphone / WhatsApp", "Quartier", "Compte réseaux sociaux (facultatif)"]]),

        SectionHead(2, "Ce que j'autorise"),
        P("J'autorise <b>Bakko</b> (Lomé, Togo) à me filmer, me photographier et enregistrer ma voix pendant ce tournage, "
          "puis à utiliser ces images, montées ou non, pour présenter et promouvoir Bakko, ses commerçants partenaires "
          "et ses challenges, <b>sur les supports que je coche</b> :"),
        Spacer(1, 3),
        checks(supports, cols=2),
        Spacer(1, 2),
        P(f"<b>Pendant</b> : {BOX} 2 ans &nbsp;&nbsp; {BOX} 5 ans &nbsp;&nbsp; {BOX} sans limite de durée "
          "&nbsp;— à partir de la signature, dans le monde entier."),
        Spacer(1, 2),
        P(f"<b>Mon prénom</b> : {BOX} peut être affiché dans la vidéo &nbsp;&nbsp; {BOX} ne doit pas être affiché"),

        SectionHead(3, "Contrepartie"),
        checks(["J'accepte sans contrepartie.",
                f"Je reçois en échange : {blank(52)} <font color='#64748B'>(gain du challenge, bon d'achat, cashback…)</font>"]),
        Spacer(1, 1),
        P("Je ne demanderai aucun autre paiement pour la diffusion des vidéos, même si elles font beaucoup de vues."),

        SectionHead(4, "Ce à quoi Bakko s'engage"),
        *bullets([
            "Ne jamais utiliser mon image d'une manière qui porte atteinte à ma dignité, à ma réputation ou à ma vie privée, "
            "ni pour un message politique ou religieux.",
            "Ne pas vendre mes images à une autre entreprise. Un commerçant partenaire qui apparaît dans la même vidéo peut seulement la repartager.",
            f"<b>Si je change d'avis</b>, je préviens Bakko par écrit ({EMAIL} ou WhatsApp) : Bakko retire la vidéo de ses comptes "
            "et arrête de la diffuser sous 30 jours. Les copies déjà partagées par d'autres personnes ne peuvent pas toujours être supprimées.",
            "Mes coordonnées servent uniquement à gérer cette autorisation et à me recontacter. Je peux les consulter, "
            f"les corriger ou les faire supprimer en écrivant à {PRIVACY} (loi togolaise n° 2019-014 du 29 octobre 2019 "
            "relative à la protection des données à caractère personnel).",
        ]),

        SectionHead(5, "Si la personne filmée a moins de 18 ans"),
        P("Un parent ou le tuteur légal donne son accord au nom de l'enfant et signe ci-dessous."),
        Spacer(1, 1),
        fields([["Nom et prénom du parent ou tuteur", "Lien avec l'enfant (mère, père, tuteur…)", "Téléphone"]]),

        Spacer(1, 10),
        KeepTogether([
            P(f"Fait à {blank(45)}, le {blank(9)} / {blank(9)} / 20{blank(7)}, en deux exemplaires."),
            Spacer(1, 6),
            signatures([
                ("La personne filmée", "Écrire « Lu et approuvé », puis signer"),
                ("Parent ou tuteur", "Seulement si moins de 18 ans"),
                ("Pour Bakko", "Nom et signature du membre de l'équipe"),
            ], height=27 * mm),
        ]),
    ]
    return build(
        "Bakko_Autorisation_droit_image.pdf",
        "Autorisation de droit à l'image",
        "Vidéos et challenges Bakko. À remplir et signer par chaque personne qui apparaît à l'écran, avant la publication.",
        story,
        "Autorisation · Vidéos & challenges",
        ["Exemplaire de Bakko", "Exemplaire de la personne filmée"],
    )


# --------------------------------------------------------------------------
# 2. Autorisation de tournage (commerçants partenaires)
# --------------------------------------------------------------------------
def form_merchant():
    story = [
        SectionHead(1, "Le commerce", space_before=2),
        fields([["Nom du commerce", "Activité"],
                ["Adresse et quartier", "RCCM (si disponible)"],
                ["Nom du responsable", "Fonction (propriétaire, gérant…)"],
                ["Téléphone / WhatsApp", "E-mail (facultatif)"]]),

        SectionHead(2, "Le tournage"),
        fields([["Date(s) prévue(s)", "Horaires", "Nombre de personnes de l'équipe Bakko"]]),
        Spacer(1, 5),
        P("<b>Type de vidéo</b> :"),
        Spacer(1, 2),
        checks(["Challenge de rue avec les passants", "Présentation du commerce", "Témoignage du commerçant",
                "Mise en avant de produits ou d'une offre", f"Autre : {blank(30)}", ""], cols=2),
        Spacer(1, 7),
        fields([["Offre annoncée dans la vidéo (taux de cashback, prix, promotion)", "Offre valable jusqu'au"]], weights=[2.4, 1]),

        SectionHead(3, "Ce que le commerce autorise"),
        P("Le commerce autorise Bakko à (cocher) :"),
        Spacer(1, 2),
        checks([
            "Filmer et photographier à l'intérieur et devant le commerce",
            "Montrer et citer le nom, l'enseigne, le logo, les produits et les prix du commerce",
            "Filmer le responsable qui signe cette fiche (son image et sa voix)",
            "Utiliser ces vidéos dans des publicités payantes sur internet",
        ]),
        Spacer(1, 3),
        P(f"<b>Supports</b> : {BOX} réseaux sociaux de Bakko &nbsp; {BOX} site et application Bakko &nbsp; "
          f"{BOX} affiches et flyers &nbsp; {BOX} télévision, presse, événements"),
        Spacer(1, 3),
        P(f"<b>Pendant</b> : {BOX} 2 ans &nbsp;&nbsp; {BOX} 5 ans &nbsp;&nbsp; {BOX} sans limite de durée &nbsp;— à partir de la signature."),
        Spacer(1, 3),
        P(f"{BOX} <b>Je veux voir la vidéo avant sa publication.</b> Bakko me l'envoie sur WhatsApp ; "
          "sans réponse de ma part sous 48 heures, elle peut être publiée."),

        SectionHead(4, "Les personnes filmées dans le commerce"),
        *bullets([
            "Chaque employé ou client qui apparaît à l'écran signe sa propre fiche « Autorisation de droit à l'image » de Bakko.",
            "Une personne qui refuse n'est pas filmée, ou son visage est flouté avant la publication.",
            "Le responsable prévient son personnel du jour et de l'heure du tournage.",
        ]),

        PageBreak(),
        SectionHead(5, "Les engagements de Bakko", space_before=0),
        *bullets([
            "Organiser le tournage à l'avance avec le commerce, sans bloquer l'entrée ni gêner le service et les clients.",
            "Respecter les lieux, le matériel et la marchandise. Tout dégât causé par l'équipe est réparé ou remboursé.",
            "Ne publier aucune fausse information sur le commerce (prix, offres, qualité).",
            f"<b>Retrait sur simple demande</b> écrite ({EMAIL} ou WhatsApp) : Bakko retire les vidéos de ses comptes et arrête "
            "les publicités sous 30 jours. Même chose si le commerce quitte le réseau Bakko.",
            "Les coordonnées du commerce servent uniquement à gérer ce partenariat (loi togolaise n° 2019-014 du 29 octobre 2019 ; "
            f"accès, correction ou suppression : {PRIVACY}).",
        ]),

        SectionHead(6, "Les engagements du commerce"),
        *bullets([
            "Le signataire a le droit d'autoriser le tournage dans ces lieux (il en est le propriétaire, ou il a l'accord du propriétaire).",
            "Le commerce applique l'offre annoncée dans la vidéo jusqu'à la date indiquée en partie 2.",
            "Le commerce ne demande pas de paiement pour la diffusion des vidéos, sauf accord écrit en partie 7.",
        ]),

        SectionHead(7, "Contrepartie et gains des challenges"),
        checks(["Tournage sans contrepartie (visibilité offerte par Bakko)", "Autre accord, détaillé ci-dessous"], cols=2),
        Spacer(1, 6),
        fields([["Détail de l'accord"]]),
        Spacer(1, 7),
        P(f"Les gains remis aux participants des challenges sont payés par : {BOX} Bakko &nbsp;&nbsp; {BOX} le commerce "
          f"&nbsp;&nbsp; {BOX} les deux"),
        Spacer(1, 6),
        fields([["Si les deux : qui paie quoi"]]),

        Spacer(1, 16),
        KeepTogether([
            P(f"Fait à {blank(45)}, le {blank(9)} / {blank(9)} / 20{blank(7)}, en deux exemplaires."),
            Spacer(1, 6),
            signatures([
                ("Pour le commerce", "Nom, « Lu et approuvé », signature et cachet"),
                ("Pour Bakko", "Nom, fonction et signature"),
            ], height=40 * mm),
        ]),
    ]
    return build(
        "Bakko_Autorisation_tournage_commercant.pdf",
        "Autorisation de tournage",
        "Commerçants partenaires de Bakko. Tournage de vidéos et de challenges dans et devant votre commerce.",
        story,
        "Autorisation · Commerçant partenaire",
        ["Exemplaire de Bakko", "Exemplaire du commerce"],
        initials=True,
    )


if __name__ == "__main__":
    for path in (form_image(), form_merchant()):
        print(path)
