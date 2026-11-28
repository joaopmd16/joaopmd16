# Sprint 4 – Computação Quântica e IA (Challenge FORZY)

FIAP · Inteligência Artificial · 2º semestre de 2026

| Nome | RM |
|---|---|
| Arthur Baptista dos Santos | 565346 |
| João Pedro de Moura Dutra Franco | 561738 |
| Nelson Félix Neto | 565603 |

## O que foi feito

- Documentação final completa: capa, sumário, contexto, arquitetura, a narrativa da Sprint 1 à 4, evolução, resultados, pendências, conclusão e referências.
- **Correção do QSVC:** na Sprint 3 ele previa tudo como "normal" (F1 = 0). Com classes balanceadas, o F1 passou para **0,34**.
- Testamos um VQC maior (reps=2 e 250 iterações). **Não melhorou**, e registramos isso como pendência.
- **6 testes automáticos da API** (pytest), todos passando.
- Teste dos 6 cenários do dataset via API: o clássico acertou 11 de 12 e o quântico 7 de 12.
- Métricas de latência e custo: o QSVC é cerca de 5.500 vezes mais lento que o SVM.
- **Slides da apresentação final**, com 10 slides.

## Arquivos

| Arquivo | O que é |
|---|---|
| `Sprint4_Quantica_Documentacao_Final.pdf` | Documentação final (entregável principal) |
| `Sprint4_Quantica_Apresentacao.pdf` | Slides da apresentação |
| `projeto/` | Código das Sprints 3 e 4 (API, pipeline, dashboard, modelos e testes) |
| `evidencias/` | Figuras e resultados dos testes |
