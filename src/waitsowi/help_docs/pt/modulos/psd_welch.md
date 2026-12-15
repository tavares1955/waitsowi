# PSD Welch

## Descrição

Estima PSD por média de segmentos sobrepostos. Segmentos menores tendem a reduzir resolução e aumentar a estabilidade.

## Entradas e saídas

Entradas: 1. Saídas: 1. Conecte os sinais necessários e execute as fontes do diagrama.

## Configuração

Abra a configuração com duplo clique. Confira os parâmetros e unidades antes de executar.

Valores iniciais (ajuste conforme o experimento):

- tipo_janela: hann
- detrend_psd: constant
- nfft_psd: 0
- duracao_segmento: 0.5
- sobreposicao_psd: 50.0
- media_psd: mean

## Exemplo

Use um registro ou sinal sintético conhecido e confira o resultado no visualizador.
