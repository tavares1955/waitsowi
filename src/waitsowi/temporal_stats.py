"""Numerical time-domain statistics and event markers; no GUI dependencies."""
from dataclasses import dataclass, replace
from math import ceil, isfinite
import numpy as np
from scipy.signal import find_peaks
from scipy.stats import skew, kurtosis
from signal1d import Signal1D
from i18n import LocalizedError, tr


@dataclass(slots=True)
class TemporalReport:
    title: str
    rows: dict[str, float | int | None]
    unit: str = ""
    intervals: np.ndarray | None = None
    note: str = ""


METRICS = (
    'Média', 'Mediana', 'Variância populacional', 'Desvio padrão populacional',
    'RMS', 'Amplitude pico a pico', 'Mínimo', 'Máximo',
    'Amplitude interquartil', 'Coeficiente de variação (%)',
    'Assimetria (Skewness)', 'Excesso de curtose (Kurtosis)',
)


def values(signal):
    if not isinstance(signal, Signal1D) or signal.dominio != 'tempo' or signal.unidade_eixo != 's' or not signal.numero_amostras:
        raise LocalizedError('Operação exige Signal1D temporal não vazio.')
    x = signal.valores_calibrados
    if not np.isfinite(x).all():
        raise LocalizedError('O sinal calibrado contém valores não finitos.')
    return x


def metric(x, i):
    # Undefined ratios/moments are represented by None, never an invented zero.
    if i == 0: v = np.mean(x)
    elif i == 1: v = np.median(x)
    elif i == 2: v = np.var(x)
    elif i == 3: v = np.std(x)
    elif i == 4:
        scale = np.max(np.abs(x))
        v = scale * np.sqrt(np.mean((x / scale)**2)) if scale else 0.
    elif i == 5: v = np.ptp(x)
    elif i == 6: v = np.min(x)
    elif i == 7: v = np.max(x)
    elif i == 8: v = np.percentile(x, 75) - np.percentile(x, 25)
    elif i == 9:
        mean = np.mean(x)
        scale = np.max(np.abs(x))
        if abs(mean) <= 10*np.finfo(float).eps*scale: return None
        v = 100 * (np.std(x) / abs(mean))
    elif i in (10, 11):
        if x.size < (3 if i == 10 else 4) or np.all(x == x[0]):
            return None
        v = skew(x, bias=False) if i == 10 else kurtosis(x, fisher=True, bias=False)
    else:
        raise LocalizedError('Medida estatística inválida.')
    return float(v) if np.isfinite(v) else None


def statistics(signal):
    x = values(signal)
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        rows = {'Amostras': int(x.size), 'Duração nominal (s)': signal.duracao}
        rows.update((name, metric(x, i)) for i, name in enumerate(METRICS))
    return TemporalReport('Estatísticas temporais', rows, signal.unidade)


def window_statistics(signal, duration, hop, measure):
    x = values(signal)
    dt = signal.intervalo
    if not all(isfinite(v) and v > 0 for v in (duration, hop)):
        raise LocalizedError('Janela e passo devem ser positivos e finitos.')
    ratios = duration / dt, hop / dt
    if not all(isfinite(v) and v <= np.iinfo(np.int64).max for v in ratios):
        raise LocalizedError('Janela ou passo inválido para o sinal.')
    n, step = (round(v) for v in ratios)
    if not 1 <= n <= x.size or step < 1:
        raise LocalizedError('Janela ou passo inválido para o sinal.')
    if not isinstance(measure, (int, np.integer)) or measure not in range(len(METRICS)):
        raise LocalizedError('Medida estatística inválida.')
    starts = range(0, x.size - n + 1, step)
    # Keep only full windows. No padding or invented axes.
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        y = np.array([np.nan if (v := metric(x[k:k+n], measure)) is None else v
                      for k in starts], dtype=float)
    unit = (f'({signal.unidade})²' if signal.unidade else '') if measure == 2 else (
        '%' if measure == 9 else '1' if measure in (10, 11) else signal.unidade)
    return replace(signal, valores=y, intervalo=step*dt,
                   inicio_eixo=signal.inicio_eixo+(n-1)*dt/2,
                   inclinacao=1., offset=0., unidade=unit,
                   identificacao=f'{signal.identificacao} - {tr(METRICS[measure])}')


def detect(signal, mode, polarity, threshold, prominence, refractory, crossing):
    x = values(signal)
    if (mode not in (0, 1, 2) or polarity not in (-1, 0, 1)
            or not all(isfinite(v) for v in (threshold, prominence, refractory, crossing))
            or not 0 < threshold <= 1 or not 0 < prominence <= 1 or refractory < 0):
        raise LocalizedError('Configuração de detecção de eventos inválida.')
    distance = max(1, ceil(min(float(x.size), refractory / 1000 / signal.intervalo)))
    if mode == 0:
        # Scale before centering to avoid overflow with large calibrated amplitudes.
        scale = np.max(np.abs(x))
        centered = x / scale if scale else x
        centered = centered - np.median(centered)
        y = np.abs(centered) if polarity == 0 else polarity * centered
        maximum = np.max(y)
        indices = (find_peaks(y / maximum, height=threshold, prominence=prominence,
                              distance=distance)[0] if maximum > 0 else np.empty(0, dtype=int))
    else:
        # Mark the first sample on the new side; no interpolation.
        indices = np.flatnonzero((x[:-1] < crossing) & (x[1:] >= crossing) if mode == 1
                                 else (x[:-1] > crossing) & (x[1:] <= crossing)) + 1
        accepted = []
        for k in indices:
            if not accepted or k - accepted[-1] >= distance:
                accepted.append(k)
        indices = np.asarray(accepted, dtype=int)
    y = np.zeros(x.size)
    y[indices] = 1.
    return replace(signal, valores=y, inclinacao=1., offset=0., unidade='1',
                   identificacao=f'{signal.identificacao} - {tr("Detecção de eventos")}')


def marker_indices(markers):
    x = values(markers)
    if markers.unidade != '1' or not np.all((x == 0) | (x == 1)):
        raise LocalizedError('A entrada deve ser uma máscara binária de eventos (0/1, unidade 1).')
    return np.flatnonzero(x)


def event_statistics(signal, markers):
    x = values(signal)
    indices = marker_indices(markers)
    if (signal.numero_amostras != markers.numero_amostras
            or not np.isclose(signal.intervalo, markers.intervalo, rtol=1e-9, atol=0)
            or not np.isclose(signal.inicio_eixo, markers.inicio_eixo, rtol=0, atol=signal.intervalo*1e-6)):
        raise LocalizedError('O sinal e a máscara de eventos devem ter o mesmo eixo temporal.')
    amplitudes = x[indices]
    rows = {'Eventos detectados': int(indices.size),
            'Taxa de eventos (Hz)': indices.size / signal.duracao}
    with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
        for i in (0, 1, 3, 6, 7, 8):
            rows[METRICS[i]] = metric(amplitudes, i) if amplitudes.size else None
    return TemporalReport('Estatísticas de eventos', rows, signal.unidade,
                          note='Confira a detecção de eventos antes de interpretar os resultados.')


def interval_statistics(markers):
    indices = marker_indices(markers)
    from pulse_stats import interval_rows
    intervals = np.diff(indices).astype(float) * markers.intervalo * 1000
    rows = interval_rows(indices.size, intervals)
    rows = {'Eventos detectados': rows.pop('Pulsos detectados'), **rows}
    mean = rows['Intervalo médio (ms)']
    rows['Frequência pelo intervalo médio (Hz)'] = 1000 / mean if mean else None
    return TemporalReport('Análise de intervalos entre eventos', rows, intervals=intervals,
                          note='Confira a detecção de eventos antes de interpretar os resultados.')
