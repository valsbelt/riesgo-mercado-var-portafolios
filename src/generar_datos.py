"""
generar_datos.py
----------------
Genera data/precios_activos.csv: precios diarios de cierre (2019-2024) de
cinco clases de activos representativas de un portafolio institucional
mexicano.

Los rendimientos se simulan con una distribución t de Student
multivariada (colas pesadas, como en los mercados reales) y una matriz de
correlación calibrada a relaciones típicas entre clases de activos.
Además se incluye un episodio de estrés (mar-abr 2020) con volatilidad
triplicada para reproducir el comportamiento observado en crisis.

Para trabajar con precios REALES de mercado, consulte la sección
"Datos reales" del README (descarga con yfinance).

Uso:
    python src/generar_datos.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "data"
SEMILLA = 357  # semilla fija: resultados reproducibles

ACTIVOS = ["IPC_Mexico", "SP500_USD", "Bonos_M_10A", "Oro", "FIBRAS"]
# Rendimiento y volatilidad anuales esperados por clase de activo
MU = np.array([0.08, 0.10, 0.075, 0.06, 0.07])
SIGMA = np.array([0.18, 0.17, 0.07, 0.15, 0.22])
CORR = np.array([
    [1.00, 0.55, 0.20, 0.05, 0.60],
    [0.55, 1.00, 0.10, 0.05, 0.40],
    [0.20, 0.10, 1.00, 0.25, 0.30],
    [0.05, 0.05, 0.25, 1.00, 0.05],
    [0.60, 0.40, 0.30, 0.05, 1.00],
])
PRECIO_INICIAL = np.array([42_000.0, 2_500.0, 100.0, 1_280.0, 25.0])
GRADOS_LIBERTAD = 5
DIAS_ANIO = 252


def simular_precios() -> pd.DataFrame:
    rng = np.random.default_rng(SEMILLA)
    fechas = pd.bdate_range("2019-01-02", "2024-12-31")
    n, k = len(fechas), len(ACTIVOS)

    # t multivariada: Z ~ N(0, R), W ~ chi2(nu)/nu, X = Z / sqrt(W)
    L = np.linalg.cholesky(CORR)
    z = rng.standard_normal((n, k)) @ L.T
    w = rng.chisquare(GRADOS_LIBERTAD, size=(n, 1)) / GRADOS_LIBERTAD
    t = z / np.sqrt(w)
    t *= np.sqrt((GRADOS_LIBERTAD - 2) / GRADOS_LIBERTAD)  # varianza unitaria

    # Régimen de volatilidad: estrés en marzo-abril de 2020
    escala = np.ones((n, 1))
    estres = (fechas >= "2020-03-01") & (fechas <= "2020-04-30")
    escala[estres] = 3.0
    sigma_d = SIGMA / np.sqrt(DIAS_ANIO)
    mu_d = MU / DIAS_ANIO - 0.5 * sigma_d**2
    rend = mu_d + escala * sigma_d * t
    rend[estres & True, :] += np.array([-0.002, -0.002, -0.0005, 0.0008, -0.003])

    precios = PRECIO_INICIAL * np.exp(np.cumsum(rend, axis=0))
    df = pd.DataFrame(precios.round(4), index=fechas, columns=ACTIVOS)
    df.index.name = "fecha"
    return df


def main() -> None:
    DATOS.mkdir(exist_ok=True)
    df = simular_precios()
    df.to_csv(DATOS / "precios_activos.csv")
    print(f"{len(df)} días x {df.shape[1]} activos -> data/precios_activos.csv")


if __name__ == "__main__":
    main()
