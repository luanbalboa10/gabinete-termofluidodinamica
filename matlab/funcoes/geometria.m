function g = geometria(p)
%GEOMETRIA Grandezas geométricas derivadas dos parâmetros (unidades SI).
%   São recalculadas a partir de p sempre que necessário, para continuarem
%   coerentes quando algum parâmetro é alterado (Partes III e IV).
g.n_canais  = numel(p.Q_canais);                      % número de canais = nº de cargas
g.A_canal   = p.s_canal * p.H_canal;                  % seção de um canal [m^2]
g.Dh_canal  = 4 * g.A_canal / (2 * (p.s_canal + p.H_canal));   % Dh = 4A/P [m]
g.alfa      = min(p.s_canal, p.H_canal) / max(p.s_canal, p.H_canal);  % razão de aspecto
g.A_entrada = p.larg_entrada * p.alt_entrada;         % área geométrica da grelha de entrada [m^2]
g.A_fonte   = p.larg_fonte * p.H_fonte;               % seção da fonte = área das suas grelhas [m^2]
g.Q_total   = sum(p.Q_canais) + p.Q_fonte;            % calor total transferido ao ar [W]
end
