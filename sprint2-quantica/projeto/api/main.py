"""
Sprint 3 - FORZY - API de predicao (FastAPI)

Expoe o HybridInferencePipeline (services/inference_pipeline.py) via REST.
Endpoint principal: POST /predict, que recebe um conjunto de leituras de
sensores (tensao, corrente, RPM, temperatura, etc.) e retorna o diagnostico:
classificacao normal/anomalia e risco de manutencao, com nivel de confianca
e indicacao de qual modelo (classico ou quantico) produziu o resultado.

Executar com:
  py -m uvicorn api.main:app --reload --port 8000   (a partir da pasta do projeto)
Documentacao interativa (Swagger): http://localhost:8000/docs
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from api.schemas import IngestRequest, PredictRequest
from services.feature_engineering import WINDOW
from services.inference_pipeline import HybridInferencePipeline

app = FastAPI(
    title="FORZY Digital Twin - API de Predicao Hibrida (Classico + QML)",
    description=(
        "Recebe leituras de sensores do motor 220V e retorna deteccao de "
        "anomalias e risco de manutencao, usando um pipeline hibrido "
        "classico/quantico (Qiskit AerSimulator). Modo classico e o padrao "
        "de producao recomendado (ver Sprint 2); modo quantico e mantido "
        "para comparacao/estudo."
    ),
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = HybridInferencePipeline()


@app.get("/")
def root():
    return {"servico": "FORZY Digital Twin API", "docs": "/docs", "health": "/health"}


@app.get("/health")
def health():
    return {"status": "ok", "janela_features": WINDOW, "sensores_esperados": 10}


@app.get("/model-info")
def model_info():
    return {
        "config": pipeline.metrics.get("config"),
        "metricas_treinamento": {
            "anomalias": pipeline.metrics.get("anomalias"),
            "manutencao": pipeline.metrics.get("manutencao"),
        },
        "observacao": (
            "Metricas medidas no retreinamento local do Sprint 3 sobre dataset "
            "sintetico alinhado a especificacao do Sprint 2. O modo classico e "
            "recomendado para producao (maior acuracia e latencia 2-3 ordens de "
            "magnitude menor); o modo quantico roda em simulador e serve para "
            "comparacao / estudo de viabilidade (ver docs/roadmap_governanca.md)."
        ),
    }


@app.post("/ingest")
def ingest(req: IngestRequest):
    status = pipeline.ingest(req.equipamento_id, req.leitura.model_dump(exclude={"timestamp"}))
    return {"equipamento_id": req.equipamento_id, **status}


@app.get("/predict/{equipamento_id}")
def predict_latest(equipamento_id: str, modelo: str = "classico"):
    try:
        return pipeline.predict(equipamento_id, backend=modelo)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/predict")
def predict(req: PredictRequest):
    """Recebe um conjunto de leituras (ordem cronologica) e retorna o
    diagnostico. Usa as ultimas WINDOW=6 leituras para montar as features;
    se menos de 6 forem enviadas, informa quantas ainda faltam."""
    for leitura in req.leituras:
        pipeline.ingest(req.equipamento_id, leitura.model_dump(exclude={"timestamp"}))
    try:
        resultado = pipeline.predict(req.equipamento_id, backend=req.modelo)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    resultado["leituras_recebidas"] = len(req.leituras)
    return resultado


@app.delete("/buffer/{equipamento_id}")
def reset_buffer(equipamento_id: str):
    pipeline.reset(equipamento_id)
    return {"equipamento_id": equipamento_id, "status": "buffer limpo"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
