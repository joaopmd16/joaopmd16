# Roadmap de Evolução Quântica e Governança — Sprint 3 FORZY

## 1. Onde estamos: simulador clássico, não hardware real

Todo o componente quântico deste projeto — nos três sprints — roda em
**simuladores de estado completo do Qiskit** (`StatevectorSampler` /
`AerSimulator`), nunca em um QPU real. Isso importa porque um simulador de
estado completo:

- Não tem ruído de porta, decoerência ou erro de leitura — os resultados
  quânticos reportados aqui são um **cenário otimista** frente a um chip
  real (conclusão já registrada no Sprint 2).
- Tem custo computacional que cresce **exponencialmente com o número de
  qubits** (2^n amplitudes) e **quadraticamente com o número de amostras de
  treino** no caso de kernels de fidelidade (QSVC): cada avaliação de kernel
  é um circuito completo.

## 2. Números medidos (não estimados) ao longo dos três sprints

| Sprint | Qubits | Amostras treino (quântico) | Treino QSVC | Inferência QSVC | Treino VQC | Inferência VQC | AUC/Acc clássico vs quântico |
|---|---|---|---|---|---|---|---|
| Sprint 1 (3 qubits, 5 sensores, 1.440 registros) | 3 | 200 | 18,7 s | — | 96,5 s | — | Anomalia: SVM 0,968 vs QSVC 0,977 (quântico levemente à frente); Manutenção: RF 0,984 vs VQC 0,965 |
| Sprint 2 (4 qubits, 10 sensores, ~5.200 registros, pipeline híbrido) | 4 | 90–150 | 91,7 s | 1.220–1.225 ms/amostra | 27–39 s | ~5 ms/amostra | Anomalia: RF AUC 0,990 vs QSVC AUC 0,622–0,675; Manutenção: RF AUC 0,990 vs QSVC AUC 0,509–0,628 |
| Sprint 3 (4 qubits, janela de 6 leituras, 60→4 features, integração) | 4 | 150 | ver `models/artifacts/metrics.json` (gerado no retreino local) | idem | idem | idem | idem |

*Os números do Sprint 3 são preenchidos automaticamente por
`models/train_models.py` em `metrics.json` e reportados na íntegra no
Relatório Final; a tabela acima documenta a tendência já observada nos
Sprints 1–2, que o retreino do Sprint 3 replica qualitativamente.*

**Leitura honesta desses números:** o ganho de acurácia do QSVC sobre o
clássico no Sprint 1 (dataset pequeno e limpo, 3 qubits) não se sustentou no
Sprint 2, quando o dataset ficou mais realista (ruído, drift, anomalias
mascaradas) e maior. Isso é o oposto do que se esperaria se o "kernel
quântico" trouxesse alguma vantagem estrutural para este problema — o mais
provável é que a vantagem do Sprint 1 tenha sido efeito de um dataset pequeno
e um kernel bem ajustado a poucas amostras, não uma vantagem quântica real.

## 3. Barreiras concretas para ir a hardware real (NISQ)

1. **Ruído domina em poucas centenas de shots.** Erros de porta de 2 qubits
   (tipicamente 0,5–1% por porta nos dispositivos supercondutores atuais) se
   acumulam rapidamente na profundidade de circuito do `ZZFeatureMap`
   (reps=2) combinado com `RealAmplitudes`. Para 4 qubits isso ainda é
   tratável, mas a fidelidade cai rápido acima de ~10–15 qubits sem correção
   de erro.
2. **Custo de fila e execução.** Cada avaliação de kernel do QSVC é um job
   separado (ou um batch) em uma fila compartilhada de um provedor de nuvem
   quântica — o tempo de parede real (não o tempo de simulação) é dominado
   por fila, não por computação, tornando inferência em tempo real
   inviável no modelo de acesso atual.
3. **Escala amostral.** QSVC com kernel de fidelidade é O(n²) em avaliações
   de circuito para treino — o Sprint 2 já não conseguiu ir além de
   ~150 amostras em simulador clássico; em hardware real, com shots
   limitados e fila, esse teto é ainda mais restritivo.
4. **Sem vantagem demonstrada neste domínio.** Os três sprints, de forma
   consistente, não encontraram uma vantagem de acurácia que justifique o
   custo — a etapa clássica de extração de features (Sprint 2) ajudou mais
   o desempenho do modelo quântico do que qualquer ajuste ao circuito.

## 4. Quando o QML compensaria frente ao clássico

Com a evidência acumulada, **hoje não compensa** para os dois cenários do
Digital Twin FORZY (detecção de anomalias, predição de manutenção) com dados
tabulares/temporais de poucos sensores. O componente quântico deste projeto
tem valor como **prova de arquitetura e benchmark contínuo**, não como
caminho de produção. Ele passaria a compensar se, cumulativamente:

- Hardware com baixa taxa de erro e centenas de qubits lógicos (correção de
  erro parcial) ficasse acessível com fila comparável a APIs clássicas;
- O problema tivesse uma estrutura onde um kernel quântico comprovadamente
  captura correlações que kernels clássicos (RBF, polinomial) não capturam
  — não é o caso observado aqui até agora;
- O volume de treino necessário para o modelo clássico se tornasse a
  barreira (ex.: poucos rótulos disponíveis), cenário em que a robustez a
  poucos dados de alguns kernels quânticos poderia, em teoria, ajudar — mas
  isso não foi observado nos dados FORZY (o quântico piorou, não melhorou,
  com poucos dados ruidosos).

## 5. Roadmap proposto

| Horizonte | Ação | Critério de decisão |
|---|---|---|
| Curto prazo (próximo sprint) | Rodar o pipeline híbrido também com o `FourierFeatureMap` experimental do Sprint 2 (AUC 0,98 em amostra pequena) em um conjunto de teste maior, para confirmar ou refutar o resultado antes de generalizar | Se o ganho não se confirmar em n≥500, descartar a hipótese de encoding periódico para este dataset |
| Médio prazo | Acompanhar disponibilidade de hardware com correção de erro parcial (ex. IBM Heron/Nighthawk, IonQ Forte) e re-rodar o benchmark do Sprint 2 (classico vs híbrido vs quântico puro) em hardware real, não apenas simulador | AUC real em hardware fica acima do clássico OU custo de fila cai a um patamar compatível com near-real-time |
| Longo prazo | Reavaliar QML apenas se surgir um cenário de dado FORZY genuinamente distinto (ex. otimização combinatória de manutenção preditiva multi-ativo, não classificação tabular) | Existência de formulação onde vantagem quântica teórica é conhecida (ex. QAOA para otimização, não classificação supervisionada) |
| Contínuo | Manter o modo quântico na API como opção de comparação/estudo, nunca como padrão de produção, até que os critérios acima sejam atendidos | — |

## 6. Governança

### 6.1 Qualidade e procedência dos dados

- O dataset usado neste sprint é **sintético**, gerado para refletir a
  especificação do Sprint 2 (ruído SNR 10–30 dB, drift de calibração,
  eventos de anomalia multivariada, anomalias mascaradas). Isso está
  documentado explicitamente em `data/gerar_dataset.py` e no Relatório
  Final — nenhum dado de produção real da FORZY foi usado.
- Antes de qualquer uso com dados reais de sensores, é necessário: (a)
  validar a calibração dos sensores na origem, (b) definir um processo de
  detecção de drift de sensor (o próprio drift simulado aqui é um lembrete
  de que sensores reais descalibram), e (c) registrar a proveniência de cada
  lote de treino (data, faixa de tempo, versão do pipeline de features).

### 6.2 Rastreabilidade das decisões do modelo

- Toda resposta da API (`POST /predict`) inclui explicitamente **qual
  modelo gerou o resultado** (`classico_svm_rbf`, `classico_random_forest`,
  `quantico_qsvc`, `quantico_vqc`), a confiança (quando disponível/calibrada)
  e a latência medida — nada é reportado como "black box".
- `GET /model-info` expõe as métricas de treino/validação de cada modelo em
  produção, permitindo auditoria a qualquer momento sem acesso ao código.
- Recomendação para produção real: persistir cada predição (entrada,
  modelo, saída, timestamp) em log estruturado com retenção definida, para
  permitir reconstrução de qualquer decisão de alerta de manutenção.

### 6.3 LGPD

- As leituras de sensores de um motor industrial não são, por si só, dado
  pessoal. Atenção é necessária se o `equipamento_id` ou metadados
  associados permitirem identificar o operador responsável pelo turno —
  nesse caso, esse vínculo deve ser tratado como dado pessoal (finalidade
  explícita, minimização, prazo de retenção).
- Não há, no estado atual do pipeline, coleta de dados de identificação de
  pessoas; caso o Digital Twin evolua para correlacionar falhas com
  operadores específicos, isso exige base legal e aviso de privacidade
  próprios, fora do escopo deste sprint.

### 6.4 Responsabilidade sobre alertas de manutenção

- O `risco_falha` retornado pela API é uma **estimativa de apoio à
  decisão**, não uma ordem automática de parada de equipamento. A ação sobre
  um alerta "crítico" deve continuar sendo validada por um responsável
  humano da manutenção antes de qualquer intervenção física.
- Dado que o Sprint 2 já demonstrou que o modelo quântico tem desempenho
  inferior ao clássico neste domínio, **o modo quântico nunca deve ser a
  única fonte de um alerta crítico em produção** — ele é auxiliar de
  comparação/estudo, não uma segunda opinião de mesma confiabilidade.
- Falsos negativos (anomalia real não detectada) têm custo de segurança
  potencialmente maior que falsos positivos (alarme desnecessário); a
  escolha de `class_weight="balanced"` no treino reflete essa priorização,
  mas o limiar de decisão deve ser revisado com a equipe de manutenção da
  FORZY antes de uso real, não herdado cegamente do default do
  scikit-learn.
