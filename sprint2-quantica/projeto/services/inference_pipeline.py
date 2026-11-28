"""
Sprint 3 - FORZY - Pipeline de inferencia hibrida (classico + QML)

Carrega os artefatos gerados por models/train_models.py e expoe uma classe
unica, HybridInferencePipeline, usada tanto pela API (api/main.py) quanto
poderia ser usada diretamente em notebooks/batch. Mantem um buffer deslizante
por equipamento (as ultimas WINDOW=6 leituras) porque o pipeline validado no
Sprint 2 opera sobre features extraidas de uma janela temporal, nao sobre uma
leitura isolada -- isso reflete fielmente a arquitetura testada, nao e uma
decisao arbitraria do Sprint 3.

Modo classico = padrao de producao (rapido, mesma acuracia ou superior,
conforme Sprint 2). Modo quantico = simulador Qiskit, mantido para fins de
comparacao/estudo, sabidamente mais lento (ver docs/roadmap_governanca.md).
"""
import json
import math
from collections import deque
from pathlib import Path

import dill
import joblib
import numpy as np

from services.feature_engineering import SENSORS, WINDOW, window_features

ARTIFACTS_DIR = Path(__file__).resolve().parent.parent / "models" / "artifacts"

RISCO_BASE = {"normal": 0.1, "alerta": 0.55, "critico": 0.95}


def _sigmoid(x):
    return 1.0 / (1.0 + math.exp(-x))


class HybridInferencePipeline:
    def __init__(self, artifacts_dir: Path = ARTIFACTS_DIR):
        self.artifacts_dir = Path(artifacts_dir)
        self._load_artifacts()
        self._buffers = {}  # equipment_id -> deque[np.ndarray]

    def _load_artifacts(self):
        d = self.artifacts_dir
        self.feature_scaler = joblib.load(d / "feature_scaler.joblib")
        self.pca = joblib.load(d / "pca.joblib")
        self.angle_scaler = joblib.load(d / "angle_scaler.joblib")
        self.le_manutencao = joblib.load(d / "label_encoder_manutencao.joblib")
        self.svm_anomalia = joblib.load(d / "svm_anomalia.joblib")
        self.rf_manutencao = joblib.load(d / "rf_manutencao.joblib")
        self.qsvc_anomalia = joblib.load(d / "qsvc_anomalia.joblib")
        with open(d / "vqc_manutencao.dill", "rb") as f:
            self.vqc_manutencao = dill.load(f)
        with open(d / "metrics.json", encoding="utf-8") as f:
            self.metrics = json.load(f)

    # -----------------------------------------------------------------
    # Ingestao / buffer por equipamento
    # -----------------------------------------------------------------
    def ingest(self, equipment_id: str, readings: dict):
        vec = np.array([float(readings[s]) for s in SENSORS], dtype=float)
        buf = self._buffers.setdefault(equipment_id, deque(maxlen=WINDOW))
        buf.append(vec)
        return {"leituras_no_buffer": len(buf), "leituras_necessarias": WINDOW}

    def buffer_size(self, equipment_id: str) -> int:
        return len(self._buffers.get(equipment_id, []))

    def reset(self, equipment_id: str):
        self._buffers.pop(equipment_id, None)

    # -----------------------------------------------------------------
    # Inferencia
    # -----------------------------------------------------------------
    def _build_features(self, equipment_id: str):
        buf = self._buffers.get(equipment_id)
        if buf is None or len(buf) < WINDOW:
            return None
        window = np.stack(list(buf), axis=0)
        feats = np.array(window_features(window)).reshape(1, -1)
        return feats

    def predict(self, equipment_id: str, backend: str = "classico") -> dict:
        feats = self._build_features(equipment_id)
        if feats is None:
            return {
                "status": "aguardando_historico",
                "equipamento_id": equipment_id,
                "leituras_no_buffer": self.buffer_size(equipment_id),
                "leituras_necessarias": WINDOW,
            }

        feats_scaled = self.feature_scaler.transform(feats)
        result = {"status": "ok", "equipamento_id": equipment_id}

        if backend in ("classico", "ambos"):
            result["classico"] = self._predict_classico(feats_scaled)
        if backend in ("quantico", "ambos"):
            feats_pca = self.pca.transform(feats_scaled)
            feats_angle = self.angle_scaler.transform(feats_pca)
            result["quantico"] = self._predict_quantico(feats_angle)

        if backend not in ("classico", "quantico", "ambos"):
            raise ValueError(f"backend invalido: {backend}")

        return result

    def _predict_classico(self, X):
        import time

        t0 = time.perf_counter()
        anom_pred = int(self.svm_anomalia.predict(X)[0])
        anom_proba = self.svm_anomalia.predict_proba(X)[0]
        anom_conf = float(anom_proba[anom_pred])

        manut_pred = int(self.rf_manutencao.predict(X)[0])
        manut_proba = self.rf_manutencao.predict_proba(X)[0]
        manut_conf = float(manut_proba[manut_pred])
        manut_label = self.le_manutencao.inverse_transform([manut_pred])[0]
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        return {
            "anomalia": {
                "classe": anom_pred,
                "rotulo": "anomalia" if anom_pred == 1 else "normal",
                "confianca": round(anom_conf, 4),
                "modelo": "classico_svm_rbf",
            },
            "manutencao": {
                "classe": manut_label,
                "confianca": round(manut_conf, 4),
                "modelo": "classico_random_forest",
            },
            "risco_falha": self._risco(manut_label, manut_conf),
            "latencia_ms": round(elapsed_ms, 3),
        }

    def _predict_quantico(self, X):
        import time

        t0 = time.perf_counter()
        anom_pred = int(np.atleast_1d(self.qsvc_anomalia.predict(X)).ravel()[0])
        try:
            dec = float(np.atleast_1d(self.qsvc_anomalia.decision_function(X)).ravel()[0])
            anom_conf = round(_sigmoid(dec if anom_pred == 1 else -dec), 4)
            anom_conf_nota = "score nao calibrado (sigmoide da distancia a margem)"
        except Exception:
            anom_conf, anom_conf_nota = None, "confianca indisponivel para este modelo"

        manut_pred = int(np.atleast_1d(self.vqc_manutencao.predict(X)).ravel()[0])
        manut_label = self.le_manutencao.inverse_transform([manut_pred])[0]
        elapsed_ms = (time.perf_counter() - t0) * 1000.0

        return {
            "anomalia": {
                "classe": anom_pred,
                "rotulo": "anomalia" if anom_pred == 1 else "normal",
                "confianca": anom_conf,
                "confianca_nota": anom_conf_nota,
                "modelo": "quantico_qsvc",
            },
            "manutencao": {
                "classe": manut_label,
                "confianca": None,
                "confianca_nota": "VQC nao produz score continuo calibrado nesta configuracao (achado documentado no Sprint 2)",
                "modelo": "quantico_vqc",
            },
            "risco_falha": self._risco(manut_label, 0.7),
            "latencia_ms": round(elapsed_ms, 3),
        }

    @staticmethod
    def _risco(manut_label: str, confianca: float) -> float:
        base = RISCO_BASE.get(manut_label, 0.5)
        confianca = confianca if confianca is not None else 0.7
        return round(min(0.99, base * (0.6 + 0.4 * confianca)), 4)
