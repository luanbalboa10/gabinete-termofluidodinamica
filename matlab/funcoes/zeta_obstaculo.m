function z = zeta_obstaculo(sigma, Cc)
%ZETA_OBSTACULO Contração + expansão, referida à velocidade na área livre.
z = (1/Cc - 1)^2 + (1 - sigma)^2;
end
