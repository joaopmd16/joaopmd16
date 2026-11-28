"""Gera slides 16:9 em PDF a partir de uma lista de dicts.
slide = {"titulo":..., "itens":[...], "img": caminho opcional, "nota": rodape opcional, "capa": bool}
"""
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader, simpleSplit

pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
W, H = 1280, 720
AZUL = colors.HexColor("#1f3b63"); CIANO = colors.HexColor("#3aa0d8")


def gerar(slides, saida, rodape):
    c = canvas.Canvas(saida, pagesize=(W, H))
    for n, s in enumerate(slides, 1):
        if s.get("capa"):
            c.setFillColor(AZUL); c.rect(0, 0, W, H, fill=1, stroke=0)
            c.setFillColor(CIANO); c.rect(0, 250, W, 6, fill=1, stroke=0)
            c.setFillColor(colors.white); c.setFont("DVB", 46)
            y = 480
            for l in simpleSplit(s["titulo"], "DVB", 46, W - 160):
                c.drawString(80, y, l); y -= 58
            c.setFont("DV", 22)
            for l in s.get("itens", []):
                c.drawString(80, y - 10, l); y -= 32
            c.setFont("DV", 17); yy = 200
            for l in s.get("autores", []):
                c.drawString(80, yy, l); yy -= 26
            c.showPage(); continue
        c.setFillColor(colors.white); c.rect(0, 0, W, H, fill=1, stroke=0)
        c.setFillColor(AZUL); c.rect(0, H - 95, W, 95, fill=1, stroke=0)
        c.setFillColor(colors.white); c.setFont("DVB", 32); c.drawString(50, H - 62, s["titulo"])
        img = s.get("img")
        tx_w = (W - 100) if not img else 560
        y = H - 150
        for it in s.get("itens", []):
            sub = it.startswith("  ")
            fs = 18 if sub else 22
            font = "DV"
            x = 80 if sub else 55
            linhas = simpleSplit(it.strip(), font, fs, tx_w - (x - 50) - 25)
            c.setFillColor(CIANO if not sub else colors.grey); c.setFont("DVB", fs)
            c.drawString(x, y, "▪" if not sub else "–")
            c.setFillColor(colors.HexColor("#222222")); c.setFont(font, fs)
            for l in linhas:
                c.drawString(x + 24, y, l); y -= fs * 1.35
            y -= 8
        if img:
            ir = ImageReader(img); iw, ih = ir.getSize()
            bw, bh = W - 660, H - 170
            k = min(bw / iw, bh / ih); dw, dh = iw * k, ih * k
            c.drawImage(ir, 640 + (bw - dw) / 2, 50 + (bh - dh) / 2, dw, dh)
        if s.get("nota"):
            c.setFont("DV", 13); c.setFillColor(colors.grey); c.drawString(55, 50, s["nota"])
        c.setFont("DV", 11); c.setFillColor(colors.grey)
        c.drawString(55, 20, rodape); c.drawRightString(W - 40, 20, f"{n}/{len(slides)}")
        c.showPage()
    c.save()
