function fRe = fRe_retangular(a)
%FRE_RETANGULAR Produto f*Re (Darcy) em duto retangular, laminar e desenvolvido.
%   fRe = fRe_retangular(a), com a = menor/maior lado da seção (0 < a <= 1).
%   Polinômio de Shah & London (1978): vale 96 para placas paralelas (a -> 0)
%   e 56,9 para seção quadrada. Para os canais (a = 0,2), fRe = 76,29.
%   O fator de atrito é obtido depois como f = fRe/Re.
fRe = 96 * (1 - 1.3553*a + 1.9467*a.^2 - 1.7012*a.^3 + 0.9564*a.^4 - 0.2537*a.^5);
end
