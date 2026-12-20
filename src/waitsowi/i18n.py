"""Catálogo central de traduções. As chaves em português são estáveis."""
from typing import Literal

Language = Literal["pt", "en"]
_language: Language = "pt"

EN: dict[str, str] = {'Sim': 'Yes', 'Não': 'No',
 'DSP Studio — Analisador de sinais 1D': 'DSP Studio — 1D Signal Analyzer',
 'Arquivo': 'File',
 'Abrir programa': 'Open program',
 'Salvar programa': 'Save program',
 'Salvar programa como': 'Save program as',
 'Sair': 'Exit',
 'Configuração': 'Config',
 'Idioma': 'Language',
 'não implementado ainda': 'not implemented yet',
 'Biblioteca de módulos': 'Module library',
 'Excluir selecionado': 'Delete selected',
 'Restaurar curva': 'Reset curve',
 'Limpar diagrama': 'Clear diagram',
 'Diagrama de fluxo  •  Saída → entrada': 'Flow diagram  •  Output → input',
 'Adicione um módulo pela biblioteca.': 'Add a module from the library.',
 '{count} / 20 blocos': '{count} / 20 blocks',
 'Sem espaço livre.': 'No free space.',
 '{kind}: arraste o bloco ou conecte sua saída verde.': '{kind}: drag the block or connect its '
                                                        'green output.',
 'Clique em uma entrada azul. Esc cancela.': 'Click a blue input. Esc cancels.',
 'Conexão criada. Arraste os controles amarelos para editar a curva.': 'Connection created. Drag '
                                                                       'the yellow handles to edit '
                                                                       'the curve.',
 'Selecione primeiro uma saída verde.': 'Select a green output first.',
 'Arraste os dois controles amarelos para ajustar a curva.': 'Drag the two yellow handles to '
                                                             'adjust the curve.',
 'Seleção cancelada.': 'Selection cancelled.',
 'Elemento removido.': 'Item removed.',
 'Limpar': 'Clear',
 'Remover todos os blocos e conexões?': 'Remove all blocks and connections?',
 'Tipo desconhecido.': 'Unknown module type.',
 'Limite de 20 blocos atingido.': '20-block limit reached.',
 'Não é permitido conectar um bloco a si mesmo.': 'A block cannot be connected to itself.',
 'Bloco inexistente.': 'Block does not exist.',
 'Entrada inválida.': 'Invalid input.',
 'Esta entrada já está conectada.': 'This input is already connected.',
 'O sinal deve ser unidimensional.': 'The signal must be one-dimensional.',
 'O intervalo deve ser positivo e finito.': 'The sampling interval must be positive and finite.',
 'A resolução deve ser positiva.': 'The resolution must be positive.',
 'Gerador senoidal': 'Sine wave generator',
 'Gerador quadrado': 'Square wave generator',
 'Gerador de ruído': 'Noise generator',
 'Entrada WAV': 'WAV input',
 'Entrada CSV': 'CSV input',
 'Ganho': 'Gain',
 'Offset': 'Offset',
 'Somador': 'Adder',
 'Subtrator': 'Subtractor',
 'Multiplicador': 'Multiplier',
 'Passa-baixas': 'Low-pass filter',
 'Passa-altas': 'High-pass filter',
 'Passa-faixa': 'Band-pass filter',
 'Rejeita-faixa': 'Band-stop filter',
 'Média móvel': 'Moving average',
 'Atraso': 'Delay',
 'Retificador': 'Rectifier',
 'FFT': 'FFT',
 'Decimador': 'Decimator',
 'Visualizador': 'Signal viewer',
 "Deseja realmente encerrar o programa?":"Are you sure you want to exit the program?"
 }

def get_language() -> Language:
    return _language

def set_language(language: Language) -> None:
    global _language
    if language not in ("pt", "en"):
        raise ValueError(f"Unsupported language: {language}")
    _language = language

def tr(key: str, **values: object) -> str:
    text = EN.get(key, key) if _language == "en" else PT_LABELS.get(key, key)
    return text.format(**values) if values else text

class LocalizedError(ValueError):
    """Erro com chave estável, traduzido no momento da exibição."""
    def __init__(self, key: str, **values: object) -> None:
        self.key = key
        self.values = values
        super().__init__(key)

    def __str__(self) -> str:
        return tr(self.key, **self.values)

EN.update({
    'frequência (Hz)': 'frequency (Hz)', 'amplitude': 'amplitude',
    'amostragem (Hz)': 'sample rate (Hz)', 'duração (s)': 'duration (s)',
    'arquivo': 'file', 'canal': 'channel', 'separador': 'delimiter',
    'coluna': 'column', 'ignorar linhas': 'skip rows', 'ganho': 'gain',
    'corte (Hz)': 'cutoff (Hz)', 'ordem': 'order', 'corte inferior (Hz)': 'lower cutoff (Hz)',
    'corte superior (Hz)': 'upper cutoff (Hz)', 'janela': 'window', 'amostras': 'samples',
    'fator': 'factor', 'modo': 'mode', 'Procurar': 'Browse', 'Salvar': 'Save', 'Cancelar': 'Cancel',
    'Sem parâmetros configuráveis.': 'No configurable parameters.',
    'Parâmetro inválido.': 'Invalid parameter.',
    'Parâmetro inválido. Use grafico ou texto para modo.': 'Invalid parameter. Use grafico or texto for mode.',
    'Execução concluída.': 'Execution completed.', 'Erro de execução': 'Execution error',
    'Amostras': 'Samples', 'Tempo (s)': 'Time (s)', 'Frequência (Hz)': 'Frequency (Hz)',
    'Exibição limitada a 10000 amostras.': 'Display limited to 10000 samples.',
    'Amostragem ou duração inválida.': 'Invalid sample rate or duration.',
    'Frequência fora da faixa válida.': 'Frequency out of valid range.', 'Canal inválido.': 'Invalid channel.',
    'Sinal de entrada ausente ou vazio.': 'Missing or empty input signal.',
    'Visualizador indisponível.': 'Viewer unavailable.', 'São necessários dois sinais.': 'Two signals are required.',
    'Sinais incompatíveis.': 'Incompatible signals.', 'Janela inválida.': 'Invalid window.',
    'Atraso inválido.': 'Invalid delay.', 'Fator inválido.': 'Invalid factor.',
    'Módulo sem saída.': 'Module has no output.', 'Conexão criaria um ciclo.': 'Connection would create a cycle.',
    'Somente fontes podem ser executadas manualmente.': 'Only sources can be manually executed.',
    'Operação exige sinal temporal.': 'Operation requires a time-domain signal.',
})

EN.update({
    'Sem título': 'Untitled',
    'Alterações não salvas': 'Unsaved changes',
    'Salvar as alterações antes de continuar?': 'Save changes before continuing?',
    'Diagramas JSON': 'JSON diagrams',
    'Todos os arquivos': 'All files',
    'Erro ao abrir programa': 'Error opening program',
    'Erro ao salvar programa': 'Error saving program',
    'Programa aberto: {name}': 'Program opened: {name}',
    'Programa salvo: {name}': 'Program saved: {name}',
    'Estrutura de diagrama inválida.': 'Invalid diagram structure.',
    'Versão de diagrama não suportada.': 'Unsupported diagram version.',
})

EN.update({
    'Nenhum processamento': 'No processing',
    'Biblioteca atualizada.': 'Module library updated.',
    'Módulo ausente: não é possível gerar um sinal.': 'Missing module: cannot generate a signal.',
})

EN.update({
    'Salva HDF5': 'Save HDF5', 'Lê HDF5': 'Read HDF5',
    'Configure o nome do arquivo HDF5.': 'Configure the HDF5 filename.',
    'Sinal de entrada ausente ou inválido.': 'Missing or invalid input signal.',
    'Formato HDF5 Signal1D não suportado.': 'Unsupported Signal1D HDF5 format.',
    'Vetor HDF5 inválido.': 'Invalid HDF5 array.',
    'Metadados HDF5 incompletos.': 'Incomplete HDF5 metadata.',
})

EN.update({
    # Nomes dos módulos
    "Média zero": "Zero mean",
    "Potência móvel": "Moving average power",
    "Seleciona intervalo": "Select interval",

    # Parâmetros de configuração
    "janela_segundos": "Window duration (s)",
    "tempo_minimo": "Start time (s)",
    "tempo_maximo": "End time (s)",
})

EN.update({
    # Módulo potencia_movel
    "A janela deve ser positiva e finita.":
        "The window duration must be positive and finite.",

    "O intervalo deve ser positivo e finito.":
        "The sampling interval must be positive and finite.",

    "O sinal deve ser unidimensional e não vazio.":
        "The signal must be one-dimensional and non-empty.",

    "A janela efetiva excede o tamanho do sinal.":
        "The effective window exceeds the signal length.",

    "O sinal calibrado contém valores não finitos.":
        "The calibrated signal contains non-finite values.",

    # Módulo seleciona_intervalo
    "Sinal de entrada ausente.":
        "Input signal is missing.",

    "Intervalo de tempo inválido.":
        "Invalid time interval.",

    "Nenhuma amostra no intervalo selecionado.":
        "No samples in the selected interval.",
})

# Traduções do plugin Gerador de pulsos.

EN.update({

    "Gerador de pulsos":
        "Pulse generator",

    "relação marca/espaço":
        "Mark-space ratio",

    "frequência (Hz)":
        "frequency (Hz)",

    "amostragem (Hz)":
        "sample rate (Hz)",

    "duração (s)":
        "duration (s)",

    "amplitude":
        "amplitude",

    "Os parâmetros devem ser finitos.":
        "Parameters must be finite.",

    "Frequência fora da faixa válida.":
        "Frequency out of valid range.",

    "A relação marca/espaço deve estar entre 0.01 e 1.0.":
        "The mark-space ratio must be between 0.01 and 1.0.",

    "Amostragem ou duração inválida.":
        "Invalid sample rate or duration.",

    "A amplitude deve ser positiva.":
        "The amplitude must be positive.",

    "Frequência de amostragem insuficiente "
    "para representar os pulsos.":
        "Insufficient sample rate to represent the pulses.",

    "Número de amostras fora da faixa permitida.":
        "Number of samples out of valid range.",

})
EN.update({
    'Wavelet CWT': 'Wavelet CWT', 'Potência wavelet': 'Wavelet power',
    'Visualiza escalograma': 'Scalogram viewer', 'Reconstrói wavelet': 'Inverse wavelet transform',
    'frequencia_minima': 'Minimum frequency (Hz)', 'frequencia_maxima': 'Maximum frequency (Hz; 0 = automatic)',
    'escalas': 'Number of scales', 'B': 'Bandwidth B', 'C': 'Center frequency C',
    'Signal2D inválido.': 'Invalid Signal2D.', 'Operação exige Signal2D.': 'Operation requires Signal2D.',
    'Operação exige Signal1D temporal não vazio.': 'Operation requires a nonempty time-domain Signal1D.',
    'Parâmetros CWT inválidos.': 'Invalid CWT parameters.',
    'Matriz CWT excede 2 GiB; reduza escalas ou duração.': 'CWT matrix exceeds 2 GiB; reduce scales or duration.',
    'Não foi possível alocar memória. Reduza escalas ou duração, ou libere memória.':
        'Could not allocate memory. Reduce scales or duration, or free memory.',
    ('Memória insuficiente para operação wavelet.\n'
     'Amostras: {samples}; escalas: {scales}.\n'
     'Matriz: {matrix:.1f} MiB; memória adicional estimada: {required:.1f} MiB; '
     'disponível: {available:.1f} MiB.\n'
     'Reduza escalas ou duração, ou libere memória.'):
        ('Insufficient memory for wavelet operation.\n'
         'Samples: {samples}; scales: {scales}.\n'
         'Matrix: {matrix:.1f} MiB; estimated additional memory: {required:.1f} MiB; '
         'available: {available:.1f} MiB.\n'
         'Reduce scales or duration, or free memory.'),
    'Selecione pelo menos duas escalas.': 'Select at least two scales.',
    'Formato HDF5 Signal2D não suportado.': 'Unsupported Signal2D HDF5 format.',
    'Signal2D HDF5 inválido.': 'Invalid HDF5 Signal2D.',
    'Escalograma de potência': 'Power scalogram', 'Potência relativa (dB)': 'Relative power (dB)',
})

# Janelamento: nomes, opções, parâmetros e validação.
EN.update({
    'Janelamento': 'Windowing', 'Escolher janela': 'Choose window',
    'Configurar janela': 'Configure window', 'Tipo de janela': 'Window type',
    'Retangular': 'Rectangular', 'Hann': 'Hann', 'Hamming': 'Hamming',
    'Blackman': 'Blackman', 'Blackman-Harris': 'Blackman-Harris',
    'Flat Top': 'Flat Top', 'Bartlett': 'Bartlett', 'Kaiser': 'Kaiser',
    'Tukey': 'Tukey', 'Gaussiana': 'Gaussian', 'Nuttall': 'Nuttall',
    'Chebyshev': 'Chebyshev', 'DPSS': 'DPSS', 'Avançar': 'Next',
    'Nenhuma': 'None', 'Correção de amplitude': 'Amplitude correction',
    'Correção de potência': 'Power correction', 'Energia preservada': 'Preserve energy',
    'Normalização': 'Normalization', 'Simetria da janela': 'Window symmetry',
    'Periódica (FFT)': 'Periodic (FFT)', 'Simétrica': 'Symmetric',
    'Beta (0–100)': 'Beta (0–100)', 'Alpha (0–1)': 'Alpha (0–1)',
    'Sigma relativo ao comprimento (0–1]': 'Sigma relative to length (0–1]',
    'Atenuação (45–300 dB)': 'Attenuation (45–300 dB)',
    'NW (produto tempo-largura de banda)': 'NW (time-bandwidth product)',
    'Esta janela não possui parâmetros específicos.': 'This window has no specific parameters.',
    'Configuração de janelamento inválida.': 'Invalid window configuration.',
    'Beta deve estar entre 0 e 100.': 'Beta must be between 0 and 100.',
    'Alpha deve estar entre 0 e 1.': 'Alpha must be between 0 and 1.',
    'Sigma relativo deve ser maior que 0 e menor ou igual a 1.': 'Relative sigma must be greater than 0 and at most 1.',
    'A atenuação deve estar entre 45 e 300 dB.': 'Attenuation must be between 45 and 300 dB.',
    'NW deve ser positivo e menor que metade do número de amostras.': 'NW must be positive and less than half the sample count.',
    'A janela contém valores não finitos.': 'Window contains non-finite values.',
    'O sinal contém valores não finitos.': 'Signal contains non-finite values.',
    'Não é possível normalizar esta janela para o sinal.': 'Cannot normalize this window for the signal.',
    'tipo_janela': 'Window type', 'normalizacao': 'Normalization',
    'periodica': 'Periodic', 'beta': 'Beta', 'alpha': 'Alpha',
    'sigma_relativo': 'Relative sigma', 'atenuacao_db': 'Attenuation (dB)', 'nw': 'NW',
})

# Estatísticas dos intervalos entre pulsos.
EN.update({
    'Estatísticas de pulsos': 'Pulse statistics',
    'polaridade_pulsos': 'Polarity (-1 negative, 0 absolute, 1 positive)',
    'limiar_relativo': 'Relative peak height (0–1]',
    'prominencia_relativa': 'Relative prominence (0–1]',
    'refratario_ms': 'Minimum peak separation (ms)',
    'Configuração de detecção de pulsos inválida.': 'Invalid pulse detection settings.',
    'Pulsos detectados': 'Detected pulses', 'Intervalos completos': 'Complete intervals',
    'Intervalo médio (ms)': 'Mean interval (ms)', 'Maior intervalo (ms)': 'Maximum interval (ms)',
    'Menor intervalo (ms)': 'Minimum interval (ms)', 'Desvio padrão amostral (ms)': 'Sample standard deviation (ms)',
    'Coeficiente de variação (%)': 'Coefficient of variation (%)', 'Variabilidade local (LV)': 'Local variation (LV)',
    'Mediana (ms)': 'Median (ms)', 'Amplitude interquartil (ms)': 'Interquartile range (ms)',
    'Assimetria (Skewness)': 'Skewness', 'Excesso de curtose (Kurtosis)': 'Excess kurtosis',
    'Não disponível': 'Not available', 'Fechar': 'Close',
    'Confira a detecção de pulsos antes de interpretar os resultados.': 'Verify pulse detection before interpreting the results.',
})

# Estimadores de densidade espectral de potência.
EN.update({
    'Periodograma': 'Periodogram', 'PSD Welch': 'Welch PSD',
    'detrend_psd': 'Detrending', 'nfft_psd': 'FFT points (0 = automatic)',
    'duracao_segmento': 'Segment duration (s)', 'sobreposicao_psd': 'Overlap (%)',
    'media_psd': 'Averaging method', 'Remover média': 'Remove mean',
    'Remover tendência linear': 'Remove linear trend', 'Média aritmética': 'Arithmetic mean',
    'Configuração de PSD inválida.': 'Invalid PSD configuration.',
    'A PSD exige pelo menos duas amostras.': 'PSD requires at least two samples.',
    'Número de pontos FFT inválido para a PSD.': 'Invalid FFT point count for PSD.',
    'A PSD contém valores não finitos.': 'PSD contains non-finite values.',
})
EN.update({
    'Remoção de tendência': 'Detrending', 'Pontos FFT (0 = automático)': 'FFT points (0 = automatic)',
    'Duração do segmento (s)': 'Segment duration (s)', 'Sobreposição (%)': 'Overlap (%)',
    'Método de média': 'Averaging method', 'Mediana': 'Median',
})

EN.update({'Módulos': 'Modules', 'Pesquisar módulos': 'Search modules', 'Inserir módulo': 'Insert module', 'Nenhum módulo encontrado.': 'No modules found.', 'Selecione um módulo e pressione Enter ou dê um duplo clique.': 'Select a module and press Enter or double-click.', 'Entrada e saída': 'Input and output', 'Geradores': 'Generators', 'Pré-processamento': 'Preprocessing', 'Operações matemáticas': 'Mathematical operations', 'Filtros digitais': 'Digital filters', 'Análise temporal': 'Time-domain analysis', 'Análise espectral': 'Spectral analysis', 'Análise tempo-frequência': 'Time-frequency analysis', 'Correlação': 'Correlation', 'Estatística': 'Statistics', 'Visualização': 'Visualization', 'Não classificados': 'Uncategorized', 'Mostrar biblioteca': 'Show library', 'Ocultar biblioteca': 'Hide library'})

EN['Mostrar/ocultar biblioteca'] = 'Show/hide library'

# Integral acumulada da energia do sinal temporal.
EN.update({
    'Energia Acumulada': 'Cumulative Energy',
    'A energia acumulada excede a faixa numérica.':
        'Cumulative energy exceeds the numerical range.',
})

EN.update({
    'Ajuda': 'Help', 'Ajuda do Waitsowi': 'Waitsowi Help',
    'Primeiros passos': 'Getting started', 'Manual do usuário': 'User manual',
    'Exemplos de processamento': 'Processing examples', 'Fundamentos teóricos': 'Theoretical background',
    'Atalhos de teclado e mouse': 'Keyboard and mouse shortcuts', 'Como citar o Waitsowi': 'How to cite Waitsowi',
    'Ajuda sobre este módulo': 'Help for this module', 'Repositório GitHub': 'GitHub repository',
    'Relatar um problema': 'Report an issue', 'Sobre o Waitsowi': 'About Waitsowi',
    'Documentação específica indisponível.': 'Specific documentation unavailable.', 'Fechar': 'Close',
})

EN['Autocorrelação'] = 'Autocorrelation'

# Leitura de registros locais WFDB.
EN.update({
    'Lê WFDB': 'Read WFDB',
    'Cabeçalho WFDB (.hea)': 'WFDB header (.hea)',
    'quadro_inicial': 'First frame (0-based)',
    'quadro_final': 'End frame (exclusive; 0 = end)',
    'Quadro inicial (base 0)': 'First frame (0-based)',
    'Quadro final (exclusivo; 0 = fim)': 'End frame (exclusive; 0 = end)',
    'Configure o arquivo de cabeçalho WFDB (.hea).': 'Select the WFDB header file (.hea).',
    'Cabeçalho WFDB não encontrado.': 'WFDB header not found.',
    'Não foi possível ler o cabeçalho WFDB.': 'Could not read the WFDB header.',
    'Registros WFDB multissegmento não são suportados nesta versão.': 'Multi-segment WFDB records are not supported in this version.',
    'Intervalo de quadros WFDB inválido.': 'Invalid WFDB frame range.',
    'Arquivo de amostras WFDB ausente ou fora da pasta do registro.': 'WFDB sample file is missing or outside the record directory.',
    'Dados WFDB vazios ou incompletos.': 'Empty or incomplete WFDB data.',
    'O trecho WFDB contém amostras ausentes ou não finitas.': 'The WFDB range contains missing or non-finite samples.',
    'Não foi possível ler os dados WFDB. Confira os arquivos e o intervalo.': 'Could not read WFDB data. Check the files and frame range.',
})

# Presentation-only aliases; serialized plugin identifiers remain stable.
PT_LABELS = {'Correlação': 'Correlação cruzada'}
EN.update({
    'Correlação': 'Cross-correlation',
    'Estatísticas temporais': 'Temporal statistics',
    'Estatísticas por janelamento': 'Windowed statistics',
    'Detecção de eventos': 'Event detection',
    'Estatísticas de eventos': 'Event statistics',
    'Análise de intervalos entre eventos': 'Inter-event interval analysis',
    'duracao_janela': 'Window duration (s)',
    'passo_janela': 'Window step (s)',
    'medida_temporal': 'Statistic',
    'modo_eventos': 'Detection method',
    'polaridade_eventos': 'Peak polarity',
    'limiar_absoluto': 'Crossing threshold (signal unit)',
    'Duração da janela (s)': 'Window duration (s)',
    'Passo da janela (s)': 'Window step (s)',
    'Medida estatística': 'Statistic',
    'Método de detecção': 'Detection method',
    'Polaridade dos picos': 'Peak polarity',
    'Picos': 'Peaks',
    'Cruzamento ascendente': 'Rising crossing',
    'Cruzamento descendente': 'Falling crossing',
    'Positiva': 'Positive',
    'Negativa': 'Negative',
    'Absoluta': 'Absolute',
    'Altura relativa (0–1]': 'Relative peak height (0–1]',
    'Proeminência relativa (0–1]': 'Relative prominence (0–1]',
    'Separação mínima (ms)': 'Minimum separation (ms)',
    'Limiar de cruzamento (unidade do sinal)': 'Crossing threshold (signal unit)',
    'Duração nominal (s)': 'Nominal duration (s)',
    'Média': 'Mean',
    'Variância populacional': 'Population variance',
    'Desvio padrão populacional': 'Population standard deviation',
    'RMS': 'RMS',
    'Amplitude pico a pico': 'Peak-to-peak amplitude',
    'Mínimo': 'Minimum',
    'Máximo': 'Maximum',
    'Amplitude interquartil': 'Interquartile range',
    'Eventos detectados': 'Detected events',
    'Taxa de eventos (Hz)': 'Event rate (Hz)',
    'Unidade do sinal': 'Signal unit',
    'Histograma dos intervalos': 'Interval histogram',
    'Frequência pelo intervalo médio (Hz)': 'Frequency from mean interval (Hz)',
    'Intervalo (ms)': 'Interval (ms)',
    'Contagem': 'Count',
    'Medida estatística inválida.': 'Invalid statistic.',
    'Janela e passo devem ser positivos e finitos.': 'Window duration and step must be positive and finite.',
    'Janela ou passo inválido para o sinal.': 'Invalid window or step for this signal.',
    'Configuração de detecção de eventos inválida.': 'Invalid event detection settings.',
    'A entrada deve ser uma máscara binária de eventos (0/1, unidade 1).': 'Input must be a binary event mask (0/1, unit 1).',
    'O sinal e a máscara de eventos devem ter o mesmo eixo temporal.': 'Signal and event mask must share the same time axis.',
    'Confira a detecção de eventos antes de interpretar os resultados.': 'Verify event detection before interpreting results.',
    'Picos: altura/proeminência relativas e polaridade. Cruzamentos: limiar absoluto.': 'Peaks: relative height/prominence and polarity. Crossings: absolute threshold.',
    'Marcadores de eventos': 'Event markers',
    'Exibição limitada a 100000 marcadores.': 'Display limited to 100000 markers.',
})

# Concatenação de dois sinais.
EN.update({
    'Juntar': 'Join',
    'Juntar exige dois sinais Signal1D.': 'Join requires two Signal1D signals.',
    'Juntar exige intervalos de amostragem iguais.': 'Join requires equal sampling intervals.',
    'Juntar exige domínios e unidades iguais.': 'Join requires matching domains and units.',
    'Juntar exige origem de eixo finita no primeiro sinal.': 'Join requires a finite first-signal axis origin.',
})

# Synthetic noise sources.
EN.update({
    'Ruído': 'Noise',
    'Ruído branco': 'White noise',
    'Ruído rosa': 'Pink noise',
    'Ruído marrom': 'Brown noise',
    'Ruído azul': 'Blue noise',
    'Ruído violeta': 'Violet noise',
    'Ruído impulsivo': 'Impulse noise',
    'Deriva de linha de base': 'Baseline drift',
    'unidade_ruido': 'Signal unit',
    'rms_ruido': 'RMS amplitude (signal unit)',
    'semente_ruido': 'Random seed (-1 = random)',
    'amplitude_impulso': 'Impulse amplitude (signal unit)',
    'probabilidade_impulso': 'Impulse probability (0–1)',
    'amplitude_deriva': 'Drift peak amplitude (signal unit)',
    'frequencia_deriva': 'Drift frequency (Hz)',
    'taxa_deriva': 'Linear drift rate (signal unit/s)',
    'Informe uma unidade física para o ruído.': 'Enter a physical unit for the noise.',
    'Semente de ruído inválida.': 'Invalid noise seed.',
    'O ruído colorido exige pelo menos três amostras.': 'Colored noise requires at least three samples.',
    'Amplitude de ruído inválida.': 'Invalid noise amplitude.',
    'A probabilidade de impulso deve estar entre 0 e 1.': 'Impulse probability must be between 0 and 1.',
    'A frequência da deriva deve ser positiva e menor que Nyquist.': 'Drift frequency must be positive and below Nyquist.',
    'A taxa de deriva deve ser finita.': 'Drift rate must be finite.',
    'Configuração de ruído inválida.': 'Invalid noise settings.',
    'O ruído gerado contém valores não finitos.': 'Generated noise contains non-finite values.',
})
PT_LABELS.update({
    'unidade_ruido': 'Unidade do sinal',
    'rms_ruido': 'Amplitude RMS (unidade do sinal)',
    'semente_ruido': 'Semente aleatória (-1 = aleatória)',
    'amplitude_impulso': 'Amplitude dos impulsos (unidade do sinal)',
    'probabilidade_impulso': 'Probabilidade de impulso (0–1)',
    'amplitude_deriva': 'Amplitude de pico da deriva (unidade do sinal)',
    'frequencia_deriva': 'Frequência da deriva (Hz)',
    'taxa_deriva': 'Taxa de deriva linear (unidade do sinal/s)',
})

EN.update({
    'Sonificar': 'Sonify',
    'volume_audio': 'Volume (0–1)',
    'velocidade_audio': 'Playback speed (×)',
    'Parar áudio': 'Stop audio',
    'Reproduzindo áudio.': 'Playing audio.',
    'Áudio finalizado.': 'Audio finished.',
    'Áudio interrompido.': 'Audio stopped.',
    'Volume ou velocidade de áudio inválidos.': 'Invalid audio volume or playback speed.',
    'Sonificação exige eixo temporal em segundos.': 'Sonification requires a time axis in seconds.',
    'Sonificação exige amostras calibradas finitas.': 'Sonification requires finite calibrated samples.',
    'Áudio excede 600 s. Selecione um intervalo ou aumente a velocidade.': 'Audio exceeds 600 s. Select an interval or increase playback speed.',
    'Reprodutor paplay ausente. Instale pulseaudio-utils.': 'paplay player not found. Install pulseaudio-utils.',
    'Windows PowerShell não encontrado.': 'Windows PowerShell not found.',
    'Reprodução de áudio indisponível neste sistema.': 'Audio playback is unavailable on this system.',
    'Não foi possível iniciar a reprodução de áudio.': 'Could not start audio playback.',
    'Falha na reprodução. Verifique o dispositivo de áudio padrão.': 'Audio playback failed. Check the default audio device.',
})
PT_LABELS.update({
    'volume_audio': 'Volume (0–1)',
    'velocidade_audio': 'Velocidade de reprodução (×)',
})

# Interactive Signal1D editor.
EN.update({
    'Editor Signal1D': 'Signal1D Editor',
    'Atualizar': 'Update',
    'Versão dos metadados Signal1D': 'Signal1D metadata version',
    'Domínio do sinal (código)': 'Signal domain (code)',
    'Resolução do conversor A/D (bits)': 'ADC resolution (bits)',
    'Corte passa-baixas (Hz)': 'Low-pass cutoff (Hz)',
    'Corte passa-altas (Hz)': 'High-pass cutoff (Hz)',
    'Origem do eixo': 'Axis origin',
    'Unidade do eixo': 'Axis unit',
    'Inclinação da calibração': 'Calibration slope',
    'Offset da calibração': 'Calibration offset',
    'Unidade física do sinal': 'Physical signal unit',
    'Ganho do amplificador': 'Amplifier gain',
    'Data de aquisição (AAAA-MM-DD)': 'Acquisition date (YYYY-MM-DD)',
    'Local de aquisição': 'Acquisition location',
    'Identificação': 'Identification',
    'Pesquisador': 'Researcher',
    'Campo livre 1': 'Free field 1',
    'Campo livre 2': 'Free field 2',
    'Campo livre 3': 'Free field 3',
    'Quantidade de valores': 'Number of values',
    'Intervalo entre amostras (unidade do eixo)': 'Sample spacing (axis unit)',
    'Taxa de amostragem (Hz; eixo temporal em s)': 'Sample rate (Hz; time axis in s)',
    'Frequência de Nyquist (Hz; eixo temporal em s)': 'Nyquist frequency (Hz; time axis in s)',
    'Duração nominal (s; eixo temporal em s)': 'Nominal duration (s; time axis in s)',
    'Não se aplica': 'Not applicable',
    'Editor Signal1D exige uma entrada Signal1D.': 'Signal1D Editor requires a Signal1D input.',
    'Campos de metadados inválidos ou não editáveis.': 'Invalid or non-editable metadata fields.',
    'Valor inválido no campo: {field}.': 'Invalid value in field: {field}.',
    'Diálogo de metadados indisponível.': 'Metadata dialog unavailable.',
    'Edite somente os metadados. Alterar domínio, unidade ou calibração não converte as amostras.': 'Edit metadata only. Changing domain, unit or calibration does not convert samples.',
    'Somente leitura': 'Read-only',
    'Metadados editáveis': 'Editable metadata',
    'Os metadados serão exibidos quando o módulo receber um Signal1D.': 'Metadata will be displayed when the module receives a Signal1D.',
})
