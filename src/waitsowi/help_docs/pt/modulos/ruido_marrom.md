# Ruído marrom

## Descrição

Fonte de ruído gaussiano sintético: PSD proporcional a 1/f², com concentração forte nas baixas frequências. A inclinação esperada da PSD em gráfico log-log é -2 (em potência, não amplitude). A síntese usa amostras gaussianas e ponderação das amplitudes dos bins da FFT por k^(-1), com componente DC removida. O registro finito é ajustado para média próxima de zero e amplitude RMS solicitada. O espectro é aproximado e limitado à faixa de fs/N até Nyquist; não é um modelo ilimitado de um processo físico.

## Entradas e saídas

Entradas: 0. Saídas: 1, Signal1D temporal, com origem 0 s, calibração unitária e unidade configurável. Clique na fonte para executá-la.

## Configuração

- Amostragem (Hz): 1000.0.
- Duração (s): 10.0; N = parte inteira de fs × duração (mínimo 3, máximo 10.000.000 amostras).
- Unidade do sinal: V (ajuste para coincidir com o sinal experimental, por exemplo mV).
- Amplitude RMS: 1.0 na unidade do sinal, não negativa; 0 gera zeros. Não é amplitude de pico.
- Semente aleatória: -1 (nova realização a cada execução) ou inteiro de 0 a 4294967295 (repete o mesmo registro para os mesmos parâmetros e ambiente NumPy).

## Exemplo

Use para estudar flutuações lentas; a síntese espectral não é uma caminhada aleatória acumulada sem limite. Conecte a fonte ao Visualizador e a PSD Welch; compare a PSD de registros longos em escala log-log. Para contaminar outro Signal1D temporal, conecte ambos a Somador, igualando número de amostras, intervalo e unidade. Execute ambas as fontes. Veja [exemplos](../exemplos.md).
