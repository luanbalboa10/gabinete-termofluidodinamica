function dp = perdas_entrada(m, p)
%PERDAS_ENTRADA Perda de pressão [Pa] na grelha de entrada do gabinete.
%   A grelha está em série com todo o resto, então é atravessada pela
%   vazão TOTAL m [kg/s]. Correlação de Collar com a velocidade superficial
%   Vg = m/(rho*A_g), em que A_g = 200 x 25 mm é a área geométrica.
%   Aceita vetores de m.
g  = geometria(p);
Vg = m ./ (p.rho * g.A_entrada);
dp = K_collar(p.sigma_entrada, p.C_collar) * p.rho .* Vg.^2 / 2;
end
