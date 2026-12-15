function r = resolver_gabinete(p)
%RESOLVER_GABINETE Resolve o gabinete completo para os parâmetros p.
%   r = resolver_gabinete(p) devolve uma struct com:
%     1. o ponto de operação (r.m [kg/s], r.dp_vent [Pa]);
%     2. a distribuição das vazões e as perdas em cada elemento;
%     3. velocidades, Reynolds e comprimento de entrada dos canais;
%     4. temperaturas de saída de cada caminho e da descarga [°C];
%     5. verificações de conservação de massa, energia e pressão (r.verif).
%   Sem argumentos, usa parametros_padrao() (configuração original).
if nargin < 1, p = parametros_padrao(); end
g = geometria(p);
dados = carregar_ventilador(p.arq_ventilador);

% 1) Ponto de operação: dp_ventilador(m) = dp_sistema(m).
% Em m ~ 0 o ventilador supera o sistema (h > 0); na vazão livre do
% ventilador (último ponto da curva, dp = 0) o sistema vence (h < 0).
% Há, portanto, uma raiz nesse intervalo, encontrada por fzero.
h = @(m) dp_ventilador(m, p) - dp_sistema(m, p);
r.m = fzero(h, [1e-9 dados(end,1)], optimset('TolX', 1e-14));

% 2) Divisão da vazão entre os ramos e perdas de pressão
[r.dp_par, r.m_canal, r.m_fonte] = distribuir_vazao(r.m, p);
r.dp_ent  = perdas_entrada(r.m, p);
r.dp_vent = dp_ventilador(r.m, p);

% 3) Velocidades (de face/superficiais) e regime de escoamento nos canais
r.V_entrada = r.m / (p.rho * g.A_entrada);
r.V_canal   = r.m_canal / (p.rho * g.A_canal);
r.V_fonte   = r.m_fonte / (p.rho * g.A_fonte);
r.Re_canal  = p.rho * r.V_canal * g.Dh_canal / p.mu;
% Comprimento de entrada hidrodinâmica laminar, Lh ~ 0,05*Re*Dh. Comparado
% com L_canal, indica se a hipótese de escoamento desenvolvido é razoável.
r.Lh_canal  = 0.05 * r.Re_canal * g.Dh_canal;
r.perdas_canal = perdas_canal(r.m_canal, p);
r.perdas_fonte = perdas_fonte(r.m_fonte, p);

% 4) Balanços de energia em cada caminho (regime permanente, paredes
% externas adiabáticas, sem variação de energia cinética/potencial):
%   Q_i = m_i*cp*(T_s,i - T_amb)  ->  T_s,i = T_amb + Q_i/(m_i*cp)
r.T_canais   = p.T_amb + p.Q_canais / (r.m_canal * p.cp);
r.T_fonte    = p.T_amb + p.Q_fonte / (r.m_fonte * p.cp);
% Mistura adiabática no plenum de saída: m*T_d = soma(m_i*T_i)
r.T_descarga = (r.m_canal * sum(r.T_canais) + r.m_fonte * r.T_fonte) / r.m;
% Caminho mais quente entre os seis (5 canais + fonte)
[r.T_max, imax] = max([r.T_canais r.T_fonte]);
nomes = [compose('Canal %d', 1:g.n_canais) {'Fonte'}];
r.caminho_T_max = nomes{imax};

% 5) Verificações (todas devem ser ~0, na precisão de máquina):
%   massa    - os ramos somam a vazão total;
%   energia  - a temperatura de mistura reproduz o calor total (145 W);
%   pressão  - ventilador = entrada + paralelo no ponto de operação;
%   resíduos - recalculando as perdas pelas expressões diretas (e não pelas
%              inversas), canal e fonte dão o mesmo dp_par.
r.verif.erro_massa   = g.n_canais * r.m_canal + r.m_fonte - r.m;
r.verif.erro_energia = r.m * p.cp * (r.T_descarga - p.T_amb) - g.Q_total;
r.verif.fechamento_p = r.dp_vent - r.dp_ent - r.dp_par;
r.verif.residuo_canal = r.perdas_canal.total - r.dp_par;
r.verif.residuo_fonte = r.perdas_fonte.total - r.dp_par;
end
