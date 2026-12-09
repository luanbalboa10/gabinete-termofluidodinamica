function mf = vazao_fonte(dp, p)
%VAZAO_FONTE Inversa de dp = K_f rho Vg^2/2 para a fonte.
g  = geometria(p);
Kf = K_collar(p.sigma_fonte_ent, p.C_collar) + K_collar(p.sigma_fonte_sai, p.C_collar) ...
   + p.n_obst * zeta_obstaculo(p.sigma_obst, p.Cc) / p.sigma_obst^2;
Vg = sqrt(2 * dp / (Kf * p.rho));
mf = p.rho * Vg * g.A_fonte;
end
