# Salva HDF5

## Descrição

Grava o sinal recebido em HDF5. Confira o caminho e preserve os dados originais.

## Entradas e saídas

Entradas: 1. Saídas: 0. Conecte os sinais necessários e execute as fontes do diagrama.

## Configuração

Abra a configuração com duplo clique. Confira os parâmetros e unidades antes de executar.

Valores iniciais (ajuste conforme o experimento):

- arquivo: (vazio)

Signal2D: a matriz complex128 está limitada a 2 GiB. A gravação verifica a memória adicional e informa falhas de alocação; preserva a gravação atômica sem substituir o destino em caso de falha.

## Exemplo

Use um registro ou sinal sintético conhecido e confira o resultado na saída ou janela correspondente.

Metadados de aquisição desconhecidos são gravados como NaN. Salve em outro caminho para preservar o registro original.
