function K = K_collar(sigma, C)
%K_COLLAR Coeficiente de perda de placa perfurada (correlação de Collar).
%   K = K_collar(sigma, C) devolve K = C(1 - sigma)/sigma^2, a ser usado em
%   dp = K*rho*Vg^2/2, onde Vg = m/(rho*A_g) é a velocidade superficial
%   calculada com a área GEOMÉTRICA da grelha (não com a área livre).
%   sigma = A_livre/A_geométrica; C = 1,5 (Koizumi et al., 2009).
%   Aceita vetores de sigma (operações elemento a elemento).
K = C .* (1 - sigma) ./ sigma.^2;
end
