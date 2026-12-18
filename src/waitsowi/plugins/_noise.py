"""Geradores de ruído sintético com parâmetros e validação compartilhados."""

from typing import ClassVar

import numpy as np

from i18n import LocalizedError
from module_api import ModuleBase, Params, Signal, Viewer, Dialog
from signal1d import Signal1D

MAX_SAMPLES = 10_000_000
COMMON: Params = {
    'amostragem (Hz)': 1000.0,
    'duração (s)': 10.0,
    'unidade_ruido': 'V',
}
COLORED: Params = COMMON | {'rms_ruido': 1.0, 'semente_ruido': -1}
IMPULSE: Params = COMMON | {'amplitude_impulso': 5.0, 'probabilidade_impulso': 0.01,
                           'semente_ruido': -1}
DRIFT: Params = COMMON | {'amplitude_deriva': 0.5, 'frequencia_deriva': 0.2,
                         'taxa_deriva': 0.0}


def validate(p: Params, mode: str) -> tuple[float, int]:
    """Validate before updating parameters or allocating arrays."""
    try:
        fs = float(p['amostragem (Hz)'])
        duration = float(p['duração (s)'])
        total = fs * duration
        if (not np.isfinite(fs) or not np.isfinite(duration) or fs <= 0
                or duration <= 0 or not np.isfinite(1 / fs)
                or not np.isfinite(total) or not 1 <= total <= MAX_SAMPLES):
            raise LocalizedError('Amostragem ou duração inválida.')
        n = int(total)
        unit = p['unidade_ruido']
        if not isinstance(unit, str) or not unit.strip():
            raise LocalizedError('Informe uma unidade física para o ruído.')
        if mode != 'drift':
            seed = int(p['semente_ruido'])
            if seed != float(p['semente_ruido']) or not -1 <= seed <= 2**32 - 1:
                raise LocalizedError('Semente de ruído inválida.')
        if mode == 'colored':
            if n < 3:
                raise LocalizedError('O ruído colorido exige pelo menos três amostras.')
            a = float(p['rms_ruido'])
            if not np.isfinite(a) or a < 0:
                raise LocalizedError('Amplitude de ruído inválida.')
        elif mode == 'impulse':
            a = float(p['amplitude_impulso'])
            prob = float(p['probabilidade_impulso'])
            if not np.isfinite(a) or a < 0:
                raise LocalizedError('Amplitude de ruído inválida.')
            if not np.isfinite(prob) or not 0 <= prob <= 1:
                raise LocalizedError('A probabilidade de impulso deve estar entre 0 e 1.')
        else:
            a = float(p['amplitude_deriva'])
            f = float(p['frequencia_deriva'])
            slope = float(p['taxa_deriva'])
            if not np.isfinite(a) or a < 0:
                raise LocalizedError('Amplitude de ruído inválida.')
            if not np.isfinite(f) or not 0 < f < fs / 2:
                raise LocalizedError('A frequência da deriva deve ser positiva e menor que Nyquist.')
            if not np.isfinite(slope):
                raise LocalizedError('A taxa de deriva deve ser finita.')
        return fs, n
    except LocalizedError:
        raise
    except (ValueError, OverflowError, TypeError, KeyError, ZeroDivisionError) as exc:
        raise LocalizedError('Configuração de ruído inválida.') from exc


def colored_noise(n: int, beta: float, rms: float, rng: np.random.Generator) -> np.ndarray:
    """PSD proportional to f**(-beta) on positive discrete Fourier bins."""
    if rms == 0:
        return np.zeros(n, dtype=np.float64)
    y = rng.standard_normal(n)
    if beta != 0:
        spectrum = np.fft.rfft(y)
        # k is frequency in units of the lowest nonzero bin (fs/n).
        # Weight magnitudes, not powers; keep DC zero and preserve real output.
        k = np.arange(1, spectrum.size, dtype=np.float64)
        spectrum[0] = 0
        spectrum[1:] *= k ** (-beta / 2)
        y = np.fft.irfft(spectrum, n=n)
    y -= y.mean()
    # Scale the finite record to the requested RMS, without squaring large amplitudes.
    y /= np.sqrt(np.mean(y * y))
    y *= rms
    return y


class NoiseSource(ModuleBase):
    inputs: ClassVar[int] = 0
    has_output: ClassVar[bool] = True
    category: ClassVar[str] = 'Ruído'
    mode: ClassVar[str] = 'colored'
    beta: ClassVar[float] = 0.0

    def config(self, dialog: Dialog) -> bool:
        values = dialog(self.kind, self.defaults | self.params)
        if values is None:
            return False
        validate(self.defaults | self.params | values, self.mode)
        self.params.update(values)
        return True

    def funcao_executiva(self, entrada: Signal | None = None, *outras: Signal,
                         viewer: Viewer | None = None) -> Signal1D:
        p = self.defaults | self.params
        fs, n = validate(p, self.mode)
        with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
            if self.mode == 'drift':
                # f/fs avoids unnecessarily large intermediate physical times.
                indices = np.arange(n, dtype=np.float64)
                phase = 2 * np.pi * (float(p['frequencia_deriva']) / fs) * indices
                y = float(p['amplitude_deriva']) * np.sin(phase)
                slope = float(p['taxa_deriva'])
                if slope:
                    y += slope * (indices / fs)
            else:
                seed = int(p['semente_ruido'])
                rng = np.random.default_rng(None if seed == -1 else seed)
                if self.mode == 'impulse':
                    # Independent Bernoulli events and symmetric random signs.
                    events = rng.random(n) < float(p['probabilidade_impulso'])
                    y = (2.0 * rng.integers(0, 2, n) - 1.0) * float(p['amplitude_impulso'])
                    y[~events] = 0
                else:
                    y = colored_noise(n, self.beta, float(p['rms_ruido']), rng)
        if not np.all(np.isfinite(y)):
            raise LocalizedError('O ruído gerado contém valores não finitos.')
        return Signal1D(valores=y, dominio='tempo', intervalo=1 / fs,
                        inicio_eixo=0.0, unidade_eixo='s', unidade=str(p['unidade_ruido']).strip(),
                        inclinacao=1.0, offset=0.0, ganho_amplificador=1.0,
                        fc_pa=float('nan'), fc_pb=float('nan'), identificacao=self.kind)
