"""Estilo comum dos gráficos (paleta categórica validada, marcas finas, grade discreta)."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from modelo_gabinete import RAIZ

DIR_FIG = os.path.join(RAIZ, "resultados", "figuras")
DIR_TAB = os.path.join(RAIZ, "resultados", "tabelas")
os.makedirs(DIR_FIG, exist_ok=True)
os.makedirs(DIR_TAB, exist_ok=True)

# Ordem fixa de cores categóricas (cada entidade mantém sempre a mesma cor)
AZUL, LARANJA, AQUA, AMARELO, MAGENTA, VERDE, VIOLETA, VERMELHO = (
    "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
TEXTO, TEXTO2, GRADE = "#191919", "#666666", "#e3e3e3"

COR = {
    "ventilador": AZUL, "sistema": LARANJA,
    "canais": AZUL, "canal5": LARANJA, "fonte": AQUA, "descarga": TEXTO2,
    "entrada": AZUL, "atrito": LARANJA, "singular": AQUA,
    "fonte_ent": AMARELO, "obstaculos": MAGENTA, "fonte_sai": VIOLETA,
}

plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 200, "savefig.bbox": "tight",
    "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
    "axes.edgecolor": TEXTO2, "axes.labelcolor": TEXTO, "xtick.color": TEXTO2, "ytick.color": TEXTO2,
    "axes.grid": True, "grid.color": GRADE, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "lines.linewidth": 2.0, "lines.markersize": 7,
    "legend.frameon": False, "axes.formatter.use_locale": False,
})


def salvar(fig, nome):
    """Salva a figura em resultados/figuras/<nome> (200 dpi) e libera a memória."""
    caminho = os.path.join(DIR_FIG, nome)
    fig.savefig(caminho)
    plt.close(fig)
    print(f"  figura salva: resultados/figuras/{nome}")
