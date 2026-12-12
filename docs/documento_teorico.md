---
title: "Riesgo de mercado y optimización de portafolios"
subtitle: "VaR, CVaR, backtesting de Kupiec y frontera eficiente de Markowitz"
author: 'Valeria Giovanna Beltrán González`\\[4pt]`{=latex}Licenciatura en Actuaría · Universidad Michoacana de San Nicolás de Hidalgo`\\`{=latex}[valegbgleo@gmail.com](mailto:valegbgleo@gmail.com)`\\[4pt]`{=latex}GitHub: [github.com/valsbelt](https://github.com/valsbelt) · LinkedIn: [Valeria Beltrán](https://www.linkedin.com/in/valeria-giovanna-beltr%C3%A1n-gonz%C3%A1lez-80aa4a455)`\\`{=latex}Repositorio del proyecto: [github.com/valsbelt/riesgo-mercado-var-portafolios](https://github.com/valsbelt/riesgo-mercado-var-portafolios)'
date: "Diciembre 2026"
lang: es
toc: true
numbersections: true
---

# Porqué: problemática y contexto

Las aseguradoras, las afores, los fondos de inversión y las tesorerías corporativas invierten grandes montos en mercados financieros. El valor de esas inversiones cambia todos los días con los precios de acciones, bonos, divisas y materias primas: es el **riesgo de mercado**. Sin una medida cuantitativa de ese riesgo, la institución no puede fijar límites de exposición, asignar capital ni demostrar solvencia ante el regulador.

El **Valor en Riesgo (VaR)** se convirtió en el estándar de la industria a partir de los acuerdos de Basilea y de la metodología RiskMetrics. En México, la CNSF (para aseguradoras), la CONSAR (para afores) y la CNBV (para bancos) exigen medir y reportar el VaR de los portafolios. Sin embargo, el VaR tiene limitaciones conocidas: no describe la magnitud de las pérdidas más allá del umbral y depende del supuesto de distribución. Por eso Basilea III adoptó el **VaR Condicional (CVaR o Expected Shortfall)** como medida principal en su revisión de la cartera de negociación.

Medir el riesgo es solo la mitad del problema. La otra mitad es **decidir cómo invertir**: la teoría moderna de portafolios de Markowitz permite encontrar las combinaciones de activos que ofrecen el máximo rendimiento esperado para cada nivel de riesgo.

Desde una perspectiva social, el riesgo de mercado no afecta solo a las instituciones: los recursos para el retiro de millones de trabajadores mexicanos se invierten mediante las afores, y las reservas que respaldan los seguros también están invertidas en estos mercados. Medir bien el riesgo es, en última instancia, una forma de proteger el patrimonio de las personas. Esta es la motivación personal de la autora, estudiante de Actuaría en la Universidad Michoacana de San Nicolás de Hidalgo, con enfoque en bases de datos y finanzas.

# Para qué: objetivos e impacto

**Objetivo general.** Construir una herramienta reproducible que mida el riesgo de mercado de un portafolio multiactivo de \$10 millones de pesos, valide estadísticamente sus estimaciones y proponga asignaciones de activos más eficientes.

**Objetivos específicos.**

- Describir estadísticamente los rendimientos de cinco clases de activos (asimetría, curtosis, correlaciones).
- Estimar el VaR y el CVaR a un día con cuatro metodologías y comparar sus resultados.
- Validar los modelos con *backtesting* y la prueba de proporción de fallas de Kupiec.
- Descomponer el riesgo total en la contribución de cada activo.
- Construir la frontera eficiente y los portafolios de mínima varianza y de máximo índice de Sharpe.

**Impacto profesional.** El proyecto reproduce las tareas diarias de un área de riesgos financieros o de una mesa de inversiones institucional: reporte de VaR, validación de modelos y propuesta de asignación estratégica de activos.

# Cómo: marco teórico

## Rendimientos

Si $S_t$ es el precio de un activo, el rendimiento aritmético diario es $R_t = S_t/S_{t-1} - 1$. Para un portafolio con pesos $w = (w_1,\dots,w_k)^\top$ con $\sum_i w_i = 1$:

$$R_{p,t} = w^\top R_t, \qquad \mathbb{E}[R_p] = w^\top\mu, \qquad \sigma_p^2 = w^\top\Sigma\,w.$$

## Valor en Riesgo y VaR Condicional

Sea $L = -R_p$ la pérdida del portafolio en un día. Con nivel de confianza $\alpha$ (95 % o 99 %):

$$\text{VaR}_\alpha = \inf\{\ell : P(L \le \ell) \ge \alpha\}, \qquad \text{CVaR}_\alpha = \mathbb{E}[L \mid L \ge \text{VaR}_\alpha].$$

El VaR responde "¿cuánto puedo perder en un día normal malo?"; el CVaR responde "si el día es peor que eso, ¿cuánto pierdo en promedio?". El CVaR es una medida de riesgo **coherente** (Artzner et al., 1999): cumple subaditividad, lo que garantiza que diversificar nunca aumenta el riesgo medido. El VaR no siempre la cumple.

## Metodologías de estimación

**Simulación histórica.** Se toma el cuantil empírico $1-\alpha$ de los rendimientos observados. No supone ninguna distribución, pero asume que el pasado representa el futuro.

**Paramétrico normal (varianza-covarianza).** Si $R_p \sim N(\mu_p, \sigma_p^2)$, con $z_{1-\alpha} = \Phi^{-1}(1-\alpha)$:

$$\text{VaR}_\alpha = -(\mu_p + z_{1-\alpha}\,\sigma_p), \qquad \text{CVaR}_\alpha = -\mu_p + \sigma_p\,\frac{\phi(z_{1-\alpha})}{1-\alpha}.$$

**Cornish-Fisher.** Corrige el cuantil normal por asimetría $S$ y exceso de curtosis $K$:

$$z_{CF} = z + \frac{(z^2-1)S}{6} + \frac{(z^3-3z)K}{24} - \frac{(2z^3-5z)S^2}{36}, \qquad \text{VaR}_\alpha = -(\mu_p + z_{CF}\,\sigma_p).$$

**Monte Carlo.** Se simulan $N = 100{,}000$ vectores de rendimientos $R^{(j)} \sim N_k(\hat\mu, \hat\Sigma)$, se calcula $R_p^{(j)} = w^\top R^{(j)}$ y se toma el cuantil empírico. Su ventaja es que se extiende fácilmente a instrumentos no lineales (opciones) y a otras distribuciones.

## Backtesting: prueba de Kupiec

Se recalcula el VaR cada día con una ventana móvil de 250 observaciones y se cuenta el número $x$ de **excepciones** (días en que la pérdida real supera el VaR del día anterior) en $n$ días. Si el modelo es correcto, $x \sim \text{Binomial}(n,\,p)$ con $p = 1-\alpha$. La prueba de proporción de fallas (POF) de Kupiec (1995) es una razón de verosimilitudes:

$$LR_{POF} = -2\ln\left[\frac{(1-p)^{n-x}\,p^{x}}{(1-\hat p)^{n-x}\,\hat p^{x}}\right] \sim \chi^2_1, \qquad \hat p = \frac{x}{n}.$$

Se rechaza el modelo al 5 % de significancia si el p-valor es menor que 0.05.

## Contribución al riesgo

Por el teorema de Euler, la volatilidad del portafolio se descompone exactamente en contribuciones por activo:

$$\sigma_p = \sum_{i=1}^{k} w_i\,\frac{\partial\sigma_p}{\partial w_i} = \sum_{i=1}^{k} w_i\,\frac{(\Sigma w)_i}{\sigma_p}.$$

Bajo normalidad, el VaR paramétrico es proporcional a $\sigma_p$, por lo que la misma descomposición aplica al VaR.

## Optimización media-varianza de Markowitz

La **frontera eficiente** resuelve, para cada rendimiento objetivo $m$:

$$\min_{w}\; w^\top\Sigma\,w \quad \text{s.a.}\quad w^\top\mu = m,\quad \mathbf 1^\top w = 1,\quad w_i \ge 0.$$

El **portafolio de máximo Sharpe** (portafolio tangente) maximiza $(w^\top\mu - r_f)/\sqrt{w^\top\Sigma w}$; la recta que lo une con la tasa libre de riesgo $r_f$ es la línea del mercado de capitales. Las restricciones $w_i \ge 0$ prohíben ventas en corto, como en la mayoría de los regímenes de inversión institucionales en México.

# Cómo: metodología paso a paso

1. **Datos** (`src/generar_datos.py`). Se generan 1,565 precios diarios (2019-2024) de cinco clases de activos: IPC México, S&P 500, Bonos M a 10 años, oro y FIBRAS. Los rendimientos siguen una distribución $t$ de Student multivariada con 5 grados de libertad (colas pesadas) y una matriz de correlación calibrada a relaciones típicas entre esos mercados. Se incluye un periodo de estrés (marzo-abril 2020) con volatilidad triplicada. La semilla fija hace reproducible cada resultado. El README explica cómo sustituir estos datos por precios reales.
2. **Rendimientos y estadística descriptiva.** Se calculan rendimientos aritméticos diarios, media y volatilidad anualizadas (factor 252), asimetría y exceso de curtosis.
3. **VaR y CVaR** con las cuatro metodologías para $\alpha \in \{95\%, 99\%\}$ y un portafolio base con pesos 25 % IPC, 20 % S&P 500, 30 % Bonos M, 10 % oro y 15 % FIBRAS.
4. **Backtesting.** Se estiman diariamente el VaR histórico y el normal con ventana móvil de 250 días y se aplica la prueba de Kupiec.
5. **Contribución al riesgo** de cada activo en el portafolio base.
6. **Optimización** con programación cuadrática secuencial (SLSQP de SciPy): 60 puntos de la frontera, portafolio de mínima varianza y de máximo Sharpe con $r_f = 5\%$.
7. **Reporte.** Se exportan tablas a `resultados/` y gráficas a `figures/`.

# Resultados

## Comportamiento de los activos

![Desempeño de los activos (base 100). El sombreado indica el episodio de estrés de 2020.](../figures/fig01_desempeno_activos.png){width=95%}

| Activo | Rend. anual | Vol. anual | Asimetría | Exceso de curtosis |
|---|---:|---:|---:|---:|
| IPC México | 7.5 % | 19.1 % | −0.38 | 5.5 |
| S&P 500 | 11.9 % | 18.4 % | 0.48 | 4.0 |
| Bonos M 10A | 6.0 % | 8.2 % | −0.63 | 17.3 |
| Oro | 7.2 % | 18.3 % | 2.68 | 35.4 |
| FIBRAS | 4.3 % | 24.6 % | −0.78 | 9.0 |

Todos los activos muestran exceso de curtosis positivo: los rendimientos extremos son mucho más frecuentes de lo que predice la distribución normal (que tiene exceso de curtosis igual a cero).

![Matriz de correlación de rendimientos diarios.](../figures/fig02_correlaciones.png){width=62%}

## VaR y CVaR del portafolio base

Para un portafolio de \$10,000,000 MXN, horizonte de un día:

| Método | VaR 95 % | CVaR 95 % | VaR 99 % | CVaR 99 % |
|---|---:|---:|---:|---:|
| Histórico | \$102,421 | \$159,819 | \$204,452 | \$267,923 |
| Normal | \$114,872 | \$144,803 | \$163,687 | \$187,960 |
| Cornish-Fisher | \$109,566 | — | \$289,236 | — |
| Monte Carlo (normal) | \$115,669 | \$144,718 | \$162,747 | \$186,938 |

![Distribución de rendimientos del portafolio con VaR y CVaR históricos.](../figures/fig03_distribucion_var.png){width=88%}

Al 95 % todos los métodos coinciden razonablemente. Al 99 % el método normal y el Monte Carlo normal **subestiman** el riesgo frente al histórico (\$163 mil contra \$204 mil), porque ignoran las colas pesadas. Cornish-Fisher, que incorpora la curtosis, produce la estimación más conservadora.

## Backtesting

| Modelo | Excepciones | Esperadas | Tasa observada | LR | p-valor | Decisión (5 %) |
|---|---:|---:|---:|---:|---:|---|
| VaR 95 % histórico | 74 | 65.7 | 5.63 % | 1.06 | 0.303 | No se rechaza |
| VaR 99 % histórico | 24 | 13.1 | 1.83 % | 7.29 | 0.007 | Se rechaza |
| VaR 95 % normal | 63 | 65.7 | 4.79 % | 0.12 | 0.731 | No se rechaza |
| VaR 99 % normal | 28 | 13.1 | 2.13 % | 12.82 | 0.000 | Se rechaza |

![Backtesting del VaR al 99 % con ventana móvil.](../figures/fig04_backtesting.png){width=95%}

Al 95 % ambos modelos son estadísticamente adecuados. Al 99 % ambos se rechazan: las colas pesadas producen más pérdidas extremas de las previstas y, además, varias excepciones se agrupan en el episodio de estrés de 2020, cuando la ventana de 250 días aún no reflejaba la nueva volatilidad. El modelo normal acumula más excepciones (28 contra 24). Esto justifica complementar el VaR con CVaR, con pruebas de estrés y con modelos que se adapten más rápido a la volatilidad (por ejemplo, EWMA o GARCH).

## Contribución al riesgo

| Activo | Peso | Contribución al riesgo |
|---|---:|---:|
| IPC México | 25 % | 36.1 % |
| S&P 500 | 20 % | 23.7 % |
| Bonos M 10A | 30 % | 9.9 % |
| Oro | 10 % | 4.7 % |
| FIBRAS | 15 % | 25.6 % |

![Peso frente a contribución al riesgo.](../figures/fig06_contribucion_riesgo.png){width=85%}

Los Bonos M pesan 30 % pero aportan menos del 10 % del riesgo; en cambio, las acciones mexicanas y las FIBRAS, altamente correlacionadas entre sí, concentran más del 60 % del riesgo con 40 % del capital.

## Portafolios óptimos

| | Base | Mínima varianza | Máximo Sharpe |
|---|---:|---:|---:|
| IPC México | 25.0 % | 3.7 % | 0.0 % |
| S&P 500 | 20.0 % | 10.7 % | 62.9 % |
| Bonos M 10A | 30.0 % | 80.0 % | 23.0 % |
| Oro | 10.0 % | 5.7 % | 14.1 % |
| FIBRAS | 15.0 % | 0.0 % | 0.0 % |
| **Rendimiento esperado** | 7.43 % | 6.77 % | 9.86 % |
| **Volatilidad** | 11.37 % | 7.66 % | 12.48 % |
| **Índice de Sharpe** | 0.21 | 0.23 | 0.39 |

![Frontera eficiente de Markowitz.](../figures/fig05_frontera_eficiente.png){width=90%}

El portafolio base está **dentro** de la frontera: es ineficiente. El de mínima varianza reduce la volatilidad de 11.4 % a 7.7 % sacrificando apenas 0.7 puntos de rendimiento, y el de máximo Sharpe casi duplica la recompensa por unidad de riesgo.

# Limitaciones y extensiones

- Los datos son simulados para garantizar reproducibilidad; el README documenta cómo descargar precios reales con `yfinance`.
- Las medias muestrales son estimadores ruidosos y la optimización de Markowitz es sensible a ellas (genera portafolios concentrados). Extensiones naturales: modelo Black-Litterman, restricciones de peso máximo y estimadores robustos de covarianza.
- El VaR con ventana fija reacciona lento a cambios de régimen; se sugiere EWMA ($\lambda = 0.94$) o GARCH(1,1).
- Se omiten el riesgo cambiario explícito del S&P 500 en pesos y los costos de transacción.

# Conclusiones

El proyecto mide el riesgo de mercado con cuatro metodologías, demuestra empíricamente por qué el supuesto de normalidad subestima las pérdidas extremas y valida los modelos con una prueba estadística formal. La descomposición del riesgo y la frontera eficiente convierten la medición en recomendaciones concretas: el portafolio base puede reducir su volatilidad en un tercio o mejorar su índice de Sharpe sin aumentar la exposición total.

# Referencias

- Artzner, P., Delbaen, F., Eber, J.-M. y Heath, D. (1999). Coherent measures of risk. *Mathematical Finance*, 9(3), 203–228.
- Basel Committee on Banking Supervision (2019). *Minimum capital requirements for market risk*. Bank for International Settlements.
- Jorion, P. (2007). *Value at Risk: The New Benchmark for Managing Financial Risk* (3.ª ed.). McGraw-Hill.
- Kupiec, P. H. (1995). Techniques for verifying the accuracy of risk measurement models. *The Journal of Derivatives*, 3(2), 73–84.
- Markowitz, H. (1952). Portfolio selection. *The Journal of Finance*, 7(1), 77–91.
- McNeil, A. J., Frey, R. y Embrechts, P. (2015). *Quantitative Risk Management* (ed. revisada). Princeton University Press.
- Sharpe, W. F. (1966). Mutual fund performance. *The Journal of Business*, 39(1), 119–138.
