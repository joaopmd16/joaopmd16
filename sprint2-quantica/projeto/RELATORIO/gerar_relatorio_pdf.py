"""Monta o Relatorio Final do Sprint 3 (PDF) a partir dos artefatos reais do
projeto (metrics.json, figuras geradas, exemplos de request/response da API)."""
import json
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image, ListFlowable, ListItem, PageBreak, Paragraph,
    SimpleDocTemplate, Spacer, Table, TableStyle,
)

BASE = Path(__file__).resolve().parent
FIG = BASE / "figuras"
with open(BASE.parent / "models" / "artifacts" / "metrics.json", encoding="utf-8") as f:
    M = json.load(f)

AZUL = colors.HexColor("#2f5f8f")
CINZA = colors.HexColor("#f2f4f7")
CINZA_TXT = colors.HexColor("#444444")

INTEGRANTES = [
    "Arthur Baptista dos Santos - RM: 565346",
    "João Pedro de Moura Dutra Franco - RM: 561738",
    "Nelson Félix Neto - RM: 565603",
]

styles = getSampleStyleSheet()
styles.add(ParagraphStyle("TituloCapa", parent=styles["Title"], textColor=AZUL, fontSize=18, spaceAfter=6, alignment=TA_CENTER))
styles.add(ParagraphStyle("SubtituloCapa", parent=styles["Normal"], textColor=CINZA_TXT, fontSize=11, alignment=TA_CENTER, spaceAfter=3))
styles.add(ParagraphStyle("H1", parent=styles["Heading1"], textColor=AZUL, fontSize=14, spaceBefore=14, spaceAfter=7))
styles.add(ParagraphStyle("H2", parent=styles["Heading2"], textColor=AZUL, fontSize=11.5, spaceBefore=10, spaceAfter=5))
styles.add(ParagraphStyle("Corpo", parent=styles["Normal"], fontSize=10, leading=14, alignment=TA_JUSTIFY, spaceAfter=6))
styles.add(ParagraphStyle("Nota", parent=styles["Normal"], fontSize=8.5, leading=12, textColor=CINZA_TXT, spaceAfter=6))
styles.add(ParagraphStyle("Codigo", parent=styles["Code"], fontSize=7.6, leading=9.5, backColor=CINZA, borderPadding=6))
styles.add(ParagraphStyle("ResumoBox", parent=styles["Normal"], fontSize=10, leading=13.5, borderColor=AZUL, borderWidth=1, borderPadding=10, backColor=CINZA))
styles.add(ParagraphStyle("CelulaTabela", parent=styles["Normal"], fontSize=8.3, leading=10.5))
styles.add(ParagraphStyle("CelulaTabelaHeader", parent=styles["Normal"], fontSize=8.3, leading=10.5, textColor=colors.white, fontName="Helvetica-Bold"))
styles.add(ParagraphStyle("Passo", parent=styles["Normal"], fontSize=10, leading=13.5, spaceAfter=3))

story = []


def h1(txt):
    story.append(Paragraph(txt, styles["H1"]))


def h2(txt):
    story.append(Paragraph(txt, styles["H2"]))


def p(txt):
    story.append(Paragraph(txt, styles["Corpo"]))


def nota(txt):
    story.append(Paragraph(txt, styles["Nota"]))


def bullets(items):
    story.append(ListFlowable([ListItem(Paragraph(i, styles["Corpo"])) for i in items],
                               bulletType="bullet", start="•", leftIndent=14))


def numerada(items):
    story.append(ListFlowable([ListItem(Paragraph(i, styles["Passo"])) for i in items],
                               bulletType="1", start="1", leftIndent=16))


def codigo(txt):
    story.append(Paragraph(txt, styles["Codigo"]))
    story.append(Spacer(1, 4))


def tabela(header, rows, col_widths=None, font_size=8.3):
    style_hdr = ParagraphStyle("CelHdr", parent=styles["CelulaTabelaHeader"], fontSize=font_size, leading=font_size + 2.2)
    style_cel = ParagraphStyle("Cel", parent=styles["CelulaTabela"], fontSize=font_size, leading=font_size + 2.2)
    data = [[Paragraph(str(c), style_hdr) for c in header]]
    for row in rows:
        data.append([Paragraph(str(c), style_cel) for c in row])
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), AZUL),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, CINZA]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))


def figura(path, width=15.5 * cm, caption=None, height=None):
    if height is None:
        from reportlab.lib.utils import ImageReader
        iw, ih = ImageReader(str(path)).getSize()
        height = width * (ih / iw)
    img = Image(str(path), width=width, height=height)
    story.append(img)
    if caption:
        story.append(Paragraph(caption, styles["Nota"]))
    story.append(Spacer(1, 8))


# =====================================================================
# CAPA
# =====================================================================
story.append(Spacer(1, 2.2 * cm))
story.append(Paragraph("Relatório Final — Sprint 3", styles["TituloCapa"]))
story.append(Paragraph("Integração do QML ao Digital Twin FORZY", styles["TituloCapa"]))
story.append(Spacer(1, 0.5 * cm))
story.append(Paragraph("Turma: 2TIAP(F-Y)-2026", styles["SubtituloCapa"]))
story.append(Paragraph("Disciplina: Computação Quântica e Inteligência Artificial", styles["SubtituloCapa"]))
story.append(Paragraph("Cliente do desafio: FORZY", styles["SubtituloCapa"]))
story.append(Spacer(1, 0.5 * cm))
story.append(Paragraph("<b>Integrantes:</b>", styles["SubtituloCapa"]))
for nome in INTEGRANTES:
    story.append(Paragraph(nome, styles["SubtituloCapa"]))
story.append(Spacer(1, 0.8 * cm))
story.append(Paragraph(
    "<b>Resumo.</b> Neste sprint a gente pegou os modelos de QML que já tinham sido "
    "testados nos Sprints 1 e 2 (detecção de anomalia e predição de manutenção de um "
    "motor 220V da FORZY) e montou um sistema funcionando de ponta a ponta: um "
    "pipeline que roda o modelo clássico ou o quântico, uma API que recebe os dados "
    "dos sensores e devolve o diagnóstico, e um dashboard pra visualizar tudo isso. "
    "Os testes que fizemos aqui confirmam o que o Sprint 2 já tinha encontrado: o "
    "modelo clássico continua sendo mais preciso e muito mais rápido que o quântico "
    "rodando em simulador. Por isso a API usa o clássico como padrão e deixa o "
    "quântico como uma opção pra quem quiser comparar.",
    styles["ResumoBox"],
))
story.append(PageBreak())

# =====================================================================
# 1. INTRODUÇÃO
# =====================================================================
h1("1. Introdução: do POC até a integração")
p("Esse projeto é a continuação dos Sprints 1 e 2 da disciplina. No <b>Sprint 1</b> a "
  "gente fez uma prova de conceito com um dataset sintético de 5 sensores e 1.440 "
  "leituras (um dia inteiro, uma leitura por minuto), comparando modelos clássicos "
  "(SVM e Random Forest) com modelos quânticos (QSVC e VQC) usando o Qiskit, com 3 "
  "qubits. Nesse dataset pequeno, o QSVC até ficou um pouco melhor que o SVM "
  "(acurácia 0,977 contra 0,968).")
p("No <b>Sprint 2</b> a gente melhorou esse pipeline: o dataset cresceu para 10 "
  "sensores e cerca de 5.200 registros, com ruído, drift do sensor de temperatura e "
  "anomalias mais difíceis de detectar (algumas até \"mascaradas\", parecidas com "
  "operação normal). Também foi montada uma arquitetura híbrida (extrai features "
  "clássicas → reduz com PCA para 4 componentes → classifica com modelo quântico) e "
  "comparado clássico, híbrido e quântico puro. Só que com esse dataset maior e mais "
  "realista, o resultado mudou: o Random Forest (clássico) ficou bem na frente do "
  "QSVC, que em alguns casos só ficava chutando a classe mais comum.")
p("O <b>Sprint 3</b>, que é esse relatório, não é sobre criar modelo novo, é sobre "
  "<b>integrar</b> o que já existia: transformar aquilo em um pipeline reutilizável, "
  "uma API que recebe leitura de sensor e devolve diagnóstico, e um dashboard pra "
  "visualizar o estado do motor. Uma coisa importante pra deixar clara: os arquivos "
  "de modelo treinado e o dataset completo dos Sprints 1 e 2 não estavam disponíveis "
  "aqui pra gente reaproveitar direto (do Sprint 1 só sobrou métrica em CSV, e do "
  "Sprint 2 só tínhamos o relatório em PDF, sem notebook nem dataset). Então a gente "
  "recriou o dataset e retreinou os 4 modelos seguindo exatamente a mesma "
  "especificação descrita nos dois relatórios anteriores — mesma arquitetura, mesmos "
  "parâmetros, mesma forma de avaliar. A seção 5 mostra que os resultados batem com o "
  "que o Sprint 2 já tinha encontrado.")

# =====================================================================
# 2. ARQUITETURA
# =====================================================================
h1("2. Arquitetura da solução")
p("A integração segue um fluxo só, com uma parte clássica que roda sempre (extração "
  "de features) e depois se divide em dois caminhos possíveis de inferência: "
  "clássico e quântico. Os dois caminhos terminam na mesma API.")
figura(FIG / "arquitetura_end_to_end.png",
       caption="Figura 1. Fluxo da solução, do sensor até o dashboard.")

h2("2.1 Onde entra a parte quântica")
p("Antes de chegar em qualquer modelo, a leitura passa por uma janela de 6 minutos "
  "que vira 60 features estatísticas (média, desvio-padrão, RMS, curtose, entropia "
  "espectral e amplitude da FFT, para cada um dos 10 sensores). Isso roda sempre, "
  "pros dois modos. Depois:")
bullets([
    "<b>Modo clássico</b> (o que usamos por padrão): usa as 60 features direto — SVM "
    "RBF pra detectar anomalia, Random Forest pra prever manutenção.",
    "<b>Modo quântico</b> (opcional, pra comparar): reduz as 60 features pra 4 com "
    "PCA, normaliza entre -π e π, e classifica com QSVC ou VQC rodando no simulador "
    "do Qiskit (AerSimulator).",
])
p("Os dois modos devolvem a resposta no mesmo formato (rótulo, confiança, risco de "
  "falha, qual modelo foi usado e quanto tempo levou), então a API e o dashboard "
  "conseguem tratar os dois do mesmo jeito.")

h2("2.2 O que cada parte do projeto faz")
tabela(
    ["Parte", "Onde está no projeto", "O que faz"],
    [
        ["Ingestão", "api/main.py (POST /ingest, POST /predict)", "Recebe as leituras e guarda um buffer com as últimas 6 de cada equipamento"],
        ["Features", "services/feature_engineering.py", "Calcula as 60 features da janela; usado tanto no treino quanto na inferência"],
        ["Inferência híbrida", "services/inference_pipeline.py", "Roda o modelo clássico e/ou o quântico quando pedido"],
        ["Modelos", "models/train_models.py → models/artifacts/", "Treina e salva os 4 modelos (SVM, RF, QSVC, VQC) e as métricas"],
        ["API", "api/main.py", "Endpoints REST, com documentação automática em /docs"],
        ["Dashboard", "dashboard/streamlit_app.py", "Consome a API e mostra os indicadores, alertas e histórico"],
    ],
    col_widths=[3.2 * cm, 5.6 * cm, 7.5 * cm],
)
nota("Por que uma janela de 6 leituras e não uma só? Porque o pipeline do Sprint 2 "
     "calcula estatística em cima de um pedaço de tempo, não de uma leitura isolada "
     "(uma vibração que só sobe aos poucos, por exemplo, só aparece olhando várias "
     "leituras juntas). Se ainda não tem 6 leituras guardadas, a API devolve "
     "<font face='Courier'>status: aguardando_historico</font> em vez de arriscar um "
     "palpite.")
story.append(PageBreak())

# =====================================================================
# 3. PIPELINE E API
# =====================================================================
h1("3. Pipeline de inferência híbrida e API")
p("A classe <b>HybridInferencePipeline</b> (services/inference_pipeline.py) carrega "
  "os 4 modelos treinados e guarda, para cada equipamento, um buffer com as últimas "
  "6 leituras. Quando pedimos uma predição, ela monta as 60 features, roda o modelo "
  "escolhido (clássico, quântico ou os dois) e devolve o diagnóstico com rótulo, "
  "confiança (quando dá pra calcular), risco de falha e o tempo que a predição "
  "levou.")

h2("3.1 Os endpoints da API")
tabela(
    ["Endpoint", "Método", "Pra que serve"],
    [
        ["/predict", "POST", "Manda um conjunto de leituras (usa as últimas 6) e recebe o diagnóstico"],
        ["/ingest", "POST", "Manda uma leitura por vez, pra simular um sensor mandando dado em tempo real"],
        ["/predict/{equipamento_id}", "GET", "Pega o diagnóstico com o buffer atual (é o que o dashboard usa)"],
        ["/model-info", "GET", "Mostra as métricas de cada modelo treinado"],
        ["/health", "GET", "Confere se a API está no ar"],
    ],
    col_widths=[4.3 * cm, 2 * cm, 10 * cm],
)

h2("3.2 Exemplo de uso (testado de verdade)")
p("Pedido com uma janela de leitura estável (POST /predict, modelo=ambos):")
codigo(
    "curl -X POST http://localhost:8000/predict -H \"Content-Type: application/json\" -d "
    "'{\"equipamento_id\": \"motor_01\", \"modelo\": \"ambos\", \"leituras\": [ ... 6 leituras "
    "com tensao_v, corrente_a, temperatura_c, rotacao_rpm, vibracao_mm_s, pressao_bar, "
    "eficiencia_pct, thd_tensao_pct, thd_corrente_pct, corrente_partida_a ... ] }'"
)
p("Resposta que a gente recebeu de verdade (leitura estável → tudo normal):")
codigo(
    '{"status": "ok", "equipamento_id": "motor_01", '
    '"classico": {"anomalia": {"classe": 0, "rotulo": "normal", "confianca": 0.9969, '
    '"modelo": "classico_svm_rbf"}, "manutencao": {"classe": "normal", "confianca": 0.74, '
    '"modelo": "classico_random_forest"}, "risco_falha": 0.0896, "latencia_ms": 33.5}, '
    '"quantico": {"anomalia": {"classe": 0, "rotulo": "normal", "confianca": 0.8024, '
    '"modelo": "quantico_qsvc"}, "manutencao": {"classe": "alerta", "confianca": null, '
    '"modelo": "quantico_vqc"}, "risco_falha": 0.484, "latencia_ms": 2030.5}}'
)
p("A gente também testou com uma leitura simulando sobreaquecimento junto com "
  "sobrecarga de corrente (um dos cenários de falha do Sprint 2). O modo clássico "
  "acertou: identificou <b>anomalia</b> (confiança 0,80) e <b>manutenção crítica</b> "
  "(confiança 0,785, risco de falha 0,868), em só 24 ms. Isso mostra que o pipeline "
  "funciona não só quando está tudo bem, mas também detectando uma falha real.")

# =====================================================================
# 4. DASHBOARD
# =====================================================================
h1("4. Dashboard / Digital Twin")
p("O dashboard (dashboard/streamlit_app.py, feito com Streamlit) só consome a API — "
  "não tem nenhuma lógica de modelo rodando nele. Tem duas formas de mandar leitura: "
  "<b>simulação a partir do dataset</b> (reproduz o dataset sintético minuto a "
  "minuto, como se fosse um sensor de verdade mandando dado) e <b>leitura manual</b> "
  "(um formulário pra digitar valores e ver o diagnóstico na hora).")
bullets([
    "Mostra o resultado de anomalia e de manutenção (rótulo, confiança, qual modelo "
    "foi usado), do modo clássico e, se a pessoa quiser, do quântico também;",
    "Mostra o risco de falha em % e quanto tempo a predição levou;",
    "Tem gráfico de temperatura/vibração e de tensão/corrente com o histórico, além "
    "de uma tabela com as últimas leituras;",
    "Dá pra avançar a simulação (de 1 em 1 ou várias de uma vez), reiniciar o buffer "
    "e trocar entre modelo clássico/quântico na hora.",
])
figura(FIG / "dashboard_ambos.png",
       caption="Figura 2. Dashboard rodando de verdade: status da API online, diagnostico "
               "atual (anomalia normal, confianca 0,9992; manutencao normal, confianca "
               "0,94; risco de falha 9,8%) e o historico com o grafico de "
               "temperatura/vibracao populado com dados reais do dataset simulado.")
figura(FIG / "dashboard_anomalia.png",
       caption="Figura 3. Formulario de \"Leitura manual\" preenchido com valores de um "
               "cenario de sobreaquecimento (temperatura 81,5C, corrente 15,2A) pronto "
               "pra enviar — e assim que a gente testa um caso de anomalia direto pelo "
               "dashboard.")
p("Essas duas capturas foram tiradas com a API e o dashboard rodando de verdade "
  "(usamos o Playwright pra automatizar o navegador e gerar as imagens). O teste "
  "com uma leitura de anomalia parecida com essa, mostrado na secao 3.2, retornou "
  "anomalia detectada (confianca 0,80) e risco de falha 0,868 — feito direto pela "
  "API, com o mesmo tipo de leitura que o formulario da Figura 3 envia.")

story.append(PageBreak())

# =====================================================================
# 5. AVALIAÇÃO
# =====================================================================
h1("5. Avaliação da solução")
p("Treinamos e avaliamos os 4 modelos no mesmo dataset sintético "
  f"(10 sensores, {M['config']['total_registros_brutos']} registros → "
  f"{M['config']['total_janelas_dataset']} janelas de {M['config']['n_features_classicas']} "
  f"features, {M['config']['n_qubits']} qubits pro lado quântico). Os modelos "
  "clássicos treinaram com o dataset inteiro; os quânticos, porque custam muito mais "
  f"caro computacionalmente (o custo do QSVC cresce com o quadrado do número de "
  f"amostras), treinaram só com {M['config']['max_qml_train']} amostras e testaram "
  f"com {M['config']['max_qml_test']} — a mesma limitação que já tinha aparecido nos "
  "Sprints 1 e 2.")

figura(FIG / "acuracia_f1.png", caption="Figura 4. Acurácia e F1 de cada modelo, medidos aqui no Sprint 3.")
figura(FIG / "latencia_comparativa.png", caption="Figura 5. Tempo de resposta de cada modelo (escala logarítmica).")
figura(FIG / "tempo_treino.png", caption="Figura 6. Tempo de treino de cada modelo.")

h2("5.1 Tabela de métricas")
tabela(
    ["Cenário", "Modelo", "Acc", "Prec", "Recall", "F1", "Treino", "Tempo/predição"],
    [
        ["Anomalias", "SVM RBF (clássico)",
         f"{M['anomalias']['classico_svm_rbf']['acuracia']:.3f}",
         f"{M['anomalias']['classico_svm_rbf']['precisao']:.3f}",
         f"{M['anomalias']['classico_svm_rbf']['recall']:.3f}",
         f"{M['anomalias']['classico_svm_rbf']['f1']:.3f}",
         f"{M['anomalias']['classico_svm_rbf']['tempo_treinamento_s']:.2f}s",
         f"{M['anomalias']['classico_svm_rbf']['latencia_inferencia_ms']:.3f} ms"],
        ["Anomalias", "QSVC (quântico)",
         f"{M['anomalias']['quantico_qsvc']['acuracia']:.3f}",
         f"{M['anomalias']['quantico_qsvc']['precisao']:.3f}",
         f"{M['anomalias']['quantico_qsvc']['recall']:.3f}",
         f"{M['anomalias']['quantico_qsvc']['f1']:.3f}",
         f"{M['anomalias']['quantico_qsvc']['tempo_treinamento_s']:.1f}s",
         f"{M['anomalias']['quantico_qsvc']['latencia_inferencia_ms']:.1f} ms"],
        ["Manutenção", "Random Forest (clássico)",
         f"{M['manutencao']['classico_random_forest']['acuracia']:.3f}",
         f"{M['manutencao']['classico_random_forest']['precisao']:.3f}",
         f"{M['manutencao']['classico_random_forest']['recall']:.3f}",
         f"{M['manutencao']['classico_random_forest']['f1']:.3f}",
         f"{M['manutencao']['classico_random_forest']['tempo_treinamento_s']:.2f}s",
         f"{M['manutencao']['classico_random_forest']['latencia_inferencia_ms']:.3f} ms"],
        ["Manutenção", "VQC (quântico)",
         f"{M['manutencao']['quantico_vqc']['acuracia']:.3f}",
         f"{M['manutencao']['quantico_vqc']['precisao']:.3f}",
         f"{M['manutencao']['quantico_vqc']['recall']:.3f}",
         f"{M['manutencao']['quantico_vqc']['f1']:.3f}",
         f"{M['manutencao']['quantico_vqc']['tempo_treinamento_s']:.1f}s",
         f"{M['manutencao']['quantico_vqc']['latencia_inferencia_ms']:.2f} ms"],
    ],
    col_widths=[2.4 * cm, 4.1 * cm, 1.4 * cm, 1.4 * cm, 1.5 * cm, 1.3 * cm, 1.6 * cm, 2.7 * cm],
    font_size=7.6,
)

h2("5.2 O que os resultados mostram")
p("O QSVC ficou só chutando a classe mais comum na detecção de anomalia (F1 = 0,00) "
  "e o VQC teve acurácia de 0,23 na predição de manutenção — pior que chutar "
  "aleatoriamente entre 3 classes (que daria uns 0,33). Isso confirma o que o Sprint "
  "2 já tinha visto: com poucas amostras de treino (só 150, porque o QSVC fica muito "
  "caro de simular com mais dados) e dados com ruído, o modelo quântico não consegue "
  "aprender direito. Já os modelos clássicos foram bem (SVM RBF: acurácia 0,946, F1 "
  "0,867; Random Forest: acurácia 0,913, F1 0,900).")
p("No tempo de resposta a diferença é ainda maior: o QSVC levou 1.199 ms pra fazer "
  "uma predição, contra 0,12 ms do SVM — quase 10 mil vezes mais devagar. O VQC levou "
  "5,2 ms contra 0,80 ms do Random Forest. No treino também: o QSVC (77,5 s) e o VQC "
  "(43,2 s) demoraram muito mais que os clássicos, mesmo treinando com bem menos "
  "dados (150 amostras contra 3.896 do modelo clássico).")

h2("5.3 Limitações que encontramos")
bullets([
    "O QSVC fica caro demais de treinar com muitas amostras (o custo cresce com o "
    "quadrado do tamanho do dataset), então não dá pra treinar com o dataset inteiro "
    "num computador normal.",
    "O tempo de resposta do QSVC (mais de 1 segundo por predição) inviabiliza usar "
    "ele num sistema que precisa responder rápido.",
    "A confiança do modo quântico não é tão confiável quanto a do clássico: o QSVC "
    "usa uma aproximação (baseada na distância até a margem de decisão) e o VQC nem "
    "consegue calcular uma confiança contínua nessa configuração — isso já tinha sido "
    "apontado no Sprint 2.",
    "O dataset usado é sintético (gerado por código), não são dados reais da FORZY.",
])

story.append(PageBreak())

# =====================================================================
# 6. ROADMAP E GOVERNANÇA
# =====================================================================
h1("6. Roadmap de evolução quântica e governança")

h2("6.1 A gente usou simulador, não um computador quântico de verdade")
p("Em todos os três sprints, a parte quântica rodou em simulador do Qiskit "
  "(AerSimulator), nunca num computador quântico real. Um simulador não tem os "
  "erros que um chip de verdade tem (ruído, decoerência, erro de leitura). Ou seja, "
  "os resultados quânticos que a gente mostrou aqui são, na real, um cenário melhor "
  "do que aconteceria num hardware real.")

h2("6.2 Como os números mudaram nos três sprints")
tabela(
    ["Sprint", "Qubits", "Amostras (quântico)", "Acurácia clássico x quântico"],
    [
        ["Sprint 1 (5 sensores, 1.440 registros)", "3", "200", "SVM 0,968 x QSVC 0,977 (quântico ganhou)"],
        ["Sprint 2 (10 sensores, ~5.200 registros)", "4", "90–150", "RF 0,990 x QSVC 0,622–0,675"],
        ["Sprint 3 (esse relatório)", "4", "150", f"SVM {M['anomalias']['classico_svm_rbf']['acuracia']:.3f} x QSVC {M['anomalias']['quantico_qsvc']['acuracia']:.3f} (QSVC só chutou a classe mais comum)"],
    ],
    col_widths=[5.2 * cm, 1.6 * cm, 2.8 * cm, 6.1 * cm],
)
p("O que isso mostra: o ganho que o quântico teve no Sprint 1 não se manteve quando "
  "o dataset ficou maior e mais parecido com a realidade. É o contrário do que a "
  "gente esperaria se o modelo quântico tivesse alguma vantagem de verdade. O mais "
  "provável é que aquele resultado do Sprint 1 tenha sido só sorte de o kernel se "
  "ajustar bem a um dataset pequeno e limpo.")

h2("6.3 Por que ainda não dá pra usar hardware quântico real")
bullets([
    "Computadores quânticos de hoje têm bastante ruído (cada porta lógica erra "
    "cerca de 0,5% a 1% das vezes), e o circuito que usamos tem profundidade "
    "suficiente pra esse erro se acumular rápido;",
    "Rodar num provedor de nuvem quântica tem fila de espera, o que torna inviável "
    "usar isso num sistema que precisa responder rápido;",
    "Já é caro treinar com 150 amostras em simulador — em hardware real, com número "
    "de execuções (shots) limitado, seria pior ainda;",
    "Nos três sprints, nenhuma vez o modelo quântico compensou o custo extra em "
    "relação ao clássico, pra esse tipo de dado.",
])
p("O quântico só passaria a valer a pena se, ao mesmo tempo: existisse hardware com "
  "pouco erro e fila rápida disponível; a gente encontrasse evidência de que o "
  "kernel quântico enxerga algum padrão que o clássico não enxerga (o que não "
  "aconteceu até agora); ou faltassem dados rotulados pro modelo clássico treinar "
  "bem, o que também não é o nosso caso.")

h2("6.4 Próximos passos sugeridos")
tabela(
    ["Prazo", "O que fazer", "Como saber se deu certo"],
    [
        ["Curto prazo", "Testar de novo o Fourier Feature Map do Sprint 2 (que teve AUC 0,98, mas só com 24 amostras de teste) num teste maior", "Se não confirmar com mais de 500 amostras, descartar essa ideia"],
        ["Médio prazo", "Rodar o mesmo comparativo (clássico x híbrido x quântico) num hardware quântico real, não só no simulador", "O quântico real supera o clássico OU a fila fica rápida o suficiente"],
        ["Longo prazo", "Só voltar a usar QML se aparecer um problema da FORZY que combine melhor com computação quântica (tipo otimização, não classificação)", "Existir um problema que não seja só classificar dados em tabela"],
        ["Sempre", "Manter o modo quântico na API só como opção de comparação, nunca como padrão", "Até que os pontos acima sejam resolvidos"],
    ],
    col_widths=[2.3 * cm, 8.7 * cm, 4.7 * cm],
    font_size=7.8,
)

h2("6.5 Governança")
p("<b>Qualidade dos dados:</b> o dataset é sintético, criado pra seguir a "
  "especificação do Sprint 2 (ruído, drift do sensor, anomalias difíceis de "
  "detectar). Nenhum dado real da FORZY foi usado. Se um dia usar dado real, tem que "
  "validar a calibração dos sensores, detectar quando um sensor está desregulando e "
  "guardar de onde veio cada lote de dado usado no treino.")
p("<b>Dá pra saber por que o modelo decidiu algo:</b> toda resposta da API diz qual "
  "modelo gerou aquele resultado, a confiança (quando dá pra calcular) e quanto "
  "tempo levou. O endpoint /model-info mostra as métricas de cada modelo, então dá "
  "pra auditar a qualquer momento.")
p("<b>LGPD:</b> leitura de sensor de motor não é dado pessoal por si só. Só vira "
  "problema se o id do equipamento ou algum outro dado conseguir identificar o "
  "operador do turno — aí sim precisaria seguir a lei (avisar a finalidade, guardar "
  "só o necessário, ter prazo de retenção).")
p("<b>Responsabilidade sobre os alertas:</b> o risco de falha que a API devolve é "
  "só uma estimativa pra ajudar na decisão, não é uma ordem automática pra parar o "
  "equipamento — sempre precisa de alguém confirmando um alerta crítico. E como o "
  "modo quântico teve desempenho pior nos nossos testes (seção 5.2), <b>ele nunca "
  "deveria ser a única fonte de um alerta crítico</b>.")

story.append(PageBreak())

# =====================================================================
# 7. COMO EXECUTAR O PROJETO
# =====================================================================
h1("7. Como executar o projeto (passo a passo)")
p("Essa seção explica como rodar o projeto do zero: instalar as dependências, "
  "treinar os modelos, subir a API e o dashboard.")

h2("Passo 1 — Instalar o Python e as bibliotecas")
p("É preciso ter o Python 3 instalado. Depois, dentro da pasta do projeto "
  "(SPRINT3_FORZY_CQ_2TIAPY_Gertrudes), rodar:")
codigo("py -m pip install -r requirements.txt")
p("Isso instala tudo: pandas, scikit-learn, Qiskit, FastAPI, Streamlit, etc. Pode "
  "demorar alguns minutos na primeira vez.")

h2("Passo 2 — Gerar o dataset (opcional)")
p("O dataset já vem pronto na pasta data/, mas se quiser gerar de novo (com outros "
  "valores aleatórios):")
codigo("py data/gerar_dataset.py")

h2("Passo 3 — Treinar os modelos")
p("Esse passo treina os 4 modelos (SVM, Random Forest, QSVC e VQC) e salva tudo na "
  "pasta models/artifacts/. A parte quântica demora mais — o treino completo leva "
  "uns 2 a 5 minutos, porque simular circuito quântico é lento.")
codigo("py models/train_models.py")

h2("Passo 4 — Ligar a API")
p("Com um terminal aberto na pasta do projeto, rodar:")
codigo("py -m uvicorn api.main:app --reload --port 8000")
p("Se aparecer a mensagem \"Uvicorn running on http://127.0.0.1:8000\", a API está "
  "no ar. Pra ver a documentação com todos os endpoints e testar direto no "
  "navegador, é só abrir:")
codigo("http://localhost:8000/docs")
p("Deixa esse terminal aberto — a API precisa continuar rodando pro dashboard "
  "conseguir conversar com ela.")

h2("Passo 5 — Ligar o dashboard")
p("Abrir um <b>segundo</b> terminal (sem fechar o da API) e, na mesma pasta do "
  "projeto, rodar:")
codigo("py -m streamlit run dashboard/streamlit_app.py")
p("O Streamlit deve abrir sozinho no navegador; se não abrir, é só entrar em:")
codigo("http://localhost:8501")

h2("Passo 6 — Testar")
numerada([
    "No dashboard, confirme que aparece \"Status da API: online\" no menu lateral. "
    "Se aparecer offline, é porque o terminal da API (passo 4) não está rodando.",
    "Escolha \"Simulação (dataset)\" e clique em \"Avançar\" algumas vezes — o "
    "diagnóstico e o gráfico de histórico devem começar a aparecer depois de 6 "
    "leituras.",
    "Pra testar um caso de anomalia, escolha \"Leitura manual\" e coloque uma "
    "temperatura bem alta (por exemplo, 80) e uma corrente alta (por exemplo, 15) — "
    "o modelo deve indicar anomalia.",
    "Pra parar tudo, é só voltar nos dois terminais e apertar Ctrl+C.",
])
nota("Se der erro de porta ocupada (\"port already in use\"), é porque já tem algo "
     "rodando nela — feche o processo antigo ou troque a porta com --port 8001, por "
     "exemplo.")

# =====================================================================
# 8. CONCLUSÃO
# =====================================================================
h1("8. Conclusão")
p("Nesse Sprint 3 a gente conseguiu montar um sistema funcionando de ponta a ponta: "
  "recebe leitura de sensor, processa, roda o modelo (clássico ou quântico), e "
  "mostra o resultado num dashboard — tudo isso reaproveitando a arquitetura e os "
  "resultados que já tinham sido validados nos Sprints 1 e 2. O retreino que fizemos "
  "aqui, em cima de um dataset recriado seguindo a especificação do Sprint 2, "
  "confirma de novo a mesma conclusão: hoje em dia, simulando em computador comum, "
  "o modelo clássico é melhor e muito mais rápido que o quântico pros dois cenários "
  "do Digital Twin da FORZY. A parte quântica desse projeto vale como estudo e "
  "comparação, mas quem realmente roda em produção, pela API e pelo dashboard, é o "
  "modelo clássico.")

doc = SimpleDocTemplate(
    str(BASE / "Relatorio_Final_Sprint3_FORZY_QML.pdf"),
    pagesize=A4,
    topMargin=1.8 * cm, bottomMargin=1.8 * cm, leftMargin=1.8 * cm, rightMargin=1.8 * cm,
    title="Relatório Final - Sprint 3 - FORZY Digital Twin",
    author="Arthur Baptista dos Santos, João Pedro de Moura Dutra Franco, Nelson Félix Neto",
)
doc.build(story)
print(f"PDF gerado em {BASE / 'Relatorio_Final_Sprint3_FORZY_QML.pdf'}")
