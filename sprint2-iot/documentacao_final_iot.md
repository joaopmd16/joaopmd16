::capa Sprint 4 – Solução IoT para Monitoramento de Motor | Documentação final · Challenge FIAP × Forzy | Arthur Baptista dos Santos – RM 565346;João Pedro de Moura Dutra Franco – RM 561738;Nelson Félix Neto – RM 565603 | 2º semestre de 2026

# Sumário

1. Introdução e origem dos dados
2. Evolução da solução IoT (Sprint 3 → Sprint 4)
3. Diferenciais e resultados alcançados
4. Limitações e possibilidades de continuidade
5. Referências e repositórios

# 1. Introdução e origem dos dados

O objetivo do projeto é monitorar um motor (a bancada de bomba centrífuga da Forzy) usando IoT. A ideia é coletar medições de vibração e temperatura, mostrar essas medições num painel e usar Machine Learning para separar funcionamento normal de funcionamento anômalo.

Neste documento comparamos o que foi entregue na **Sprint 3** (repositório `SPRINT3IOT`, 22/08/2026) com o que foi apresentado na **Sprint 4** (sistema IMS Forzy, repositório `FORZY-PRINCIPAL`, última versão em 24/10/2026). Nesta sprint não fizemos nenhuma coleta nova. Todos os números abaixo vêm dos arquivos que já estavam nos repositórios, e rodamos os scripts de novo para conferir.

Como o enunciado pede, deixamos claro de onde veio cada dado:

| Fonte de dados | Tipo | Onde está | Tamanho |
|---|---|---|---|
| Base da Sprint 3 (`dados_coleta_sprint.csv`) | **Simulação** (gerada pelo `coletor.py --generate-mock`, porque não conseguimos coletar a tempo com o motor) | SPRINT3IOT | 12.000 amostras (6.000 normal / 6.000 anômala) |
| Capturas ESP32 + MPU6050 (`dados/dados_2026-*.csv`) | **Experimento representativo** (sensor real preso na bancada, maio/junho) | FORZY-PRINCIPAL | 5 arquivos, ~6.000 leituras |
| Dataset Forzy (`data/forzy.csv`) | **Motor real** (bancada da Forzy, 2 eixos, sensores industriais IO-Link, 19/05/2026) | FORZY-PRINCIPAL | 7.183 leituras, 6 variáveis |
| Forzy Cloud S1/S2 (`dados/forzy_cloud_log.csv`) | **Motor real** (endpoints da Forzy coletados pelo `daily_bridge.py`) | FORZY-PRINCIPAL | 410 registros (24/08, 27/08 e 06/09) |

\pagebreak

# 2. Evolução da solução IoT (Sprint 3 → Sprint 4)

## 2.1 Quadro comparativo

| Aspecto | Sprint 3 | Sprint 4 | Evidência |
|---|---|---|---|
| **Coleta** | ESP32 + MPU6050 lendo X, Y, Z a 100 Hz e mandando pela serial. Base entregue era simulada. | Firmware novo calcula o **RMS de velocidade em janelas de 1 s a 200 Hz** no próprio ESP32 e manda JSON (`ax_rms`, `mag_rms`, `temp_c`, `freq_hz`). Somamos duas fontes reais da Forzy: o dataset da bancada e a Forzy Cloud (S1/S2). | `firmware/esp32_devkit_mpu6050_rms/`, `serial_bridge.py`, `daily_bridge.py` |
| **Registro** | `coletor.py` salvava um CSV com timestamp e rótulo (normal/anômala). | Além do CSV, o `daily_bridge.py` foi feito para rodar **sozinho pelo Agendador de Tarefas do Windows** e grava a Forzy Cloud em `forzy_cloud_log.csv` (410 registros, 0 erros). Ele rodou uma vez em 24/08, de hora em hora em 27/08 e numa sessão contínua de cerca de 2 h em 06/09. O sistema também guarda leituras e eventos no navegador. | `dados/forzy_cloud_log.csv` (Fig. 3) |
| **Visualização** | Gráfico estático em matplotlib (`comparacao_condicoes.png`) e um `dashboard.html` que só lia o CSV. | Painel web **ao vivo** (IMS Forzy): gauges, histórico, faixas da ISO 10816, alarmes ISA‑18.2, SCADA 2D/3D e tela "IoT ao Vivo" que lê o ESP32 por Web Serial ou pelo bridge Python. Dá pra escolher a fonte: Dataset Forzy, ESP32, Forzy Cloud ou simulado. | `vision.html`, `iot.js`, `forzy.js` (Fig. 3, 4 e 6) |
| **ML / DL** | **Não tinha.** A separação normal/anômala era só visual, pelo RMS. | **Autoencoder** (rede neural 6‑8‑2‑8‑6, NumPy puro) treinado nos dados reais da bancada, que gera um índice de anomalia. Roda direto no navegador. | `treinar_modelo.py`, `modelo.js`, `data/forzy-model.js` (Fig. 6 e 7) |
| **Uso dos alertas** | Não tinha. | O índice de anomalia e os limites viram alerta crítico na tela, entram no Diagnóstico (causa raiz, projeção de falha) e geram Ordem de Serviço automática. | `alerta-critico.js`, `copiloto.js` |

## 2.2 Sprint 3 – o que tínhamos

Na Sprint 3 a base era simulada, mas já dava pra ver bem a diferença entre as duas condições. Rodamos o `visualizar.py` de novo e ele deu exatamente os mesmos valores de antes:

| Condição | RMS X (g) | RMS Y (g) | RMS Z (g) | RMS magnitude (g) |
|---|---|---|---|---|
| Normal (repouso) | 0,0149 | 0,0150 | 0,0152 | 0,0152 |
| Anômala (vibrando) | 0,2901 | 0,3641 | 0,4491 | 0,4035 |

![Sprint 3 – sinal normal x anômalo da base simulada (gerado por visualizar.py)](evidencias/fig1_sprint3_comparacao_condicoes.png)

## 2.3 Sprint 4 – o que avançou

**Coleta mais "inteligente" no ESP32.** Antes o ESP32 mandava o dado bruto e o PC fazia tudo. Agora o firmware já calcula o RMS e a frequência dominante e manda um JSON por segundo. Isso diminui muito o volume de dados e deixa a saída parecida com a de um sensor industrial (velocidade RMS em mm/s, o que a ISO 10816 usa).

**Dados reais.** Na Sprint 4 passamos a trabalhar principalmente com dados do motor real da Forzy. A Figura 2 mostra as capturas que fizemos com o MPU6050 na bancada, e a Figura 3 mostra a Forzy Cloud coletada automaticamente.

![Capturas reais do ESP32 + MPU6050 na bancada (aceleração total menos a média)](evidencias/fig4_capturas_esp32.png)

![Forzy Cloud S1/S2 gravada pelo daily_bridge.py (motor parado em todo o período coletado)](evidencias/fig5_forzy_cloud.png)

![Tela "IoT ao Vivo" do IMS Forzy: fontes Simulação, ESP32 Real (USB) e Forzy Cloud, com leituras em tempo real e status ISO](evidencias/tela_iot.png)

![Tela Início: fábrica com 18 motores, status por setor e alertas automáticos à direita](evidencias/tela_inicio.png)

**O que não avançou e por quê:**

- **A base rotulada normal/anômala com motor real não foi refeita.** Para gerar uma anomalia de verdade a gente precisaria desbalancear ou danificar a bancada da Forzy, e isso não era permitido. Por isso usamos um modelo **não supervisionado** (autoencoder), que só precisa de dados normais.
- **O ESP32 não ficou ligado o tempo todo.** Ele depende de um PC com o bridge rodando, e por isso a coleta contínua acabou sendo feita pela Forzy Cloud.

\pagebreak

# 3. Diferenciais e resultados alcançados

## 3.1 O que as visualizações mostraram

A Figura 6 junta as variáveis do motor real com o índice de anomalia. Dá pra ver:

- **Quatro partidas do motor** (por volta de 3, 30, 87 e 118 min), com a vibração chegando a **7,46 mm/s**, acima do limite de alarme da ISO 10816 (4,5 mm/s). Em média, a velocidade do eixo 1 ficou em 2,5 mm/s.
- **Os dois eixos sobem juntos.** A correlação entre eixo 1 e eixo 2 é praticamente 1, porque eles fazem parte do mesmo conjunto mecânico.
- **A temperatura sobe devagar** depois do período de operação pesada: vai de 27 °C até 46 °C e depois esfria. O eixo 2 fica sempre mais quente.
- Na Forzy Cloud (Fig. 3), o motor ficou praticamente parado durante a coleta: velocidade de no máximo 0,06 mm/s e temperatura entre 33 e 34 °C. Isso mostra que a coleta automática funcionou, mas que nesse período não aconteceu nenhum evento.

![Dataset Forzy (motor real): velocidade, temperatura e índice de anomalia do autoencoder](evidencias/fig2_forzy_serie_autoencoder.png)

## 3.2 Resultado do Machine Learning

Usamos um **autoencoder** porque o dataset real não tem rótulo, ou seja, ninguém marcou "aqui deu problema". A rede aprende a reconstruir uma leitura normal. Quando ela não consegue reconstruir, o erro sobe e isso vira o índice de anomalia.

| Item | Valor |
|---|---|
| Arquitetura | 6 → 8 → 2 → 8 → 6 (152 parâmetros), tanh / sigmoide |
| Entradas | velocidade, aceleração e temperatura dos 2 eixos |
| Treino / validação | 5.746 / 1.437 leituras do Dataset Forzy |
| MSE treino / validação | 0,000330 / 0,000351 |
| Leituras do histórico que viram alarme | 8 (P2) e 2 (P1) de 7.183, ou seja, 0,1% |

Retreinamos o modelo nesta sprint (com `seed` fixa) e chegamos nos mesmos números da versão entregue.

**Ele consegue separar normal de anômalo?** Como não tínhamos anomalias reais rotuladas, fizemos um teste: pegamos 600 leituras normais e criamos 600 leituras anômalas "fisicamente impossíveis" para essa máquina. São três tipos, com 200 de cada:

| Tipo de anomalia injetada | Detectadas |
|---|---|
| Eixo 1 vibrando forte e eixo 2 parado | 100% |
| Vibração alta com aceleração zero (sensor travado) | 100% |
| Aquecimento de 8 a 15 °C só no eixo 1 | 91,5% |

No geral, com o limiar P2: **acurácia de 98,5%, precisão de 99,8%, recall de 97,2% e F1 de 0,985**. Só 1 leitura normal virou falso alarme.

![Separação das classes pelo erro de reconstrução e matriz de confusão](evidencias/fig3_teste_anomalias.png)

O ponto mais interessante é que, nos dois primeiros tipos, **cada valor sozinho está dentro da faixa normal**. Um alarme comum por limite fixo não pegaria. O autoencoder pega porque aprendeu a relação entre as variáveis.

Cuidado ao ler esses números: as anomalias foram **criadas por nós** e são mais fáceis do que uma falha real que começa aos poucos. Então esse resultado mostra que o modelo funciona, mas ainda não prova que ele vai acertar falhas de verdade.

## 3.3 Como a IoT ajudou

Sem a parte de IoT, o modelo e o painel não teriam o que mostrar. O ESP32 e o bridge entregam leituras a cada segundo, já em RMS. O `daily_bridge.py` guarda a Forzy Cloud sem ninguém precisar ficar com o navegador aberto (só o PC precisa estar ligado). E tudo chega com data e hora, então o mesmo dado serve pra três coisas: mostrar ao vivo, guardar o histórico e treinar ou testar o modelo.

## 3.4 Feedback dos avaliadores

Na devolutiva da Sprint 3, os avaliadores da Forzy disseram que:

- **Ponto positivo:** o projeto ficou **muito bom** de forma geral.
- **Ponto de melhoria:** devíamos **focar mais no modelo e nas funcionalidades dele**.

**O que fizemos com esse feedback:** a maior parte da evolução depois da Sprint 3 foi no modelo e em como ele é usado:

- trocamos o z-score por um **autoencoder** treinado nos dados reais da bancada;
- documentamos a arquitetura, o treino e os limiares (README e `treinar_modelo.py`);
- ligamos o índice de anomalia ao **alerta crítico**, ao **Diagnóstico** (causa raiz e projeção de falha) e à **Ordem de Serviço** automática;
- colocamos as métricas do modelo na tela de Governança.

Nesta sprint, o teste com anomalias injetadas (seção 3.2) também foi feito para responder a esse ponto, mostrando com números o que o modelo consegue detectar.

\pagebreak

# 4. Limitações e possibilidades de continuidade

## 4.1 Limitações observadas

- **Não temos anomalia real rotulada.** O teste de ML usou anomalias que nós mesmos criamos. A base da Sprint 3, que era rotulada, foi simulada.
- **MPU6050 é um sensor barato.** Ele tem ruído e não serve para análise de rolamento em alta frequência. Na prática, o RMS funciona bem até umas centenas de Hz.
- **O ESP32 depende de um PC** (Web Serial ou bridge em `localhost`). Ainda não tem Wi‑Fi/MQTT direto para a nuvem.
- **A Forzy Cloud teve pouca variação** no período coletado (motor parado), então ela não ajudou a treinar o modelo.
- **Não tem servidor próprio.** Leituras e eventos ficam no `localStorage` do navegador, e cada máquina tem o seu histórico.

## 4.2 O que estava previsto e não foi concluído

| Previsto | Situação | Motivo |
|---|---|---|
| Coletar normal e anômalo no motor real | Não feito | Não podíamos provocar falha na bancada da Forzy |
| ESP32 mandando direto pra nuvem (MQTT) | Não feito | Faltou tempo; priorizamos o painel e o modelo |
| Inferência no próprio ESP32 (TinyML) | Não feito | O modelo foi feito em NumPy/JS; portar para C exigiria quantização |
| Diagnóstico desenhado em cima do modelo 3D | Parcial (hoje tem um link do 3D para o Diagnóstico) | Ficou fora do escopo |

## 4.3 Melhorias futuras

1. Colocar **MQTT** no ESP32 (por exemplo com Mosquitto ou HiveMQ) e guardar num banco de séries temporais (InfluxDB), com o Grafana ou o próprio IMS lendo dali.
2. Fazer uma **coleta rotulada de verdade** numa bancada nossa (motor pequeno com massa de desbalanceamento) para validar o autoencoder com falhas reais.
3. **TinyML**: o autoencoder tem só 152 parâmetros, então cabe no ESP32. Com isso o alerta funcionaria mesmo sem rede.
4. Trocar o MPU6050 por um acelerômetro industrial e somar sensores de corrente e temperatura no mesmo nó.
5. Mandar alertas por **Telegram ou e-mail** quando o índice passar do limiar P1.

# 5. Referências e repositórios

- Sprint 3 IoT: https://github.com/joaopmd16/SPRINT3IOT
- Sistema final (Sprint 4): https://github.com/joaopmd16/FORZY-PRINCIPAL
- ISO 10816-3 – Vibração mecânica: avaliação por medições em partes não rotativas.
- ANSI/ISA-18.2-2016 – Management of Alarm Systems for the Process Industries.
- Goodfellow, I.; Bengio, Y.; Courville, A. *Deep Learning*. MIT Press, 2016 (cap. 14, Autoencoders).
- Script das evidências desta sprint: `evidencias/gerar_evidencias.py` (refaz as Figuras 2 a 5 e o teste do modelo).
