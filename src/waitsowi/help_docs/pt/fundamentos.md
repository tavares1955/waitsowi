# Fundamentos teóricos

## Amostragem

Δt = 1/fs. Frequências acima de fs/2 podem causar aliasing; utilize filtragem analógica antes da aquisição.

## Energia e espectro

Energia integra x² no tempo; PSD distribui potência por frequência. FFT de amplitude não é PSD.

## Wavelets

Permitem localizar componentes em tempo e escala; há compromisso entre resolução temporal e frequencial.

## Ruídos sintéticos

Nas fontes coloridas, a PSD é proporcional a f elevada a um expoente: branco (0), rosa (-1), marrom (-2), azul (+1), violeta (+2). O expoente descreve a potência por unidade de frequência, não a amplitude. As realizações são limitadas em frequência e duração e têm RMS configurável. Ruído impulsivo modela espículas esparsas e deriva de linha de base modela tendências lentas. Consulte a seção Ruído do [manual](index.md).
