# Estatísticas temporais

## Descrição

Calcula medidas descritivas do sinal temporal calibrado inteiro: média, mediana, variância e desvio padrão populacionais (divisor N), RMS, pico a pico, mínimo, máximo, IQR (Q3−Q1), CV = 100·desvio/|média|, assimetria corrigida e excesso de curtose corrigido. Valores indefinidos aparecem como Não disponível. CV não é interpretável quando a média é zero ou próxima de zero; o módulo retorna Não disponível quando |média| ≤ 10 ε max|x| (ε da aritmética float64).

## Entradas e saídas

Uma entrada Signal1D temporal; sem saída. Exibe tabela de resultados e unidades.

## Configuração

Sem parâmetros. As amostras precisam ser finitas. Não remove a média automaticamente.

## Exemplo

Gerador senoidal → Estatísticas temporais. Para a senoide de amplitude 1 com ciclos completos, RMS ≈ 0,707 e variância ≈ 0,5.

