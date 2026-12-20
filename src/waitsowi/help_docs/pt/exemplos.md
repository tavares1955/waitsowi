# Exemplos de processamento

## Energia de pulsos

Gerador de pulsos → Energia Acumulada → Visualizador. Compare com uma senoide de mesma duração e amplitude. Use Média zero antes da energia apenas se desejar remover DC.

## Frequência

Gerador senoidal → FFT → Visualizador. Compare com PSD Welch usando outro visualizador.

## Tempo-frequência

Lê HDF5 → Wavelet CWT → Visualiza escalograma. Confira faixa de frequências e resolução.

## Importar ECG do PhysioNet

Lê WFDB → Visualizador. Selecione o cabeçalho .hea, mantenha os arquivos de amostras na mesma pasta e escolha o canal. Para converter o sinal, use Lê WFDB → Salva HDF5. Consulte a [ajuda do módulo](modulos/le_wfdb.md) para definir um trecho.

## Análise temporal de eventos

Abra exemplos/analise_temporal.json. Execute o gerador senoidal de 10 Hz para comparar a forma de onda, os marcadores, o RMS por janelas, as estatísticas globais, as amplitudes nos eventos e os intervalos de aproximadamente 100 ms. Para sinais WFDB, substitua a fonte e ajuste cuidadosamente o detector; não é um algoritmo QRS validado para uso clínico.

## Juntar dois sinais

Abra exemplos/juntar.json. Execute ambas as fontes: senoide (porta 1) e onda quadrada (porta 2). Juntar produz 1500 amostras a 1000 Hz, com duração nominal de 1,5 s. Consulte a [ajuda do módulo](modulos/juntar.md) para conhecer os requisitos de compatibilidade.

## Ruído sintético e densidade espectral

Abra exemplos/ruido.json. Execute a senoide e o Ruído rosa (RMS 0,3 V, semente 42). O Somador entrega o sinal contaminado a um Visualizador e à PSD Welch, seguida de outro Visualizador. Troque o tipo de ruído mantendo 1000 Hz, 10 s e V. Para comparar exclusivamente as cores, ligue cada fonte diretamente à PSD Welch e aumente a duração do registro. Use a mesma semente para repetir o experimento; -1 gera uma nova realização.

## Sonificação de um sinal

Abra exemplos/sonificar.json e execute a fonte de 440 Hz. Ajuste a velocidade para 2 para ouvir 880 Hz; use o botão Parar áudio para interromper. Consulte a [ajuda do módulo](modulos/sonificar.md).

## Editor Signal1D

Abra exemplos/editor_signal1d.json, clique no gerador e edite a identificação ou unidade física. Atualize para enviar o sinal ao visualizador ou cancele para manter os metadados originais.
