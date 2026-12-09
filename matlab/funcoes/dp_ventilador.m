function dp = dp_ventilador(m, p)
%DP_VENTILADOR Elevação de pressão estática do ventilador [Pa] (interpolação linear).
dados = carregar_ventilador(p.arq_ventilador);
dp = interp1(dados(:,1), dados(:,2), m, 'linear', NaN);
end
