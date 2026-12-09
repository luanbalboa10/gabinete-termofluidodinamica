function dados = carregar_ventilador(arq)
%CARREGAR_VENTILADOR Lê a curva digitalizada [vazão kg/s, pressão Pa] (com cache).
persistent arq_cache dados_cache
if isempty(dados_cache) || ~strcmp(arq_cache, arq)
    fid = fopen(arq, 'r');
    c = textscan(fid, '%f %f', 'Delimiter', ',', 'HeaderLines', 1);
    fclose(fid);
    dados_cache = [c{1} c{2}];
    arq_cache = arq;
end
dados = dados_cache;
end
