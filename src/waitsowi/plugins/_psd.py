"""Rotinas comuns aos estimadores unilaterais de densidade espectral."""
from dataclasses import replace
from typing import ClassVar
import numpy as np
from scipy.signal import periodogram, welch
from module_api import ModuleBase, Params, Signal, Viewer, Dialog, samples
from signal1d import Signal1D
from i18n import LocalizedError

WINDOWS: dict[str, str] = {'boxcar': 'Retangular', 'hann': 'Hann', 'hamming': 'Hamming',
    'blackman': 'Blackman', 'blackmanharris': 'Blackman-Harris', 'flattop': 'Flat Top',
    'bartlett': 'Bartlett', 'nuttall': 'Nuttall'}
DETREND: dict[str, str] = {'constant': 'Remover média', 'linear': 'Remover tendência linear', 'none': 'Nenhuma'}
AVERAGE: dict[str, str] = {'mean': 'Média aritmética', 'median': 'Mediana'}
COMMON: Params = {'tipo_janela': 'hann', 'detrend_psd': 'constant', 'nfft_psd': 0}
MAX_FFT = 2**24


def validate(p: Params, is_welch: bool) -> None:
    try:
        nfft = int(p['nfft_psd'])
        if nfft != float(p['nfft_psd']) or not 0 <= nfft <= MAX_FFT:
            raise ValueError
        if p['tipo_janela'] not in WINDOWS or p['detrend_psd'] not in DETREND:
            raise ValueError
        if is_welch:
            duration = float(p['duracao_segmento'])
            overlap = float(p['sobreposicao_psd'])
            if not np.isfinite(duration) or duration <= 0 or not 0 <= overlap < 100 or p['media_psd'] not in AVERAGE:
                raise ValueError
    except (ValueError, TypeError, OverflowError, KeyError) as exc:
        raise LocalizedError('Configuração de PSD inválida.') from exc


class PSDBase(ModuleBase):
    is_welch: ClassVar[bool] = False

    def config(self, dialog: Dialog) -> bool:
        values = dialog(self.kind, self.defaults | self.params)
        if values is None:
            return False
        validate(values, self.is_welch)
        self.params.update(values)
        return True

    def funcao_executiva(self, entrada: Signal | None = None, *outras: Signal,
                         viewer: Viewer | None = None) -> Signal1D:
        if not isinstance(entrada, Signal1D):
            raise LocalizedError('Operação exige Signal1D temporal não vazio.')
        x = samples(entrada, temporal=True)
        if x.size < 2:
            raise LocalizedError('A PSD exige pelo menos duas amostras.')
        if not np.all(np.isfinite(x)):
            raise LocalizedError('O sinal contém valores não finitos.')
        p = self.defaults | self.params
        validate(p, self.is_welch)
        fs = entrada.frequencia_amostragem
        if not np.isfinite(fs) or fs <= 0:
            raise LocalizedError('Amostragem ou duração inválida.')
        length = x.size
        if self.is_welch:
            duration = float(p['duracao_segmento'])
            # Limita ao registro antes da conversão para inteiro.
            length = x.size if duration >= entrada.duracao else int(round(duration * fs))
            if length < 2:
                raise LocalizedError('A PSD exige pelo menos duas amostras.')
        nfft = int(p['nfft_psd']) or length
        if nfft < length or nfft > MAX_FFT:
            raise LocalizedError('Número de pontos FFT inválido para a PSD.')
        detrend = False if p['detrend_psd'] == 'none' else str(p['detrend_psd'])
        kwargs = dict(fs=fs, window=str(p['tipo_janela']), nfft=nfft,
                      detrend=detrend, return_onesided=True, scaling='density')
        if self.is_welch:
            overlap = min(length - 1, int(length * float(p['sobreposicao_psd']) / 100))
            f, y = welch(x, nperseg=length, noverlap=overlap,
                         average=str(p['media_psd']), **kwargs)
        else:
            f, y = periodogram(x, **kwargs)
        if not np.all(np.isfinite(y)):
            raise LocalizedError('A PSD contém valores não finitos.')
        unit = entrada.unidade.strip()
        return replace(entrada, valores=y, intervalo=float(f[1]-f[0]),
                       dominio='frequencia', inicio_eixo=0.0, unidade_eixo='Hz', inclinacao=1.0, offset=0.0,
                       unidade=f'({unit})²/Hz' if unit and unit != 'V' else ('V²/Hz' if unit else '1/Hz'))
