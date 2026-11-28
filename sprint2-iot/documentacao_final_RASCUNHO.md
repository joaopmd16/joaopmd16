# Sprint 4 – Solução IoT para Monitoramento de Motor

**Integrantes:** Arthur Baptista dos Santos (RM 565346) · João Pedro de Moura Dutra Franco (RM 561738) · Nelson Félix Neto (RM 565603)

> Rascunho. Trechos [PREENCHER] dependem do material das Sprints 3 e 4.

**Origem dos dados:** [PREENCHER – motor real / experimento representativo (ex.: ventilador, motor DC) / simulação (ex.: Wokwi)]

## 1. Evolução da solução IoT (Sprint 3 → Sprint 4)

| Aspecto | Sprint 3 | Sprint 4 | Evidência | Se não avançou, por quê |
|---|---|---|---|---|
| Coleta e registro | [PREENCHER – ex.: ESP32 + sensor de vibração/temperatura/corrente, envio MQTT, CSV] | [PREENCHER] | foto/print/CSV | |
| Visualização | [PREENCHER – ex.: Node-RED / Grafana / ThingSpeak] | [PREENCHER] | print do dashboard | |
| ML/DL | [PREENCHER – ex.: não havia / modelo inicial] | [PREENCHER – ex.: Isolation Forest / Random Forest] | métricas, notebook | |

Features monitoradas: [PREENCHER – ex.: vibração RMS, temperatura, corrente, RPM]

## 2. Diferenciais e resultados alcançados
**O que as visualizações mostraram:** [PREENCHER – ex.: na condição anômala a vibração RMS subiu X% e a temperatura passou de Y °C]

**Resultado do ML:** [PREENCHER – modelo, acurácia/F1/matriz de confusão; o modelo separou normal x anômalo?]

**Papel da IoT:** o dispositivo coleta as medições continuamente e envia para a nuvem/broker, o que deixa os dados disponíveis em tempo real para o dashboard e já organizados (com data/hora) para treinar e testar o modelo, sem coleta manual.

**Feedback dos avaliadores:**
- Pontos positivos: [PREENCHER]
- Pontos de melhoria: [PREENCHER]

## 3. Limitações e continuidade
**Limitações:** [PREENCHER – ex.: poucos dados de anomalia, anomalia induzida artificialmente, sensor de baixo custo com ruído, testes em bancada e não em motor industrial]

**Previsto e não concluído:** [PREENCHER – item + motivo]

**Melhorias futuras:**
- Coletar mais dados, com mais tipos de falha (desbalanceamento, desalinhamento, rolamento).
- Fazer a inferência no próprio ESP32 (TinyML), gerando alerta sem depender da nuvem.
- Alertas automáticos (e-mail/Telegram) quando a condição for anômala.
- Testar em motor real, em ambiente industrial.
