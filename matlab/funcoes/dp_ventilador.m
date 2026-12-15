function dp = dp_ventilador(m, p)
%DP_VENTILADOR Elevação de pressão estática do ventilador [Pa] para a vazão m [kg/s].
%   Interpolação linear entre os pontos digitalizados, como pede o
%   enunciado. Fora da faixa da curva (acima da vazão livre) o resultado é
%   NaN, em vez de uma extrapolação sem sentido físico.
dados = carregar_ventilador(p.arq_ventilador);
dp = interp1(dados(:,1), dados(:,2), m, 'linear', NaN);
end
