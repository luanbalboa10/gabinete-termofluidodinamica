function fRe = fRe_retangular(a)
%FRE_RETANGULAR f.Re (Darcy) laminar desenvolvido em duto retangular, a = razão de aspecto.
fRe = 96 * (1 - 1.3553*a + 1.9467*a.^2 - 1.7012*a.^3 + 0.9564*a.^4 - 0.2537*a.^5);
end
