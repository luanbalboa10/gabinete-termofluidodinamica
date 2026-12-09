function dp = dp_sistema(m, p)
%DP_SISTEMA Curva característica do sistema: entrada (série) + ramos em paralelo.
dp = zeros(size(m));
for i = 1:numel(m)
    dp(i) = perdas_entrada(m(i), p) + distribuir_vazao(m(i), p);
end
end
