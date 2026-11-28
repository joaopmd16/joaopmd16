::capa Documentação Final – Challenge FORZY | Computação Quântica e IA · Sprint 4 · Turma 2TIAP(F-Y)-2026;QML integrado ao Digital Twin FORZY | Arthur Baptista dos Santos – RM 565346;João Pedro de Moura Dutra Franco – RM 561738;Nelson Félix Neto – RM 565603 | 2º semestre de 2026

# Sumário

1. Introdução
2. Contexto da FORZY e o problema
3. Arquitetura da solução integrada
4. Narrativa do projeto: do POC à integração
5. Evolução da Sprint 3 até a apresentação final
6. Diferenciais e resultados
7. Pendências, justificativas e melhorias futuras
8. Conclusão
9. Referências

# 1. Introdução

Este documento fecha a trilha do Challenge FORZY na disciplina de Computação Quântica e IA. Desde a Sprint 1, a nossa pergunta foi: **modelos de Quantum Machine Learning (QML) ajudam a detectar anomalias e a prever manutenção de um motor da FORZY?** Para responder, sempre comparamos com modelos clássicos.

Aqui juntamos tudo que foi feito: o POC (Sprint 1), a validação (Sprint 2) e a integração num produto funcional (Sprint 3). Também mostramos os ajustes feitos depois da Sprint 3, os resultados com os números reais e o que ficou pendente.

Nesta sprint não criamos nenhuma funcionalidade nova. O que fizemos foi consolidar o projeto: corrigimos um problema que tinha ficado aberto no QSVC, criamos testes automáticos para a API e retreinamos os modelos para conferir as métricas.

# 2. Contexto da FORZY e o problema

A FORZY trabalha com monitoramento de ativos industriais e quer um **Digital Twin** de um motor elétrico 220 V, ou seja, uma cópia digital que acompanha o motor em tempo real e avisa quando algo sai do normal. O desafio tem dois problemas:

| Problema | Tipo | Saída |
|---|---|---|
| Detecção de anomalias | Classificação binária | normal / anomalia |
| Predição de manutenção | Classificação em 3 classes | normal / alerta / crítico |

**Dados.** Usamos um dataset sintético com **10 sensores** (tensão, corrente, temperatura, rotação, vibração, pressão, eficiência, THD de tensão, THD de corrente e corrente de partida) e **5.200 leituras** (uma por minuto). Ele inclui seis padrões de operação: normal, sobreaquecimento com sobrecarga, distorção harmônica, vibração com queda de rotação, degradação gradual e anomalia "mascarada". Cerca de 20% das leituras são anômalas. O dataset é sintético porque não tivemos acesso a dados rotulados de falha do motor real.

\pagebreak

# 3. Arquitetura da solução integrada

![Arquitetura end-to-end (sensor → features → modelo clássico ou quântico → API → dashboard)](evidencias/arquitetura_end_to_end.png)

O fluxo é sempre o mesmo:

1. **Ingestão** (`POST /ingest` ou `POST /predict`): a API guarda as últimas 6 leituras de cada equipamento.
2. **Features clássicas** (`services/feature_engineering.py`): a janela de 6 leituras vira **60 features** (média, desvio, RMS, curtose, entropia espectral e amplitude da FFT de cada sensor). Essa etapa roda nos dois modos.
3. **Inferência** (`services/inference_pipeline.py`):
   - **Clássico (padrão):** SVM RBF para anomalia e Random Forest para manutenção, usando as 60 features.
   - **Quântico (opcional):** PCA para 4 componentes, normalização para [-π, π] e circuito com **4 qubits**. O QSVC usa `ZZFeatureMap` (reps=2) com kernel de fidelidade; o VQC usa `ZZFeatureMap` com `RealAmplitudes` e otimizador COBYLA. Tudo roda no simulador do Qiskit.
4. **API REST** (FastAPI): `/predict`, `/ingest`, `/predict/{id}`, `/model-info` e `/health`.
5. **Dashboard** (Streamlit): só consome a API e mostra o estado do motor, os alertas e o histórico.

O modo `ambos` roda os dois ramos lado a lado na mesma resposta. Isso foi pensado para a FORZY poder comparar os dois no dia a dia.

![Dashboard do Digital Twin comparando os dois ramos (captura da Sprint 3)](evidencias/dashboard_ambos.png)

# 4. Narrativa do projeto: do POC à integração

| Sprint | Foco | O que fizemos | Principal resultado |
|---|---|---|---|
| 1 | POC | Dataset com 5 sensores e 1.440 leituras; 3 qubits; SVM e RF contra QSVC e VQC | Anomalia: **QSVC 0,977** contra SVM 0,968 de acurácia. Manutenção: RF 0,984 contra VQC 0,965 |
| 2 | Validação | Dataset maior e mais realista (10 sensores, ruído, drift, anomalias mascaradas); pipeline híbrido com PCA para 4 qubits | O ganho do quântico **sumiu**: RF com AUC 0,990 contra QSVC com AUC de 0,62 a 0,68 |
| 3 | Integração | Pipeline híbrido, API FastAPI, dashboard Streamlit e roadmap | Produto funcionando de ponta a ponta; o clássico virou o padrão e o quântico ficou só para comparação |
| 4 | Fechamento | Correção do QSVC, testes da API, retreino e documentação | Ver seções 5 e 6 |

A história é simples. No dataset pequeno e "limpo" da Sprint 1, o quântico pareceu melhor. Quando o dado ficou mais realista, essa vantagem desapareceu. Hoje entendemos que o resultado da Sprint 1 foi um efeito do dataset pequeno, e não uma vantagem quântica de verdade.

\pagebreak

# 5. Evolução da Sprint 3 até a apresentação final

## 5.1 Registro de avanços

| Data | Item | Antes (Sprint 3) | Depois (Sprint 4) | Evidência |
|---|---|---|---|---|
| 28/11/2026 | QSVC (anomalia) | Previa **tudo como normal**: acurácia 0,80, mas F1 = 0 e recall = 0 | Adicionamos `class_weight="balanced"`. Agora o modelo acerta parte das anomalias: **F1 = 0,34** | `models/train_models.py`, `metrics.json` |
| 28/11/2026 | VQC (manutenção) | `RealAmplitudes` com reps=1 e COBYLA com 120 iterações: acurácia 0,23 | Testamos reps=2 e 250 iterações: acurácia 0,22. **Não melhorou** | `metrics.json` |
| 28/11/2026 | Testes automáticos | Só um teste manual com `curl` | **6 testes com pytest** (saúde da API, caso normal, caso de anomalia, modo `ambos`, entrada inválida e janela incompleta). **Todos passando** | `tests/test_api.py` |
| 28/11/2026 | Teste por cenário | Testamos só 2 casos (estável e sobreaquecimento) | Testamos os **6 padrões** do dataset nos dois ramos | `evidencias/teste_api_por_cenario.json` |
| 28/11/2026 | Repositório | Métricas só da última execução | Guardamos `metrics_sprint3.json` (antes) e `metrics.json` (depois), além de um README com a estrutura | `models/artifacts/` |

## 5.2 Antes x depois em números

![Acurácia e F1 no conjunto de teste, Sprint 3 x Sprint 4](evidencias/fig_s3_vs_s4.png)

| Modelo | Acurácia S3 → S4 | F1 S3 → S4 | Treino (s) S3 → S4 | Inferência (ms) S3 → S4 |
|---|---|---|---|---|
| SVM RBF (clássico) | 0,946 → 0,946 | 0,867 → 0,867 | 1,5 → 1,8 | 0,12 → 0,13 |
| QSVC (quântico) | 0,800 → 0,770 | **0,000 → 0,343** | 77,5 → 62,7 | 1.199 → 716 |
| Random Forest (clássico) | 0,913 → 0,913 | 0,900 → 0,900 | 4,2 → 3,0 | 0,80 → 0,48 |
| VQC (quântico) | 0,230 → 0,220 | 0,221 → 0,199 | 43,2 → 69,1 | 5,2 → 3,7 |

A acurácia do QSVC caiu um pouco, mas isso é esperado e é bom sinal: na Sprint 3 os 0,80 vinham de **chutar sempre a classe mais comum**, já que 80% do teste é normal. Agora o modelo tenta achar anomalias, erra algumas e acerta outras. O F1 mostra isso melhor do que a acurácia. Os tempos mudaram um pouco porque rodamos em outra máquina; os modelos clássicos são os mesmos (mesma `seed`).

\pagebreak

# 6. Diferenciais e resultados

## 6.1 Diferenciais

- **Arquitetura híbrida de verdade.** A parte clássica, que é a extração de features, ajuda o quântico. Trocar de modelo é só mudar um parâmetro na API (`classico`, `quantico` ou `ambos`).
- **Integração de ponta a ponta.** O dado sai do sensor (simulado), passa pela API e chega no dashboard. O QML não ficou parado num notebook, ele está dentro de um produto.
- **Benchmark contínuo.** Como o modo `ambos` existe, a FORZY pode continuar comparando os dois modelos no próprio produto quando tiver hardware quântico melhor.
- **Leitura honesta dos resultados.** A gente não "forçou" vantagem quântica. Registramos quando o quântico foi melhor (Sprint 1) e quando foi pior (Sprints 2 a 4), e explicamos o motivo.

## 6.2 Resultados por cenário (teste via API, modo `ambos`)

| Cenário (6 leituras seguidas) | Real | Clássico | Quântico |
|---|---|---|---|
| Normal | normal / normal | ✔ normal / ✔ normal | ✔ normal / ✘ crítico |
| Sobreaquecimento + sobrecarga | anomalia / crítico | ✔ anomalia / ✔ crítico | ✘ normal / ✔ crítico |
| Distorção harmônica | anomalia / alerta | ✔ anomalia / ✔ alerta | ✔ anomalia / ✔ alerta |
| Vibração + queda de rotação | anomalia / crítico | ✔ anomalia / ✔ crítico | ✘ normal / ✘ alerta |
| Degradação gradual | normal / alerta | ✔ normal / ✔ alerta | ✔ normal / ✔ alerta |
| Anomalia mascarada | anomalia / alerta | ✘ normal / ✔ alerta | ✘ normal / ✔ alerta |

Nessa amostra, o clássico acertou **11 de 12** respostas, errando só a anomalia mascarada, que foi feita justamente para ser difícil. O quântico acertou **7 de 12**. Cada janela é um caso só, então isso é uma evidência ilustrativa e não uma métrica. As métricas oficiais estão na seção 5.2.

## 6.3 Latência e custo de simulação

| Modelo | Latência por amostra | Tempo de treino | Amostras de treino |
|---|---|---|---|
| SVM RBF | 0,13 ms | 1,8 s | ~4.150 |
| Random Forest | 0,48 ms | 3,0 s | ~4.150 |
| QSVC (4 qubits) | **716 ms** | 62,7 s | 150 |
| VQC (4 qubits) | 3,7 ms | 69,1 s | 150 |

Medido pela API, o modo `ambos` levou **1,6 a 2,0 s** por diagnóstico, contra **16 a 21 ms** do clássico. O QSVC é o gargalo, porque calcula um circuito para cada par (amostra nova, amostra de treino). Por isso ele só aguenta uns 150 exemplos de treino em simulador. É cerca de **5.500 vezes mais lento** que o SVM e ainda assim é menos preciso.

![Latência comparativa (Sprint 3)](evidencias/latencia_comparativa.png)

## 6.4 Interpretação honesta

1. **Para este problema, o clássico é melhor em tudo:** acerta mais, é milhares de vezes mais rápido e treina com o dataset inteiro.
2. **O quântico perde em parte por limitação nossa e não só "da física":** usamos só 4 qubits (o PCA joga fora informação), só 150 amostras e um simulador sem ruído.
3. **Ainda assim, o projeto tem valor:** a arquitetura está pronta para trocar o simulador por um backend real do IBM Quantum sem mexer na API nem no dashboard.

\pagebreak

# 7. Pendências, justificativas e melhorias futuras

| Pendência | Por que não foi feito | Melhoria futura |
|---|---|---|
| Rodar em **hardware quântico real** (IBM Quantum) | Fila e tempo de execução tornam a inferência em tempo real inviável; o QSVC precisaria de milhares de circuitos | Rodar só o **treino/benchmark** em lote no IBM Quantum (plano gratuito), com mitigação de erro, e comparar com o simulador |
| VQC com desempenho baixo (acurácia 0,22) | Testamos mais camadas e mais iterações e não resolveu. Achamos que o problema é o PCA para 4 componentes, que perde informação das 3 classes | Testar 6 a 8 qubits, outro *feature map* e o otimizador SPSA; balancear as classes no treino |
| Treino quântico limitado a 150 amostras | Custo O(n²) do kernel de fidelidade no simulador | Kernels aproximados (Nyström) ou treino em lote na GPU (`qiskit-aer-gpu`) |
| Dados reais do motor FORZY | Não tivemos dados rotulados de falha do motor real | Usar os dados de vibração e temperatura da bancada (projeto IoT) para validar o ramo clássico |
| API pronta para produção | Fora do escopo acadêmico | Autenticação, Docker, logs, monitoramento de *drift* e deploy em nuvem |
| Persistência dos diagnósticos | O buffer fica só em memória | Banco de séries temporais com o histórico de diagnósticos |

**Proposta de evolução factível:** manter o clássico em produção e rodar o quântico como um **benchmark agendado**, por exemplo uma vez por mês. Esse benchmark retreinaria o QSVC com dados novos e compararia com o clássico pelo modo `ambos`. Se um dia o quântico passar o clássico, a troca é só uma configuração.

# 8. Conclusão

Ao longo das quatro sprints construímos um Digital Twin com QML integrado, desde o POC até uma API com dashboard funcionando e testada. O resultado mais importante não foi "o quântico ganhou". Foi **saber medir e explicar por que ele ainda não ganha** neste problema: pouca dimensão (4 qubits), pouca amostra (150) e um custo de simulação muito alto. A arquitetura híbrida deixa o caminho pronto para quando o hardware evoluir. Até lá, o modelo clássico atende a FORZY com acurácia de 0,95 na detecção de anomalia e F1 de 0,90 na manutenção, com resposta em milissegundos.

# 9. Referências

- Repositório do projeto (Sprints 3 e 4): pasta `projeto/` desta entrega; Sprint 1: https://github.com/joaopmd16/SP1-2026-1SEM-Quantica
- Relatórios das Sprints 1 e 3: `Relatorio_Final_Sprint1_FORZY_QML.pdf` e `projeto/RELATORIO/Relatorio_Final_Sprint3_FORZY_QML.pdf`.
- Havlíček, V. et al. Supervised learning with quantum-enhanced feature spaces. *Nature*, 567, 209–212, 2019.
- Schuld, M.; Petruccione, F. *Machine Learning with Quantum Computers*. 2. ed. Springer, 2021.
- Qiskit Machine Learning – documentação (QSVC, VQC, FidelityQuantumKernel). https://qiskit-community.github.io/qiskit-machine-learning/
- Pedregosa, F. et al. Scikit-learn: Machine Learning in Python. *JMLR*, 12, 2011.
