#!/usr/bin/env python3
"""Crea la Scheda Finale brandizzata "Infoprodotti dal Passato" in PDF.

Uso:
    python3 scripts/scheda_pdf.py scheda.json output.pdf

scheda.json:
{
  "nome_prodotto": "...",
  "sottotitolo": "formato · per chi",            (facoltativo)
  "promessa": "risultato in una frase",          (facoltativo, in evidenza)
  "sezioni": [
    {"titolo": "...", "testo": "..."},                     paragrafo
    {"titolo": "...", "punti": ["...", "..."]},            elenco puntato
    (un punto può essere {"testo": "...", "url": "..."} per un link cliccabile)
    {"titolo": "...", "numerati": ["...", "..."]},         elenco numerato
    {"titolo": "...", "testo"|"punti"|"numerati": ..., "stile": "scuro"|"chiaro"}   box
  ]
}
Le sezioni vengono stampate nell'ordine dato.
"""
import json, os, sys
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle, KeepTogether, Image)
from xml.sax.saxutils import escape

NIGHT = HexColor("#19120d"); VIOLET = HexColor("#a77d2e"); VIOLET2 = HexColor("#d4a64f")
LAV = HexColor("#f8f0e1"); INK = HexColor("#241a12"); MUTED = HexColor("#6b5d4c"); WHITE = HexColor("#ffffff")
HERE = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(HERE, "..", "assets", "logo.jpg")

W, H = A4
M = 18 * mm
HEADER_H = 46 * mm

st_label = ParagraphStyle("label", fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=VIOLET, spaceAfter=2)
st_body = ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=15, textColor=INK, alignment=TA_LEFT)
st_title = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=22, leading=26, textColor=NIGHT)
st_sub = ParagraphStyle("sub", fontName="Helvetica", fontSize=10.5, leading=14, textColor=MUTED)
st_box_t = ParagraphStyle("boxt", fontName="Helvetica-Bold", fontSize=11, leading=15, textColor=WHITE)
st_box_b = ParagraphStyle("boxb", fontName="Helvetica", fontSize=10, leading=14.5, textColor=HexColor("#efe4d0"))
st_box_l = ParagraphStyle("boxl", fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=VIOLET2, spaceAfter=3)
st_quote = ParagraphStyle("quote", fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=VIOLET)


def P(text, style):
    return Paragraph(escape(str(text)).replace("\n", "<br/>"), style)


def on_first(c, doc):
    c.saveState()
    c.setFillColor(NIGHT); c.rect(0, H - HEADER_H, W, HEADER_H, stroke=0, fill=1)
    if os.path.exists(LOGO):
        from reportlab.lib.utils import ImageReader
        iw, ih = ImageReader(LOGO).getSize(); lw = 125 * mm; lh = lw * ih / iw
        c.drawImage(LOGO, (W - lw) / 2, H - HEADER_H + 11 * mm, lw, lh, preserveAspectRatio=True, mask="auto")
    c.setFillColor(VIOLET2); c.setFont("Helvetica-Bold", 8.5)
    c.drawCentredString(W / 2, H - HEADER_H + 5 * mm, "SCHEDA FINALE  ·  LA TUA IDEA DI INFOPRODOTTO")
    footer(c)
    c.restoreState()


def on_later(c, doc):
    c.saveState()
    c.setFillColor(NIGHT); c.rect(0, H - 12 * mm, W, 12 * mm, stroke=0, fill=1)
    c.setFillColor(VIOLET2); c.setFont("Helvetica-Bold", 8)
    c.drawString(M, H - 7.5 * mm, "INFOPRODOTTI DAL PASSATO  ·  SCHEDA FINALE")
    footer(c)
    c.restoreState()


def footer(c):
    c.setFont("Helvetica", 7.5); c.setFillColor(MUTED)
    c.drawString(M, 10 * mm, "Infoprodotti dal Passato · un metodo di Simone Milani")
    c.drawRightString(W - M, 10 * mm, str(c.getPageNumber()))


def section(label, value):
    if not value:
        return []
    return [KeepTogether([P(label.upper(), st_label), P(value, st_body), Spacer(1, 5 * mm)])]


def dark_box(label, title, lines):
    rows = [[P(label.upper(), st_box_l)]]
    if title:
        rows.append([P(title, st_box_t)])
    for ln in lines:
        rows.append([P(ln, st_box_b)])
    t = Table(rows, colWidths=[W - 2 * M])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NIGHT),
                           ("LEFTPADDING", (0, 0), (-1, -1), 6 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 6 * mm),
                           ("TOPPADDING", (0, 0), (-1, -1), 1.2 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2 * mm),
                           ("TOPPADDING", (0, 0), (-1, 0), 5 * mm), ("BOTTOMPADDING", (0, -1), (-1, -1), 5 * mm)]))
    return [KeepTogether([t]), Spacer(1, 6 * mm)]


def lav_box(label, value):
    if not value:
        return []
    t = Table([[P(label.upper(), st_label)], [P(value, st_body)]], colWidths=[W - 2 * M])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LAV),
                           ("LINEBEFORE", (0, 0), (0, -1), 3, VIOLET),
                           ("LEFTPADDING", (0, 0), (-1, -1), 6 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 6 * mm),
                           ("TOPPADDING", (0, 0), (-1, 0), 4 * mm), ("BOTTOMPADDING", (0, -1), (-1, -1), 4 * mm)]))
    return [KeepTogether([t]), Spacer(1, 5 * mm)]


def body_items(sec, dark=False):
    sb = st_box_b if dark else st_body
    out = []
    if sec.get("testo"):
        out.append(P(sec["testo"], sb))
    for x in sec.get("punti") or []:
        if isinstance(x, dict):
            t = escape(str(x.get("testo", "")))
            u = str(x.get("url") or "").strip()
            if u and not u.lower().startswith(("http://", "https://")):
                u = "https://" + u
            if u:
                t = f'<a href="{escape(u, {chr(34): "&quot;"})}" color="#a77d2e"><u>{t}</u></a>'
            out.append(Paragraph("•  " + t, sb))
        else:
            out.append(P("•  " + str(x), sb))
    for i, x in enumerate(sec.get("numerati") or [], 1):
        out.append(P(f"{i}.  {x}", sb))
    return out


def boxed(sec, dark):
    rows = [[P(str(sec.get("titolo", "")).upper(), st_box_l if dark else st_label)]]
    rows += [[x] for x in body_items(sec, dark)]
    t = Table(rows, colWidths=[W - 2 * M])
    style = [("LEFTPADDING", (0, 0), (-1, -1), 6 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 6 * mm),
             ("TOPPADDING", (0, 0), (-1, -1), 1.2 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.2 * mm),
             ("TOPPADDING", (0, 0), (-1, 0), 5 * mm), ("BOTTOMPADDING", (0, -1), (-1, -1), 5 * mm),
             ("BACKGROUND", (0, 0), (-1, -1), NIGHT if dark else LAV)]
    if not dark:
        style.append(("LINEBEFORE", (0, 0), (0, -1), 3, VIOLET))
    t.setStyle(TableStyle(style))
    return [KeepTogether([t]), Spacer(1, 6 * mm)]


def build(data, out):
    doc = BaseDocTemplate(out, pagesize=A4, title="Scheda Finale - " + str(data.get("nome_prodotto", "")),
                          author="Infoprodotti dal Passato")
    f1 = Frame(M, 16 * mm, W - 2 * M, H - HEADER_H - 26 * mm, id="f1")
    f2 = Frame(M, 16 * mm, W - 2 * M, H - 34 * mm, id="f2")
    doc.addPageTemplates([PageTemplate("first", [f1], onPage=on_first, autoNextPageTemplate="later"),
                          PageTemplate("later", [f2], onPage=on_later)])
    s = [Spacer(1, 2 * mm), P(data.get("nome_prodotto") or "La tua idea di infoprodotto", st_title), Spacer(1, 2 * mm)]
    if data.get("sottotitolo"):
        s.append(P(data["sottotitolo"], st_sub))
    s.append(Spacer(1, 6 * mm))
    if data.get("promessa"):
        s += [P("RISULTATO CHE PROMETTE", st_label), P(data["promessa"], st_quote), Spacer(1, 6 * mm)]
    for sec in data.get("sezioni") or []:
        items = body_items(sec)
        if not items:
            continue
        if sec.get("stile") in ("scuro", "chiaro"):
            s += boxed(sec, sec["stile"] == "scuro")
        else:
            block = [P(str(sec.get("titolo", "")).upper(), st_label)] + items + [Spacer(1, 5 * mm)]
            s.append(KeepTogether(block) if len(items) <= 8 else block[0])
            if len(items) > 8:
                s += block[1:]
    doc.build(s)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Uso: python3 scripts/scheda_pdf.py scheda.json output.pdf")
    with open(sys.argv[1], encoding="utf-8") as fh:
        build(json.load(fh), sys.argv[2])
    print("PDF creato:", sys.argv[2])
