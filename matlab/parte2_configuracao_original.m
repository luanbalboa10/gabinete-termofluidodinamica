%% PARTE II — Configuração original
% Resolve o gabinete com os dados do enunciado, imprime os resultados
% (ponto de operação, perdas, vazões, velocidades, Re, Lh, temperaturas e
% verificações) e salva a tabela parte2_resultados.csv e as figuras.
% Caminhos: as funções do modelo ficam em funcoes/; os resultados vão para
% ../resultados/matlab/. O script também roda sozinho, sem o main.m.
aqui = fileparts(mfilename('fullpath'));
addpath(fullfile(aqui, 'funcoes'));
saida = fullfile(fileparts(aqui), 'resultados', 'matlab');
if ~exist(saida, 'dir'), mkdir(saida); end
if ~exist('gerar_figuras', 'var'), gerar_figuras = true; end   % false: só números (útil em matlab -batch)

p = parametros_padrao();     % configuração original
g = geometria(p);
r = resolver_gabinete(p);    % todo o cálculo acontece aqui; o resto é saída

fprintf('=== PARTE II — CONFIGURAÇÃO ORIGINAL ===\n');
fprintf('Ponto de operação: m = %.3f g/s (%.3f L/s), dp_vent = %.3f Pa\n', r.m*1e3, r.m/p.rho*1e3, r.dp_vent);
fprintf('Perdas: entrada = %.3f Pa (%.1f%%), paralelo = %.3f Pa (%.1f%%)\n', ...
    r.dp_ent, 100*r.dp_ent/r.dp_vent, r.dp_par, 100*r.dp_par/r.dp_vent);
fprintf('  canal: atrito = %.4f Pa, singular = %.4f Pa\n', r.perdas_canal.atrito, r.perdas_canal.singular);
fprintf('  fonte: grelha ent. = %.4f Pa, obstáculos = %.4f Pa, grelha saída = %.4f Pa\n', ...
    r.perdas_fonte.entrada, r.perdas_fonte.obstaculos, r.perdas_fonte.saida);
fprintf('Vazões: canal = %.4f g/s, fonte = %.4f g/s (%.1f%%)\n', r.m_canal*1e3, r.m_fonte*1e3, 100*r.m_fonte/r.m);
fprintf('Velocidades: entrada Vg = %.3f m/s, canal = %.3f m/s, fonte = %.3f m/s\n', r.V_entrada, r.V_canal, r.V_fonte);
fprintf('Canal: Dh = %.2f mm, fRe = %.2f, Re = %.0f, Lh = %.3f m\n', g.Dh_canal*1e3, fRe_retangular(g.alfa), r.Re_canal, r.Lh_canal);
fprintf('Temperaturas: canais = [%s] °C, fonte = %.2f °C, descarga = %.2f °C\n', ...
    sprintf('%.2f ', r.T_canais), r.T_fonte, r.T_descarga);
fprintf('Maior temperatura: %s (%.2f °C)\n', r.caminho_T_max, r.T_max);
fprintf('Verificações: massa = %.1e kg/s, energia = %.1e W, pressão = %.1e Pa\n', ...
    r.verif.erro_massa, r.verif.erro_energia, r.verif.fechamento_p);

if gerar_figuras
% Curvas do ventilador e do sistema
dados = carregar_ventilador(p.arq_ventilador);
m = linspace(0, 0.010, 201);
f1 = figure('Name', 'Ponto de operação');
plot(dados(:,1)*1e3, dados(:,2), 'o-', 'Color', [0.145 0.490 0.878], 'LineWidth', 2, 'MarkerSize', 4); hold on
plot(m*1e3, dp_sistema(m, p), '-', 'Color', [0.957 0.447 0.188], 'LineWidth', 2);
plot(r.m*1e3, r.dp_vent, 'ko', 'MarkerFaceColor', 'k', 'MarkerSize', 8);
text(r.m*1e3 - 3.2, r.dp_vent + 4, sprintf('Operação: %.2f g/s; %.2f Pa', r.m*1e3, r.dp_vent));
grid on; xlabel('Vazão mássica [g/s]'); ylabel('Pressão [Pa]'); xlim([0 10]); ylim([0 22.5]);
legend('Ventilador', 'Sistema', 'Ponto de operação'); title('Curvas características');
exportgraphics(f1, fullfile(saida, 'p2_ponto_operacao.png'), 'Resolution', 200);

% Participação dos elementos (cada caminho série = entrada + ramo).
% As barras são empilhadas POR CAMINHO: os ramos em paralelo têm o mesmo
% dp, então somar as perdas de ramos paralelos entre si seria errado.
% Cada linha de M é um caminho; as colunas que não pertencem a ele são zero.
f2 = figure('Name', 'Participação das perdas');
M = [r.dp_ent r.perdas_canal.atrito r.perdas_canal.singular 0 0 0;
     r.dp_ent 0 0 r.perdas_fonte.entrada r.perdas_fonte.obstaculos r.perdas_fonte.saida];
barh(M, 'stacked'); grid on
yticklabels({'Caminho pelos canais', 'Caminho pela fonte'});
xlabel('Perda de pressão acumulada [Pa]');
legend('Entrada', 'Canal - atrito', 'Canal - singular', 'Fonte - grelha ent.', ...
       'Fonte - obstáculos', 'Fonte - grelha saída', 'Location', 'southoutside', 'NumColumns', 3);
title('Participação dos elementos na perda total');
exportgraphics(f2, fullfile(saida, 'p2_participacao_perdas.png'), 'Resolution', 200);
end

% Tabela de resultados (vazões em g/s)
T = table({'m_total_g_s'; 'dp_vent_Pa'; 'dp_entrada_Pa'; 'dp_paralelo_Pa'; 'm_canal_g_s'; 'm_fonte_g_s'; ...
           'V_canal_m_s'; 'V_fonte_m_s'; 'Re_canal'; 'Lh_canal_m'; 'T_canal1a4_C'; 'T_canal5_C'; ...
           'T_fonte_C'; 'T_descarga_C'}, ...
          [r.m*1e3; r.dp_vent; r.dp_ent; r.dp_par; r.m_canal*1e3; r.m_fonte*1e3; r.V_canal; ...
           r.V_fonte; r.Re_canal; r.Lh_canal; r.T_canais(1); r.T_canais(end); r.T_fonte; r.T_descarga], ...
          'VariableNames', {'grandeza', 'valor'});
writetable(T, fullfile(saida, 'parte2_resultados.csv'));
