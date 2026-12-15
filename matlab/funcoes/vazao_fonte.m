function mf = vazao_fonte(dp, p)
%VAZAO_FONTE Vazão [kg/s] na fonte sujeita à diferença de pressão dp [Pa].
%   Todas as perdas da fonte são quadráticas, então ela se reduz a um único
%   coeficiente global Kf referido à velocidade de face Vg:
%       dp = Kf*rho*Vg^2/2  ->  Vg = sqrt(2*dp/(Kf*rho)).
%   Elementos em série somam seus coeficientes depois de referidos à mesma
%   velocidade: o termo dos obstáculos, definido com Vl = Vg/sigma_obst, é
%   dividido por sigma_obst^2.
g  = geometria(p);
Kf = K_collar(p.sigma_fonte_ent, p.C_collar) + K_collar(p.sigma_fonte_sai, p.C_collar) ...
   + p.n_obst * zeta_obstaculo(p.sigma_obst, p.Cc) / p.sigma_obst^2;
Vg = sqrt(2 * dp / (Kf * p.rho));
mf = p.rho * Vg * g.A_fonte;
end
