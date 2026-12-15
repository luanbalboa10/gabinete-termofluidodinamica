function z = zeta_obstaculo(sigma, Cc)
%ZETA_OBSTACULO Coeficiente de perda de um obstáculo, referido à velocidade na área livre.
%   O escoamento contrai até a veia contraída (área Cc*A_l) e depois se
%   expande até a seção total:
%     zeta_c = (1/Cc - 1)^2  - perda da re-expansão logo após a veia contraída;
%     zeta_e = (1 - sigma)^2 - expansão brusca (Borda-Carnot), sigma = A_l/A_d.
z = (1/Cc - 1)^2 + (1 - sigma)^2;
end
