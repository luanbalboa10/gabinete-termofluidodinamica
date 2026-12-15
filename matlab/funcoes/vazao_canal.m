function mc = vazao_canal(dp, p)
%VAZAO_CANAL Vazão [kg/s] em UM canal sujeito à diferença de pressão dp [Pa].
%   Inversa explícita de perdas_canal. Substituindo f = fRe*mu/(rho*V*Dh)
%   em dp = (f*L/Dh + zeta)*rho*V^2/2, obtém-se
%       dp = a*V^2 + b*V,  a = zeta*rho/2           (perdas singulares)
%                          b = fRe*mu*L/(2*Dh^2)    (atrito laminar, linear em V)
%   e V é a raiz positiva dessa equação do 2º grau.
g = geometria(p);
a = p.zeta_canal * p.rho / 2;
b = fRe_retangular(g.alfa) * p.mu * p.L_canal / (2 * g.Dh_canal^2);
V = (-b + sqrt(b^2 + 4*a*dp)) / (2*a);
mc = p.rho * V * g.A_canal;
end
