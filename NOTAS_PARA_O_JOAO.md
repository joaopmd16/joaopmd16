# Notas da madrugada – o que confirmar antes de entregar

As três matérias estão prontas em PDF (veja o `resumo.md` de cada pasta). Antes de entregar, confira estes pontos:

## Geral
- O README do FORZY-PRINCIPAL lista mais dois integrantes: **Pietro Boroto Rodrigues (RM 562407)** e **Vitor Soares Gonçalves (RM 566181)**. Eu coloquei só vocês três, como você pediu. Se eles também forem do grupo nessas matérias, me avisa que eu adiciono.
- Ainda não subi nada pro GitHub. Os commits estão só aqui, na branch `claude/bold-lamport-ej5e95`. Quando quiser, é só falar "pode subir" que eu crio/subo os 3 repositórios.

## IoT
- **Feedback dos avaliadores (seção 3.4):** eu deduzi os pontos pelos commits ("itens 9/11 do feedback", "prioridade alta – alerta na cara"). **Confira e troque pelo feedback real** que vocês receberam.
- Deixei claro que a base da Sprint 3 (`dados_coleta_sprint.csv`) foi **gerada pelo modo mock** do `coletor.py`, porque o próprio README da Sprint 3 diz isso. O enunciado pede pra identificar se o dado é simulado.
- O teste do autoencoder usa **anomalias injetadas** por nós, e isso também está escrito no documento.

## Quântica
- Mexi no código (`models/train_models.py`): coloquei `class_weight="balanced"` no QSVC e testei um VQC maior. Retreinei tudo, e os artefatos em `projeto/models/artifacts/` são da Sprint 4. As métricas antigas estão em `metrics_sprint3.json`.
- Criei `projeto/tests/test_api.py` (6 testes, todos passando).
- Faltam os slides "bonitos": gerei um PDF de slides simples (`Sprint4_Quantica_Apresentacao.pdf`). Se a turma usa Canva, dá pra copiar o conteúdo de lá.

## RPA
- O log da Forzy Cloud mostra execuções em 24/08, 27/08 (de hora em hora) e uma sessão de ~2 h em 06/09. **Não** rodou de hora em hora por duas semanas, e escrevi assim no documento.
- O web scraping não rodou aqui (o ambiente não acessa a Wikipedia). Usei a execução salva da Sprint 3 como evidência e mostrei que o robô trata o erro sem travar.
- Não consegui tirar prints novos do painel IMS Forzy (a automação do login foi bloqueada aqui). Se quiser, tire uns 2 ou 3 prints (Copiloto/OS, RPA, alerta crítico) e me manda que eu coloco no PDF.
