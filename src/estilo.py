"""
estilo.py
---------
Paleta de colores y configuración visual común para todas las gráficas
del proyecto. Centralizar el estilo garantiza un diseño coherente.
"""
import matplotlib as mpl

# Paleta rosa formal (de oscuro a claro)
CIRUELA = "#4A1D3A"   # texto y ejes
VINO = "#8E2A5E"      # serie principal oscura
FRAMBUESA = "#B83280" # serie principal
ROSA = "#EC4899"      # serie secundaria
CHICLE = "#F472B6"    # acentos
PALO_ROSA = "#F9A8D4" # rellenos
RUBOR = "#FCE7F3"     # fondos suaves
GRIS = "#9C8A94"      # referencias y líneas auxiliares

SERIE = [FRAMBUESA, ROSA, VINO, CHICLE, GRIS, PALO_ROSA]


def aplicar_estilo() -> None:
    """Aplica el estilo global de matplotlib."""
    mpl.rcParams.update({
        "figure.figsize": (9, 5.2),
        "figure.dpi": 110,
        "savefig.dpi": 160,
        "savefig.bbox": "tight",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#D9C2CF",
        "axes.labelcolor": CIRUELA,
        "axes.titlecolor": CIRUELA,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.labelsize": 10.5,
        "axes.grid": True,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.prop_cycle": mpl.cycler(color=SERIE),
        "grid.color": "#F3E3EC",
        "grid.linewidth": 0.8,
        "xtick.color": CIRUELA,
        "ytick.color": CIRUELA,
        "legend.frameon": False,
        "legend.fontsize": 9.5,
        "font.family": "DejaVu Sans",
        "lines.linewidth": 2.0,
    })
