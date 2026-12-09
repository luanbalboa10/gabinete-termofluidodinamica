function r = resolver_gabinete(p)
%RESOLVER_GABINETE Ponto de operação, distribuição de vazões, perdas e temperaturas.
if nargin < 1, p = parametros_padrao(); end
g = geometria(p);
dados = carregar_ventilador(p.arq_ventilador);

% Ponto de operação: dp_ventilador(m) = dp_sistema(m)
h = @(m) dp_ventilador(m, p) - dp_sistema(m, p);
r.m = fzero(h, [1e-9 dados(end,1)], optimset('TolX', 1e-14));

[r.dp_par, r.m_canal, r.m_fonte] = distribuir_vazao(r.m, p);
r.dp_ent  = perdas_entrada(r.m, p);
r.dp_vent = dp_ventilador(r.m, p);

r.V_entrada = r.m / (p.rho * g.A_entrada);
r.V_canal   = r.m_canal / (p.rho * g.A_canal);
r.V_fonte   = r.m_fonte / (p.rho * g.A_fonte);
r.Re_canal  = p.rho * r.V_canal * g.Dh_canal / p.mu;
r.Lh_canal  = 0.05 * r.Re_canal * g.Dh_canal;
r.perdas_canal = perdas_canal(r.m_canal, p);
r.perdas_fonte = perdas_fonte(r.m_fonte, p);

% Balanços de energia (regime permanente, paredes adiabáticas)
r.T_canais   = p.T_amb + p.Q_canais / (r.m_canal * p.cp);
r.T_fonte    = p.T_amb + p.Q_fonte / (r.m_fonte * p.cp);
r.T_descarga = (r.m_canal * sum(r.T_canais) + r.m_fonte * r.T_fonte) / r.m;
[r.T_max, imax] = max([r.T_canais r.T_fonte]);
nomes = [compose('Canal %d', 1:g.n_canais) {'Fonte'}];
r.caminho_T_max = nomes{imax};

% Verificações de conservação e fechamento
r.verif.erro_massa   = g.n_canais * r.m_canal + r.m_fonte - r.m;
r.verif.erro_energia = r.m * p.cp * (r.T_descarga - p.T_amb) - g.Q_total;
r.verif.fechamento_p = r.dp_vent - r.dp_ent - r.dp_par;
r.verif.residuo_canal = r.perdas_canal.total - r.dp_par;
r.verif.residuo_fonte = r.perdas_fonte.total - r.dp_par;
end
