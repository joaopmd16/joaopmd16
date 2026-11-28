"""Conversor simples de Markdown -> PDF (reportlab).
Suporta: # titulos, paragrafos, listas (- / 1.), tabelas |..|, imagens ![legenda](arquivo),
**negrito**, `codigo`, blocos ``` e quebra de pagina (linha com \\pagebreak).
Uso: python md2pdf.py entrada.md saida.pdf
"""
import re, sys, os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, Preformatted, ListFlowable, ListItem, KeepTogether)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FONT, FONTB, MONO = "Helvetica", "Helvetica-Bold", "Courier"
for reg, bold in [("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]:
    if os.path.exists(reg) and os.path.exists(bold):
        pdfmetrics.registerFont(TTFont("DV", reg)); pdfmetrics.registerFont(TTFont("DVB", bold))
        from reportlab.lib.fonts import addMapping
        addMapping("DV", 0, 0, "DV"); addMapping("DV", 1, 0, "DVB"); addMapping("DV", 0, 1, "DV"); addMapping("DV", 1, 1, "DVB")
        FONT, FONTB = "DV", "DVB"

ss = getSampleStyleSheet()
AZUL = colors.HexColor("#1f3b63")
st = {
    "body": ParagraphStyle("b", parent=ss["BodyText"], fontName=FONT, fontSize=10, leading=14, spaceAfter=5, alignment=4),
    "h1": ParagraphStyle("h1", parent=ss["Heading1"], fontName=FONTB, fontSize=16, textColor=AZUL, spaceBefore=10, spaceAfter=8),
    "h2": ParagraphStyle("h2", parent=ss["Heading2"], fontName=FONTB, fontSize=13, textColor=AZUL, spaceBefore=8, spaceAfter=5),
    "h3": ParagraphStyle("h3", parent=ss["Heading3"], fontName=FONTB, fontSize=11, spaceBefore=6, spaceAfter=3),
    "cell": ParagraphStyle("c", parent=ss["BodyText"], fontName=FONT, fontSize=8.3, leading=10.5),
    "cellh": ParagraphStyle("ch", parent=ss["BodyText"], fontName=FONTB, fontSize=8.5, leading=10.5, textColor=colors.white),
    "cap": ParagraphStyle("cap", parent=ss["BodyText"], fontName=FONT, fontSize=8.5, textColor=colors.grey, alignment=1, spaceAfter=8),
    "title": ParagraphStyle("t", parent=ss["Title"], fontName=FONTB, fontSize=22, textColor=AZUL, leading=28),
    "sub": ParagraphStyle("s", parent=ss["BodyText"], fontName=FONT, fontSize=12, alignment=1, leading=17),
}


def inline(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)
    t = re.sub(r"`([^`]+)`", r'<font face="Courier">\1</font>', t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<link href="\2" color="blue">\1</link>', t)
    return t


def build(md_path, pdf_path, rodape=""):
    base = os.path.dirname(os.path.abspath(md_path))
    lines = open(md_path, encoding="utf-8").read().splitlines()
    story, i, fig = [], 0, 0
    largura = A4[0] - 4 * cm
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()
        if s == "\\pagebreak":
            story.append(PageBreak()); i += 1; continue
        if s.startswith("::capa"):
            # ::capa titulo | subtitulo | linhas extras separadas por ;
            partes = s[6:].split("|")
            story += [Spacer(1, 5 * cm), Paragraph(inline(partes[0].strip()), st["title"]), Spacer(1, .6 * cm)]
            for p in partes[1:]:
                for q in p.split(";"):
                    story.append(Paragraph(inline(q.strip()), st["sub"]))
                story.append(Spacer(1, .5 * cm))
            story.append(PageBreak()); i += 1; continue
        if s.startswith("```"):
            buf = []; i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            story.append(Preformatted("\n".join(buf), ParagraphStyle("pre", fontName=MONO, fontSize=7.8, leading=9.5, backColor=colors.HexColor("#f3f3f3"), borderPadding=4, spaceAfter=6)))
            continue
        m = re.match(r"^(#{1,3})\s+(.*)", s)
        if m:
            story.append(Paragraph(inline(m.group(2)), st["h" + str(len(m.group(1)))])); i += 1; continue
        m = re.match(r"^!\[(.*?)\]\((.*?)\)", s)
        if m:
            p = os.path.join(base, m.group(2))
            from PIL import Image as PI
            w, h = PI.open(p).size
            iw = min(largura, w * 0.75); ih = iw * h / w
            if ih > 15 * cm: ih = 15 * cm; iw = ih * w / h
            fig += 1
            story.append(KeepTogether([Image(p, iw, ih), Paragraph(f"Figura {fig} – " + inline(m.group(1)), st["cap"])]))
            i += 1; continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                r = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in r if c):
                    rows.append(r)
                i += 1
            nc = max(len(r) for r in rows)
            data = [[Paragraph(inline(c), st["cellh" if k == 0 else "cell"]) for c in r + [""] * (nc - len(r))] for k, r in enumerate(rows)]
            t = Table(data, colWidths=[largura / nc] * nc, repeatRows=1)
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), AZUL), ("GRID", (0, 0), (-1, -1), .4, colors.grey),
                                   ("VALIGN", (0, 0), (-1, -1), "TOP"), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#eef2f7")])]))
            story += [t, Spacer(1, 7)]
            continue
        if re.match(r"^(\s*)([-*]|\d+\.)\s+", ln):
            items, num = [], bool(re.match(r"^\s*\d+\.", ln))
            while i < len(lines) and re.match(r"^(\s*)([-*]|\d+\.)\s+", lines[i]):
                txt = re.sub(r"^(\s*)([-*]|\d+\.)\s+", "", lines[i])
                ind = len(lines[i]) - len(lines[i].lstrip())
                items.append(ListItem(Paragraph(inline(txt), st["body"]), leftIndent=12 + ind * 6))
                i += 1
            story.append(ListFlowable(items, bulletType="1" if num else "bullet", start="1" if num else None, leftIndent=14, bulletFontSize=7))
            continue
        if not s:
            i += 1; continue
        buf = [s]; i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r"^(#|\||!\[|```|\s*[-*]\s|\s*\d+\.\s|\\pagebreak|::)", lines[i].strip()):
            buf.append(lines[i].strip()); i += 1
        story.append(Paragraph(inline(" ".join(buf)), st["body"]))

    def pag(c, d):
        c.saveState(); c.setFont(FONT, 7.5); c.setFillColor(colors.grey)
        c.drawString(2 * cm, 1.2 * cm, rodape); c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"{d.page}")
        c.restoreState()
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=2 * cm,
                            title=os.path.basename(pdf_path))
    doc.build(story, onFirstPage=lambda c, d: None, onLaterPages=pag)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "")
