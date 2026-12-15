function d = perdas_fonte(mf, p)
%PERDAS_FONTE Perdas de pressão [Pa] na fonte com vazão mf [kg/s].
%   Grelha de entrada + n obstáculos + grelha de saída, em série:
%     d.entrada, d.saida - correlação de Collar com a velocidade de face Vg;
%     d.obstaculos       - n*(zeta_c + zeta_e)*rho*Vl^2/2, com Vl na área livre;
%     d.total            - soma das três parcelas.
%   Os obstáculos ocupam a mesma seção da fonte (75 x 125 mm), então a
%   velocidade na sua área livre é Vl = Vg/sigma_obst.
g  = geometria(p);
Vg = mf / (p.rho * g.A_fonte);   % velocidade de face
Vl = Vg / p.sigma_obst;          % velocidade na área livre dos obstáculos
d.entrada    = K_collar(p.sigma_fonte_ent, p.C_collar) * p.rho * Vg^2 / 2;
d.saida      = K_collar(p.sigma_fonte_sai, p.C_collar) * p.rho * Vg^2 / 2;
d.obstaculos = p.n_obst * zeta_obstaculo(p.sigma_obst, p.Cc) * p.rho * Vl^2 / 2;
d.total      = d.entrada + d.obstaculos + d.saida;
end
