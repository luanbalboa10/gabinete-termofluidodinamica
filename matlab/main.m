%% MAIN  Termofluidodinâmica II — Análise térmica e aerodinâmica de um gabinete eletrônico
% Executa as Partes II, III e IV. Figuras e tabelas são salvas em
% ../resultados/matlab/.
% Os scripts das partes compartilham o mesmo workspace (são scripts, não
% funções), então a variável gerar_figuras definida aqui vale para todos.
clear; clc; close all;
gerar_figuras = true;   % defina false para rodar só os cálculos (ex.: matlab -batch)
aqui = fileparts(mfilename('fullpath'));
addpath(fullfile(aqui, 'funcoes'));

parte2_configuracao_original;
parte3_parametrico;
parte4_alternativas;
