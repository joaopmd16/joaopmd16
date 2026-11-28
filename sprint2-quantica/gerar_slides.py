"""Gera os slides da apresentacao final (Sprint 4) em PDF. Uso: python gerar_slides.py"""
from slides_lib import gerar
E = "evidencias/"
S = [
 {"capa": True, "titulo": "FORZY Digital Twin com QML", "itens": ["Computação Quântica e IA · Sprint 4 · Apresentação final"],
  "autores": ["Arthur Baptista dos Santos – RM 565346", "João Pedro de Moura Dutra Franco – RM 561738", "Nelson Félix Neto – RM 565603"]},
 {"titulo": "O problema da FORZY", "itens": [
   "Digital Twin de um motor 220 V: acompanhar o motor e avisar quando algo foge do normal",
   "Dois problemas:", "  Detecção de anomalia (normal / anomalia)", "  Predição de manutenção (normal / alerta / crítico)",
   "10 sensores, 5.200 leituras (1 por minuto), 6 padrões de operação",
   "Pergunta do projeto: QML ajuda nisso ou não?"]},
 {"titulo": "A jornada: do POC à integração", "itens": [
   "Sprint 1 – POC: 3 qubits, dataset pequeno → QSVC 0,977 vs SVM 0,968",
   "Sprint 2 – Validação: dado realista (ruído, drift) → a vantagem sumiu (RF AUC 0,99 vs QSVC ~0,65)",
   "Sprint 3 – Integração: pipeline híbrido + API FastAPI + dashboard Streamlit",
   "Sprint 4 – Fechamento: correção do QSVC, testes automáticos e documentação"]},
 {"titulo": "Arquitetura híbrida", "img": E + "arquitetura_end_to_end.png", "itens": [
   "Janela de 6 leituras → 60 features (sempre clássico)",
   "Ramo clássico: SVM RBF + Random Forest (padrão)",
   "Ramo quântico: PCA → 4 qubits → QSVC / VQC (Qiskit)",
   "API: /predict com modelo = classico | quantico | ambos",
   "Dashboard só consome a API"]},
 {"titulo": "Produto funcionando", "img": E + "dashboard_ambos.png", "itens": [
   "Dashboard do Digital Twin mostrando os dois ramos lado a lado",
   "Simulação a partir do dataset ou leitura manual",
   "Resposta com rótulo, confiança, risco de falha e latência"]},
 {"titulo": "O que evoluiu depois da Sprint 3", "img": E + "fig_s3_vs_s4.png", "itens": [
   "QSVC previa tudo como 'normal' (F1 = 0)",
   "  Correção: class_weight balanceado → F1 = 0,34",
   "VQC: mais camadas e iterações → não melhorou (0,22)",
   "6 testes automáticos da API (pytest), todos passando",
   "Teste dos 6 cenários do dataset nos dois ramos"]},
 {"titulo": "Resultados", "itens": [
   "Clássico: anomalia acc 0,95 / F1 0,87 · manutenção acc 0,91 / F1 0,90",
   "Quântico: QSVC F1 0,34 · VQC acc 0,22",
   "Latência: SVM 0,13 ms vs QSVC 716 ms por amostra (~5.500×)",
   "Teste por cenário via API: clássico 11/12 acertos, quântico 7/12",
   "  Único erro do clássico: a 'anomalia mascarada' (feita pra ser difícil)"], "img": E + "latencia_comparativa.png"},
 {"titulo": "Leitura honesta", "itens": [
   "Para este problema, hoje, o clássico ganha em acurácia, tempo e escala",
   "O quântico sofre com: só 4 qubits (PCA perde info), só 150 amostras, custo O(n²) do kernel",
   "A vantagem da Sprint 1 era efeito de dataset pequeno, não vantagem quântica",
   "Diferencial: arquitetura pronta pra trocar o simulador por hardware real sem mexer na API"]},
 {"titulo": "Pendências e próximos passos", "itens": [
   "Hardware real (IBM Quantum): rodar o benchmark em lote, não em tempo real",
   "VQC: testar 6–8 qubits, outro feature map, SPSA e classes balanceadas",
   "Escala: kernels aproximados (Nyström) ou simulação em GPU",
   "Produção: autenticação, Docker, logs e histórico de diagnósticos",
   "Proposta: clássico em produção + benchmark quântico mensal pelo modo 'ambos'"]},
 {"capa": True, "titulo": "Obrigado!", "itens": ["Documentação completa: Sprint4_Quantica_Documentacao_Final.pdf", "Código e testes: pasta projeto/"],
  "autores": ["Arthur Baptista dos Santos – RM 565346", "João Pedro de Moura Dutra Franco – RM 561738", "Nelson Félix Neto – RM 565603"]},
]
gerar(S, "Sprint4_Quantica_Apresentacao.pdf", "FORZY · Computação Quântica e IA · Sprint 4")
