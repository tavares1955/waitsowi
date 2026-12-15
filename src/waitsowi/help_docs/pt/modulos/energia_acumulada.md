# Energia Acumulada

## Descrição

Integra o quadrado do sinal temporal calibrado pelo método dos trapézios. E[0] = 0; E[n] = E[n−1] + Δt (x[n−1]² + x[n]²)/2. A saída tem o mesmo número de amostras, é não decrescente e tem unidade (U)²·s. Ruído e componente contínua contribuem; não é necessariamente energia em joules.

## Entradas e saídas

Entradas: 1. Saídas: 1. Conecte os sinais necessários e execute as fontes do diagrama.

## Configuração

Não possui parâmetros. Use Signal1D temporal; a saída também é Signal1D.

## Exemplo

Compare Gerador senoidal → Energia Acumulada → Visualizador com Gerador de pulsos → Energia Acumulada → Visualizador. A primeira curva cresce aproximadamente de forma linear; a segunda tende a apresentar patamares.
