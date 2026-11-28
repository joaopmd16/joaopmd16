"""
Sprint 3 - FORZY - Dashboard / Digital Twin visual (Streamlit)

Consome a API de predicao (api/main.py) e apresenta o estado do motor em
tempo quase real: indicadores dos sensores, alerta de anomalia, risco de
manutencao e historico. Pode operar em duas fontes de leitura:
  - "Simulacao (dataset)": reproduz o dataset sintetico do Sprint 3 minuto a
    minuto, como se fossem leituras chegando do OPC-UA/IoT do ativo FORZY.
  - "Leitura manual": o usuario digita uma leitura e ve o diagnostico na hora.

Executar com (a partir da pasta do projeto, com a API rodando em outra aba):
  py -m streamlit run dashboard/streamlit_app.py
"""
import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from services.feature_engineering import SENSORS, WINDOW  # noqa: E402

API_URL = os.environ.get("FORZY_API_URL", "http://localhost:8000")
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "dataset_motor_forzy_sprint2.csv"

st.set_page_config(page_title="FORZY Digital Twin", page_icon="🛠️", layout="wide")

SENSOR_LABELS = {
    "tensao_v": "Tensao (V)", "corrente_a": "Corrente (A)", "temperatura_c": "Temperatura (C)",
    "rotacao_rpm": "Rotacao (RPM)", "vibracao_mm_s": "Vibracao (mm/s)", "pressao_bar": "Pressao (bar)",
    "eficiencia_pct": "Eficiencia (%)", "thd_tensao_pct": "THD Tensao (%)",
    "thd_corrente_pct": "THD Corrente (%)", "corrente_partida_a": "Corrente partida (A)",
}

if "historico" not in st.session_state:
    st.session_state.historico = []
if "pos" not in st.session_state:
    st.session_state.pos = 0
if "equipamento_id" not in st.session_state:
    st.session_state.equipamento_id = "motor_01"


@st.cache_data
def carregar_dataset():
    return pd.read_csv(DATA_PATH)


def api_ok():
    try:
        r = requests.get(f"{API_URL}/health", timeout=2)
        return r.status_code == 200
    except requests.RequestException:
        return False


def enviar_leitura(equipamento_id, leitura: dict):
    try:
        r = requests.post(f"{API_URL}/ingest", json={"equipamento_id": equipamento_id, "leitura": leitura}, timeout=5)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        st.error(f"Falha ao contatar a API em {API_URL}: {e}")
        return None


def obter_diagnostico(equipamento_id, modelo):
    try:
        r = requests.get(f"{API_URL}/predict/{equipamento_id}", params={"modelo": modelo}, timeout=30)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        st.error(f"Falha ao obter diagnostico: {e}")
        return None


st.title("🛠️ FORZY Digital Twin — Monitoramento Hibrido (Classico + QML)")

with st.sidebar:
    st.header("Configuracao")
    st.text_input("URL da API", value=API_URL, key="api_url_display", disabled=True)
    ok = api_ok()
    st.markdown(f"**Status da API:** {'🟢 online' if ok else '🔴 offline'}")
    if not ok:
        st.warning(f"Inicie a API antes: `py -m uvicorn api.main:app --reload` (esperada em {API_URL})")

    equipamento_id = st.text_input("ID do equipamento", value=st.session_state.equipamento_id)
    st.session_state.equipamento_id = equipamento_id

    modelo = st.radio("Modelo de inferencia", ["classico", "quantico", "ambos"], index=0,
                       help="Classico = recomendado para producao (rapido). "
                            "Quantico = simulador Qiskit, mais lento, para comparacao.")

    st.divider()
    st.subheader("Fonte de leituras")
    fonte = st.radio("Fonte", ["Simulacao (dataset)", "Leitura manual"], label_visibility="collapsed")

st.caption(
    f"Janela de features: ultimas {WINDOW} leituras · Buffer atual do equipamento monitorado no lado da API."
)

col_status, col_hist = st.columns([1, 2])

if fonte == "Simulacao (dataset)":
    df = carregar_dataset()
    st.sidebar.divider()
    passo = st.sidebar.number_input("Avancar N leituras por clique", min_value=1, max_value=60, value=6)
    c1, c2, c3 = st.sidebar.columns(3)
    avancar = c1.button("▶ Avancar")
    auto = c2.checkbox("Auto")
    reiniciar = c3.button("⟲ Reiniciar")

    if reiniciar:
        st.session_state.pos = 0
        st.session_state.historico = []
        try:
            requests.delete(f"{API_URL}/buffer/{equipamento_id}", timeout=3)
        except requests.RequestException:
            pass

    if avancar or auto:
        for _ in range(passo):
            if st.session_state.pos >= len(df):
                break
            row = df.iloc[st.session_state.pos]
            leitura = {s: float(row[s]) for s in SENSORS}
            enviar_leitura(equipamento_id, leitura)
            st.session_state.historico.append({"timestamp": row["timestamp"], **leitura,
                                                "anomalia_real": int(row["anomalia"]),
                                                "urgencia_real": row["urgencia_manutencao"]})
            st.session_state.pos += 1

    diagnostico = obter_diagnostico(equipamento_id, modelo)

    if auto:
        time.sleep(1.2)
        st.rerun()
else:
    st.subheader("Leitura manual")
    with st.form("leitura_manual"):
        vals = {}
        cols = st.columns(5)
        defaults = {"tensao_v": 220.0, "corrente_a": 9.5, "temperatura_c": 55.0, "rotacao_rpm": 1750.0,
                    "vibracao_mm_s": 1.3, "pressao_bar": 4.0, "eficiencia_pct": 92.0, "thd_tensao_pct": 2.5,
                    "thd_corrente_pct": 3.5, "corrente_partida_a": 46.0}
        for i, s in enumerate(SENSORS):
            with cols[i % 5]:
                vals[s] = st.number_input(SENSOR_LABELS[s], value=defaults[s], key=f"manual_{s}")
        enviado = st.form_submit_button("Enviar leitura")
    if enviado:
        enviar_leitura(equipamento_id, vals)
        st.session_state.historico.append({"timestamp": pd.Timestamp.now().isoformat(), **vals,
                                            "anomalia_real": None, "urgencia_real": None})
    diagnostico = obter_diagnostico(equipamento_id, modelo)

with col_status:
    st.subheader("Diagnostico atual")
    if diagnostico is None:
        st.info("Sem resposta da API ainda.")
    elif diagnostico.get("status") == "aguardando_historico":
        n = diagnostico["leituras_no_buffer"]
        st.warning(f"Aguardando historico: {n}/{WINDOW} leituras no buffer. Envie mais leituras.")
        st.progress(n / WINDOW)
    else:
        def render_bloco(bloco, titulo):
            st.markdown(f"**{titulo}**")
            anom = bloco["anomalia"]
            manut = bloco["manutencao"]
            cor = "🟢" if anom["rotulo"] == "normal" else "🔴"
            st.markdown(f"{cor} Anomalia: **{anom['rotulo']}** "
                        f"(confianca: {anom['confianca'] if anom['confianca'] is not None else 'N/D'}) "
                        f"— modelo: `{anom['modelo']}`")
            cor_manut = {"normal": "🟢", "alerta": "🟡", "critico": "🔴"}.get(manut["classe"], "⚪")
            st.markdown(f"{cor_manut} Manutencao: **{manut['classe']}** "
                        f"(confianca: {manut['confianca'] if manut['confianca'] is not None else 'N/D'}) "
                        f"— modelo: `{manut['modelo']}`")
            st.metric("Risco de falha", f"{bloco['risco_falha']*100:.1f}%")
            st.caption(f"Latencia de inferencia: {bloco['latencia_ms']} ms")

        if "classico" in diagnostico:
            render_bloco(diagnostico["classico"], "Modo classico")
        if "quantico" in diagnostico:
            st.divider()
            render_bloco(diagnostico["quantico"], "Modo quantico (simulador)")

with col_hist:
    st.subheader("Historico de leituras")
    if st.session_state.historico:
        hist_df = pd.DataFrame(st.session_state.historico[-200:])
        tabs = st.tabs(["Temperatura / Vibracao", "Tensao / Corrente", "Tabela"])
        with tabs[0]:
            st.line_chart(hist_df.set_index("timestamp")[["temperatura_c", "vibracao_mm_s"]])
        with tabs[1]:
            st.line_chart(hist_df.set_index("timestamp")[["tensao_v", "corrente_a"]])
        with tabs[2]:
            st.dataframe(hist_df.tail(30), use_container_width=True)
    else:
        st.info("Nenhuma leitura enviada ainda nesta sessao.")

st.divider()
with st.expander("Sobre este Digital Twin"):
    st.markdown(
        "Este dashboard consome a API de predicao hibrida (FastAPI) que combina "
        "um modelo classico (SVM RBF / Random Forest) e um modelo quantico "
        "(QSVC / VQC, Qiskit AerSimulator) treinados sobre o mesmo pipeline de "
        "features validado no Sprint 2 (janela deslizante de 6 leituras, 60 "
        "features estatisticas/espectrais, PCA para 4 qubits). Consulte "
        "`docs/roadmap_governanca.md` para as limitacoes de latencia e custo do "
        "modo quantico."
    )
