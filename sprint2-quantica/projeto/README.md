# FORZY Digital Twin — Integração QML (Sprints 3 e 4)

Grupo Gertrudes · Computação Quântica e IA · Turma 2TIAP(F-Y)-2026

Este sprint integra os modelos de QML validados nos Sprints 1 e 2 (detecção
de anomalias e predição de manutenção) a um Digital Twin funcional: pipeline
de inferência híbrida (clássico + quântico), API REST e dashboard de
monitoramento. Veja `docs/arquitetura_end_to_end.md` para o diagrama
completo e `docs/roadmap_governanca.md` para as limitações e o roadmap de
evolução para hardware quântico real.

## Integrantes

| Nome | RM |
|---|---|
| Arthur Baptista dos Santos | 565346 |
| João Pedro de Moura Dutra Franco | 561738 |
| Nelson Félix Neto | 565603 |

## O que mudou na Sprint 4

- `models/train_models.py`: QSVC com `class_weight="balanced"` (na Sprint 3 ele previa tudo como normal, F1 = 0; agora F1 = 0,34). VQC testado com `reps=2` e 250 iterações (não melhorou, ver documentação).
- `models/artifacts/metrics_sprint3.json` (antes) e `metrics.json` (depois), pra comparar.
- `tests/test_api.py`: 6 testes automáticos da API (`python -m pytest -q tests`).
- Documentação final em PDF na pasta acima (`../Sprint4_Quantica_Documentacao_Final.pdf`).

## Estrutura

```
data/                   dataset sintético (10 sensores, ~5.200 registros) e gerador
models/train_models.py  treina SVM RBF, Random Forest, QSVC e VQC; salva em models/artifacts/
services/                engenharia de features + HybridInferencePipeline
api/                     API de predição (FastAPI)
dashboard/               Digital Twin visual (Streamlit)
docs/                    arquitetura end-to-end + roadmap/governança
RELATORIO/               Relatório Final da Sprint 3 (PDF) + figuras
tests/                   testes automáticos da API (Sprint 4)
```

## Como rodar

```bash
py -m pip install -r requirements.txt

# 1. (opcional) regenerar o dataset sintético
py data/gerar_dataset.py

# 2. treinar os 4 modelos (classico x2 + quantico x2) e salvar artefatos
py models/train_models.py

# 3. subir a API (a partir desta pasta)
py -m uvicorn api.main:app --reload --port 8000
# Documentação interativa: http://localhost:8000/docs

# 4. subir o dashboard (em outro terminal, com a API rodando)
py -m streamlit run dashboard/streamlit_app.py
```

## Exemplo de uso da API

`POST /predict` recebe um conjunto de leituras de sensores (a API usa as
últimas 6, que é a janela usada pelo pipeline de features validado no
Sprint 2) e retorna o diagnóstico.

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "equipamento_id": "motor_01",
    "modelo": "classico",
    "leituras": [
      {"tensao_v":219.8,"corrente_a":9.4,"temperatura_c":55.2,"rotacao_rpm":1748,"vibracao_mm_s":1.31,"pressao_bar":4.02,"eficiencia_pct":91.8,"thd_tensao_pct":2.6,"thd_corrente_pct":3.4,"corrente_partida_a":45.7},
      {"tensao_v":220.1,"corrente_a":9.5,"temperatura_c":55.4,"rotacao_rpm":1751,"vibracao_mm_s":1.28,"pressao_bar":4.01,"eficiencia_pct":91.9,"thd_tensao_pct":2.5,"thd_corrente_pct":3.5,"corrente_partida_a":45.9},
      {"tensao_v":219.5,"corrente_a":9.6,"temperatura_c":55.6,"rotacao_rpm":1745,"vibracao_mm_s":1.35,"pressao_bar":4.03,"eficiencia_pct":91.7,"thd_tensao_pct":2.6,"thd_corrente_pct":3.4,"corrente_partida_a":46.0},
      {"tensao_v":220.3,"corrente_a":9.4,"temperatura_c":55.3,"rotacao_rpm":1752,"vibracao_mm_s":1.29,"pressao_bar":4.02,"eficiencia_pct":92.0,"thd_tensao_pct":2.5,"thd_corrente_pct":3.3,"corrente_partida_a":45.8},
      {"tensao_v":219.9,"corrente_a":9.5,"temperatura_c":55.5,"rotacao_rpm":1749,"vibracao_mm_s":1.30,"pressao_bar":4.02,"eficiencia_pct":91.8,"thd_tensao_pct":2.6,"thd_corrente_pct":3.4,"corrente_partida_a":45.9},
      {"tensao_v":220.0,"corrente_a":9.5,"temperatura_c":55.4,"rotacao_rpm":1750,"vibracao_mm_s":1.30,"pressao_bar":4.02,"eficiencia_pct":91.9,"thd_tensao_pct":2.5,"thd_corrente_pct":3.4,"corrente_partida_a":45.8}
    ]
  }'
```

Resposta esperada (exemplo, leitura estável → normal):

```json
{
  "status": "ok",
  "equipamento_id": "motor_01",
  "classico": {
    "anomalia": {"classe": 0, "rotulo": "normal", "confianca": 0.97, "modelo": "classico_svm_rbf"},
    "manutencao": {"classe": "normal", "confianca": 0.94, "modelo": "classico_random_forest"},
    "risco_falha": 0.096,
    "latencia_ms": 0.8
  },
  "leituras_recebidas": 6
}
```

Use `"modelo": "quantico"` para o ramo QSVC/VQC (mais lento, ver
`docs/roadmap_governanca.md`) ou `"modelo": "ambos"` para comparar os dois
lado a lado na mesma resposta.

## Reaproveitamento dos Sprints 1 e 2

Ver a seção "Nota sobre a origem dos dados e modelos" em
`docs/arquitetura_end_to_end.md`: o Sprint 1 não deixou binários de modelo
serializados e o Sprint 2 só estava disponível como relatório PDF (sem
notebook/dataset anexados nesta pasta). O dataset e os modelos deste sprint
foram reconstruídos fielmente a partir dessas especificações para permitir a
integração — nenhuma arquitetura foi redesenhada.
