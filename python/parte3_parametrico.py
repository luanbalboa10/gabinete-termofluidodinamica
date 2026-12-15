"""Parte III — Influência da fração de área livre da entrada (30% a 90%).

Varre σ_entrada de 0,30 a 0,90 em passos de 0,01, mantendo a área geométrica
da grelha e todos os outros parâmetros. Para cada σ o gabinete é resolvido por
completo (novo ponto de operação). Gera a tabela parte3_parametrico.csv e as
figuras p3_*.png pedidas no enunciado, além do ganho marginal (discussão c).
"""
import csv
import os
from dataclasses import replace

import numpy as np

from estilo import COR, DIR_TAB, TEXTO, TEXTO2, AZUL, LARANJA, AQUA, AMARELO, plt, salvar
from modelo_gabinete import (K_collar, Parametros, carregar_ventilador, dp_sistema, resolver)


def main():
    base = Parametros()
    # np.round evita valores como 0.30000000000000004 nas comparações e na tabela
    sigmas = np.round(np.arange(0.30, 0.9001, 0.01), 4)
    # Só sigma_entrada muda; `replace` cria uma cópia dos parâmetros originais
    res = [resolver(replace(base, sigma_entrada=s)) for s in sigmas]

    # Resistência da entrada em duas formas: o coeficiente adimensional K e a
    # resistência dimensional R, que dá Δp_ent = R ṁ² diretamente.
    K = np.array([K_collar(s, base.C_collar) for s in sigmas])
    R = K / (2 * base.rho * base.A_entrada ** 2)          # Δp_ent = R ṁ²  [Pa/(kg/s)²]
    # Extrai de cada resultado as grandezas a serem plotadas em função de σ
    m = np.array([r.m for r in res])
    dpv = np.array([r.dp_vent for r in res])
    dpe = np.array([r.dp_ent for r in res])
    mc = np.array([r.m_canal for r in res])
    mf = np.array([r.m_fonte for r in res])
    Tc14 = np.array([r.T_canais[0] for r in res])
    Tc5 = np.array([r.T_canais[-1] for r in res])
    Tf = np.array([r.T_fonte for r in res])
    Td = np.array([r.T_descarga for r in res])

    with open(os.path.join(DIR_TAB, "parte3_parametrico.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sigma_entrada", "K_entrada", "R_entrada_Pa_s2_kg2", "m_total_g_s", "dp_vent_Pa",
                    "dp_entrada_Pa", "m_canal_g_s", "m_fonte_g_s", "T_canais1a4_C", "T_canal5_C",
                    "T_fonte_C", "T_descarga_C"])
        for i, s in enumerate(sigmas):
            w.writerow([f"{s:.2f}", f"{K[i]:.4f}", f"{R[i]:.1f}", f"{m[i]*1e3:.4f}", f"{dpv[i]:.4f}",
                        f"{dpe[i]:.4f}", f"{mc[i]*1e3:.4f}", f"{mf[i]*1e3:.4f}", f"{Tc14[i]:.3f}",
                        f"{Tc5[i]:.3f}", f"{Tf[i]:.3f}", f"{Td[i]:.3f}"])
    print("=== PARTE III — ÁREA LIVRE DA ENTRADA ===")
    print(f"{'σ':>5} {'K':>7} {'ṁ [g/s]':>8} {'Δp [Pa]':>8} {'ṁc [g/s]':>9} {'ṁf [g/s]':>9} "
          f"{'T5 [°C]':>8} {'Tf [°C]':>8} {'Td [°C]':>8}")
    for s in (0.30, 0.40, 0.50, 0.60, 0.75, 0.90):
        i = int(np.argmin(abs(sigmas - s)))
        print(f"{s:5.2f} {K[i]:7.3f} {m[i]*1e3:8.3f} {dpv[i]:8.3f} {mc[i]*1e3:9.4f} {mf[i]*1e3:9.4f} "
              f"{Tc5[i]:8.2f} {Tf[i]:8.2f} {Td[i]:8.2f}")
    # Razões de vazão usadas na discussão (a): proporcionalidade área livre × vazão
    i30, i90 = 0, len(sigmas) - 1
    print(f"  σ triplica (0,30->0,90): ṁ aumenta {m[i90]/m[i30]:.2f}x ; "
          f"(0,50->0,90): {m[i90]/m[np.argmin(abs(sigmas-0.5))]:.2f}x")
    print("  tabela salva: resultados/tabelas/parte3_parametrico.csv")

    x = sigmas * 100

    # Resistência da entrada (duas medidas -> dois painéis, sem eixo duplo)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4))
    a1.plot(x, K, color=AZUL)
    a1.set(xlabel="Fração de área livre da entrada [%]", ylabel="K = C(1−σ)/σ²  [−]",
           title="Coeficiente de perda da entrada")
    a2.plot(x, R / 1e3, color=AZUL)
    a2.set(xlabel="Fração de área livre da entrada [%]", ylabel="R = Δp/ṁ²  [10³ Pa·s²/kg²]",
           title="Resistência aerodinâmica da entrada")
    for a in (a1, a2):
        a.set_yscale("log")
        a.axvline(50, color=TEXTO2, lw=1, ls=":")
    fig.tight_layout()
    salvar(fig, "p3_resistencia_entrada.png")

    # Vazão total e Δp do ventilador. A vazão tende assintoticamente à vazão
    # livre (9,0 g/s); o Δp é separado nas parcelas da entrada e dos ramos.
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4))
    a1.plot(x, m * 1e3, color=AZUL)
    a1.axhline(9.0, color=TEXTO2, ls="--", lw=1.2)
    a1.text(31, 8.85, "vazão livre do ventilador (9,0 g/s)", color=TEXTO2, fontsize=8.5, va="top")
    a1.set(xlabel="Fração de área livre da entrada [%]", ylabel="Vazão mássica total [g/s]",
           title="Vazão total", ylim=(4, 9.5))
    a2.plot(x, dpv, color=AZUL, label="Ventilador (= perda total)")
    a2.plot(x, dpe, color=LARANJA, label="Parcela da entrada")
    a2.plot(x, dpv - dpe, color=AQUA, label="Parcela dos ramos em paralelo")
    a2.set(xlabel="Fração de área livre da entrada [%]", ylabel="Pressão [Pa]",
           title="Elevação de pressão do ventilador")
    a2.legend(fontsize=8.5)
    fig.tight_layout()
    salvar(fig, "p3_vazao_pressao.png")

    # Vazões nos canais e na fonte
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    ax.plot(x, mc * 1e3, color=COR["canais"], label="Cada canal (1 a 5)")
    ax.plot(x, mf * 1e3, color=COR["fonte"], label="Fonte de alimentação")
    ax.text(x[-1] + 1, mc[-1] * 1e3, "canal", color=TEXTO, va="center", fontsize=8.5)
    ax.text(x[-1] + 1, mf[-1] * 1e3, "fonte", color=TEXTO, va="center", fontsize=8.5)
    ax.set(xlabel="Fração de área livre da entrada [%]", ylabel="Vazão mássica [g/s]",
           title="Vazões nos ramos em paralelo", ylim=(0, None), xlim=(30, 97))
    ax.legend(loc="lower right")
    salvar(fig, "p3_vazoes_ramos.png")

    # Temperaturas
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    ax.plot(x, Tc5, color=COR["canal5"], label="Canal 5 (40 W)")
    ax.plot(x, Tf, color=COR["fonte"], label="Fonte (25 W)")
    ax.plot(x, Td, color=COR["descarga"], ls="--", label="Descarga (mistura)")
    ax.plot(x, Tc14, color=COR["canais"], label="Canais 1 a 4 (20 W)")
    ax.set(xlabel="Fração de área livre da entrada [%]", ylabel="Temperatura de saída [°C]",
           title="Temperaturas de saída do ar")
    ax.legend()
    salvar(fig, "p3_temperaturas.png")

    # Curva do ventilador + sistemas para 30/50/75/90 % (pedido explícito do
    # enunciado): mostra o ponto de operação descendo pela curva do ventilador.
    mv, dpfan = carregar_ventilador()
    mm = np.linspace(0, 0.010, 201)
    fig, ax = plt.subplots(figsize=(6.6, 4.4))
    ax.plot(mv * 1e3, dpfan, color=TEXTO, lw=2.2, label="Ventilador")
    # Os pontos de operação ficam muito próximos entre si: seus valores vão na legenda
    # (anotações sobre o gráfico se sobrepunham).
    for s, c in zip((0.30, 0.50, 0.75, 0.90), (AZUL, LARANJA, AQUA, AMARELO)):
        p = replace(base, sigma_entrada=s)
        r = resolver(p)
        ax.plot(mm * 1e3, dp_sistema(mm, p), color=c,
                label=f"Sistema, σ = {s:.0%}  →  {r.m*1e3:.2f} g/s; {r.dp_vent:.2f} Pa")
        ax.plot(r.m * 1e3, r.dp_vent, "o", color=c, mec="white", mew=2, ms=9, zorder=5)
    ax.set(xlabel="Vazão mássica [g/s]", ylabel="Pressão [Pa]", xlim=(0, 10), ylim=(0, 32),
           title="Ventilador e curvas do sistema para diferentes áreas livres")
    ax.legend(title="Pontos de operação (●)", title_fontsize=9, fontsize=9, loc="upper center")
    salvar(fig, "p3_curvas_sistema.png")

    # Ganho marginal: d(ṁ)/dσ e d(T)/dσ por ponto percentual, por diferenças
    # finitas (np.gradient). Identifica a região de ganhos térmicos reduzidos.
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4))
    a1.plot(x, np.gradient(m * 1e3, x), color=AZUL)
    a1.set(xlabel="Fração de área livre da entrada [%]", ylabel="dṁ/dσ [g/s por p.p.]",
           title="Ganho marginal de vazão")
    a2.plot(x, np.gradient(Tc5, x), color=COR["canal5"], label="Canal 5")
    a2.plot(x, np.gradient(Tf, x), color=COR["fonte"], label="Fonte")
    a2.set(xlabel="Fração de área livre da entrada [%]", ylabel="dT/dσ [K por p.p.]",
           title="Ganho marginal de temperatura")
    a2.legend()
    fig.tight_layout()
    salvar(fig, "p3_ganho_marginal.png")


if __name__ == "__main__":
    main()
