function dp = perdas_entrada(m, p)
%PERDAS_ENTRADA Perda na grelha de entrada do gabinete (vazão total).
g  = geometria(p);
Vg = m ./ (p.rho * g.A_entrada);
dp = K_collar(p.sigma_entrada, p.C_collar) * p.rho .* Vg.^2 / 2;
end
