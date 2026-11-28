"""Gera o diagrama de arquitetura end-to-end como imagem (para o Relatorio Final em PDF)."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

FIG_DIR = Path(__file__).resolve().parent / "figuras"
FIG_DIR.mkdir(exist_ok=True)

AZUL = "#2f5f8f"
ROXO = "#7b52ab"
VERDE = "#3f8f5f"
CINZA_CLARO = "#eef1f5"
CINZA_BORDA = "#9aa5b1"


def box(ax, xy, w, h, text, color, fontsize=8.2, fontcolor="white"):
    x, y = xy
    b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.05",
                        linewidth=1.2, edgecolor=CINZA_BORDA, facecolor=color)
    ax.add_patch(b)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize,
            color=fontcolor, wrap=True, linespacing=1.4)
    return (x, y, w, h)


def arrow(ax, b1, b2, **kw):
    x1, y1, w1, h1 = b1
    x2, y2, w2, h2 = b2
    p1 = (x1 + w1, y1 + h1 / 2)
    p2 = (x2, y2 + h2 / 2)
    a = FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=14,
                         linewidth=1.4, color="#444444", **kw)
    ax.add_patch(a)


fig, ax = plt.subplots(figsize=(13, 5.2))
ax.set_xlim(0, 13)
ax.set_ylim(0, 5.2)
ax.axis("off")

b_sensores = box(ax, (0.2, 2.0), 1.9, 1.6, "Sensores do motor\n220V (OPC-UA/IoT)\n10 sinais", CINZA_BORDA, fontcolor="black")
b_ingest = box(ax, (2.5, 2.0), 1.9, 1.6, "Ingestao\nPOST /ingest\nbuffer deslizante\n(6 leituras)", AZUL)
b_features = box(ax, (4.8, 2.0), 2.0, 1.6, "Pre-processamento\nJanela W=6 -> 60\nfeatures estat./espectrais", AZUL)

b_classico = box(ax, (7.2, 3.0), 2.2, 1.4, "Modelo classico\nSVM RBF / Random Forest\n(padrao de producao)", VERDE)
b_quantico = box(ax, (7.2, 0.7), 2.2, 1.4, "Modelo quantico\nQSVC / VQC (PCA-4 qubits)\nQiskit AerSimulator\n(comparacao/estudo)", ROXO)

b_api = box(ax, (9.9, 2.0), 1.6, 1.6, "API REST\n(FastAPI)\nPOST /predict", AZUL)
b_dash = box(ax, (11.9, 2.0), 1.0, 1.6, "Dashboard\nDigital Twin\n(Streamlit)", AZUL, fontsize=7.6)

arrow(ax, b_sensores, b_ingest)
arrow(ax, b_ingest, b_features)
arrow(ax, b_features, b_classico)
arrow(ax, b_features, b_quantico)
arrow(ax, b_classico, b_api)
arrow(ax, b_quantico, b_api)
arrow(ax, b_api, b_dash)

ax.text(6.75, 4.85, "Arquitetura de integracao end-to-end - FORZY Digital Twin (Sprint 3)",
        fontsize=12.5, ha="center", weight="bold")
ax.text(6.75, 0.15, "Fluxo: leitura de sensor -> buffer -> features -> inferencia hibrida (classico e/ou quantico) -> API -> dashboard",
        fontsize=8.5, ha="center", color="#555555")

fig.tight_layout()
fig.savefig(FIG_DIR / "arquitetura_end_to_end.png", dpi=160)
print(f"Diagrama salvo em {FIG_DIR / 'arquitetura_end_to_end.png'}")
