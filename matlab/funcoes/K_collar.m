function K = K_collar(sigma, C)
%K_COLLAR Coeficiente de perda de placa perfurada (Collar), base em Vg.
K = C .* (1 - sigma) ./ sigma.^2;
end
