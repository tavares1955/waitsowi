# Análise de intervalos entre eventos

## Descrição

Calcula intervalos completos entre marcadores consecutivos, em milissegundos: média, mínimo, máximo, desvio padrão amostral (N−1), CV, variabilidade local (LV), mediana, IQR, assimetria e excesso de curtose. LV = 3 vezes a média de ((Iᵢ−Iᵢ₊₁)/(Iᵢ+Iᵢ₊₁))². A frequência estimada é 1000 dividido pelo intervalo médio em ms. Exibe histograma quando há pelo menos um intervalo; não inclui os intervalos incompletos das bordas.

## Entradas e saídas

Uma entrada Signal1D temporal com máscara 0/1 e unidade 1; sem saída. Uma tabela apresenta contagem e estatísticas; valores insuficientes ou indefinidos aparecem como Não disponível. Intervalos não são um Signal1D uniforme e não são propagados.

## Configuração

Sem parâmetros próprios. A configuração é feita no detector.

## Exemplo

Gerador senoidal (10 Hz) → Detecção de eventos (picos positivos) → Análise de intervalos entre eventos. Intervalos esperados de aproximadamente 100 ms.

