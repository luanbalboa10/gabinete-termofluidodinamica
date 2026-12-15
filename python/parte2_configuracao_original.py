"""Parte II — Análise da configuração original.

Resolve o gabinete com os dados do enunciado e produz:
  * resultados/tabelas/parte2_resultados.csv: ponto de operação, vazões,
    velocidades, perdas, Re, L_h, temperaturas e verificações;
  * p2_ponto_operacao.png: curvas do ventilador e do sistema;
  * p2_participacao_perdas.png e p2_perdas_ramos_paralelo.png: participação
    dos elementos na perda total;
  * p2_vazoes_temperaturas.png: vazão e temperatura de saída por caminho.
"""
import csv
import os

import numpy as np

from estilo import COR, DIR_TAB, TEXTO, TEXTO2, plt, salvar
from modelo_gabinete import (Parametros, carregar_ventilador, dp_sistema, fRe_retangular,
                             resolver, resumo)


def main():
    p = Parametros()
    r = resolver(p)
    print("=== PARTE II — CONFIGURAÇÃO ORIGINAL ===")
    print(resumo(r))

    # ---------------- Tabela de resultados ---------------- #
    # Cada linha: (grandeza, valor, unidade). Vazões são convertidas para g/s e
    # as velocidades são dadas tanto na área geométrica quanto na área livre.
    linhas = [
        ("Vazão mássica total", r.m * 1e3, "g/s"),
        ("Vazão volumétrica total", r.m / p.rho * 1e3, "L/s"),
        ("Elevação de pressão do ventilador", r.dp_vent, "Pa"),
        ("Vazão mássica por canal", r.m_canal * 1e3, "g/s"),
        ("Vazão mássica na fonte", r.m_fonte * 1e3, "g/s"),
        ("Velocidade superficial na entrada (Vg)", r.V_entrada, "m/s"),
        ("Velocidade nas perfurações da entrada (Vl)", r.V_entrada / p.sigma_entrada, "m/s"),
        ("Velocidade média no canal", r.V_canal, "m/s"),
        ("Velocidade de face na fonte", r.V_fonte, "m/s"),
        ("Velocidade na área livre dos obstáculos", r.V_fonte / p.sigma_obst, "m/s"),
        ("Perda na entrada do gabinete", r.dp_ent, "Pa"),
        ("Perda no canal - atrito", r.perdas_canal["atrito"], "Pa"),
        ("Perda no canal - singular", r.perdas_canal["singular"], "Pa"),
        ("Perda na fonte - grelha de entrada", r.perdas_fonte["entrada"], "Pa"),
        ("Perda na fonte - 10 obstáculos", r.perdas_fonte["obstaculos"], "Pa"),
        ("Perda na fonte - grelha de saída", r.perdas_fonte["saida"], "Pa"),
        ("Perda nos ramos em paralelo", r.dp_par, "Pa"),
        ("Diâmetro hidráulico do canal", p.Dh_canal * 1e3, "mm"),
        ("Produto fRe", fRe_retangular(p.alfa_canal), "-"),
        ("Número de Reynolds do canal", r.Re_canal, "-"),
        ("Comprimento de entrada hidrodinâmica", r.Lh_canal, "m"),
    ]
    linhas += [(f"Temperatura de saída - canal {i+1}", T, "°C") for i, T in enumerate(r.T_canais)]
    linhas += [("Temperatura de saída - fonte", r.T_fonte, "°C"),
               ("Temperatura de descarga", r.T_descarga, "°C")]
    linhas += [(f"Verificação: {k}", v, "") for k, v in r.verif.items()]
    with open(os.path.join(DIR_TAB, "parte2_resultados.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["grandeza", "valor", "unidade"])
        for n, v, u in linhas:
            w.writerow([n, f"{v:.6g}", u])
    print("  tabela salva: resultados/tabelas/parte2_resultados.csv")

    # ---------------- Fig. 1: curvas do ventilador e do sistema ---------------- #
    # A curva do sistema é calculada ponto a ponto com dp_sistema; o ponto de
    # operação (r.m, r.dp_vent) é a interseção já obtida por resolver().
    mv, dpv = carregar_ventilador()
    m = np.linspace(0, 0.010, 201)
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    ax.plot(mv * 1e3, dpv, color=COR["ventilador"], marker="o", ms=3.5, label="Ventilador (pontos digitalizados)")
    ax.plot(m * 1e3, dp_sistema(m, p), color=COR["sistema"], label="Sistema (modelo)")
    ax.plot(r.m * 1e3, r.dp_vent, "o", ms=9, color=TEXTO, mec="white", mew=2, zorder=5)
    ax.annotate(f"Ponto de operação\n{r.m*1e3:.2f} g/s; {r.dp_vent:.2f} Pa",
                (r.m * 1e3, r.dp_vent), xytext=(4.6, 9.5), color=TEXTO,
                arrowprops=dict(arrowstyle="-", color=TEXTO2, lw=1))
    ax.set(xlabel="Vazão mássica [g/s]", ylabel="Pressão [Pa]", xlim=(0, 10), ylim=(0, 22.5),
           title="Curvas características do ventilador e do sistema")
    ax.legend(loc="upper right")
    salvar(fig, "p2_ponto_operacao.png")

    # ---------------- Fig. 2: participação dos elementos ---------------- #
    # Cada caminho (série) vai do ambiente ao ventilador; os dois caminhos em
    # paralelo compartilham a perda da entrada e somam o mesmo Δp total.
    # Por isso as barras são empilhadas POR CAMINHO: somar as perdas dos ramos
    # em paralelo entre si seria fisicamente errado.
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    caminhos = {
        "Caminho\npelos canais": [("Entrada do gabinete", r.dp_ent, COR["entrada"]),
                                  ("Canal - atrito", r.perdas_canal["atrito"], COR["atrito"]),
                                  ("Canal - singular (ζ)", r.perdas_canal["singular"], COR["singular"])],
        "Caminho\npela fonte": [("Entrada do gabinete", r.dp_ent, COR["entrada"]),
                                ("Fonte - grelha de entrada", r.perdas_fonte["entrada"], COR["fonte_ent"]),
                                ("Fonte - obstáculos", r.perdas_fonte["obstaculos"], COR["obstaculos"]),
                                ("Fonte - grelha de saída", r.perdas_fonte["saida"], COR["fonte_sai"])],
    }
    vistos = set()
    for y, (nome, elems) in enumerate(caminhos.items()):
        x0 = 0.0
        for rot, v, c in elems:
            ax.barh(y, v, left=x0, height=0.55, color=c, edgecolor="white", linewidth=2,
                    label=None if rot in vistos else rot)
            vistos.add(rot)
            x0 += v
        ax.text(x0 + 0.04, y, f"{x0:.2f} Pa", va="center", color=TEXTO)
    ax.text(r.dp_ent / 2, -0.47, f"entrada: {r.dp_ent:.2f} Pa ({100*r.dp_ent/r.dp_vent:.0f}%)",
            ha="center", va="center", color=TEXTO2, fontsize=8.5)
    ax.text(r.dp_ent + r.dp_par / 2, 1.47, f"paralelo: {r.dp_par:.2f} Pa ({100*r.dp_par/r.dp_vent:.0f}%)",
            ha="right", va="center", color=TEXTO2, fontsize=8.5)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(list(caminhos))
    ax.set(xlabel="Perda de pressão acumulada [Pa]", xlim=(0, 4.1), ylim=(-0.7, 1.7),
           title="Participação dos elementos na perda total (série + paralelo)")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.28), ncol=3, fontsize=8.5)
    salvar(fig, "p2_participacao_perdas.png")

    # Detalhe só dos ramos em paralelo (escala ampliada): a entrada (94 %) não
    # aparece, para que atrito, perdas singulares, grelhas e obstáculos sejam visíveis.
    fig, ax = plt.subplots(figsize=(7.2, 2.4))
    for y, (nome, elems) in enumerate(caminhos.items()):
        x0 = 0.0
        for rot, v, c in elems[1:]:
            ax.barh(y, v, left=x0, height=0.55, color=c, edgecolor="white", linewidth=2, label=rot)
            if v / r.dp_par > 0.12:
                ax.text(x0 + v / 2, y, f"{v*1e3:.0f} mPa", ha="center", va="center", color="white", fontsize=8.5)
            x0 += v
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["Canal\n(cada um)", "Fonte"])
    ax.set(xlabel="Perda de pressão [Pa]", title="Detalhe: decomposição da perda nos ramos em paralelo")
    ax.grid(axis="y", visible=False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.38), ncol=3, fontsize=8.5)
    salvar(fig, "p2_perdas_ramos_paralelo.png")

    # ---------------- Fig. 3: vazões e temperaturas por caminho ---------------- #
    # As barras de temperatura partem de T_amb, de modo que a altura de cada
    # barra é a elevação de temperatura ΔT = Q/(ṁ cp) do caminho.
    nomes = [f"Canal {i+1}" for i in range(p.n_canais)] + ["Fonte"]
    vaz = [r.m_canal * 1e3] * p.n_canais + [r.m_fonte * 1e3]
    temps = r.T_canais + [r.T_fonte]
    cores = [COR["canais"]] * (p.n_canais - 1) + [COR["canal5"], COR["fonte"]]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.4))
    a1.bar(nomes, vaz, color=cores, width=0.6)
    for i, v in enumerate(vaz):
        a1.text(i, v + 0.03, f"{v:.3f}", ha="center", color=TEXTO, fontsize=8.5)
    a1.set(ylabel="Vazão mássica [g/s]", title="Distribuição das vazões")
    a2.bar(nomes, np.array(temps) - p.T_amb, bottom=p.T_amb, color=cores, width=0.6)
    for i, T in enumerate(temps):
        a2.text(i, T + 0.6, f"{T:.1f}", ha="center", color=TEXTO, fontsize=8.5)
    a2.axhline(r.T_descarga, color=COR["descarga"], ls="--", lw=1.5)
    a2.text(-0.4, r.T_descarga + 0.8, f"descarga {r.T_descarga:.1f} °C", color=TEXTO2, fontsize=8.5)
    a2.set(ylabel="Temperatura de saída [°C]", ylim=(p.T_amb, 60), title="Temperaturas de saída do ar")
    for a in (a1, a2):
        a.grid(axis="x", visible=False)
        a.tick_params(axis="x", labelsize=8.5)
    fig.tight_layout()
    salvar(fig, "p2_vazoes_temperaturas.png")
    return r


if __name__ == "__main__":
    main()
