function p = parametros_padrao()
%PARAMETROS_PADRAO Dados do problema do gabinete (unidades SI).
%   Altere os campos da struct retornada para estudar outras configurações
%   sem reformular as equações.

raiz = fileparts(fileparts(fileparts(mfilename('fullpath'))));

% Propriedades do ar
p.rho   = 1.124;      % massa específica [kg/m^3]
p.mu    = 1.85e-5;    % viscosidade dinâmica [Pa.s]
p.cp    = 1005;       % calor específico [J/(kg.K)]
p.T_amb = 25;         % temperatura ambiente [°C]

% Canais entre placas
p.s_canal    = 0.025; % espaçamento [m]
p.H_canal    = 0.125; % altura [m]
p.L_canal    = 0.250; % comprimento [m]
p.zeta_canal = 1.87;  % perdas singulares

% Entrada perfurada do gabinete
p.larg_entrada  = 0.200;
p.alt_entrada   = 0.025;
p.sigma_entrada = 0.50;

% Fonte de alimentação
p.larg_fonte      = 0.075;
p.H_fonte         = 0.125;
p.sigma_fonte_ent = 0.35;
p.sigma_fonte_sai = 0.35;
p.n_obst          = 10;
p.sigma_obst      = 0.50;
p.Cc              = 0.62;

% Correlação de Collar
p.C_collar = 1.5;

% Cargas térmicas transferidas ao ar [W]
p.Q_canais = [20 20 20 20 40];
p.Q_fonte  = 25;

% Curva do ventilador digitalizada (Figura 2)
p.arq_ventilador = fullfile(raiz, 'dados', 'curva_ventilador.csv');
end
