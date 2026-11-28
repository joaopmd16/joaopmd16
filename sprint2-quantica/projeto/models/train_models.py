"""
Sprint 3 - FORZY - Treinamento do pipeline hibrido (classico + QML)

Reaproveita a arquitetura validada no Sprint 2 (ver PDF do Sprint 2):
ClassicalFeatureExtractor (janela deslizante W=6, 60 features estatisticas)
-> PCA(4) -> QuantumClassifier (QSVC/VQC), comparado a um baseline classico
treinado diretamente sobre as 60 features. O Sprint 2 concluiu que os
modelos classicos permanecem superiores em acuracia e MUITO mais rapidos
(0,03-0,35 ms/amostra vs 800-1225 ms/amostra do QSVC em simulador) -- esta
conclusao molda o pipeline de inferencia do Sprint 3, que usa o classico
como modo padrao de producao e o quantico como modo de comparacao/estudo.

Executar com:
  py -m pip install -r ../requirements.txt
  py train_models.py
"""
import json
import sys
import time
from pathlib import Path

import dill
import joblib
import numpy as np
import pandas as pd
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, MinMaxScaler, StandardScaler
from sklearn.svm import SVC

from qiskit.circuit.library import RealAmplitudes, ZZFeatureMap
from qiskit.primitives import StatevectorSampler
from qiskit_algorithms.optimizers import COBYLA
from qiskit_algorithms.state_fidelities import ComputeUncompute
from qiskit_machine_learning.algorithms import QSVC, VQC
from qiskit_machine_learning.kernels import FidelityQuantumKernel

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR.parent))
from services.feature_engineering import SENSORS, WINDOW, feature_names, window_features  # noqa: E402

RANDOM_STATE = 42
N_QUBITS = 4
MAX_QML_TRAIN = 150
MAX_QML_TEST = 100

DATA_PATH = BASE_DIR.parent / "data" / "dataset_motor_forzy_sprint2.csv"
ARTIFACTS_DIR = BASE_DIR / "artifacts"
ARTIFACTS_DIR.mkdir(exist_ok=True)


def build_windowed_dataset(df):
    """Janela deslizante W=6, passo=1. Rotulo = estado da ultima amostra da janela."""
    values = df[SENSORS].values
    anomalia = df["anomalia"].values
    urgencia = df["urgencia_manutencao"].values

    n = len(df)
    rows = []
    y_anom = []
    y_manut = []
    for end in range(WINDOW, n + 1):
        window = values[end - WINDOW:end]
        rows.append(window_features(window))
        y_anom.append(anomalia[end - 1])
        y_manut.append(urgencia[end - 1])

    X = pd.DataFrame(rows, columns=feature_names())
    return X, np.array(y_anom), np.array(y_manut)


def evaluate(y_true, y_pred, average="binary"):
    return {
        "acuracia": accuracy_score(y_true, y_pred),
        "precisao": precision_score(y_true, y_pred, average=average, zero_division=0),
        "recall": recall_score(y_true, y_pred, average=average, zero_division=0),
        "f1": f1_score(y_true, y_pred, average=average, zero_division=0),
    }


def measure_latency_ms(model, X_sample, n_repeats=20):
    n = min(n_repeats, len(X_sample))
    X_sample = X_sample[:n]
    start = time.perf_counter()
    model.predict(X_sample)
    elapsed = time.perf_counter() - start
    return (elapsed / n) * 1000.0


def subsample(X, y, max_n):
    if len(X) <= max_n:
        return X, y
    X_sub, _, y_sub, _ = train_test_split(X, y, train_size=max_n, stratify=y, random_state=RANDOM_STATE)
    return X_sub, y_sub


def main():
    print(f"Carregando dataset de {DATA_PATH}")
    df = pd.read_csv(DATA_PATH)

    print(f"Construindo janelas deslizantes (W={WINDOW})...")
    X_feat, y_anomalia, y_manut_raw = build_windowed_dataset(df)
    print(f"  {len(X_feat)} janelas, {X_feat.shape[1]} features por janela")

    le_manutencao = LabelEncoder()
    y_manutencao = le_manutencao.fit_transform(y_manut_raw)

    feat_scaler = StandardScaler().fit(X_feat.values)
    X_scaled = feat_scaler.transform(X_feat.values)

    pca = PCA(n_components=N_QUBITS, random_state=RANDOM_STATE).fit(X_scaled)
    X_pca = pca.transform(X_scaled)
    angle_scaler = MinMaxScaler(feature_range=(-np.pi, np.pi)).fit(X_pca)
    X_angle = angle_scaler.transform(X_pca)

    joblib.dump(feat_scaler, ARTIFACTS_DIR / "feature_scaler.joblib")
    joblib.dump(pca, ARTIFACTS_DIR / "pca.joblib")
    joblib.dump(angle_scaler, ARTIFACTS_DIR / "angle_scaler.joblib")
    joblib.dump(le_manutencao, ARTIFACTS_DIR / "label_encoder_manutencao.joblib")
    joblib.dump(list(X_feat.columns), ARTIFACTS_DIR / "feature_names.joblib")

    metrics = {}

    # ---------------------------------------------------------------
    # Cenario 1: deteccao de anomalias (binario)
    # classico: 60 features estatisticas padronizadas (sem PCA)
    # quantico: PCA(4) + angle encoding [-pi, pi] (ZZFeatureMap)
    # ---------------------------------------------------------------
    print("\n=== Cenario: anomalias ===")
    idx = np.arange(len(X_scaled))
    idx_tr, idx_te = train_test_split(
        idx, test_size=0.2, stratify=y_anomalia, random_state=RANDOM_STATE
    )

    print("Treinando SVM RBF (classico, 60 features)...")
    t0 = time.perf_counter()
    svm = SVC(kernel="rbf", probability=True, class_weight="balanced", random_state=RANDOM_STATE)
    svm.fit(X_scaled[idx_tr], y_anomalia[idx_tr])
    t_svm = time.perf_counter() - t0
    m_svm = evaluate(y_anomalia[idx_te], svm.predict(X_scaled[idx_te]))
    m_svm["tempo_treinamento_s"] = t_svm
    m_svm["latencia_inferencia_ms"] = measure_latency_ms(svm, X_scaled[idx_te])
    m_svm["n_features"] = X_scaled.shape[1]
    joblib.dump(svm, ARTIFACTS_DIR / "svm_anomalia.joblib")
    print(f"  SVM RBF: acc={m_svm['acuracia']:.4f} f1={m_svm['f1']:.4f} treino={t_svm:.2f}s")

    print("Treinando QSVC (quantico, PCA(4) + ZZFeatureMap, AerSimulator/StatevectorSampler)...")
    Xtr_q, ytr_q = subsample(X_angle[idx_tr], y_anomalia[idx_tr], MAX_QML_TRAIN)
    Xte_q, yte_q = subsample(X_angle[idx_te], y_anomalia[idx_te], MAX_QML_TEST)
    feature_map_qsvc = ZZFeatureMap(feature_dimension=N_QUBITS, reps=2)
    qkernel = FidelityQuantumKernel(
        feature_map=feature_map_qsvc, fidelity=ComputeUncompute(sampler=StatevectorSampler())
    )
    # Sprint 4: class_weight="balanced" -- na Sprint 3 o QSVC previa tudo como "normal"
    # (classe positiva so ~20% das amostras), por isso acc 0,80 e F1 = 0.
    qsvc = QSVC(quantum_kernel=qkernel, class_weight="balanced")
    t0 = time.perf_counter()
    qsvc.fit(Xtr_q, ytr_q)
    t_qsvc = time.perf_counter() - t0
    m_qsvc = evaluate(yte_q, qsvc.predict(Xte_q))
    m_qsvc["tempo_treinamento_s"] = t_qsvc
    m_qsvc["latencia_inferencia_ms"] = measure_latency_ms(qsvc, Xte_q, n_repeats=10)
    m_qsvc["n_qubits"] = N_QUBITS
    m_qsvc["n_amostras_treino"] = len(Xtr_q)
    m_qsvc["n_amostras_teste"] = len(Xte_q)
    joblib.dump(qsvc, ARTIFACTS_DIR / "qsvc_anomalia.joblib")
    print(f"  QSVC: acc={m_qsvc['acuracia']:.4f} f1={m_qsvc['f1']:.4f} treino={t_qsvc:.2f}s")

    metrics["anomalias"] = {"classico_svm_rbf": m_svm, "quantico_qsvc": m_qsvc}

    # ---------------------------------------------------------------
    # Cenario 2: predicao de manutencao (multiclasse: normal/alerta/critico)
    # ---------------------------------------------------------------
    print("\n=== Cenario: manutencao ===")
    idx2_tr, idx2_te = train_test_split(
        idx, test_size=0.2, stratify=y_manutencao, random_state=RANDOM_STATE
    )

    print("Treinando Random Forest (classico, 60 features)...")
    t0 = time.perf_counter()
    rf = RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=RANDOM_STATE)
    rf.fit(X_scaled[idx2_tr], y_manutencao[idx2_tr])
    t_rf = time.perf_counter() - t0
    m_rf = evaluate(y_manutencao[idx2_te], rf.predict(X_scaled[idx2_te]), average="macro")
    m_rf["tempo_treinamento_s"] = t_rf
    m_rf["latencia_inferencia_ms"] = measure_latency_ms(rf, X_scaled[idx2_te])
    m_rf["n_features"] = X_scaled.shape[1]
    joblib.dump(rf, ARTIFACTS_DIR / "rf_manutencao.joblib")
    print(f"  Random Forest: acc={m_rf['acuracia']:.4f} f1={m_rf['f1']:.4f} treino={t_rf:.2f}s")

    print("Treinando VQC (quantico, PCA(4) + ZZFeatureMap + RealAmplitudes, COBYLA)...")
    Xtr2_q, ytr2_q = subsample(X_angle[idx2_tr], y_manutencao[idx2_tr], MAX_QML_TRAIN)
    Xte2_q, yte2_q = subsample(X_angle[idx2_te], y_manutencao[idx2_te], MAX_QML_TEST)
    feature_map_vqc = ZZFeatureMap(feature_dimension=N_QUBITS, reps=1)
    # Sprint 4: ansatz com 2 repeticoes (mais parametros treinaveis) e mais iteracoes do COBYLA
    ansatz_vqc = RealAmplitudes(num_qubits=N_QUBITS, reps=2)
    vqc = VQC(
        sampler=StatevectorSampler(),
        feature_map=feature_map_vqc,
        ansatz=ansatz_vqc,
        optimizer=COBYLA(maxiter=250),
    )
    t0 = time.perf_counter()
    vqc.fit(Xtr2_q, ytr2_q)
    t_vqc = time.perf_counter() - t0
    m_vqc = evaluate(yte2_q, vqc.predict(Xte2_q), average="macro")
    m_vqc["tempo_treinamento_s"] = t_vqc
    m_vqc["latencia_inferencia_ms"] = measure_latency_ms(vqc, Xte2_q, n_repeats=10)
    m_vqc["n_qubits"] = N_QUBITS
    m_vqc["n_amostras_treino"] = len(Xtr2_q)
    m_vqc["n_amostras_teste"] = len(Xte2_q)
    # VQC carrega uma funcao local (interpret) nao serializavel por joblib/pickle padrao; usamos dill.
    with open(ARTIFACTS_DIR / "vqc_manutencao.dill", "wb") as f:
        dill.dump(vqc, f)
    print(f"  VQC: acc={m_vqc['acuracia']:.4f} f1={m_vqc['f1']:.4f} treino={t_vqc:.2f}s")

    metrics["manutencao"] = {"classico_random_forest": m_rf, "quantico_vqc": m_vqc}
    metrics["config"] = {
        "n_qubits": N_QUBITS,
        "window": WINDOW,
        "n_features_classicas": X_scaled.shape[1],
        "max_qml_train": MAX_QML_TRAIN,
        "max_qml_test": MAX_QML_TEST,
        "sensores": SENSORS,
        "classes_manutencao": list(le_manutencao.classes_),
        "random_state": RANDOM_STATE,
        "total_janelas_dataset": len(X_feat),
        "total_registros_brutos": len(df),
    }

    with open(ARTIFACTS_DIR / "metrics.json", "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)

    print(f"\nArtefatos salvos em {ARTIFACTS_DIR}")
    print("Treinamento concluido.")


if __name__ == "__main__":
    main()
