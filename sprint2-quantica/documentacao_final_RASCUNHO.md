# Documentação Final – Challenge FORZY
## Computação Quântica e IA – Sprint 4

**Integrantes:** Arthur Baptista dos Santos (RM 565346) · João Pedro de Moura Dutra Franco (RM 561738) · Nelson Félix Neto (RM 565603)

> Rascunho. Trechos marcados com [PREENCHER] dependem do material das Sprints 1–3.

## Sumário
1. Introdução
2. Contexto e problema
3. Arquitetura da solução
4. Evolução: Sprint 3 → apresentação final
5. Diferenciais e resultados
6. Pendências, justificativas e melhorias futuras
7. Conclusão
8. Referências

## 1. Introdução
A FORZY precisa detectar anomalias e prever manutenção dos equipamentos a partir dos dados do seu Digital Twin. Ao longo do semestre a gente testou se modelos de Quantum Machine Learning (QML) poderiam ajudar nisso, comparando com modelos clássicos. Esse documento junta tudo que foi feito, do POC até a integração.

## 2. Contexto e problema
- Cliente: FORZY. Problema: detecção de anomalias e predição de manutenção.
- Dataset: [PREENCHER – origem, nº de amostras, sensores/features, classes]

## 3. Arquitetura da solução
Dados do Digital Twin → pré-processamento (normalização, PCA/seleção de features) → modelo híbrido (clássico + circuito quântico) → API → dashboard.
- Bibliotecas: [PREENCHER – ex.: Qiskit / PennyLane, scikit-learn, FastAPI, Streamlit]
- Modelo quântico: [PREENCHER – ex.: VQC/QSVM, nº de qubits, ansatz, feature map]

## 4. Evolução da Sprint 3 até a apresentação final
| Item | Sprint 3 (antes) | Final (depois) | Evidência |
|---|---|---|---|
| Pipeline híbrido | [PREENCHER] | [PREENCHER] | print/métrica |
| API | [PREENCHER] | [PREENCHER] | print |
| Dashboard | [PREENCHER] | [PREENCHER] | print |

## 5. Diferenciais e resultados
**Diferenciais:** abordagem híbrida clássico/quântico; integração ponta a ponta com o Digital Twin; comparação honesta com baseline clássico.

| Modelo | Acurácia | F1 | Latência de inferência | Custo/tempo de simulação |
|---|---|---|---|---|
| Clássico (baseline) | [PREENCHER] | | | |
| Quântico/híbrido | [PREENCHER] | | | |

Leitura crítica: [PREENCHER – ex.: o modelo quântico ficou próximo/abaixo do clássico; a vantagem não é de desempenho hoje, mas de aprendizado e preparo para hardware real.]

## 6. Pendências, justificativas e melhorias futuras
| Pendência | Motivo | Melhoria futura |
|---|---|---|
| Execução em hardware quântico real | fila/custo, ruído | rodar no IBM Quantum com mitigação de erro |
| Poucos qubits / features reduzidas | limite do simulador | mais qubits, melhor seleção de features |
| API sem autenticação/deploy | tempo e prioridade | auth, testes, container e deploy |
| [PREENCHER] | | |

## 7. Conclusão
[PREENCHER após os dados]

## 8. Referências
- Qiskit Documentation. https://docs.quantum.ibm.com
- Schuld, M.; Petruccione, F. *Machine Learning with Quantum Computers*. Springer, 2021.
- Havlíček, V. et al. Supervised learning with quantum-enhanced feature spaces. *Nature*, 2019.
