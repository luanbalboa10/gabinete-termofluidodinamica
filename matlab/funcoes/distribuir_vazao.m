function [dp_par, mc, mf] = distribuir_vazao(m, p)
%DISTRIBUIR_VAZAO Divide a vazão total m entre os ramos em paralelo.
%   [dp_par, mc, mf] = distribuir_vazao(m, p) devolve o Δp comum aos ramos
%   [Pa], a vazão em cada canal e a vazão na fonte [kg/s].
%
%   Os canais e a fonte ligam os mesmos plenums (pressão uniforme), logo
%   estão sob o mesmo dp_par. A conservação da massa no plenum de entrada
%   exige  n*mc(dp_par) + mf(dp_par) = m. O lado esquerdo cresce
%   monotonicamente com dp_par, então a raiz é única.
if m <= 0
    dp_par = 0; mc = 0; mf = 0; return
end
n = numel(p.Q_canais);
fun = @(dp) n*vazao_canal(dp, p) + vazao_fonte(dp, p) - m;
% Intervalo de busca: fun(0) = -m < 0; dobra-se o limite superior até fun
% mudar de sinal, e fzero encontra a raiz dentro de [0, hi].
hi = 1;
while fun(hi) < 0, hi = 2*hi; end
dp_par = fzero(fun, [0 hi], optimset('TolX', 1e-14));
mc = vazao_canal(dp_par, p);
mf = vazao_fonte(dp_par, p);
end
