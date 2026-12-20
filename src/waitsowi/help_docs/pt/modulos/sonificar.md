# Sonificar

## Descrição

Reproduz a forma de onda de um sinal temporal como áudio mono no dispositivo de som padrão do computador. A sonificação direta permite ouvir ritmos, oscilações, pulsos e alterações de padrões, sem criar um arquivo de saída permanente.

## Entradas e saídas

- Entrada: um Signal1D temporal, eixo em segundos, não vazio e com valores calibrados finitos.
- Saída: som, sem porta de saída de dados. O sinal original não é modificado.
- Usa os valores calibrados, remove a componente contínua, reamostra por Fourier para 44.100 Hz, normaliza o pico e converte para PCM mono de 16 bits. Uma transição suave de até 5 ms nas extremidades reduz estalos. Sinais constantes produzem silêncio.
- A reamostragem limita as frequências à faixa de Nyquist da saída (22.050 Hz). A hipótese de registro periódico pode produzir artefatos nas bordas; o áudio não substitui a análise quantitativa.

## Configuração

- Volume (0–1): padrão 0,2; 0 = silêncio. É uma fração do pico digital, não uma medida de pressão sonora. Comece com volume baixo no sistema.
- Velocidade de reprodução (×): padrão 1,0; de 0,01 a 1000. Um fator v multiplica as frequências por v e divide a duração nominal por v. A velocidade pode tornar audíveis componentes originalmente muito lentas.
- Duração máxima de 600 segundos (10 minutos) após aplicar a velocidade. Para registros maiores, use Seleciona intervalo ou aumente a velocidade. Componentes fora da faixa audível não se tornam audíveis automaticamente.
- O Linux requer paplay (no Ubuntu/Mint: sudo apt install pulseaudio-utils e uma sessão de áudio PulseAudio ou PipeWire compatível). No Windows, usa Windows PowerShell e o sistema de áudio padrão; no macOS, afplay. Não requer novas bibliotecas Python.
- A preparação do áudio é síncrona: registros longos podem consumir mais memória e deixar a interface temporariamente sem resposta antes da reprodução. A reprodução é assíncrona: o editor permanece disponível enquanto toca. O botão Parar áudio interrompe a reprodução; outra execução de Sonificar substitui o áudio anterior. Há somente uma reprodução por vez.

## Exemplo

Abra exemplos/sonificar.json ou ligue um Gerador senoidal (440 Hz, 4.000 amostras/s, 2 s) a Sonificar, na categoria Entrada e saída. Clique no gerador para ouvir o tom. Configure velocidade 2 para ouvir aproximadamente 880 Hz durante 1 s. Para comparar amplitudes físicas, use um visualizador: a normalização independente de cada execução não preserva a amplitude absoluta entre registros.
