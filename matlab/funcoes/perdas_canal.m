function d = perdas_canal(mc, p)
%PERDAS_CANAL Perdas de pressão [Pa] em UM canal com vazão mc [kg/s].
%   dp_c = (f*L/Dh + zeta)*rho*V^2/2, separada em
%     d.atrito   - parcela distribuída, f = fRe/Re (laminar desenvolvido);
%     d.singular - parcela localizada (zeta = 1,87);
%     d.total    - soma das duas.
%   V é a velocidade média no canal e Re é baseado no diâmetro hidráulico.
g = geometria(p);
V = mc / (p.rho * g.A_canal);
Re = p.rho * V * g.Dh_canal / p.mu;
f  = fRe_retangular(g.alfa) / Re;
d.atrito   = f * p.L_canal / g.Dh_canal * p.rho * V^2 / 2;
d.singular = p.zeta_canal * p.rho * V^2 / 2;
d.total    = d.atrito + d.singular;
end
