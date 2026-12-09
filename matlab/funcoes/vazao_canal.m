function mc = vazao_canal(dp, p)
%VAZAO_CANAL Inversa explícita de dp = a V^2 + b V para um canal.
g = geometria(p);
a = p.zeta_canal * p.rho / 2;
b = fRe_retangular(g.alfa) * p.mu * p.L_canal / (2 * g.Dh_canal^2);
V = (-b + sqrt(b^2 + 4*a*dp)) / (2*a);
mc = p.rho * V * g.A_canal;
end
