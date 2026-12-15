"""
Modelo de rede de resistências aerodinâmicas e balanço térmico de um gabinete
eletrônico com ventilação forçada (Termofluidodinâmica II — Trabalho 1).

Rede aerodinâmica (ventilador em sucção, na descarga):

    ambiente -> [entrada perfurada] -> plenum de entrada --+-- canal 1 --+
                                                           +-- canal 2 --+
                                                           +--  ...    --+-> plenum -> ventilador -> ambiente
                                                           +-- canal 5 --+
                                                           +-- fonte  ---+
    fonte = [perfurado de entrada] + [10 obstáculos] + [perfurado de saída]  (série)

Hipóteses principais:
  * regime permanente, ar incompressível, propriedades constantes;
  * plenums de entrada e de saída com pressão uniforme (os ramos em paralelo
    estão submetidos à mesma diferença de pressão);
  * perdas de cada elemento independentes entre si (aditivas);
  * atrito nas paredes da passagem da fonte desprezado (dominado pelas grelhas
    e obstáculos);
  * paredes externas adiabáticas; variações de energia cinética e potencial
    desprezadas no balanço de energia.

Todas as grandezas em unidades SI (m, kg, s, Pa, W, K/°C).
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field, replace
from typing import Dict, List, Tuple

import numpy as np
from scipy.optimize import brentq

# Consoles do Windows (cp1252) não imprimem símbolos como "ṁ" e "Δ": força UTF-8.
for _fluxo in (sys.stdout, sys.stderr):
    if hasattr(_fluxo, "reconfigure"):
        _fluxo.reconfigure(encoding="utf-8")

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ARQ_VENTILADOR = os.path.join(RAIZ, "dados", "curva_ventilador.csv")


# --------------------------------------------------------------------------- #
# Parâmetros                                                                  #
# --------------------------------------------------------------------------- #
@dataclass
class Parametros:
    """Todos os dados do problema, em unidades SI.

    As equações do modelo só leem os valores desta classe. Para estudar outra
    configuração basta criar uma cópia com campos alterados, por exemplo:
        p = replace(Parametros(), sigma_entrada=0.75)
    É assim que as Partes III e IV são feitas.
    """

    # Propriedades do ar
    rho: float = 1.124            # massa específica [kg/m³]
    mu: float = 1.85e-5           # viscosidade dinâmica [Pa·s]
    cp: float = 1005.0            # calor específico [J/(kg·K)]
    T_amb: float = 25.0           # temperatura ambiente [°C]

    # Gabinete (apenas informativo)
    L_gab: float = 0.300
    W_gab: float = 0.200
    H_gab: float = 0.125

    # Canais entre placas
    s_canal: float = 0.025        # espaçamento entre placas [m]
    H_canal: float = 0.125        # altura [m]
    L_canal: float = 0.250        # comprimento na direção do escoamento [m]
    zeta_canal: float = 1.87      # perdas singulares do canal (contração na entrada + expansão na saída)

    # Entrada perfurada do gabinete
    larg_entrada: float = 0.200   # largura da região perfurada [m]
    alt_entrada: float = 0.025    # altura da região perfurada [m]
    sigma_entrada: float = 0.50   # fração de área livre σ = A_livre / A_geométrica [-]

    # Fonte de alimentação
    larg_fonte: float = 0.075     # largura da passagem [m]
    H_fonte: float = 0.125        # altura da passagem [m]; a seção é também a área das grelhas
    sigma_fonte_ent: float = 0.35 # fração livre da grelha de entrada da fonte [-]
    sigma_fonte_sai: float = 0.35 # fração livre da grelha de saída da fonte [-]
    n_obst: int = 10              # número de obstáculos internos (perdas somadas)
    sigma_obst: float = 0.50      # fração livre de cada obstáculo [-]
    Cc: float = 0.62              # coeficiente de contração da veia contraída

    # Correlação de Collar (Koizumi et al., 2009)
    C_collar: float = 1.5

    # Cargas térmicas transferidas ao ar [W] (tabela do enunciado). Canais 1 a 4
    # recebem 10 W de cada placa vizinha; o canal 5 recebe 10 W da placa 4 e os
    # 30 W da placa 5, cuja face externa é adiabática. O número de canais é
    # deduzido do tamanho desta tupla.
    Q_canais: Tuple[float, ...] = (20.0, 20.0, 20.0, 20.0, 40.0)
    Q_fonte: float = 25.0

    # Curva do ventilador (pontos digitalizados da Figura 2)
    arq_ventilador: str = ARQ_VENTILADOR

    # ---- grandezas derivadas -------------------------------------------- #
    # São propriedades (calculadas na hora) para que fiquem sempre coerentes
    # com os campos acima quando estes forem alterados.
    @property
    def n_canais(self) -> int:
        return len(self.Q_canais)

    @property
    def A_canal(self) -> float:
        return self.s_canal * self.H_canal

    @property
    def Dh_canal(self) -> float:
        # Diâmetro hidráulico Dh = 4A/P (seção 25 × 125 mm -> 41,7 mm)
        return 4.0 * self.A_canal / (2.0 * (self.s_canal + self.H_canal))

    @property
    def alfa_canal(self) -> float:
        # Razão de aspecto α = menor/maior dimensão (0,2), usada em fRe(α)
        return min(self.s_canal, self.H_canal) / max(self.s_canal, self.H_canal)

    @property
    def A_entrada(self) -> float:
        return self.larg_entrada * self.alt_entrada

    @property
    def A_fonte(self) -> float:
        return self.larg_fonte * self.H_fonte

    @property
    def Q_total(self) -> float:
        return float(sum(self.Q_canais) + self.Q_fonte)


# --------------------------------------------------------------------------- #
# Correlações elementares                                                     #
# --------------------------------------------------------------------------- #
def K_collar(sigma: float, C: float = 1.5) -> float:
    """Coeficiente de perda de placa perfurada (correlação de Collar).

    K = C(1-σ)/σ², usado em Δp = K ρ Vg²/2, onde Vg = ṁ/(ρ A_g) é a velocidade
    superficial calculada com a área GEOMÉTRICA da grelha (e não com a área
    livre). O efeito da obstrução já está embutido no termo 1/σ².
    """
    return C * (1.0 - sigma) / sigma ** 2


def fRe_retangular(alfa: float) -> float:
    """Produto f·Re (fator de atrito de Darcy) em duto retangular, laminar e desenvolvido.

    Polinômio de Shah & London (1978) em α = menor/maior lado (0 < α ≤ 1);
    vale 96 para placas paralelas (α -> 0) e 56,9 para seção quadrada.
    O fator de atrito é obtido como f = fRe / Re.
    """
    return 96.0 * (1 - 1.3553 * alfa + 1.9467 * alfa ** 2 - 1.7012 * alfa ** 3
                   + 0.9564 * alfa ** 4 - 0.2537 * alfa ** 5)


def zeta_obstaculo(sigma: float, Cc: float = 0.62) -> float:
    """Coeficiente de perda de um obstáculo, referido à velocidade na área livre Vl.

    O escoamento contrai até a veia contraída (área Cc·A_l) e depois se expande:
      ζc = (1/Cc - 1)²  -> perda da re-expansão logo após a veia contraída;
      ζe = (1 - A_l/A_d)² = (1 - σ)²  -> expansão brusca (Borda-Carnot) até a seção total.
    """
    zc = (1.0 / Cc - 1.0) ** 2
    ze = (1.0 - sigma) ** 2
    return zc + ze


def carregar_ventilador(arq: str = ARQ_VENTILADOR) -> Tuple[np.ndarray, np.ndarray]:
    """Lê os pontos (ṁ [kg/s], Δp [Pa]) digitalizados da Figura 2 do enunciado."""
    d = np.loadtxt(arq, delimiter=",", skiprows=1)
    return d[:, 0], d[:, 1]


def dp_ventilador(m, p: Parametros):
    """Elevação de pressão estática do ventilador [Pa] por interpolação linear.

    Acima da vazão livre (último ponto, Δp = 0) a curva não é definida e o
    resultado é NaN, em vez de uma extrapolação sem sentido físico.
    """
    mv, dpv = carregar_ventilador(p.arq_ventilador)
    return np.interp(m, mv, dpv, right=np.nan)


# --------------------------------------------------------------------------- #
# Perdas de pressão de cada elemento (funções da vazão mássica)               #
# --------------------------------------------------------------------------- #
# Cada função recebe a vazão mássica que atravessa o elemento e devolve a perda
# em Pa. São usadas para montar a curva do sistema e, depois de achado o ponto
# de operação, para detalhar a contribuição de cada elemento.

def perdas_entrada(m: float, p: Parametros) -> float:
    """Grelha de entrada do gabinete: é atravessada pela vazão TOTAL (elemento em série)."""
    Vg = m / (p.rho * p.A_entrada)
    return K_collar(p.sigma_entrada, p.C_collar) * p.rho * Vg ** 2 / 2.0


def perdas_canal(mc: float, p: Parametros) -> Dict[str, float]:
    """Perdas em um canal: Δp_c = (fL/Dh + ζ) ρV²/2, separadas em atrito e singular.

    V é a velocidade média no canal e Re é baseado no diâmetro hidráulico.
    Com f = fRe/Re, o termo de atrito fica linear em V (regime laminar).
    """
    V = mc / (p.rho * p.A_canal)
    if V <= 0:
        return {"atrito": 0.0, "singular": 0.0, "total": 0.0}
    Re = p.rho * V * p.Dh_canal / p.mu
    f = fRe_retangular(p.alfa_canal) / Re
    atr = f * p.L_canal / p.Dh_canal * p.rho * V ** 2 / 2.0
    sing = p.zeta_canal * p.rho * V ** 2 / 2.0
    return {"atrito": atr, "singular": sing, "total": atr + sing}


def perdas_fonte(mf: float, p: Parametros) -> Dict[str, float]:
    """Perdas na fonte: grelha de entrada + n obstáculos + grelha de saída (em série).

    As grelhas usam a correlação de Collar com a velocidade de face Vg (seção
    75 × 125 mm). Os obstáculos ocupam a mesma seção, então a velocidade na sua
    área livre é Vl = Vg/σ_obst; as perdas dos n obstáculos são somadas.
    """
    Vg = mf / (p.rho * p.A_fonte)                 # velocidade de face da fonte
    Vl = Vg / p.sigma_obst                        # velocidade na área livre do obstáculo
    ent = K_collar(p.sigma_fonte_ent, p.C_collar) * p.rho * Vg ** 2 / 2.0
    sai = K_collar(p.sigma_fonte_sai, p.C_collar) * p.rho * Vg ** 2 / 2.0
    obs = p.n_obst * zeta_obstaculo(p.sigma_obst, p.Cc) * p.rho * Vl ** 2 / 2.0
    return {"entrada": ent, "obstaculos": obs, "saida": sai, "total": ent + obs + sai}


# --------------------------------------------------------------------------- #
# Inversas: vazão em cada ramo para uma dada diferença de pressão             #
# --------------------------------------------------------------------------- #
# Nos ramos em paralelo a incógnita natural é o Δp comum (plenums de pressão
# uniforme). Por isso é útil escrever ṁ = função(Δp) para cada ramo; as duas
# inversas abaixo são explícitas, sem iteração.
def vazao_canal(dp: float, p: Parametros) -> float:
    """Vazão em UM canal sujeito a Δp.

    Substituindo f = fRe·μ/(ρ V Dh) em Δp_c = (fL/Dh + ζ)ρV²/2 obtém-se
        Δp = a V² + b V,  com  a = ζρ/2  (perdas singulares, inercial)
                               b = fRe·μ·L/(2 Dh²)  (atrito laminar, viscoso)
    e V é a raiz positiva dessa equação do 2º grau.
    """
    a = p.zeta_canal * p.rho / 2.0
    b = fRe_retangular(p.alfa_canal) * p.mu * p.L_canal / (2.0 * p.Dh_canal ** 2)
    V = (-b + np.sqrt(b ** 2 + 4.0 * a * dp)) / (2.0 * a)
    return p.rho * V * p.A_canal


def coef_fonte(p: Parametros) -> float:
    """Coeficiente global da fonte referido à velocidade de face: Δp = K_f ρ Vg²/2.

    Como os elementos estão em série, os coeficientes se somam depois de
    referidos à mesma velocidade: o termo dos obstáculos, definido com
    Vl = Vg/σ_obst, é dividido por σ_obst².
    """
    return (K_collar(p.sigma_fonte_ent, p.C_collar) + K_collar(p.sigma_fonte_sai, p.C_collar)
            + p.n_obst * zeta_obstaculo(p.sigma_obst, p.Cc) / p.sigma_obst ** 2)


def vazao_fonte(dp: float, p: Parametros) -> float:
    """Vazão na fonte sujeita a Δp (todas as perdas são quadráticas: inversão direta)."""
    Vg = np.sqrt(2.0 * dp / (coef_fonte(p) * p.rho))
    return p.rho * Vg * p.A_fonte


def distribuir(m: float, p: Parametros) -> Tuple[float, float, float]:
    """Divide a vazão total ṁ entre os ramos em paralelo.

    Todos os ramos estão sob o mesmo Δp_par; a conservação da massa no plenum
    de entrada exige  n·ṁ_c(Δp_par) + ṁ_f(Δp_par) = ṁ.  Como o lado esquerdo
    cresce monotonicamente com Δp_par, a raiz é única.
    Retorna (Δp_par, ṁ_canal, ṁ_fonte).
    """
    if m <= 0:
        return 0.0, 0.0, 0.0
    g = lambda dp: p.n_canais * vazao_canal(dp, p) + vazao_fonte(dp, p) - m
    # Intervalo de busca: g(0) = -ṁ < 0; dobra-se o limite superior até g mudar
    # de sinal, e o método de Brent encontra a raiz dentro de [0, hi].
    hi = 1.0
    while g(hi) < 0:
        hi *= 2.0
    dp = brentq(g, 0.0, hi, xtol=1e-14, rtol=1e-12)
    return dp, vazao_canal(dp, p), vazao_fonte(dp, p)


def dp_sistema(m, p: Parametros):
    """Curva característica do sistema: Δp_sis(ṁ) = Δp_entrada + Δp_paralelo.

    A entrada está em série com o conjunto em paralelo, então as perdas se
    somam. Aceita um número ou um vetor de vazões (para traçar a curva).
    """
    m_arr = np.atleast_1d(np.asarray(m, dtype=float))
    out = np.array([perdas_entrada(mi, p) + distribuir(mi, p)[0] for mi in m_arr])
    return out if np.ndim(m) else float(out[0])


# --------------------------------------------------------------------------- #
# Solução completa                                                            #
# --------------------------------------------------------------------------- #
@dataclass
class Resultado:
    p: Parametros
    m: float                     # vazão mássica total [kg/s]
    dp_vent: float               # elevação de pressão do ventilador [Pa]
    dp_ent: float                # perda na entrada [Pa]
    dp_par: float                # perda nos ramos em paralelo [Pa]
    m_canal: float               # vazão em cada canal [kg/s]
    m_fonte: float               # vazão na fonte [kg/s]
    V_canal: float               # velocidade média no canal [m/s]
    V_fonte: float               # velocidade de face da fonte [m/s]
    V_entrada: float             # velocidade superficial na entrada [m/s]
    Re_canal: float
    Lh_canal: float              # comprimento de entrada hidrodinâmica [m]
    perdas_canal: Dict[str, float]
    perdas_fonte: Dict[str, float]
    T_canais: List[float]        # temperaturas de saída dos canais [°C]
    T_fonte: float
    T_descarga: float
    verif: Dict[str, float] = field(default_factory=dict)

    @property
    def T_max(self) -> float:
        return max(max(self.T_canais), self.T_fonte)

    @property
    def caminho_T_max(self) -> str:
        temps = {f"Canal {i+1}": T for i, T in enumerate(self.T_canais)}
        temps["Fonte"] = self.T_fonte
        return max(temps, key=temps.get)


def resolver(p: Parametros | None = None) -> Resultado:
    """Resolve o gabinete completo para os parâmetros dados.

    1. Ponto de operação: interseção das curvas do ventilador e do sistema.
    2. Distribuição das vazões e perdas em cada elemento.
    3. Velocidades, Reynolds e comprimento de entrada dos canais.
    4. Balanços de energia: temperatura de saída de cada caminho e da descarga.
    5. Verificações de conservação de massa, energia e fechamento de pressão.
    """
    p = p or Parametros()
    mv, _ = carregar_ventilador(p.arq_ventilador)
    # 1) Ponto de operação: Δp_vent(ṁ) - Δp_sis(ṁ) = 0. Em ṁ ≈ 0 o ventilador
    # supera o sistema (h > 0); na vazão livre do ventilador, Δp_vent = 0 < Δp_sis
    # (h < 0). Logo há uma raiz nesse intervalo, encontrada pelo método de Brent.
    h = lambda m: dp_ventilador(m, p) - dp_sistema(m, p)
    m = brentq(h, 1e-9, mv[-1], xtol=1e-14, rtol=1e-12)

    dp_ent = perdas_entrada(m, p)
    dp_par, mc, mf = distribuir(m, p)
    dpv = float(dp_ventilador(m, p))

    Vc = mc / (p.rho * p.A_canal)
    Vf = mf / (p.rho * p.A_fonte)
    Ve = m / (p.rho * p.A_entrada)
    Re = p.rho * Vc * p.Dh_canal / p.mu
    # Comprimento de entrada hidrodinâmica laminar, L_h ≈ 0,05·Re·Dh. Comparado
    # com L_canal, indica se a hipótese de escoamento desenvolvido é razoável.
    Lh = 0.05 * Re * p.Dh_canal

    # Balanços de energia em cada caminho (volume de controle do canal/fonte),
    # regime permanente, paredes externas adiabáticas, sem variações de energia
    # cinética/potencial:  Q_i = ṁ_i cp (T_s,i - T_amb)  ->  T_s,i = T_amb + Q_i/(ṁ_i cp).
    # Como todos os canais têm a mesma vazão, o mais quente é o de maior carga.
    T_c = [p.T_amb + Q / (mc * p.cp) for Q in p.Q_canais]
    T_f = p.T_amb + p.Q_fonte / (mf * p.cp)
    # Mistura adiabática no plenum de saída: ṁ cp T_d = Σ ṁ_i cp T_i
    T_d = (sum(mc * T for T in T_c) + mf * T_f) / m

    pc, pf = perdas_canal(mc, p), perdas_fonte(mf, p)
    # Verificações (todas devem ser ~0, na precisão de máquina):
    #  - massa: os ramos somam a vazão total;
    #  - energia: a temperatura de mistura reproduz o calor total (145 W);
    #  - pressão: ventilador = entrada + paralelo no ponto de operação;
    #  - resíduos: recalculando as perdas pelas expressões diretas (e não pelas
    #    inversas), canal e fonte dão o mesmo Δp_par.
    verif = {
        "erro_massa_kg_s": p.n_canais * mc + mf - m,
        "erro_energia_W": m * p.cp * (T_d - p.T_amb) - p.Q_total,
        "fechamento_pressao_Pa": dpv - dp_ent - dp_par,
        "residuo_canal_Pa": pc["total"] - dp_par,
        "residuo_fonte_Pa": pf["total"] - dp_par,
    }
    return Resultado(p, m, dpv, dp_ent, dp_par, mc, mf, Vc, Vf, Ve, Re, Lh,
                     pc, pf, T_c, T_f, T_d, verif)


def resumo(r: Resultado) -> str:
    """Texto com os principais resultados (impresso pela Parte II e pelo próprio módulo)."""
    p = r.p
    L = []
    L.append(f"Ponto de operação: ṁ = {r.m*1e3:.3f} g/s  (Q = {r.m/p.rho*1e3:.3f} L/s = "
             f"{r.m/p.rho*2118.88:.2f} cfm),  Δp_vent = {r.dp_vent:.3f} Pa")
    L.append(f"Perdas: entrada = {r.dp_ent:.3f} Pa ({100*r.dp_ent/r.dp_vent:.1f}%), "
             f"paralelo = {r.dp_par:.3f} Pa ({100*r.dp_par/r.dp_vent:.1f}%)")
    L.append(f"  canal: atrito = {r.perdas_canal['atrito']:.4f} Pa, singular = {r.perdas_canal['singular']:.4f} Pa")
    L.append(f"  fonte: grelha ent. = {r.perdas_fonte['entrada']:.4f} Pa, obstáculos = "
             f"{r.perdas_fonte['obstaculos']:.4f} Pa, grelha saída = {r.perdas_fonte['saida']:.4f} Pa")
    L.append(f"Vazões: canal = {r.m_canal*1e3:.4f} g/s ({100*r.m_canal/r.m:.1f}% cada; "
             f"{100*p.n_canais*r.m_canal/r.m:.1f}% nos canais), fonte = {r.m_fonte*1e3:.4f} g/s "
             f"({100*r.m_fonte/r.m:.1f}%)")
    L.append(f"Velocidades: entrada (Vg) = {r.V_entrada:.3f} m/s, canal = {r.V_canal:.3f} m/s, "
             f"fonte (face) = {r.V_fonte:.3f} m/s, obstáculos (Vl) = {r.V_fonte/p.sigma_obst:.3f} m/s")
    L.append(f"Canal: Dh = {p.Dh_canal*1e3:.2f} mm, α = {p.alfa_canal:.2f}, fRe = {fRe_retangular(p.alfa_canal):.2f}, "
             f"Re = {r.Re_canal:.0f}, L_h ≈ 0,05·Re·Dh = {r.Lh_canal:.3f} m (L/L_h = {p.L_canal/r.Lh_canal:.3f})")
    L.append("Temperaturas de saída: " + ", ".join(f"canal {i+1} = {T:.2f} °C" for i, T in enumerate(r.T_canais))
             + f", fonte = {r.T_fonte:.2f} °C, descarga = {r.T_descarga:.2f} °C")
    L.append(f"Maior temperatura: {r.caminho_T_max} ({r.T_max:.2f} °C)")
    L.append("Verificações: " + ", ".join(f"{k} = {v:.2e}" for k, v in r.verif.items()))
    return "\n".join(L)


if __name__ == "__main__":
    print(resumo(resolver()))
