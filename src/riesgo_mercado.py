"""
riesgo_mercado.py
-----------------
Medición de riesgo de mercado y optimización de un portafolio de
inversión multiactivo.

Etapas:
  1. Rendimientos y estadística descriptiva (media, volatilidad,
     asimetría, curtosis, correlaciones).
  2. Valor en Riesgo (VaR) y VaR Condicional (CVaR / Expected Shortfall)
     a 1 día con cuatro metodologías:
        - Simulación histórica
        - Paramétrico normal (varianza-covarianza)
        - Paramétrico con expansión de Cornish-Fisher
        - Simulación Monte Carlo
  3. Backtesting del VaR con ventana móvil y prueba de Kupiec (POF).
  4. Descomposición del riesgo por activo (VaR por componente).
  5. Optimización media-varianza de Markowitz: frontera eficiente,
     portafolio de mínima varianza y portafolio de máximo Sharpe.

Uso:
    python src/riesgo_mercado.py
    python src/riesgo_mercado.py --monto 25000000 --rf 0.06

Salidas:
    resultados/*.csv   tablas numéricas
    figures/*.png      gráficas del análisis
"""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from scipy import optimize, stats

from estilo import (CIRUELA, CHICLE, FRAMBUESA, GRIS, PALO_ROSA, ROSA, RUBOR,
                    VINO, aplicar_estilo)

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data"
FIGURAS = RAIZ / "figures"
RESULTADOS = RAIZ / "resultados"

DIAS_ANIO = 252
VENTANA = 250          # ventana móvil para backtesting (≈ 1 año bursátil)
N_SIM = 100_000        # escenarios Monte Carlo
SEMILLA = 7

# Portafolio base (política de inversión inicial)
PESOS_BASE = {"IPC_Mexico": 0.25, "SP500_USD": 0.20, "Bonos_M_10A": 0.30,
              "Oro": 0.10, "FIBRAS": 0.15}

ETIQUETAS = {"IPC_Mexico": "IPC México", "SP500_USD": "S&P 500",
             "Bonos_M_10A": "Bonos M 10A", "Oro": "Oro", "FIBRAS": "FIBRAS"}


# ---------------------------------------------------------------------------
# 1. Datos y rendimientos
# ---------------------------------------------------------------------------
def cargar_rendimientos() -> tuple[pd.DataFrame, pd.DataFrame]:
    precios = pd.read_csv(DATOS / "precios_activos.csv", index_col="fecha", parse_dates=True)
    rend = precios.pct_change().dropna()   # rendimientos aritméticos diarios
    return precios, rend


def estadistica_descriptiva(rend: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame({
        "rend_anual": rend.mean() * DIAS_ANIO,
        "vol_anual": rend.std() * np.sqrt(DIAS_ANIO),
        "asimetria": rend.skew(),
        "exceso_curtosis": rend.kurt(),
        "peor_dia": rend.min(),
        "mejor_dia": rend.max(),
    })


# ---------------------------------------------------------------------------
# 2. VaR y CVaR
# ---------------------------------------------------------------------------
def var_historico(r: np.ndarray, alpha: float) -> tuple[float, float]:
    """VaR y CVaR por simulación histórica (pérdidas en positivo)."""
    q = np.quantile(r, 1 - alpha)
    return -q, -r[r <= q].mean()


def var_normal(mu: float, sigma: float, alpha: float) -> tuple[float, float]:
    """VaR y CVaR bajo normalidad: VaR = -(mu + z*sigma)."""
    z = stats.norm.ppf(1 - alpha)
    cvar = -(mu - sigma * stats.norm.pdf(z) / (1 - alpha))
    return -(mu + z * sigma), cvar


def var_cornish_fisher(r: np.ndarray, alpha: float) -> float:
    """VaR con cuantil ajustado por asimetría (S) y exceso de curtosis (K)."""
    z = stats.norm.ppf(1 - alpha)
    S, K = stats.skew(r), stats.kurtosis(r)
    z_cf = (z + (z**2 - 1) * S / 6 + (z**3 - 3 * z) * K / 24
            - (2 * z**3 - 5 * z) * S**2 / 36)
    return -(r.mean() + z_cf * r.std(ddof=1))


def var_monte_carlo(rend: pd.DataFrame, w: np.ndarray, alpha: float) -> tuple[float, float]:
    """Simula rendimientos conjuntos con la media y covarianza muestrales."""
    rng = np.random.default_rng(SEMILLA)
    sims = rng.multivariate_normal(rend.mean().to_numpy(), rend.cov().to_numpy(), size=N_SIM)
    return var_historico(sims @ w, alpha)


def tabla_var(rend: pd.DataFrame, w: np.ndarray, monto: float) -> pd.DataFrame:
    rp = rend.to_numpy() @ w
    mu, sigma = rp.mean(), rp.std(ddof=1)
    filas = []
    for alpha in (0.95, 0.99):
        h = var_historico(rp, alpha)
        n = var_normal(mu, sigma, alpha)
        mc = var_monte_carlo(rend, w, alpha)
        cf = var_cornish_fisher(rp, alpha)
        for metodo, var, cvar in [("Histórico", *h), ("Normal", *n),
                                  ("Cornish-Fisher", cf, np.nan), ("Monte Carlo", *mc)]:
            filas.append({"confianza": f"{alpha:.0%}", "metodo": metodo,
                          "VaR_%": var * 100, "CVaR_%": cvar * 100,
                          "VaR_MXN": var * monto, "CVaR_MXN": cvar * monto})
    return pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# 3. Backtesting
# ---------------------------------------------------------------------------
def kupiec(excepciones: int, n: int, alpha: float) -> tuple[float, float]:
    """
    Prueba de proporción de fallas de Kupiec (1995).
    H0: la tasa observada de excepciones es igual a 1 - alpha.
    LR ~ chi2(1).
    """
    p = 1 - alpha
    x = excepciones
    phat = x / n
    if x == 0:
        lr = -2 * (n * np.log(1 - p))
    else:
        lr = -2 * ((n - x) * np.log(1 - p) + x * np.log(p)
                   - (n - x) * np.log(1 - phat) - x * np.log(phat))
    return lr, 1 - stats.chi2.cdf(lr, df=1)


def backtesting(rp: pd.Series) -> tuple[pd.DataFrame, pd.DataFrame]:
    hist = {a: rp.rolling(VENTANA).quantile(1 - a).shift(1) * -1 for a in (0.95, 0.99)}
    norm = {a: -(rp.rolling(VENTANA).mean() + stats.norm.ppf(1 - a) * rp.rolling(VENTANA).std()).shift(1)
            for a in (0.95, 0.99)}
    serie = pd.DataFrame({"rend": rp,
                          "VaR95_hist": hist[0.95], "VaR99_hist": hist[0.99],
                          "VaR95_normal": norm[0.95], "VaR99_normal": norm[0.99]}).dropna()
    filas = []
    for col in ["VaR95_hist", "VaR99_hist", "VaR95_normal", "VaR99_normal"]:
        alpha = 0.95 if "95" in col else 0.99
        exc = int((serie["rend"] < -serie[col]).sum())
        n = len(serie)
        lr, pv = kupiec(exc, n, alpha)
        filas.append({"modelo": col, "observaciones": n, "excepciones": exc,
                      "esperadas": round(n * (1 - alpha), 1), "tasa_obs_%": 100 * exc / n,
                      "LR_kupiec": lr, "p_valor": pv,
                      "decision_5%": "No se rechaza" if pv > 0.05 else "Se rechaza"})
    return serie, pd.DataFrame(filas)


# ---------------------------------------------------------------------------
# 4. Contribución al riesgo
# ---------------------------------------------------------------------------
def contribucion_riesgo(cov: np.ndarray, w: np.ndarray, nombres) -> pd.DataFrame:
    sigma_p = np.sqrt(w @ cov @ w)
    marginal = cov @ w / sigma_p
    componente = w * marginal
    return pd.DataFrame({"peso_%": w * 100,
                         "contribucion_riesgo_%": componente / sigma_p * 100},
                        index=nombres)


# ---------------------------------------------------------------------------
# 5. Markowitz
# ---------------------------------------------------------------------------
def optimizar(mu: np.ndarray, cov: np.ndarray, rf: float):
    k = len(mu)
    limites = [(0, 1)] * k                        # sin ventas en corto
    suma_uno = {"type": "eq", "fun": lambda w: w.sum() - 1}
    w0 = np.full(k, 1 / k)
    vol = lambda w: np.sqrt(w @ cov @ w)

    minvar = optimize.minimize(vol, w0, bounds=limites, constraints=[suma_uno], method="SLSQP").x
    sharpe_neg = lambda w: -(w @ mu - rf) / vol(w)
    maxsh = optimize.minimize(sharpe_neg, w0, bounds=limites, constraints=[suma_uno], method="SLSQP").x

    objetivos = np.linspace(minvar @ mu, mu.max(), 60)
    frontera = []
    for m in objetivos:
        res = optimize.minimize(vol, w0, bounds=limites, method="SLSQP",
                                constraints=[suma_uno, {"type": "eq", "fun": lambda w, m=m: w @ mu - m}])
        if res.success:
            frontera.append((vol(res.x), m))
    return minvar, maxsh, np.array(frontera)


# ---------------------------------------------------------------------------
# 6. Gráficas
# ---------------------------------------------------------------------------
def graficar(precios, rend, w, serie_bt, mu_a, cov_a, minvar, maxsh, frontera, rf, contrib):
    FIGURAS.mkdir(exist_ok=True)
    nombres = [ETIQUETAS[c] for c in rend.columns]
    colores = [ROSA, CIRUELA, FRAMBUESA, GRIS, PALO_ROSA]

    # Fig 1. Desempeño histórico
    fig, ax = plt.subplots()
    base100 = precios / precios.iloc[0] * 100
    for c, col in zip(base100.columns, colores):
        ax.plot(base100.index, base100[c], color=col, lw=1.5, label=ETIQUETAS[c])
    ax.axvspan(pd.Timestamp("2020-03-01"), pd.Timestamp("2020-04-30"), color=RUBOR, zorder=0)
    ax.text(pd.Timestamp("2020-03-05"), ax.get_ylim()[1] * 0.97, "Estrés\n2020", color=CIRUELA, fontsize=8.5, va="top")
    ax.set_title("Desempeño de los activos (base 100)")
    ax.legend(ncol=5, loc="upper left", bbox_to_anchor=(0, -0.08))
    fig.savefig(FIGURAS / "fig01_desempeno_activos.png")
    plt.close(fig)

    # Fig 2. Matriz de correlación
    cmap = LinearSegmentedColormap.from_list("rosas", ["#FFFFFF", PALO_ROSA, FRAMBUESA, VINO])
    corr = rend.corr().to_numpy()
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    im = ax.imshow(corr, cmap=cmap, vmin=0, vmax=1)
    ax.set_xticks(range(len(nombres)), nombres, rotation=35, ha="right")
    ax.set_yticks(range(len(nombres)), nombres)
    ax.grid(False)
    for i in range(len(nombres)):
        for j in range(len(nombres)):
            ax.text(j, i, f"{corr[i, j]:.2f}", ha="center", va="center",
                    color="white" if corr[i, j] > 0.55 else CIRUELA, fontsize=9.5)
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title("Matriz de correlación de rendimientos diarios")
    fig.savefig(FIGURAS / "fig02_correlaciones.png")
    plt.close(fig)

    # Fig 3. Distribución del rendimiento del portafolio con VaR/CVaR
    rp = rend.to_numpy() @ w
    fig, ax = plt.subplots()
    ax.hist(rp * 100, bins=90, density=True, color=PALO_ROSA, edgecolor="white", label="Rendimientos observados")
    xs = np.linspace(rp.min(), rp.max(), 400)
    ax.plot(xs * 100, stats.norm.pdf(xs, rp.mean(), rp.std()) / 100, color=VINO, lw=1.6, label="Ajuste normal")
    v95, c95 = var_historico(rp, 0.95)
    v99, c99 = var_historico(rp, 0.99)
    for val, txt, col, ls in [(v95, "VaR 95%", ROSA, "--"), (v99, "VaR 99%", FRAMBUESA, "--"),
                              (c99, "CVaR 99%", VINO, ":")]:
        ax.axvline(-val * 100, color=col, ls=ls, lw=1.6, label=f"{txt}: {-val:.2%}")
    ax.set_xlim(np.quantile(rp, 0.0005) * 100 * 1.1, np.quantile(rp, 0.9995) * 100 * 1.1)
    ax.set_title("Distribución del rendimiento diario del portafolio")
    ax.set_xlabel("Rendimiento diario (%)")
    ax.set_ylabel("Densidad")
    ax.legend()
    fig.savefig(FIGURAS / "fig03_distribucion_var.png")
    plt.close(fig)

    # Fig 4. Backtesting
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(serie_bt.index, serie_bt["rend"] * 100, color=GRIS, width=1.0, alpha=0.6, label="Rendimiento diario")
    ax.plot(serie_bt.index, -serie_bt["VaR99_hist"] * 100, color=FRAMBUESA, lw=1.5, label="-VaR 99% histórico")
    ax.plot(serie_bt.index, -serie_bt["VaR99_normal"] * 100, color=VINO, lw=1.2, ls="--", label="-VaR 99% normal")
    exc = serie_bt[serie_bt["rend"] < -serie_bt["VaR99_hist"]]
    ax.scatter(exc.index, exc["rend"] * 100, color=ROSA, s=26, zorder=5, edgecolor=VINO,
               label=f"Excepciones VaR hist. ({len(exc)})")
    ax.set_title("Backtesting del VaR 99% con ventana móvil de 250 días")
    ax.set_ylabel("Rendimiento (%)")
    ax.legend(ncol=2, loc="lower right")
    fig.savefig(FIGURAS / "fig04_backtesting.png")
    plt.close(fig)

    # Fig 5. Frontera eficiente
    fig, ax = plt.subplots()
    vol = lambda x: np.sqrt(x @ cov_a @ x)
    ax.plot(frontera[:, 0] * 100, frontera[:, 1] * 100, color=FRAMBUESA, lw=2.4, label="Frontera eficiente")
    for k, n in enumerate(nombres):
        ax.scatter(np.sqrt(cov_a[k, k]) * 100, mu_a[k] * 100, color=GRIS, s=40, zorder=4)
        ax.annotate(n, (np.sqrt(cov_a[k, k]) * 100, mu_a[k] * 100), xytext=(6, 2),
                    textcoords="offset points", fontsize=8.5, color=CIRUELA)
    s_max = vol(maxsh)
    xs = np.linspace(0, frontera[:, 0].max() * 1.05, 50)
    ax.plot(xs * 100, (rf + (maxsh @ mu_a - rf) / s_max * xs) * 100, color=GRIS, ls=":", lw=1.3,
            label="Línea del mercado de capitales")
    for pw, lab, col, mk in [(minvar, "Mínima varianza", VINO, "D"), (maxsh, "Máximo Sharpe", ROSA, "*"),
                             (w, "Portafolio base", CHICLE, "o")]:
        ax.scatter(vol(pw) * 100, pw @ mu_a * 100, color=col, s=150 if mk == "*" else 70, marker=mk,
                   edgecolor="white", zorder=6, label=lab)
    ax.set_xlim(0, None)
    ax.set_title("Frontera eficiente de Markowitz (sin ventas en corto)")
    ax.set_xlabel("Volatilidad anual (%)")
    ax.set_ylabel("Rendimiento esperado anual (%)")
    ax.legend(loc="lower right")
    fig.savefig(FIGURAS / "fig05_frontera_eficiente.png")
    plt.close(fig)

    # Fig 6. Peso vs contribución al riesgo
    fig, ax = plt.subplots()
    x = np.arange(len(nombres))
    ax.bar(x - 0.2, contrib["peso_%"], width=0.4, color=PALO_ROSA, label="Peso en el portafolio")
    ax.bar(x + 0.2, contrib["contribucion_riesgo_%"], width=0.4, color=FRAMBUESA, label="Contribución al riesgo")
    ax.set_xticks(x, nombres)
    ax.set_ylabel("%")
    ax.set_title("Peso vs. contribución al riesgo (portafolio base)")
    ax.legend()
    ax.grid(axis="x", visible=False)
    fig.savefig(FIGURAS / "fig06_contribucion_riesgo.png")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 7. Programa principal
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="VaR, CVaR y optimización de portafolios")
    parser.add_argument("--monto", type=float, default=10_000_000, help="Valor del portafolio en MXN")
    parser.add_argument("--rf", type=float, default=0.05, help="Tasa libre de riesgo anual")
    args = parser.parse_args()

    aplicar_estilo()
    RESULTADOS.mkdir(exist_ok=True)
    precios, rend = cargar_rendimientos()
    w = np.array([PESOS_BASE[c] for c in rend.columns])

    desc = estadistica_descriptiva(rend)
    var_tab = tabla_var(rend, w, args.monto)
    rp = pd.Series(rend.to_numpy() @ w, index=rend.index, name="portafolio")
    serie_bt, kup = backtesting(rp)
    contrib = contribucion_riesgo(rend.cov().to_numpy(), w, [ETIQUETAS[c] for c in rend.columns])

    mu_a = rend.mean().to_numpy() * DIAS_ANIO
    cov_a = rend.cov().to_numpy() * DIAS_ANIO
    minvar, maxsh, frontera = optimizar(mu_a, cov_a, args.rf)
    vol = lambda x: np.sqrt(x @ cov_a @ x)
    port = pd.DataFrame({"Base": w, "Mínima varianza": minvar, "Máximo Sharpe": maxsh},
                        index=[ETIQUETAS[c] for c in rend.columns]) * 100
    metricas = pd.DataFrame({k: [p @ mu_a * 100, vol(p) * 100, (p @ mu_a - args.rf) / vol(p)]
                             for k, p in {"Base": w, "Mínima varianza": minvar, "Máximo Sharpe": maxsh}.items()},
                            index=["Rendimiento %", "Volatilidad %", "Sharpe"])

    desc.round(6).to_csv(RESULTADOS / "estadistica_descriptiva.csv")
    var_tab.round(4).to_csv(RESULTADOS / "var_cvar.csv", index=False)
    kup.round(4).to_csv(RESULTADOS / "backtesting_kupiec.csv", index=False)
    contrib.round(3).to_csv(RESULTADOS / "contribucion_riesgo.csv")
    pd.concat([port, metricas]).round(4).to_csv(RESULTADOS / "portafolios_optimos.csv")

    graficar(precios, rend, w, serie_bt, mu_a, cov_a, minvar, maxsh, frontera, args.rf, contrib)

    pd.options.display.float_format = "{:,.4f}".format
    print(f"\n=== Riesgo de mercado | portafolio de ${args.monto:,.0f} MXN ===\n")
    print("Estadística descriptiva (anualizada):\n", desc.to_string(), "\n")
    print("VaR y CVaR a 1 día:\n", var_tab.to_string(index=False), "\n")
    print("Backtesting (Kupiec):\n", kup.to_string(index=False), "\n")
    print("Contribución al riesgo:\n", contrib.to_string(), "\n")
    print("Portafolios (pesos % y métricas):\n", pd.concat([port, metricas]).to_string())
    print("\nArchivos generados en resultados/ y figures/")


if __name__ == "__main__":
    matplotlib.use("Agg")  # backend sin ventana: funciona en cualquier equipo/servidor
    main()
