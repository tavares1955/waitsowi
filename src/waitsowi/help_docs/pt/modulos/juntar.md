# Juntar

## Descrição

Concatena dois sinais unidimensionais (Signal1D), colocando todas as amostras da entrada 1 antes de todas as amostras da entrada 2. Diferentemente do Somador, não soma amostras nem exige comprimentos iguais. Se os sinais possuem N1 e N2 amostras, o resultado possui N1 + N2 amostras.

## Entradas e saídas

- Entrada 1 (porta azul superior): primeiro trecho; define a origem e o intervalo do eixo de saída.
- Entrada 2 (porta azul inferior): segundo trecho; sua primeira amostra fica na posição origem + N1 × intervalo. Sua origem anterior é ignorada.
- Saída: um novo Signal1D, com os valores físicos calibrados de ambos os trechos, sem alterar os sinais originais. A calibração da saída é identidade (inclinação 1, offset 0); os demais metadados são herdados da entrada 1.

Os sinais devem ser não vazios, ter o mesmo domínio, unidade física, unidade do eixo e intervalo de amostragem (tolerância relativa de 10⁻⁹). Valores NaN existentes são preservados. Não há interpolação, reamostragem, conversão de unidades, suavização, alinhamento por relógio, preenchimento de lacunas ou remoção de sobreposição. O módulo apenas cria um novo eixo uniforme. Descontinuidades na junção podem afetar, por exemplo, a análise espectral. Metadados da segunda aquisição não são incorporados; mantenha os registros originais para rastreabilidade científica.

## Configuração

Nenhum parâmetro configurável. Localize Juntar no grupo Pré-processamento, ou procure por Juntar, Join ou concatenar. Execute ambas as fontes, em qualquer ordem; a ordem das portas determina a saída.

## Exemplo

Se a entrada 1 fornece [1, 2, 3] e a entrada 2 fornece [4, 5], ambas com calibração identidade e intervalo de 1 ms, o sinal resultante é [1, 2, 3, 4, 5]. Com origem zero, o eixo é [0, 1, 2, 3, 4] ms e a duração nominal é 5 ms.

Abra exemplos/juntar.json para conectar uma senoide de 1 s e uma onda quadrada de 0,5 s ao Visualizador via Juntar. Clique uma vez em cada gerador. A saída tem 1500 amostras, a 1000 Hz, com a senoide seguida da onda quadrada.
