from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class LeituraSensores(BaseModel):
    timestamp: Optional[str] = None
    tensao_v: float = Field(..., description="Tensao do motor (V), esperada proxima de 220V")
    corrente_a: float = Field(..., description="Corrente eletrica (A)")
    temperatura_c: float = Field(..., description="Temperatura operacional (C)")
    rotacao_rpm: float = Field(..., description="Rotacao do eixo (RPM)")
    vibracao_mm_s: float = Field(..., description="Vibracao mecanica (mm/s)")
    pressao_bar: float = Field(..., description="Pressao do sistema (bar)")
    eficiencia_pct: float = Field(..., description="Eficiencia energetica (%)")
    thd_tensao_pct: float = Field(..., description="Distorcao harmonica de tensao (%)")
    thd_corrente_pct: float = Field(..., description="Distorcao harmonica de corrente (%)")
    corrente_partida_a: float = Field(..., description="Corrente de partida/inrush (A)")

    class Config:
        json_schema_extra = {
            "example": {
                "timestamp": "2026-08-10T14:32:00",
                "tensao_v": 219.8, "corrente_a": 9.4, "temperatura_c": 55.2,
                "rotacao_rpm": 1748.0, "vibracao_mm_s": 1.31, "pressao_bar": 4.02,
                "eficiencia_pct": 91.8, "thd_tensao_pct": 2.6, "thd_corrente_pct": 3.4,
                "corrente_partida_a": 45.7,
            }
        }


ModeloBackend = Literal["classico", "quantico", "ambos"]


class PredictRequest(BaseModel):
    equipamento_id: str = Field(default="motor_01", description="Identificador do ativo monitorado")
    leituras: List[LeituraSensores] = Field(
        ..., min_length=1,
        description="Leituras mais recentes do equipamento (ordem cronologica). "
                    "As ultimas 6 sao usadas para montar a janela de features.",
    )
    modelo: ModeloBackend = Field(default="classico", description="classico | quantico | ambos")


class IngestRequest(BaseModel):
    equipamento_id: str = "motor_01"
    leitura: LeituraSensores
