function [dp_par, mc, mf] = distribuir_vazao(m, p)
%DISTRIBUIR_VAZAO Resolve os ramos em paralelo: n*mc(dp) + mf(dp) = m.
if m <= 0
    dp_par = 0; mc = 0; mf = 0; return
end
n = numel(p.Q_canais);
fun = @(dp) n*vazao_canal(dp, p) + vazao_fonte(dp, p) - m;
hi = 1;
while fun(hi) < 0, hi = 2*hi; end
dp_par = fzero(fun, [0 hi], optimset('TolX', 1e-14));
mc = vazao_canal(dp_par, p);
mf = vazao_fonte(dp_par, p);
end
