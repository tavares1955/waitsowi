# Wavelet CWT

## Descrição

Calcula transformada wavelet contínua em escalas associadas a frequências, produzindo Signal2D.

## Entradas e saídas

Entradas: 1. Saídas: 1. Conecte os sinais necessários e execute as fontes do diagrama.

## Configuração

Abra a configuração com duplo clique. Confira os parâmetros e unidades antes de executar.

Valores iniciais (ajuste conforme o experimento):

- frequencia_minima: 10.0
- frequencia_maxima: 0.0
- escalas: 128
- B: 1.5
- C: 1.0

A matriz de coeficientes complex128 é limitada a 2 GiB (16 bytes × amostras × escalas). Antes do cálculo, o módulo estima a RAM adicional necessária, incluindo vetores temporários e margem de segurança. Se a memória disponível for insuficiente, informa os valores estimados e recomenda reduzir escalas ou duração. A consulta é aproximada; se indisponível, permanecem o limite fixo e o tratamento de falha de alocação. O sistema operacional ainda pode encerrar processos em situações extremas. O cálculo permanece síncrono.

## Exemplo

Use um registro ou sinal sintético conhecido e confira o resultado no visualizador.
