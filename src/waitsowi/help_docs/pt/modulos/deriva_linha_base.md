# Deriva de linha de base

## Descrição

Simula uma variação lenta da linha de base (baseline wander) como uma senoide de baixa frequência mais uma tendência linear: d(t) = A × sen(2πft) + b × t. É uma perturbação aditiva determinística, útil como modelo simplificado de movimento, respiração ou deriva instrumental; não representa todas as causas fisiológicas ou físicas de deriva.

## Entradas e saídas

Entradas: 0. Saídas: 1, Signal1D temporal com origem 0 s e calibração unitária. A mesma configuração sempre produz o mesmo sinal, sem semente.

## Configuração

- Amostragem (Hz): 1000.0; duração (s): 10.0; N = parte inteira de fs × duração (1 a 10.000.000).
- Unidade do sinal: V.
- Amplitude de pico da deriva (A): 0.5, não negativa, na unidade do sinal.
- Frequência da deriva (f): 0.2 Hz, positiva e inferior a fs/2. Escolha uma frequência baixa em relação ao sinal útil.
- Taxa de deriva linear (b): 0.0 na unidade do sinal por segundo; pode ser positiva ou negativa.
- Para deriva puramente linear, ajuste A = 0; para deriva apenas senoidal, ajuste b = 0.

## Exemplo

Conecte ao Visualizador; some a uma senoide ou registro experimental temporal (mesma quantidade de amostras, intervalo e unidade). Examine o efeito de um passa-altas e a possível perda de informação de baixa frequência.
