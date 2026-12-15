%% PARTE III — Influência da fração de área livre da entrada (30% a 90%)
% Varre sigma_entrada de 0,30 a 0,90 (passo 0,01) mantendo a área geométrica
% da grelha e todos os outros parâmetros. Para cada valor o gabinete é
% resolvido por completo (novo ponto de operação).
% Caminhos: as funções do modelo ficam em funcoes/; os resultados vão para
% ../resultados/matlab/. O script também roda sozinho, sem o main.m.
aqui = fileparts(mfilename('fullpath'));
addpath(fullfile(aqui, 'funcoes'));
saida = fullfile(fileparts(aqui), 'resultados', 'matlab');
if ~exist(saida, 'dir'), mkdir(saida); end
if ~exist('gerar_figuras', 'var'), gerar_figuras = true; end   % false: só números (útil em matlab -batch)

base = parametros_padrao();
g = geometria(base);
sig = 0.30:0.01:0.90;
N = numel(sig);
[K, R, m, dpv, dpe, mc, mf, Tc14, Tc5, Tf, Td] = deal(zeros(1, N));   % pré-alocação
for i = 1:N
    p = base; p.sigma_entrada = sig(i);   % só a fração livre da entrada muda
    r = resolver_gabinete(p);
    K(i) = K_collar(sig(i), p.C_collar);
    R(i) = K(i) / (2 * p.rho * g.A_entrada^2);   % resistência: dp_ent = R*m^2 [Pa/(kg/s)^2]
    m(i) = r.m; dpv(i) = r.dp_vent; dpe(i) = r.dp_ent;
    mc(i) = r.m_canal; mf(i) = r.m_fonte;
    Tc14(i) = r.T_canais(1); Tc5(i) = r.T_canais(end); Tf(i) = r.T_fonte; Td(i) = r.T_descarga;
end
fprintf('\n=== PARTE III — ÁREA LIVRE DA ENTRADA ===\n');
fprintf('%6s %8s %9s %9s %9s %9s %8s %8s %8s\n', 'sigma', 'K', 'm[g/s]', 'dp[Pa]', 'mc[g/s]', 'mf[g/s]', 'T5[C]', 'Tf[C]', 'Td[C]');
% Tabela resumida no console (a completa vai para o CSV)
for s = [0.30 0.40 0.50 0.60 0.75 0.90]
    i = find(abs(sig - s) < 1e-9);   % comparação com tolerância (ponto flutuante)
    fprintf('%6.2f %8.3f %9.3f %9.3f %9.4f %9.4f %8.2f %8.2f %8.2f\n', s, K(i), m(i)*1e3, dpv(i), mc(i)*1e3, mf(i)*1e3, Tc5(i), Tf(i), Td(i));
end
writetable(table(sig', K', R', m'*1e3, dpv', dpe', mc'*1e3, mf'*1e3, Tc14', Tc5', Tf', Td', ...
    'VariableNames', {'sigma', 'K', 'R_Pa_s2_kg2', 'm_g_s', 'dp_vent_Pa', 'dp_ent_Pa', 'm_canal_g_s', ...
    'm_fonte_g_s', 'T_canais1a4_C', 'T_canal5_C', 'T_fonte_C', 'T_descarga_C'}), ...
    fullfile(saida, 'parte3_parametrico.csv'));

if gerar_figuras
x = 100*sig;
f = figure('Name', 'Parte III', 'Position', [100 100 1100 700]);
tiledlayout(2, 3);
nexttile; semilogy(x, R, 'LineWidth', 2); grid on
xlabel('\sigma_{entrada} [%]'); ylabel('R = \Deltap/m^2 [Pa s^2/kg^2]'); title('Resistência da entrada');
nexttile; plot(x, m*1e3, 'LineWidth', 2); grid on; yline(9, '--', 'vazão livre');
xlabel('\sigma_{entrada} [%]'); ylabel('Vazão total [g/s]'); title('Vazão total');
nexttile; plot(x, dpv, x, dpe, x, dpv - dpe, 'LineWidth', 2); grid on
xlabel('\sigma_{entrada} [%]'); ylabel('Pressão [Pa]'); title('Elevação de pressão');
legend('Ventilador', 'Entrada', 'Paralelo');
nexttile; plot(x, mc*1e3, x, mf*1e3, 'LineWidth', 2); grid on
xlabel('\sigma_{entrada} [%]'); ylabel('Vazão [g/s]'); title('Vazões nos ramos'); legend('Cada canal', 'Fonte');
nexttile; plot(x, Tc5, x, Tf, x, Td, '--', x, Tc14, 'LineWidth', 2); grid on
xlabel('\sigma_{entrada} [%]'); ylabel('T [°C]'); title('Temperaturas de saída');
legend('Canal 5', 'Fonte', 'Descarga', 'Canais 1-4');
% Último painel: curva do ventilador e curvas do sistema para 30/50/75/90 %
nexttile; hold on; grid on
dados = carregar_ventilador(base.arq_ventilador);
plot(dados(:,1)*1e3, dados(:,2), 'k-', 'LineWidth', 2);
mm = linspace(0, 0.010, 151);
for s = [0.30 0.50 0.75 0.90]
    p = base; p.sigma_entrada = s; r = resolver_gabinete(p);
    plot(mm*1e3, dp_sistema(mm, p), 'LineWidth', 1.8);
    plot(r.m*1e3, r.dp_vent, 'ko', 'MarkerFaceColor', 'w', 'HandleVisibility', 'off');
end
xlim([0 10]); ylim([0 22.5]); xlabel('Vazão [g/s]'); ylabel('Pressão [Pa]'); title('Ventilador e sistemas');
legend('Ventilador', '\sigma = 30%', '\sigma = 50%', '\sigma = 75%', '\sigma = 90%');
exportgraphics(f, fullfile(saida, 'p3_parametrico.png'), 'Resolution', 200);
end
