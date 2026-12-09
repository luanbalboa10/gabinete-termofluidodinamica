# Análise térmica e aerodinâmica de um gabinete eletrônico

Trabalho 1 de **Termofluidodinâmica II** (USP, 2026). O trabalho modela um gabinete eletrônico com ventilação forçada por meio de uma rede de resistências aerodinâmicas acoplada a balanços de energia. O problema é baseado em Ellison (1995).

O ar entra por uma grelha perfurada e se divide entre **5 canais entre placas** e **uma fonte de alimentação**, todos em paralelo, antes de ser descarregado pelo ventilador. O modelo calcula:

- o ponto de operação do ventilador;
- a distribuição das vazões;
- as perdas de pressão em cada elemento;
- os números de Reynolds;
- as temperaturas de saída do ar em cada caminho.

Também inclui a análise paramétrica da área livre da entrada e a avaliação das alternativas de projeto.

O modelo foi implementado em **Python** e em **MATLAB**. As duas versões dão os mesmos resultados.

## Principais resultados

| | Original | A (entrada 75 %) | B (grelhas da fonte 70 %) | C (obstáculos 75 %) | D (A+B+C) |
|---|---|---|---|---|---|
| Vazão total [g/s] | 7,87 | 8,63 | 7,87 | 7,87 | 8,64 |
| Δp do ventilador [Pa] | 3,50 | 1,12 | 3,50 | 3,49 | 1,08 |
| Vazão por canal [g/s] | 1,376 | 1,511 | 1,337 | 1,324 | 1,333 |
| Vazão na fonte [g/s] | 0,985 | 1,072 | 1,185 | 1,250 | 1,975 |
| T canal 5 [°C] | 53,9 | **51,3** | 54,8 | 55,1 | 54,9 |
| T fonte [°C] | 50,3 | 48,2 | 46,0 | 44,9 | **37,6** |
| T descarga [°C] | 43,3 | 41,7 | 43,3 | 43,3 | 41,7 |

- A grelha de entrada responde por **94 % da perda de pressão** e é a restrição dominante.
- O **canal 5** (40 W) é o caminho mais quente em todas as configurações.
- Apenas a alternativa **A** reduz a temperatura máxima. As alternativas B, C e D desviam ar dos canais para a fonte e **pioram** o canal 5, mesmo quando a vazão total aumenta.

## Estrutura do repositório

```
├── dados/
│   └── curva_ventilador.csv        # pontos digitalizados da curva do ventilador (Figura 2)
├── python/
│   ├── modelo_gabinete.py          # modelo: parâmetros, perdas, distribuição, balanços, verificações
│   ├── estilo.py                   # estilo comum dos gráficos
│   ├── parte2_configuracao_original.py
│   ├── parte3_parametrico.py
│   ├── parte4_alternativas.py
│   ├── main.py                     # executa as Partes II, III e IV
│   └── requirements.txt
├── matlab/
│   ├── funcoes/                    # modelo (uma função por arquivo)
│   │   ├── parametros_padrao.m     # todos os dados do problema
│   │   ├── resolver_gabinete.m     # ponto de operação + temperaturas + verificações
│   │   └── ...                     # perdas_*, vazao_*, distribuir_vazao, dp_sistema, ...
│   ├── parte2_configuracao_original.m
│   ├── parte3_parametrico.m
│   ├── parte4_alternativas.m
│   └── main.m                      # executa as Partes II, III e IV
├── resultados/
│   ├── figuras/                    # gráficos gerados pelo Python (usados no relatório)
│   ├── tabelas/                    # tabelas CSV geradas pelo Python
│   └── matlab/                     # tabelas (e figuras) geradas pelo MATLAB
└── relatorio/
    ├── relatorio.tex               # relatório técnico (LaTeX)
    └── relatorio.pdf               # relatório compilado
```

## Como executar

### Python (3.8 ou mais recente)

```bash
cd python
pip install -r requirements.txt
python main.py                 # todas as partes
python modelo_gabinete.py      # só o resumo da configuração original
```

As figuras vão para `resultados/figuras/` e as tabelas para `resultados/tabelas/`.

### MATLAB (R2019b ou mais recente)

```matlab
cd matlab
main
```

As tabelas e figuras vão para `resultados/matlab/`. Para rodar só os cálculos, sem gráficos (por exemplo, com `matlab -batch`), use:

```matlab
gerar_figuras = false; addpath('funcoes');
parte2_configuracao_original; parte3_parametrico; parte4_alternativas
```

### Relatório

```bash
cd relatorio
pdflatex relatorio.tex && pdflatex relatorio.tex
```

## Como alterar parâmetros

Todos os dados do problema ficam em um único lugar: a dataclass `Parametros` em `python/modelo_gabinete.py` e a função `parametros_padrao.m` no MATLAB. Isso inclui geometria, frações de área livre, coeficientes, propriedades do ar, cargas térmicas e o arquivo da curva do ventilador. Para estudar outra configuração, basta alterar esses valores. As equações não precisam mudar.

```python
from dataclasses import replace
from modelo_gabinete import Parametros, resolver, resumo

p = replace(Parametros(), sigma_entrada=0.75, Q_canais=(20, 20, 20, 20, 40))
print(resumo(resolver(p)))
```

```matlab
p = parametros_padrao(); p.sigma_entrada = 0.75;
r = resolver_gabinete(p)
```

## Modelo em resumo

- **Entrada e grelhas da fonte.** Usam a correlação de Collar, `K = C(1−σ)/σ²` com `C = 1,5`, e `Δp = Kρ·Vg²/2`.
- **Canais.** `Δp = (fL/Dh + ζ)ρ·V²/2`, com `ζ = 1,87`. O `fRe` vem da correlação laminar para dutos retangulares, com α = 0,2, o que dá `fRe = 76,3`.
- **Obstáculos da fonte.** São 10 contrações seguidas de expansões: `Δp = n(ζc + ζe)ρ·Vl²/2`, com `Cc = 0,62`.
- **Rede.** A entrada fica em série com 6 ramos em paralelo (5 canais e a fonte), todos com o mesmo Δp. As vazões dos ramos são invertidas de forma explícita, e `Σṁᵢ = ṁ` é resolvido pelo método de Brent (`brentq` no Python, `fzero` no MATLAB).
- **Ponto de operação.** É a raiz de `Δp_vent(ṁ) = Δp_sis(ṁ)`, com interpolação linear da curva do ventilador.
- **Energia.** Em cada caminho, `T_s = T_amb + Q/(ṁ·cp)`. A descarga é a mistura adiabática das correntes.
- **Verificações automáticas.** O código confere o resíduo de massa, de energia e de fechamento de pressão. Todos ficam abaixo de 1e-12.

## Referências

- ELLISON, G. N. *Fan Cooled Enclosure Analysis Using a First Order Method*. Electronics Cooling, 1995.
- KOIZUMI et al. *Effect of Shape Parameters on Flow Resistance of Perforated Plates…*. Journal of Environment and Engineering, 4(3), 502–511, 2009.
- SHAH, R. K.; LONDON, A. L. *Laminar Flow Forced Convection in Ducts*. Academic Press, 1978.
