# Arquitetura de Integração End-to-End — Sprint 3 FORZY

## Visão geral do fluxo

```mermaid
flowchart LR
    subgraph Campo["Chão de fábrica"]
        S["Sensores do motor 220V\n(OPC-UA / IoT)\n10 sinais: tensão, corrente,\ntemperatura, RPM, vibração,\npressão, eficiência, THD (V/A),\ncorrente de partida"]
    end

    subgraph Ingestao["Ingestão"]
        ING["POST /ingest\nbuffer deslizante por equipamento\n(últimas 6 leituras)"]
    end

    subgraph Prep["Pré-processamento"]
        WIN["Janela deslizante W=6\n60 features estatísticas/espectrais\n(média, desvio, RMS, curtose,\nentropia espectral, amplitude FFT)"]
        SC["StandardScaler"]
        PCA["PCA → 4 componentes\n(alinhado a 4 qubits)"]
        ANG["MinMaxScaler → [-π, π]\n(angle encoding)"]
    end

    subgraph Inferencia["Inferência híbrida"]
        CL["Modelo clássico\nSVM RBF (anomalia)\nRandom Forest (manutenção)\n— padrão de produção —"]
        QT["Modelo quântico\nQSVC / VQC\nZZFeatureMap + RealAmplitudes\nQiskit AerSimulator\n— modo comparação/estudo —"]
    end

    subgraph Persist["Persistência"]
        RES["Resultado do diagnóstico\n(anomalia, risco, confiança,\nmodelo usado, latência)"]
    end

    subgraph Viz["Visualização"]
        API["API REST (FastAPI)\nPOST /predict · GET /predict/{id}\nGET /model-info · GET /health"]
        DASH["Dashboard Digital Twin\n(Streamlit)\nindicadores · alertas · histórico"]
    end

    S --> ING --> WIN --> SC
    SC -->|60 features| CL
    SC --> PCA --> ANG -->|4 features| QT
    CL --> RES
    QT --> RES
    RES --> API --> DASH
```

## Onde o componente quântico entra

O pipeline é **híbrido por desenho**, não por acidente: a etapa clássica de
extração de features (janela deslizante + estatísticas/FFT) roda sempre,
para ambos os modos. A partir daí, o sinal segue por um de dois ramos:

- **Ramo clássico** (`SVM RBF` para anomalia, `Random Forest` para
  manutenção): consome as 60 features padronizadas diretamente. É o modo
  padrão de produção da API (`modelo=classico`).
- **Ramo quântico** (`QSVC` para anomalia, `VQC` para manutenção): reduz as
  60 features a 4 componentes principais (PCA), normaliza para o intervalo
  `[-π, π]` (angle encoding) e roda um circuito parametrizado
  (`ZZFeatureMap` + `RealAmplitudes`) no simulador `AerSimulator` /
  `StatevectorSampler` do Qiskit. É opt-in (`modelo=quantico`) ou executado
  lado a lado (`modelo=ambos`) para fins de comparação.

Os dois ramos coexistem no mesmo serviço (`services/inference_pipeline.py`,
classe `HybridInferencePipeline`) e retornam a mesma estrutura de resposta
(rótulo, confiança, risco de falha, modelo usado, latência), o que permite à
API e ao dashboard tratá-los de forma intercambiável.

## Componentes e responsabilidades

| Componente | Local | Responsabilidade |
|---|---|---|
| Ingestão | `api/main.py` (`POST /ingest`, `POST /predict`) | Recebe leituras de sensores (simulando OPC-UA/IoT) e mantém um buffer deslizante por `equipamento_id` |
| Pré-processamento | `services/feature_engineering.py` | Janela deslizante W=6 → 60 features estatísticas/espectrais; compartilhado entre treino e inferência para garantir paridade |
| Inferência híbrida | `services/inference_pipeline.py` | Carrega os artefatos treinados e roda o modelo clássico e/ou quântico sob demanda |
| Modelos | `models/train_models.py` → `models/artifacts/*.joblib` | Treina e serializa os 4 modelos (SVM, RF, QSVC, VQC) + metadados (`metrics.json`) |
| API de predição | `api/main.py` | Contrato REST documentado (Swagger em `/docs`) |
| Persistência dos resultados | Em memória (buffer por equipamento no processo da API) | Suficiente para o escopo do Sprint 3; roadmap de produção descrito em `roadmap_governanca.md` |
| Dashboard / Digital Twin | `dashboard/streamlit_app.py` | Consome a API, simula o streaming de leituras a partir do dataset e exibe indicadores, alertas e histórico |

## Por que uma janela de 6 leituras, e não uma leitura isolada

O pipeline validado no Sprint 2 extrai features estatísticas/espectrais
(incluindo componentes de frequência via FFT e entropia espectral) sobre uma
janela temporal de sinais, não sobre uma amostra isolada — isso é necessário
para capturar padrões como vibração crescente ou distorção harmônica, que só
aparecem ao longo do tempo. O Sprint 3 preserva essa decisão de arquitetura:
o buffer da API acumula as últimas 6 leituras por equipamento antes de gerar
um diagnóstico; leituras insuficientes retornam explicitamente
`status: aguardando_historico` em vez de uma previsão não confiável.

## Nota sobre a origem dos dados e modelos

O Sprint 1 documentou a arquitetura QSVC/VQC (3 qubits) sobre um dataset de
5 sensores / 1.440 registros, mas não deixou binários de modelo serializados
— apenas métricas em CSV. O Sprint 2 evoluiu essa base para 10 sensores,
~5.200 registros e uma arquitetura híbrida `ClassicalFeatureExtractor →
PCA(4) → QuantumClassifier`, documentada em relatório PDF (também sem
notebook/binários anexados). Para a integração do Sprint 3, o dataset e o
pipeline de features foram **reconstruídos fielmente a partir dessa
especificação** (mesmas 10 variáveis, mesma janela de 6 minutos, mesmas 60
features, mesmo PCA para 4 qubits) e os 4 modelos foram retreinados sobre
essa base — não houve redesenho de arquitetura, apenas geração dos artefatos
de inferência necessários para a integração, como orienta o enunciado do
Sprint 3.
