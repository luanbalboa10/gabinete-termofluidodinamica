function d = perdas_canal(mc, p)
%PERDAS_CANAL Perdas em um canal: atrito (fL/Dh) e singular (zeta).
g = geometria(p);
V = mc / (p.rho * g.A_canal);
Re = p.rho * V * g.Dh_canal / p.mu;
f  = fRe_retangular(g.alfa) / Re;
d.atrito   = f * p.L_canal / g.Dh_canal * p.rho * V^2 / 2;
d.singular = p.zeta_canal * p.rho * V^2 / 2;
d.total    = d.atrito + d.singular;
end
