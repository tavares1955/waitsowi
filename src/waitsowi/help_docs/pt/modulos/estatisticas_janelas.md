# Estatísticas por janelamento

## Descrição

Calcula uma medida por janela temporal completa. A saída tem amostragem uniforme: cada ponto representa o centro de uma janela; o intervalo de saída é o passo efetivo. O trecho final incompleto é descartado.

## Entradas e saídas

Uma entrada Signal1D temporal e uma saída Signal1D temporal, com calibração unitária. A variância tem unidade ao quadrado; CV em %, assimetria e curtose adimensionais. Outras medidas têm a unidade original. Medidas indefinidas são NaN e podem ser recusadas por plugins que exigem dados finitos.

## Configuração

Duração da janela (padrão 0,1 s) e passo (0,05 s) são arredondados à amostra mais próxima; ambos devem resultar em pelo menos uma amostra. Passo menor que a janela permite sobreposição; maior permite lacunas. Selecione a medida na lista: média, mediana, variância, desvio padrão, RMS, pico a pico, mínimo, máximo, IQR, CV, assimetria ou curtose. As definições são as de Estatísticas temporais.

## Exemplo

Lê HDF5 → Estatísticas por janelamento (RMS) → Visualizador. Conecte também Salva HDF5 se desejar preservar a série derivada.

