"""Gera as figuras do Relatorio Final a partir de models/artifacts/metrics.json
e de um teste real do endpoint /predict (ver relatorio/exemplos_api.json)."""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parent
with open(BASE.parent / "models" / "artifacts" / "metrics.json", encoding="utf-8") as f:
    M = json.load(f)

FIG_DIR = BASE / "figuras"
FIG_DIR.mkdir(exist_ok=True)

AZUL = "#2f5f8f"
ROXO = "#7b52ab"
VERDE = "#3f8f5f"
CINZA = "#888888"


def fig_acuracia_f1():
    fig, axes = plt.subplots(1, 2, figsize=(9, 4))
    cenarios = [
        ("Anomalias", M["anomalias"]["classico_svm_rbf"], M["anomalias"]["quantico_qsvc"], "SVM RBF", "QSVC"),
        ("Manutencao", M["manutencao"]["classico_random_forest"], M["manutencao"]["quantico_vqc"], "Random Forest", "VQC"),
    ]
    for ax, (nome, c, q, nome_c, nome_q) in zip(axes, cenarios):
        labels = [nome_c, nome_q]
        acc = [c["acuracia"], q["acuracia"]]
        f1 = [c["f1"], q["f1"]]
        x = np.arange(2)
        w = 0.32
        ax.bar(x - w / 2, acc, w, label="Acuracia", color=[AZUL, ROXO])
        ax.bar(x + w / 2, f1, w, label="F1", color=[AZUL, ROXO], alpha=0.55, hatch="//")
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_ylim(0, 1.05)
        ax.set_title(f"Cenario: {nome}")
        ax.legend(fontsize=8)
        for i, v in enumerate(acc):
            ax.text(i - w / 2, v + 0.02, f"{v:.2f}", ha="center", fontsize=8)
        for i, v in enumerate(f1):
            ax.text(i + w / 2, v + 0.02, f"{v:.2f}", ha="center", fontsize=8)
    fig.suptitle("Classico vs Quantico - Acuracia e F1 (retreino local Sprint 3)")
    fig.tight_layout()
    fig.savefig(FIG_DIR / "acuracia_f1.png", dpi=150)
    plt.close(fig)


def fig_latencia():
    fig, ax = plt.subplots(figsize=(7, 4))
    modelos = ["SVM RBF\n(anomalia)", "Random Forest\n(manutencao)", "QSVC\n(anomalia)", "VQC\n(manutencao)"]
    lat = [
        M["anomalias"]["classico_svm_rbf"]["latencia_inferencia_ms"],
        M["manutencao"]["classico_random_forest"]["latencia_inferencia_ms"],
        M["anomalias"]["quantico_qsvc"]["latencia_inferencia_ms"],
        M["manutencao"]["quantico_vqc"]["latencia_inferencia_ms"],
    ]
    cores = [AZUL, AZUL, ROXO, ROXO]
    bars = ax.bar(modelos, lat, color=cores)
    ax.set_yscale("log")
    ax.set_ylabel("Latencia de inferencia (ms/amostra, escala log)")
    ax.set_title("Latencia de inferencia por modelo (medida localmente)")
    for b, v in zip(bars, lat):
        ax.text(b.get_x() + b.get_width() / 2, v * 1.15, f"{v:.2f} ms", ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "latencia_comparativa.png", dpi=150)
    plt.close(fig)


def fig_tempo_treino():
    fig, ax = plt.subplots(figsize=(7, 4))
    modelos = ["SVM RBF", "Random Forest", "QSVC", "VQC"]
    tempos = [
        M["anomalias"]["classico_svm_rbf"]["tempo_treinamento_s"],
        M["manutencao"]["classico_random_forest"]["tempo_treinamento_s"],
        M["anomalias"]["quantico_qsvc"]["tempo_treinamento_s"],
        M["manutencao"]["quantico_vqc"]["tempo_treinamento_s"],
    ]
    n_amostras = [
        "3.896 amostras", "3.896 amostras",
        f"{M['anomalias']['quantico_qsvc']['n_amostras_treino']} amostras",
        f"{M['manutencao']['quantico_vqc']['n_amostras_treino']} amostras",
    ]
    cores = [AZUL, AZUL, ROXO, ROXO]
    bars = ax.bar(modelos, tempos, color=cores)
    ax.set_ylabel("Tempo de treinamento (s)")
    ax.set_title("Tempo de treinamento por modelo (simulador Qiskit AerSimulator)")
    for b, v, n in zip(bars, tempos, n_amostras):
        ax.text(b.get_x() + b.get_width() / 2, v + max(tempos) * 0.02, f"{v:.1f}s\n({n})", ha="center", fontsize=7)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "tempo_treino.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    fig_acuracia_f1()
    fig_latencia()
    fig_tempo_treino()
    print(f"Figuras salvas em {FIG_DIR}")
