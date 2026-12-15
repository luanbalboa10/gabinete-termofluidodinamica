"""Parte IV — Avaliação das alternativas de projeto A, B, C e D.

Cada alternativa é a configuração original com alguns parâmetros trocados
(A, B e C individualmente; D reúne as três). Gera a tabela comparativa
parte4_alternativas.csv e a figura p4_alternativas.png.
"""
import csv
import os
from dataclasses import replace

import numpy as np

from estilo import COR, DIR_TAB, TEXTO, plt, salvar
from modelo_gabinete import Parametros, resolver

BASE = Parametros()
# Nenhuma equação muda entre as alternativas: só os parâmetros das aberturas.
#   A: grelha de entrada do gabinete (elemento em SÉRIE, afeta a vazão total);
#   B e C: grelhas e obstáculos da fonte (um dos ramos em PARALELO, afetam a divisão).
ALTERNATIVAS = {
    "Original": BASE,
    "A": replace(BASE, sigma_entrada=0.75),
    "B": replace(BASE, sigma_fonte_ent=0.70, sigma_fonte_sai=0.70),
    "C": replace(BASE, sigma_obst=0.75),
    "D": replace(BASE, sigma_entrada=0.75, sigma_fonte_ent=0.70, sigma_fonte_sai=0.70, sigma_obst=0.75),
}
DESCR = {
    "Original": "Configuração original",
    "A": "Entrada 50% -> 75%",
    "B": "Grelhas da fonte 35% -> 70%",
    "C": "Obstáculos 50% -> 75%",
    "D": "A + B + C",
}


def main():
    res = {k: resolver(p) for k, p in ALTERNATIVAS.items()}
    # Colunas pedidas: ponto de operação, vazões, T do canal de maior dissipação
    # (canal 5), da fonte e da descarga, e a maior T entre os seis caminhos.
    cab = ["alternativa", "descricao", "m_total_g_s", "dp_vent_Pa", "m_canal_g_s", "m_fonte_g_s",
           "frac_fonte_pct", "T_canal5_C", "T_fonte_C", "T_descarga_C", "T_max_C", "caminho_T_max"]
    with open(os.path.join(DIR_TAB, "parte4_alternativas.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cab)
        for k, r in res.items():
            w.writerow([k, DESCR[k], f"{r.m*1e3:.3f}", f"{r.dp_vent:.3f}", f"{r.m_canal*1e3:.4f}",
                        f"{r.m_fonte*1e3:.4f}", f"{100*r.m_fonte/r.m:.2f}", f"{r.T_canais[-1]:.2f}",
                        f"{r.T_fonte:.2f}", f"{r.T_descarga:.2f}", f"{r.T_max:.2f}", r.caminho_T_max])

    print("=== PARTE IV — ALTERNATIVAS ===")
    print(f"{'Alt.':<9}{'ṁ [g/s]':>8}{'Δp [Pa]':>9}{'ṁc [g/s]':>10}{'ṁf [g/s]':>10}{'%fonte':>8}"
          f"{'T5 [°C]':>9}{'Tf [°C]':>9}{'Td [°C]':>9}{'Tmax [°C]':>10}  caminho")
    for k, r in res.items():
        print(f"{k:<9}{r.m*1e3:8.3f}{r.dp_vent:9.3f}{r.m_canal*1e3:10.4f}{r.m_fonte*1e3:10.4f}"
              f"{100*r.m_fonte/r.m:8.2f}{r.T_canais[-1]:9.2f}{r.T_fonte:9.2f}{r.T_descarga:9.2f}"
              f"{r.T_max:10.2f}  {r.caminho_T_max}")
    print("  tabela salva: resultados/tabelas/parte4_alternativas.csv")

    # Gráfico comparativo: temperaturas por caminho (barras a partir de T_amb)
    # ao lado da vazão total, para mostrar que mais vazão total não implica
    # temperatura máxima menor (alternativa D).
    nomes = list(res)
    x = np.arange(len(nomes))
    larg = 0.2
    series = [("Canal 5", [r.T_canais[-1] for r in res.values()], COR["canal5"]),
              ("Fonte", [r.T_fonte for r in res.values()], COR["fonte"]),
              ("Canais 1 a 4", [r.T_canais[0] for r in res.values()], COR["canais"]),
              ("Descarga", [r.T_descarga for r in res.values()], COR["descarga"])]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.8), gridspec_kw={"width_ratios": [2.2, 1]})
    for j, (rot, vals, c) in enumerate(series):
        pos = x + (j - 1.5) * larg
        a1.bar(pos, np.array(vals) - BASE.T_amb, bottom=BASE.T_amb, width=larg * 0.92, color=c, label=rot)
    for i, r in enumerate(res.values()):
        a1.text(x[i], r.T_max + 1.2, f"máx {r.T_max:.1f}", ha="center", fontsize=8.5, color=TEXTO)
    a1.set_xticks(x)
    a1.set_xticklabels(nomes)
    a1.set(ylabel="Temperatura de saída [°C]", ylim=(BASE.T_amb, 62), title="Temperaturas de saída por alternativa")
    a1.legend(ncol=4, fontsize=8.5, loc="upper center")
    a1.grid(axis="x", visible=False)

    a2.bar(x, [r.m * 1e3 for r in res.values()], color=COR["ventilador"], width=0.6)
    for i, r in enumerate(res.values()):
        a2.text(x[i], r.m * 1e3 + 0.1, f"{r.m*1e3:.2f}", ha="center", fontsize=8.5, color=TEXTO)
    a2.set_xticks(x)
    a2.set_xticklabels(nomes)
    a2.set(ylabel="Vazão mássica total [g/s]", ylim=(0, 10), title="Vazão total")
    a2.grid(axis="x", visible=False)
    fig.tight_layout()
    salvar(fig, "p4_alternativas.png")
    return res


if __name__ == "__main__":
    main()
