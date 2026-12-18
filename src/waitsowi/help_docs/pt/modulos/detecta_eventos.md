# Detecção de eventos

## Descrição

Detecta picos positivos, negativos ou de magnitude absoluta em relação à mediana global, ou cruzamentos ascendentes/descendentes de um limiar absoluto. A seleção de picos usa altura e proeminência relativas ao máximo da série de detecção. Picos nas extremidades não são detectados; cruzamentos são marcados na primeira amostra do novo lado, sem interpolação.

## Entradas e saídas

Uma entrada Signal1D temporal calibrado e uma saída Signal1D temporal com valores 0 (sem evento) e 1 (evento), unidade adimensional 1, mesmo eixo e calibração unitária. Cada marcador representa um instante, não a duração do evento.

## Configuração

Método: Picos (padrão), Cruzamento ascendente ou descendente. Polaridade dos picos: positiva (padrão), negativa ou absoluta. Altura relativa 0,2 e proeminência relativa 0,1, ambas em (0,1], apenas para picos. Separação mínima de 1 ms (arredondada para cima). Nos cruzamentos use limiar absoluto (padrão 0, na unidade física do sinal); o primeiro cruzamento é mantido no período refratário.

## Exemplo

Gerador senoidal → Detecção de eventos → Visualizador. Escolha picos positivos ou cruzamentos ascendentes de zero para obter um marcador por ciclo. Confira a forma de onda original em outro visualizador. Para ECG, ajuste parâmetros e valide com dados anotados; não é um detector QRS clínico.

