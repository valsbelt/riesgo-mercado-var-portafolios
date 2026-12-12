"""
descargar_datos_reales.py  (OPCIONAL)
-------------------------------------
Descarga precios de cierre reales desde Yahoo Finance y los guarda con el
mismo formato que data/precios_activos.csv, para repetir todo el análisis
con datos de mercado.

Requiere conexión a internet y la librería yfinance:
    pip install yfinance
    python src/descargar_datos_reales.py

Nota: no existe en Yahoo Finance un índice de Bonos M a 10 años; se usa
como sustituto el ETF de bonos gubernamentales de EUA de mediano plazo
(IEF). Para bonos mexicanos, utilice los vectores de precios de un
proveedor (Valmer, PiP) o las series de Banxico.
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
TICKERS = {
    "IPC_Mexico": "^MXX",
    "SP500_USD": "^GSPC",
    "Bonos_M_10A": "IEF",      # sustituto, ver nota
    "Oro": "GC=F",
    "FIBRAS": "FUNO11.MX",
}


def main() -> None:
    import yfinance as yf  # importación local: solo se necesita en este script

    datos = yf.download(list(TICKERS.values()), start="2019-01-01", end="2024-12-31",
                        auto_adjust=True, progress=False)["Close"]
    datos = datos.rename(columns={v: k for k, v in TICKERS.items()})[list(TICKERS)]
    datos = datos.ffill().dropna()
    datos.index.name = "fecha"
    destino = RAIZ / "data" / "precios_activos.csv"
    datos.round(4).to_csv(destino)
    print(f"{len(datos)} días descargados -> {destino.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
