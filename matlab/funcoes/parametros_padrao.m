function p = parametros_padrao()
%PARAMETROS_PADRAO Dados do problema do gabinete (unidades SI).
%   Todas as equações do modelo leem os valores desta struct. Para estudar
%   outra configuração, altere os campos da struct retornada, sem
%   reformular as equações. Exemplo (alternativa A da Parte IV):
%       p = parametros_padrao();  p.sigma_entrada = 0.75;
%       r = resolver_gabinete(p);

% Raiz do projeto (três níveis acima deste arquivo: funcoes -> matlab -> raiz)
raiz = fileparts(fileparts(fileparts(mfilename('fullpath'))));

% Propriedades do ar (constantes)
p.rho   = 1.124;      % massa específica [kg/m^3]
p.mu    = 1.85e-5;    % viscosidade dinâmica [Pa.s]
p.cp    = 1005;       % calor específico [J/(kg.K)]
p.T_amb = 25;         % temperatura ambiente [°C]

% Canais entre placas
p.s_canal    = 0.025; % espaçamento entre placas [m]
p.H_canal    = 0.125; % altura [m]
p.L_canal    = 0.250; % comprimento na direção do escoamento [m]
p.zeta_canal = 1.87;  % perdas singulares (contração na entrada + expansão na saída)

% Entrada perfurada do gabinete
p.larg_entrada  = 0.200;  % largura da região perfurada [m]
p.alt_entrada   = 0.025;  % altura da região perfurada [m]
p.sigma_entrada = 0.50;   % fração de área livre = A_livre/A_geométrica [-]

% Fonte de alimentação
p.larg_fonte      = 0.075;  % largura da passagem [m]
p.H_fonte         = 0.125;  % altura da passagem [m]
p.sigma_fonte_ent = 0.35;   % fração livre da grelha de entrada da fonte [-]
p.sigma_fonte_sai = 0.35;   % fração livre da grelha de saída da fonte [-]
p.n_obst          = 10;     % número de obstáculos internos (perdas somadas)
p.sigma_obst      = 0.50;   % fração livre de cada obstáculo [-]
p.Cc              = 0.62;   % coeficiente de contração da veia contraída

% Correlação de Collar para placas perfuradas (Koizumi et al., 2009)
p.C_collar = 1.5;

% Cargas térmicas transferidas ao ar [W]. Canais 1 a 4: 10 W de cada placa
% vizinha; canal 5: 10 W da placa 4 + 30 W da placa 5 (face externa
% adiabática). O número de canais é deduzido do tamanho deste vetor.
p.Q_canais = [20 20 20 20 40];
p.Q_fonte  = 25;

% Curva do ventilador digitalizada da Figura 2 do enunciado
p.arq_ventilador = fullfile(raiz, 'dados', 'curva_ventilador.csv');
end
