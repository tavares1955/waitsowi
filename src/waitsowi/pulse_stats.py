"""Detecção de pulsos e estatísticas de intervalos, independente da GUI."""
from dataclasses import dataclass
from math import ceil, isfinite
import numpy as np
from numpy.typing import NDArray
from scipy.signal import find_peaks
from scipy.stats import skew, kurtosis
from signal1d import Signal1D
from i18n import LocalizedError

@dataclass(slots=True)
class PulseStats:
    indices: NDArray[np.int64]
    intervals: NDArray[np.float64]
    rows: dict[str, float | int | None]


def analyze(signal: Signal1D, polarity: int = 0, threshold: float = 0.2,
            prominence: float = 0.1, refractory_ms: float = 1.0) -> PulseStats:
    if not isinstance(signal, Signal1D) or signal.dominio != 'tempo' or not signal.numero_amostras:
        raise LocalizedError('Operação exige Signal1D temporal não vazio.')
    if (polarity not in (-1, 0, 1) or not all(map(isfinite, (threshold, prominence, refractory_ms)))
            or not 0 < threshold <= 1 or not 0 < prominence <= 1 or refractory_ms < 0):
        raise LocalizedError('Configuração de detecção de pulsos inválida.')
    x = signal.valores_calibrados
    if not np.all(np.isfinite(x)):
        raise LocalizedError('O sinal calibrado contém valores não finitos.')
    x = x - np.median(x)
    y = np.abs(x) if polarity == 0 else polarity * x
    maximum = float(np.max(y))
    distance = max(1, ceil(min(float(y.size), refractory_ms / 1000 / signal.intervalo)))
    indices = (find_peaks(y / maximum, height=threshold, prominence=prominence, distance=distance)[0]
               if maximum > 0 else np.empty(0, dtype=np.int64))
    ipi = np.diff(indices).astype(np.float64) * signal.intervalo * 1000
    return PulseStats(indices, ipi, interval_rows(indices.size, ipi))


def interval_rows(count: int, ipi: NDArray[np.float64]) -> dict[str, float | int | None]:
    """Shared interval statistics; retains legacy report keys."""
    n = ipi.size
    mean = float(np.mean(ipi)) if n else None
    sd = float(np.std(ipi, ddof=1)) if n >= 2 else None
    variable = n >= 2 and not np.allclose(ipi, ipi[0], rtol=1e-12, atol=0)
    lv = float(3 * np.mean(((ipi[:-1] - ipi[1:]) / (ipi[:-1] + ipi[1:])) ** 2)) if n >= 2 else None
    rows = {
        'Pulsos detectados': int(count), 'Intervalos completos': int(n),
        'Intervalo médio (ms)': mean,
        'Maior intervalo (ms)': float(np.max(ipi)) if n else None,
        'Menor intervalo (ms)': float(np.min(ipi)) if n else None,
        'Desvio padrão amostral (ms)': sd,
        'Coeficiente de variação (%)': 100 * sd / mean if sd is not None and mean else None,
        'Variabilidade local (LV)': lv,
        'Mediana (ms)': float(np.median(ipi)) if n else None,
        'Amplitude interquartil (ms)': float(np.percentile(ipi, 75) - np.percentile(ipi, 25)) if n else None,
        'Assimetria (Skewness)': float(skew(ipi, bias=False)) if n >= 3 and variable else None,
        'Excesso de curtose (Kurtosis)': float(kurtosis(ipi, fisher=True, bias=False)) if n >= 4 and variable else None,
    }
    return rows
