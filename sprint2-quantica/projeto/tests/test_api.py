"""Testes da API e do pipeline hibrido (Sprint 4).
Rodar a partir da pasta projeto/:  python -m pytest -q tests
"""
import sys
from pathlib import Path

import pandas as pd
from fastapi.testclient import TestClient

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from api.main import app  # noqa: E402

client = TestClient(app)
SENSORES = ["tensao_v", "corrente_a", "temperatura_c", "rotacao_rpm", "vibracao_mm_s",
            "pressao_bar", "eficiencia_pct", "thd_tensao_pct", "thd_corrente_pct", "corrente_partida_a"]
df = pd.read_csv(RAIZ / "data" / "dataset_motor_forzy_sprint2.csv")


def janela(inicio):
    return df.iloc[inicio:inicio + 6][SENSORES].to_dict(orient="records")


def test_health():
    r = client.get("/health")
    assert r.status_code == 200


def test_predict_classico_normal():
    # pega 6 leituras seguidas que sao normais no dataset
    i = int(df.index[(df["anomalia"].rolling(6).max() == 0)][0]) - 5
    r = client.post("/predict", json={"equipamento_id": "t1", "modelo": "classico", "leituras": janela(i)})
    assert r.status_code == 200
    corpo = r.json()
    assert corpo["classico"]["anomalia"]["rotulo"] == "normal"
    assert 0 <= corpo["classico"]["risco_falha"] <= 1


def test_predict_classico_anomalia():
    i = int(df.index[(df["anomalia"].rolling(6).min() == 1)][0]) - 5
    r = client.post("/predict", json={"equipamento_id": "t2", "modelo": "classico", "leituras": janela(i)})
    assert r.status_code == 200
    assert r.json()["classico"]["anomalia"]["classe"] == 1


def test_predict_ambos_retorna_os_dois_ramos():
    r = client.post("/predict", json={"equipamento_id": "t3", "modelo": "ambos", "leituras": janela(0)})
    assert r.status_code == 200
    corpo = r.json()
    assert "classico" in corpo and "quantico" in corpo
    assert corpo["quantico"]["latencia_ms"] > corpo["classico"]["latencia_ms"]


def test_leitura_invalida_da_422():
    r = client.post("/predict", json={"leituras": [{"tensao_v": 220}]})
    assert r.status_code == 422


def test_poucas_leituras_nao_quebra():
    r = client.post("/predict", json={"equipamento_id": "t4", "leituras": janela(0)[:2]})
    assert r.status_code in (200, 400, 422)
