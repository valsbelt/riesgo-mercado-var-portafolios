<p align="center">
  <img src="assets/banner.svg" alt="Riesgo de mercado y portafolios" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-B83280?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/SciPy-Optimización-EC4899?style=for-the-badge&logo=scipy&logoColor=white" alt="SciPy">
  <img src="https://img.shields.io/badge/Área-Riesgos%20financieros-8E2A5E?style=for-the-badge" alt="Área">
  <img src="https://img.shields.io/badge/Licencia-MIT-F472B6?style=for-the-badge" alt="Licencia">
</p>

<p align="center">
  <a href="#-resumen-ejecutivo">Resumen</a> ·
  <a href="#-resultados-principales">Resultados</a> ·
  <a href="#%EF%B8%8F-requisitos-del-entorno">Requisitos</a> ·
  <a href="#-guía-de-ejecución-paso-a-paso">Ejecución</a> ·
  <a href="#-datos">Datos</a> ·
  <a href="docs/documento_teorico.pdf">Documento teórico (PDF)</a>
</p>

---

## 🌸 Resumen ejecutivo

Herramienta de **medición de riesgo de mercado y optimización de portafolios** para un portafolio multiactivo de **\$10 millones de pesos** (IPC México, S&P 500, Bonos M 10 años, oro y FIBRAS). El proyecto:

1. Analiza estadísticamente los rendimientos (volatilidad, asimetría, colas pesadas, correlaciones).
2. Estima el **VaR** y el **CVaR (Expected Shortfall)** a un día con **cuatro metodologías**: histórica, paramétrica normal, Cornish-Fisher y Monte Carlo.
3. Valida los modelos con **backtesting** y la **prueba de Kupiec**.
4. Descompone el riesgo en la **contribución de cada activo**.
5. Construye la **frontera eficiente de Markowitz** y los portafolios de mínima varianza y máximo Sharpe.

> [!NOTE]
> **Problema de negocio:** ¿cuánto puede perder el portafolio en un día adverso, qué tan confiable es esa cifra y cómo se puede invertir de forma más eficiente? Son las preguntas que responden diariamente las áreas de riesgos de aseguradoras, afores, bancos y fondos de inversión, bajo regulación de la CNSF, la CONSAR y la CNBV.

## 💭 Por qué hice este proyecto

Los ahorros para el retiro de millones de trabajadores mexicanos se invierten en los mercados financieros a través de las afores, igual que las reservas de las aseguradoras. Cuando un portafolio pierde valor, el impacto termina llegando a las personas. Me interesa este tema porque **medir bien el riesgo es una forma de cuidar el patrimonio de la gente**. Además, el proyecto une mis dos enfoques: el manejo de bases de datos de precios y el análisis financiero.

## 📊 Resultados principales

| Métrica (1 día, portafolio de \$10 M) | 95 % | 99 % |
|---|---:|---:|
| VaR histórico | \$102,421 | \$204,452 |
| CVaR histórico | \$159,819 | \$267,923 |
| VaR normal | \$114,872 | \$163,687 |
| VaR Cornish-Fisher | \$109,566 | \$289,236 |

- 🔎 **Hallazgo 1:** al 99 % el supuesto de normalidad **subestima el riesgo** (\$164 mil vs. \$204 mil histórico) porque ignora las colas pesadas; la prueba de Kupiec lo rechaza (p-valor < 0.001).
- 🧩 **Hallazgo 2:** IPC México y FIBRAS pesan 40 % del portafolio pero aportan **62 % del riesgo**.
- 🎯 **Hallazgo 3:** el portafolio de mínima varianza reduce la volatilidad de **11.4 % a 7.7 %** con solo 0.7 pp menos de rendimiento esperado.

<table>
  <tr>
    <td width="50%"><img src="figures/fig03_distribucion_var.png" alt="Distribución y VaR"></td>
    <td width="50%"><img src="figures/fig05_frontera_eficiente.png" alt="Frontera eficiente"></td>
  </tr>
  <tr>
    <td align="center"><sub>Distribución del rendimiento con VaR y CVaR</sub></td>
    <td align="center"><sub>Frontera eficiente de Markowitz</sub></td>
  </tr>
  <tr>
    <td width="50%"><img src="figures/fig04_backtesting.png" alt="Backtesting"></td>
    <td width="50%"><img src="figures/fig06_contribucion_riesgo.png" alt="Contribución al riesgo"></td>
  </tr>
  <tr>
    <td align="center"><sub>Backtesting del VaR 99 %</sub></td>
    <td align="center"><sub>Peso vs. contribución al riesgo</sub></td>
  </tr>
</table>

<p align="center">
  <img src="figures/fig01_desempeno_activos.png" alt="Desempeño" width="62%">
  <img src="figures/fig02_correlaciones.png" alt="Correlaciones" width="36%">
</p>

## 📁 Estructura del repositorio

```
riesgo-mercado-var-portafolios/
├── README.md
├── requirements.txt
├── LICENSE
├── assets/banner.svg
├── data/
│   └── precios_activos.csv        precios diarios 2019-2024 (5 activos)
├── docs/
│   ├── documento_teorico.pdf      documento teórico y metodológico
│   └── documento_teorico.md
├── src/
│   ├── generar_datos.py           genera data/precios_activos.csv
│   ├── riesgo_mercado.py          script principal (VaR, backtesting, Markowitz)
│   ├── descargar_datos_reales.py  (opcional) precios reales con yfinance
│   └── estilo.py                  paleta y estilo de las gráficas
├── notebooks/
│   └── analisis_riesgo.ipynb      recorrido interactivo con resultados
├── figures/                       gráficas generadas (PNG)
└── resultados/                    tablas generadas (CSV)
```

## ⚙️ Requisitos del entorno

| Software | Versión mínima | Probado con |
|---|---|---|
| Python | 3.10 | 3.13 |
| numpy | 1.24 | 2.5 |
| pandas | 2.2 | 3.0 |
| scipy | 1.10 | 1.18 |
| matplotlib | 3.7 | 3.11 |
| jupyter *(opcional)* | 1.0 | — |
| yfinance *(opcional, solo datos reales)* | 0.2 | — |

## 🚀 Guía de ejecución paso a paso

**1. Clonar el repositorio**

```bash
git clone https://github.com/valsbelt/riesgo-mercado-var-portafolios.git
cd riesgo-mercado-var-portafolios
```

**2. Crear y activar un entorno virtual**

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # macOS / Linux
```

**3. Instalar dependencias**

```bash
pip install -r requirements.txt
```

**4. (Opcional) Regenerar los datos** — el CSV ya está incluido; con la semilla fija se obtiene exactamente el mismo archivo.

```bash
python src/generar_datos.py
```

**5. Ejecutar el análisis completo** (≈ 3 segundos)

```bash
python src/riesgo_mercado.py
# parámetros opcionales:
python src/riesgo_mercado.py --monto 25000000 --rf 0.06
```

| Parámetro | Significado | Valor por omisión |
|---|---|---|
| `--monto` | valor del portafolio en MXN | 10,000,000 |
| `--rf` | tasa libre de riesgo anual (Sharpe y LMC) | 0.05 |

**6. Revisar las salidas**

| Archivo | Contenido |
|---|---|
| `resultados/estadistica_descriptiva.csv` | rendimiento, volatilidad, asimetría y curtosis por activo |
| `resultados/var_cvar.csv` | VaR y CVaR por método y nivel de confianza |
| `resultados/backtesting_kupiec.csv` | excepciones, estadístico LR y p-valor |
| `resultados/contribucion_riesgo.csv` | peso y contribución al riesgo por activo |
| `resultados/portafolios_optimos.csv` | pesos y métricas de los portafolios |
| `figures/fig01` … `fig06` | gráficas del análisis |

**7. (Opcional) Cuaderno interactivo**

```bash
jupyter notebook notebooks/analisis_riesgo.ipynb
```

## 🗂 Datos

`data/precios_activos.csv` contiene 1,565 precios de cierre diarios (2 ene 2019 – 31 dic 2024).

| Columna | Descripción |
|---|---|
| `fecha` | día hábil (AAAA-MM-DD) |
| `IPC_Mexico` | índice de la Bolsa Mexicana de Valores |
| `SP500_USD` | índice S&P 500 |
| `Bonos_M_10A` | índice de precio de bono gubernamental a 10 años |
| `Oro` | precio del oro |
| `FIBRAS` | índice de fideicomisos de inversión en bienes raíces |

Los datos se **simulan** con una distribución *t* de Student multivariada (5 grados de libertad) para reproducir colas pesadas, con correlaciones calibradas a relaciones típicas entre estos mercados y un periodo de estrés en marzo-abril de 2020. Así cualquier persona obtiene exactamente los mismos resultados.

> [!TIP]
> **Usar precios reales de mercado:**
> ```bash
> pip install yfinance
> python src/descargar_datos_reales.py   # sobrescribe data/precios_activos.csv
> python src/riesgo_mercado.py
> ```
> El script descarga `^MXX`, `^GSPC`, `GC=F`, `FUNO11.MX` e `IEF` (sustituto de bonos; ver nota en el script).

## 📐 Metodología (resumen)

| Concepto | Fórmula |
|---|---|
| VaR normal | $\text{VaR}_\alpha = -(\mu_p + z_{1-\alpha}\sigma_p)$ |
| CVaR | $\text{CVaR}_\alpha = \mathbb E[L \mid L \ge \text{VaR}_\alpha]$ |
| Cornish-Fisher | $z_{CF} = z + \tfrac{(z^2-1)S}{6} + \tfrac{(z^3-3z)K}{24} - \tfrac{(2z^3-5z)S^2}{36}$ |
| Kupiec | $LR = -2\ln\frac{(1-p)^{n-x}p^x}{(1-\hat p)^{n-x}\hat p^x} \sim \chi^2_1$ |
| Contribución | $RC_i = w_i (\Sigma w)_i / \sigma_p$ |
| Markowitz | $\min_w w^\top\Sigma w$ s.a. $w^\top\mu = m$, $\mathbf 1^\top w = 1$, $w \ge 0$ |

📄 Justificación, marco teórico completo y discusión de resultados: **[documento teórico (PDF)](docs/documento_teorico.pdf)**.

## 👩‍💼 Autoría

**Valeria Giovanna Beltrán González** · Actuaría, UMSNH · [valegbgleo@gmail.com](mailto:valegbgleo@gmail.com) · [LinkedIn](https://www.linkedin.com/in/valeria-giovanna-beltr%C3%A1n-gonz%C3%A1lez-80aa4a455) · [Portafolio](https://github.com/valsbelt)

Proyecto de autoría propia desarrollado para la materia de Cálculo Actuarial. Distribuido bajo licencia [MIT](LICENSE).
