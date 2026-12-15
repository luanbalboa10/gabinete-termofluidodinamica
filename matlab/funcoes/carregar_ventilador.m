function dados = carregar_ventilador(arq)
%CARREGAR_VENTILADOR Lê a curva do ventilador digitalizada da Figura 2.
%   dados = carregar_ventilador(arq) devolve uma matriz N x 2 com
%   [vazão mássica (kg/s), pressão estática (Pa)], lida do CSV indicado.
%
%   A curva é usada milhares de vezes (cada avaliação do sistema e cada
%   ponto da Parte III), então o conteúdo fica guardado em variáveis
%   persistentes e o arquivo só é lido de novo se o caminho mudar.
persistent arq_cache dados_cache
if isempty(dados_cache) || ~strcmp(arq_cache, arq)
    fid = fopen(arq, 'r');
    c = textscan(fid, '%f %f', 'Delimiter', ',', 'HeaderLines', 1);   % pula o cabeçalho
    fclose(fid);
    dados_cache = [c{1} c{2}];
    arq_cache = arq;
end
dados = dados_cache;
end
