"""Engenharia de features compartilhada entre treino (models/train_models.py)
e inferencia (services/inference_pipeline.py) -- mesma janela deslizante
W=6 e as mesmas 6 estatisticas por sensor usadas na validacao do Sprint 2,
para garantir paridade exata entre treino e inferencia.
"""
import numpy as np
from scipy.stats import kurtosis as _scipy_kurtosis

WINDOW = 6
SENSORS = [
    "tensao_v", "corrente_a", "temperatura_c", "rotacao_rpm", "vibracao_mm_s",
    "pressao_bar", "eficiencia_pct", "thd_tensao_pct", "thd_corrente_pct", "corrente_partida_a",
]
STATS = ["media", "desvio", "rms", "curtose", "entropia_espectral", "amplitude_fft"]


def spectral_entropy(x):
    spec = np.abs(np.fft.rfft(x - np.mean(x)))
    power = spec ** 2
    total = power.sum()
    if total <= 1e-12:
        return 0.0
    p = power / total
    p = p[p > 1e-12]
    return float(-(p * np.log2(p)).sum())


def _kurtosis(x):
    x = np.asarray(x, dtype=float)
    if np.std(x) <= 1e-9:
        return 0.0
    return float(_scipy_kurtosis(x, fisher=True, bias=False))


def window_features(values):
    """values: array shape (WINDOW, n_sensors) -> vetor de 60 features (6 stats x 10 sensores)."""
    feats = []
    for j in range(values.shape[1]):
        x = values[:, j]
        fft_mag = np.abs(np.fft.rfft(x - np.mean(x)))
        dominant_amp = float(fft_mag[1:].max()) if len(fft_mag) > 1 else 0.0
        feats.extend([
            float(np.mean(x)),
            float(np.std(x)),
            float(np.sqrt(np.mean(x ** 2))),
            _kurtosis(x),
            spectral_entropy(x),
            dominant_amp,
        ])
    return feats


def feature_names():
    return [f"{s}_{stat}" for s in SENSORS for stat in STATS]
