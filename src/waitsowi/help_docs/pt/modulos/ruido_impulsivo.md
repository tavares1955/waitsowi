# Ruído impulsivo

## Descrição

Gera eventos positivos ou negativos, independentes, com igual probabilidade de sinal. Cada amostra recebe um impulso de amplitude fixa A com probabilidade p; nos demais casos, é zero. Modela espículas isoladas de uma amostra, não rajadas ou pulsos de largura variável. A taxa média é p × fs eventos por segundo; o RMS teórico é A × √p (o RMS observado varia conforme o número de eventos).

## Entradas e saídas

Entradas: 0. Saídas: 1, Signal1D temporal de origem 0 s, com calibração unitária.

## Configuração

- Amostragem (Hz): 1000.0; duração (s): 10.0; N = parte inteira de fs × duração (1 a 10.000.000).
- Unidade do sinal: V; ajuste conforme a grandeza.
- Amplitude dos impulsos: 5.0, não negativa, na unidade do sinal.
- Probabilidade de impulso: 0.01 por amostra (0 = sem impulsos; 1 = todas as amostras são impulsos).
- Semente aleatória: -1 para nova realização ou inteiro de 0 a 4294967295 para repetir o registro.

## Exemplo

Conecte ao Visualizador para observar espículas. Some ao sinal experimental usando Somador (mesmo comprimento, intervalo de amostragem e unidade) para estudar sensibilidade a valores atípicos ou filtros de mediana.
