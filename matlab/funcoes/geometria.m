function g = geometria(p)
%GEOMETRIA Grandezas geométricas derivadas dos parâmetros.
g.n_canais  = numel(p.Q_canais);
g.A_canal   = p.s_canal * p.H_canal;
g.Dh_canal  = 4 * g.A_canal / (2 * (p.s_canal + p.H_canal));
g.alfa      = min(p.s_canal, p.H_canal) / max(p.s_canal, p.H_canal);
g.A_entrada = p.larg_entrada * p.alt_entrada;
g.A_fonte   = p.larg_fonte * p.H_fonte;
g.Q_total   = sum(p.Q_canais) + p.Q_fonte;
end
