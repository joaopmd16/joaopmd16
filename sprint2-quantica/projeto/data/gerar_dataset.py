"""
Sprint 3 - FORZY - Regeracao do dataset sintetico alinhado ao Sprint 2.

O Sprint 2 (ver SPRINT 2/SPRINT2_FORZY_CQ_2TIAP_GERTRUDES.pdf) estendeu o
dataset do Sprint 1 (5 sensores, 1.440 registros) para 10 sensores e ~5.200
registros, com ruido gaussiano (SNR 10-30 dB), drift termico, e 38 eventos de
anomalia multivariada (~19,9% das amostras) em 4 cenarios + variantes
"mascaradas". O notebook/gerador original do Sprint 2 nao estava disponivel
localmente (apenas o PDF do relatorio) -- este script reconstroi o dataset
seguindo fielmente essa especificacao para permitir a integracao real no
Sprint 3, documentando a decisao no Relatorio Final.

Saida: data/dataset_motor_forzy_sprint2.csv
"""
import numpy as np
import pandas as pd

RANDOM_STATE = 42
rng = np.random.default_rng(RANDOM_STATE)

CYCLE_OPERACAO_MIN = 480
CYCLE_PARADA_MIN = 60
CYCLE_LEN = CYCLE_OPERACAO_MIN + CYCLE_PARADA_MIN
TOTAL_MIN = 5200

# ---------------------------------------------------------------------
# Linha de base (operacao normal), replicando as faixas do Sprint 1 e
# estendendo para os 5 novos sinais descritos no Sprint 2.
# ---------------------------------------------------------------------
BASELINE = {
    "tensao_v": (220.0, 2.5),
    "corrente_a": (9.5, 0.5),
    "temperatura_c": (55.0, 3.0),
    "rotacao_rpm": (1750.0, 30.0),
    "vibracao_mm_s": (1.3, 0.2),
    "pressao_bar": (4.0, 0.3),
    "eficiencia_pct": (92.0, 1.5),
    "thd_tensao_pct": (2.5, 0.4),
    "thd_corrente_pct": (3.5, 0.6),
    "corrente_partida_a": (46.0, 3.0),
}
SENSORS = list(BASELINE.keys())
NOISY_SNR_SENSORS = ["temperatura_c", "corrente_a", "vibracao_mm_s"]

# cenarios: multiplicadores/offsets aplicados durante o evento (severidade 1.0 = tipico, mascarada usa 0.35)
SCENARIOS = {
    "anomalia_sobreaquecimento_sobrecarga": {
        "temperatura_c": ("add", 22.0), "corrente_a": ("add", 4.5), "eficiencia_pct": ("add", -6.0),
        "urgencia": "critico",
    },
    "anomalia_vibracao_queda_rotacao": {
        "vibracao_mm_s": ("mult", 3.2), "rotacao_rpm": ("add", -180.0), "pressao_bar": ("add", -0.6),
        "urgencia": "critico",
    },
    "anomalia_distorcao_harmonica": {
        "thd_tensao_pct": ("add", 4.5), "thd_corrente_pct": ("add", 6.0), "eficiencia_pct": ("add", -3.0),
        "urgencia": "alerta",
    },
    "anomalia_mascarada": {
        "temperatura_c": ("add", 6.0), "vibracao_mm_s": ("mult", 1.5), "thd_corrente_pct": ("add", 1.5),
        "urgencia": "alerta",
    },
}


def snr_noise(signal, snr_db):
    sig_power = np.mean(signal ** 2) + 1e-9
    noise_power = sig_power / (10 ** (snr_db / 10))
    return rng.normal(0.0, np.sqrt(noise_power), size=len(signal))


def gerar():
    n = TOTAL_MIN
    t = np.arange(n)
    timestamps = pd.date_range("2026-05-01", periods=n, freq="min")

    data = {s: np.full(n, BASELINE[s][0]) for s in SENSORS}
    for s in SENSORS:
        mu, sigma = BASELINE[s]
        data[s] = data[s] + rng.normal(0.0, sigma, size=n)

    ciclo_pos = t % CYCLE_LEN
    em_parada = ciclo_pos >= CYCLE_OPERACAO_MIN

    # regime de parada programada: rotacao/corrente/vibracao caem, temperatura relaxa
    data["rotacao_rpm"][em_parada] = rng.normal(20.0, 8.0, size=em_parada.sum())
    data["corrente_a"][em_parada] = rng.normal(0.6, 0.15, size=em_parada.sum())
    data["vibracao_mm_s"][em_parada] = rng.normal(0.15, 0.05, size=em_parada.sum())
    data["pressao_bar"][em_parada] = rng.normal(0.5, 0.1, size=em_parada.sum())
    data["temperatura_c"][em_parada] = 30.0 + (data["temperatura_c"][em_parada] - 30.0) * 0.3
    data["eficiencia_pct"][em_parada] = 0.0

    # drift termico gradual (desvio de calibracao do sensor), cumulativo ao longo da serie
    drift = np.linspace(0.0, 2.2, n)
    data["temperatura_c"] = data["temperatura_c"] + drift

    # ruido gaussiano controlado por SNR (10-30 dB, sorteado por trecho de 200 min)
    for s in NOISY_SNR_SENSORS:
        for start in range(0, n, 200):
            end = min(start + 200, n)
            snr_db = rng.uniform(10, 30)
            data[s][start:end] = data[s][start:end] + snr_noise(data[s][start:end], snr_db)

    padrao = np.array(["normal"] * n, dtype=object)
    anomalia = np.zeros(n, dtype=int)
    urgencia = np.array(["normal"] * n, dtype=object)

    # -------------------------------------------------------------
    # degradacao gradual: pré-alerta de manutencao sem anomalia confirmada
    # -------------------------------------------------------------
    op_windows = []
    start = None
    for i in range(n):
        if not em_parada[i] and start is None:
            start = i
        elif em_parada[i] and start is not None:
            op_windows.append((start, i))
            start = None
    if start is not None:
        op_windows.append((start, n))

    for (ws, we) in op_windows:
        if (we - ws) > 250 and rng.random() < 0.5:
            seg_len = rng.integers(150, min(280, we - ws))
            seg_start = rng.integers(ws, we - seg_len)
            seg_end = seg_start + seg_len
            ramp = np.linspace(0, 1, seg_len)
            data["temperatura_c"][seg_start:seg_end] += ramp * 4.0
            data["vibracao_mm_s"][seg_start:seg_end] += ramp * 0.6
            padrao[seg_start:seg_end] = "degradacao_gradual"
            urgencia[seg_start:seg_end] = "alerta"

    # -------------------------------------------------------------
    # eventos de anomalia multivariada (38 eventos, 12-45 min, ~19,9% das amostras)
    # -------------------------------------------------------------
    target_anom_rows = int(round(0.199 * n))
    scenario_names = list(SCENARIOS.keys())
    scenario_weights = [0.32, 0.28, 0.22, 0.18]
    used_rows = 0
    n_events = 0
    occupied = np.zeros(n, dtype=bool)
    occupied[em_parada] = True

    attempts = 0
    while used_rows < target_anom_rows and attempts < 2000:
        attempts += 1
        duration = int(rng.integers(12, 46))
        ws, we = op_windows[rng.integers(0, len(op_windows))]
        if (we - ws) <= duration:
            continue
        ev_start = int(rng.integers(ws, we - duration))
        ev_end = ev_start + duration
        if occupied[ev_start:ev_end].any():
            continue

        scenario = str(rng.choice(scenario_names, p=scenario_weights))
        spec = SCENARIOS[scenario]
        for sensor, val in spec.items():
            if sensor == "urgencia":
                continue
            kind, magnitude = val
            severity = rng.uniform(0.7, 1.0)
            if scenario == "anomalia_mascarada":
                severity *= 0.4
            if kind == "add":
                data[sensor][ev_start:ev_end] += magnitude * severity
            else:
                factor = 1.0 + (magnitude - 1.0) * severity
                data[sensor][ev_start:ev_end] *= factor

        padrao[ev_start:ev_end] = scenario
        anomalia[ev_start:ev_end] = 1
        urgencia[ev_start:ev_end] = spec["urgencia"]
        occupied[ev_start:ev_end] = True
        used_rows += duration
        n_events += 1

    print(f"Eventos de anomalia gerados: {n_events}, linhas anomalas: {used_rows} ({used_rows/n*100:.1f}%)")

    for s in SENSORS:
        data[s] = np.clip(data[s], a_min=0.0, a_max=None)

    df = pd.DataFrame(data)
    df.insert(0, "timestamp", timestamps)
    df["padrao_operacional"] = padrao
    df["anomalia"] = anomalia
    df["urgencia_manutencao"] = urgencia

    df[SENSORS] = df[SENSORS].round(3)
    return df


if __name__ == "__main__":
    df = gerar()
    out_path = __file__.replace("gerar_dataset.py", "dataset_motor_forzy_sprint2.csv")
    df.to_csv(out_path, index=False)
    print(f"Dataset salvo em {out_path} ({len(df)} linhas)")
    print(df["urgencia_manutencao"].value_counts())
    print(df["anomalia"].value_counts())
