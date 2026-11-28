"""Tira screenshots reais do dashboard rodando (Streamlit) usando Playwright.
Pre-requisito: a API (porta 8000) e o dashboard (porta 8501) precisam estar rodando.
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

FIG_DIR = Path(__file__).resolve().parent / "figuras"
FIG_DIR.mkdir(exist_ok=True)
URL = "http://localhost:8501"


def main():
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1360, "height": 1000})
        page.goto(URL, wait_until="networkidle")
        page.wait_for_timeout(1500)

        reiniciar = page.get_by_role("button", name="Reiniciar")
        if reiniciar.count():
            reiniciar.click()
            page.wait_for_timeout(4000)

        # --- Captura 1: estado normal (6 leituras, modo classico) ---
        avancar = page.get_by_role("button", name="Avancar")
        avancar.click()
        page.wait_for_timeout(4000)
        for tentativa in range(6):
            if page.locator("text=Temperatura / Vibracao").count() > 0:
                break
            print(f"tentativa {tentativa}: historico ainda vazio, esperando mais...")
            page.wait_for_timeout(2000)
        print("estado 1 pronto:", page.locator("text=Risco de falha").count(),
              "historico:", page.locator("text=Temperatura / Vibracao").count())
        page.wait_for_timeout(1000)
        page.screenshot(path=str(FIG_DIR / "dashboard_normal.png"), full_page=True)
        print("Salvo dashboard_normal.png")

        # --- Captura 2: modo "ambos" (classico + quantico lado a lado) ---
        page.get_by_text("ambos", exact=True).click()
        page.wait_for_timeout(3000)
        avancar = page.get_by_role("button", name="Avancar")
        avancar.click()
        page.wait_for_timeout(5000)
        for tentativa in range(8):
            if page.locator("text=Modo quantico").count() > 0:
                break
            print(f"tentativa {tentativa}: modo quantico ainda nao apareceu, esperando mais...")
            page.wait_for_timeout(2000)
        print("estado 2 pronto:", page.locator("text=Modo quantico").count())
        page.wait_for_timeout(1000)
        page.screenshot(path=str(FIG_DIR / "dashboard_ambos.png"), full_page=True)
        print("Salvo dashboard_ambos.png")

        # --- Captura 3: leitura manual simulando uma anomalia ---
        page.get_by_text("classico", exact=True).click()
        page.wait_for_timeout(3000)

        page.get_by_text("Leitura manual", exact=True).click()
        page.wait_for_timeout(2500)

        campos_anomalia = {
            "Tensao (V)": "218.0",
            "Corrente (A)": "15.2",
            "Temperatura (C)": "81.5",
            "Rotacao (RPM)": "1720",
            "Vibracao (mm/s)": "1.45",
            "Pressao (bar)": "3.75",
            "Eficiencia (%)": "83.5",
            "THD Tensao (%)": "2.7",
            "THD Corrente (%)": "3.9",
            "Corrente partida (A)": "46.3",
        }
        for label, valor in campos_anomalia.items():
            page.get_by_label(label, exact=True).fill(valor)
        page.wait_for_timeout(500)

        page.get_by_role("button", name="Enviar leitura").click()
        page.wait_for_timeout(4000)
        for tentativa in range(8):
            if page.locator("text=classico_svm_rbf").count() > 0 and page.locator("text=Modo quantico").count() == 0:
                break
            print(f"tentativa {tentativa}: estado ainda nao consistente, esperando mais...")
            page.wait_for_timeout(2000)
        print("estado 3 pronto:", page.locator("text=classico_svm_rbf").count(),
              "quantico residual:", page.locator("text=Modo quantico").count())
        page.wait_for_timeout(1000)
        page.screenshot(path=str(FIG_DIR / "dashboard_anomalia.png"), full_page=True)
        print("Salvo dashboard_anomalia.png")

        browser.close()


if __name__ == "__main__":
    main()
