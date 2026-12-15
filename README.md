# Análise térmica e aerodinâmica de um gabinete eletrônico

![Python](https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white)
![MATLAB](https://img.shields.io/badge/MATLAB-R2019b%2B-e16737)
![LaTeX](https://img.shields.io/badge/relat%C3%B3rio-LaTeX-008080?logo=latex&logoColor=white)

Trabalho 1 de **Termofluidodinâmica II** (USP, 2026), baseado em Ellison (1995).

O modelo representa um gabinete eletrônico com ventilação forçada por uma **rede de resistências aerodinâmicas** acoplada a **balanços de energia**. Com ele se determinam o ponto de operação do ventilador, a distribuição das vazões, as perdas de pressão em cada elemento e as temperaturas do ar em cada caminho. O trabalho inclui ainda um estudo paramétrico da grelha de entrada e a avaliação de alternativas de projeto.

📄 **Relatório técnico completo:** [`relatorio/relatorio.pdf`](relatorio/relatorio.pdf)

---

## Sumário

- [O problema](#o-problema)
- [Modelo](#modelo)
- [Resultados](#resultados)
  - [Configuração original](#configuração-original-parte-ii)
  - [Influência da área livre da entrada](#influência-da-área-livre-da-entrada-parte-iii)
  - [Alternativas de projeto](#alternativas-de-projeto-parte-iv)
- [Como executar](#como-executar)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Referências](#referências)

---

## O problema

O ar ambiente (25 °C) entra no gabinete (300 × 200 × 125 mm) por uma grelha perfurada de 200 × 25 mm com 50 % de área livre. Em seguida, ele se divide entre:

- **5 canais** entre placas de circuito impresso (25 × 125 mm de seção, 250 mm de comprimento);
- **uma fonte de alimentação** (passagem de 75 × 125 mm), com grelhas de 35 % de área livre na entrada e na saída e 10 obstáculos internos com 50 % de área livre.

Os escoamentos se reúnem e são descarregados por um ventilador em sucção.

| Caminho | Calor transferido ao ar |
|---|---|
| Canais 1 a 4 | 20 W cada |
| Canal 5 (placa de extremidade, 30 W, mais uma face da placa 4) | 40 W |
| Fonte de alimentação | 25 W |
| **Total** | **145 W** |

## Modelo

### Rede de resistências

A grelha de entrada fica **em série** com seis ramos **em paralelo**: os cinco canais e a fonte. Dentro da fonte, as duas grelhas e os obstáculos estão em série.

```mermaid
flowchart LR
    A((Ambiente)) --> E[Grelha de entrada]
    E --> P1{{Plenum de entrada}}
    P1 --> C1[Canal 1] --> P2{{Plenum de saída}}
    P1 --> C2[Canal 2] --> P2
    P1 --> C3[Canal 3] --> P2
    P1 --> C4[Canal 4] --> P2
    P1 --> C5["Canal 5 (40 W)"] --> P2
    P1 --> FE[Grelha fonte] --> FO[10 obstáculos] --> FS[Grelha fonte] --> P2
    P2 --> V((Ventilador)) --> S((Ambiente))
```

### Perdas de pressão

| Elemento | Expressão |
|---|---|
| Grelhas perfuradas (Collar, $C = 1{,}5$) | $\Delta p = K\,\rho V_g^2/2$, com $K = C(1-\sigma)/\sigma^2$ e $V_g = \dot m/(\rho A_g)$ |
| Canais entre placas | $\Delta p_c = \left(f L/D_h + \zeta\right)\rho V_c^2/2$, com $\zeta = 1{,}87$ e $f\,\mathrm{Re} = 76{,}29$ ($\alpha = 0{,}2$) |
| Obstáculos da fonte | $\Delta p_o = n_o(\zeta_c + \zeta_e)\,\rho V_l^2/2$, com $\zeta_c = (1/C_c - 1)^2$ e $\zeta_e = (1-\sigma_o)^2$ |

### Equações do sistema

$$
\dot m = 5\,\dot m_c + \dot m_f, \qquad
\Delta p_c(\dot m_c) = \Delta p_f(\dot m_f) = \Delta p_{par}, \qquad
\Delta p_{vent}(\dot m) = \Delta p_{ent}(\dot m) + \Delta p_{par}(\dot m)
$$

A temperatura de saída de cada caminho e a da descarga, por mistura adiabática, vêm dos balanços de energia:

$$
T_{s,i} = T_{amb} + \frac{\dot Q_i}{\dot m_i\,c_p}, \qquad
T_d = T_{amb} + \frac{\dot Q_{tot}}{\dot m\,c_p}
$$

A curva do ventilador vem de 19 pontos lidos da figura do enunciado ([`dados/curva_ventilador.csv`](dados/curva_ventilador.csv)), com interpolação linear. As equações são resolvidas pelo método de Brent (`brentq` no Python, `fzero` no MATLAB).

**Verificações automáticas:** em toda solução, o código calcula os erros de conservação de massa e de energia e o fechamento das perdas de pressão. Todos ficam na precisão de máquina (≤ 10⁻¹³). As versões em Python e MATLAB dão os mesmos resultados.

---

## Resultados

### Configuração original (Parte II)

| Grandeza | Valor |
|---|---|
| Ponto de operação | **ṁ = 7,87 g/s** (7,00 L/s), **Δp = 3,50 Pa** |
| Vazão por canal / na fonte | 1,376 g/s (17,5 % cada) / 0,985 g/s (12,5 %) |
| Velocidade média nos canais | 0,39 m/s, Re ≈ 990 (laminar) |
| Comprimento de entrada hidrodinâmica | L_h ≈ 2,1 m, cerca de 8 vezes o comprimento do canal |
| Temperaturas de saída | canais 1–4: 39,5 °C · **canal 5: 53,9 °C** · fonte: 50,3 °C · descarga: 43,3 °C |

<p align="center">
  <img src="resultados/figuras/p2_ponto_operacao.png" width="560" alt="Curvas do ventilador e do sistema com o ponto de operação">
</p>

A **grelha de entrada responde por 94 % da perda de pressão** e é a restrição dominante. Os ramos em paralelo, que estão sujeitos ao mesmo Δp, somam apenas 0,20 Pa.

<p align="center">
  <img src="resultados/figuras/p2_participacao_perdas.png" width="560" alt="Participação dos elementos na perda de pressão">
</p>

O escoamento se divide igualmente entre os canais, sem levar em conta a carga térmica de cada um. Por isso o **canal 5**, com o dobro da carga dos outros, é o caminho mais quente:

<p align="center">
  <img src="resultados/figuras/p2_vazoes_temperaturas.png" width="760" alt="Vazões e temperaturas de saída por caminho">
</p>

### Influência da área livre da entrada (Parte III)

A fração de área livre da entrada foi variada de 30 % a 90 %. A vazão cresce de forma **fortemente sublinear**: triplicar a área livre aumenta a vazão em apenas 44 %. A vazão se aproxima assintoticamente da vazão livre do ventilador (9,0 g/s), e acima de σ ≈ 60 % os ganhos térmicos ficam pequenos.

<p align="center">
  <img src="resultados/figuras/p3_curvas_sistema.png" width="560" alt="Curva do ventilador e curvas do sistema para 30, 50, 75 e 90 % de área livre">
</p>

<p align="center">
  <img src="resultados/figuras/p3_vazao_pressao.png" width="760" alt="Vazão total e elevação de pressão em função da área livre">
  <img src="resultados/figuras/p3_temperaturas.png" width="760" alt="Vazões nos ramos e temperaturas em função da área livre">
</p>

### Alternativas de projeto (Parte IV)

| | Original | A (entrada 75 %) | B (grelhas da fonte 70 %) | C (obstáculos 75 %) | D (A+B+C) |
|---|---|---|---|---|---|
| Vazão total [g/s] | 7,87 | 8,63 | 7,87 | 7,87 | 8,64 |
| Δp do ventilador [Pa] | 3,50 | 1,12 | 3,50 | 3,49 | 1,08 |
| Vazão por canal [g/s] | 1,376 | 1,511 | 1,337 | 1,324 | 1,333 |
| Vazão na fonte [g/s] | 0,985 | 1,072 | 1,185 | 1,250 | 1,975 |
| T canal 5 [°C] | 53,9 | **51,3** | 54,8 | 55,1 | 54,9 |
| T fonte [°C] | 50,3 | 48,2 | 46,0 | 44,9 | **37,6** |
| T descarga [°C] | 43,3 | 41,7 | 43,3 | 43,3 | 41,7 |

<p align="center">
  <img src="resultados/figuras/p4_alternativas.png" width="760" alt="Temperaturas e vazão total por alternativa">
</p>

> **Mais vazão total não significa melhor resfriamento.** Só a alternativa **A**, que atua sobre a resistência em série dominante, reduz a temperatura máxima. As alternativas B, C e D abrem a fonte, que é um ramo em paralelo, e desviam ar dos canais. Com isso o canal 5 esquenta, mesmo quando a vazão total aumenta (caso D).

### Limitações

O escoamento nos canais está em desenvolvimento em todo o comprimento ($L/L_h \approx 0{,}12$), e os plenums foram tratados como ideais. Além disso, a resistência do sistema calculada aqui é cerca de 2,4 vezes menor que a curva de sistema de Ellison (1995): por aquela curva, a vazão seria ≈ 6,9 g/s e o canal 5 chegaria a ≈ 58 °C. A discussão completa está no [relatório](relatorio/relatorio.pdf).

---

## Como executar

### Python (3.8 ou mais recente)

```bash
cd python
pip install -r requirements.txt
python main.py                 # Partes II, III e IV: figuras e tabelas
python modelo_gabinete.py      # apenas o resumo da configuração original
```

As figuras vão para `resultados/figuras/` e as tabelas para `resultados/tabelas/`.

### MATLAB (R2019b ou mais recente)

```matlab
cd matlab
main
```

As tabelas e figuras vão para `resultados/matlab/`. Para rodar só os cálculos, sem gráficos (por exemplo, com `matlab -batch`):

```matlab
gerar_figuras = false; addpath('funcoes');
parte2_configuracao_original; parte3_parametrico; parte4_alternativas
```

### Relatório

```bash
cd relatorio
pdflatex relatorio.tex && pdflatex relatorio.tex
```

### Alterando parâmetros

Todos os dados do problema ficam em um único lugar: a dataclass `Parametros` em [`python/modelo_gabinete.py`](python/modelo_gabinete.py) e a função [`matlab/funcoes/parametros_padrao.m`](matlab/funcoes/parametros_padrao.m). Ali estão a geometria, as frações de área livre, os coeficientes, as propriedades do ar, as cargas térmicas e a curva do ventilador. Para estudar outra configuração, basta mudar esses valores:

```python
from dataclasses import replace
from modelo_gabinete import Parametros, resolver, resumo

p = replace(Parametros(), sigma_entrada=0.75, Q_canais=(20, 20, 20, 20, 50))
print(resumo(resolver(p)))
```

---

## Estrutura do repositório

```
├── dados/
│   └── curva_ventilador.csv          # pontos lidos da curva do ventilador
├── python/
│   ├── modelo_gabinete.py            # modelo: parâmetros, perdas, distribuição, balanços, verificações
│   ├── parte2_configuracao_original.py
│   ├── parte3_parametrico.py
│   ├── parte4_alternativas.py
│   ├── main.py                       # executa as Partes II, III e IV
│   ├── estilo.py                     # estilo comum dos gráficos
│   └── requirements.txt
├── matlab/
│   ├── funcoes/                      # modelo, uma função por arquivo
│   │   ├── parametros_padrao.m       # todos os dados do problema
│   │   ├── resolver_gabinete.m       # ponto de operação, temperaturas e verificações
│   │   └── ...                       # perdas_*, vazao_*, distribuir_vazao, dp_sistema, ...
│   ├── parte2_configuracao_original.m
│   ├── parte3_parametrico.m
│   ├── parte4_alternativas.m
│   └── main.m
├── resultados/
│   ├── figuras/                      # gráficos (Python), usados no relatório
│   ├── tabelas/                      # tabelas CSV (Python)
│   └── matlab/                       # tabelas CSV (MATLAB)
└── relatorio/
    ├── relatorio.tex                 # código-fonte LaTeX
    └── relatorio.pdf                 # relatório compilado
```

## Referências

- ELLISON, G. N. Fan cooled enclosure analysis using a first order method. *Electronics Cooling*, 1995.
- KOIZUMI, K. et al. Effect of shape parameters on flow resistance of perforated plates and the flow resistance characteristic for design of natural air cooled electronic equipment. *Journal of Environment and Engineering*, v. 4, n. 3, p. 502–511, 2009.
- SHAH, R. K.; LONDON, A. L. *Laminar Flow Forced Convection in Ducts*. Academic Press, 1978.
- IDELCHIK, I. E. *Handbook of Hydraulic Resistance*. 3. ed. Begell House, 1996.

---

**Autor:** Luan Guio Cotini, Termofluidodinâmica II, USP, 2026.
