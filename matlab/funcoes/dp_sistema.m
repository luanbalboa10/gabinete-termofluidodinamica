function dp = dp_sistema(m, p)
%DP_SISTEMA Curva característica do sistema [Pa] para a vazão total m [kg/s].
%   A grelha de entrada está em SÉRIE com o conjunto de ramos em paralelo,
%   então  dp_sis(m) = dp_entrada(m) + dp_paralelo(m).
%   Aceita um vetor de vazões (usado para traçar a curva); cada ponto exige
%   resolver a divisão entre os ramos, por isso o laço.
dp = zeros(size(m));
for i = 1:numel(m)
    % distribuir_vazao devolve dp_par como primeira saída
    dp(i) = perdas_entrada(m(i), p) + distribuir_vazao(m(i), p);
end
end
