%% MAIN  Termofluidodinâmica II — Análise térmica e aerodinâmica de um gabinete eletrônico
% Executa as Partes II, III e IV. Figuras e tabelas são salvas em
% ../resultados/matlab/.
clear; clc; close all;
gerar_figuras = true;   % defina false para rodar só os cálculos (ex.: matlab -batch)
aqui = fileparts(mfilename('fullpath'));
addpath(fullfile(aqui, 'funcoes'));

parte2_configuracao_original;
parte3_parametrico;
parte4_alternativas;
