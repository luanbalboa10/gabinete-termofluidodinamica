%% PARTE IV — Alternativas de projeto A, B, C e D
% Cada alternativa é a configuração original com alguns parâmetros trocados;
% nenhuma equação muda. A atua na entrada (em SÉRIE: muda a vazão total);
% B e C atuam na fonte (um ramo em PARALELO: mudam a divisão da vazão).
% Caminhos: as funções do modelo ficam em funcoes/; os resultados vão para
% ../resultados/matlab/. O script também roda sozinho, sem o main.m.
aqui = fileparts(mfilename('fullpath'));
addpath(fullfile(aqui, 'funcoes'));
saida = fullfile(fileparts(aqui), 'resultados', 'matlab');
if ~exist(saida, 'dir'), mkdir(saida); end
if ~exist('gerar_figuras', 'var'), gerar_figuras = true; end   % false: só números (útil em matlab -batch)

base = parametros_padrao();
alt = {'Original', 'A', 'B', 'C', 'D'};
P = repmat(base, 1, 5);   % 5 cópias da configuração original; altera-se cada uma
P(2).sigma_entrada = 0.75;
P(3).sigma_fonte_ent = 0.70; P(3).sigma_fonte_sai = 0.70;
P(4).sigma_obst = 0.75;
P(5).sigma_entrada = 0.75; P(5).sigma_fonte_ent = 0.70; P(5).sigma_fonte_sai = 0.70; P(5).sigma_obst = 0.75;

fprintf('\n=== PARTE IV — ALTERNATIVAS ===\n');
fprintf('%-9s %8s %8s %9s %9s %8s %8s %8s %8s  %s\n', 'Alt.', 'm[g/s]', 'dp[Pa]', 'mc[g/s]', 'mf[g/s]', 'T5[C]', 'Tf[C]', 'Td[C]', 'Tmax', 'caminho');
% V guarda, por alternativa: m, dp, m_canal, m_fonte, T5, Tf, Td e Tmax
V = zeros(5, 8); cam = cell(5, 1);
for k = 1:5
    r = resolver_gabinete(P(k));
    V(k, :) = [r.m*1e3 r.dp_vent r.m_canal*1e3 r.m_fonte*1e3 r.T_canais(end) r.T_fonte r.T_descarga r.T_max];
    cam{k} = r.caminho_T_max;
    fprintf('%-9s %8.3f %8.3f %9.4f %9.4f %8.2f %8.2f %8.2f %8.2f  %s\n', alt{k}, V(k, :), cam{k});
end
T = array2table(V, 'VariableNames', {'m_g_s', 'dp_vent_Pa', 'm_canal_g_s', 'm_fonte_g_s', ...
    'T_canal5_C', 'T_fonte_C', 'T_descarga_C', 'T_max_C'});
T = addvars(T, alt', 'Before', 1, 'NewVariableNames', 'alternativa');
T.caminho_T_max = cam;
writetable(T, fullfile(saida, 'parte4_alternativas.csv'));

if gerar_figuras
f = figure('Name', 'Parte IV');
bar(categorical(alt, alt), V(:, [5 6 7])); grid on; ylim([25 60]);
ylabel('Temperatura de saída [°C]'); legend('Canal 5', 'Fonte', 'Descarga', 'Location', 'northoutside', 'NumColumns', 3);
title('Comparação das alternativas');
exportgraphics(f, fullfile(saida, 'p4_alternativas.png'), 'Resolution', 200);
end
