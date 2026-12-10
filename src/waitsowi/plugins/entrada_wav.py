from typing import ClassVar
from scipy.io import wavfile
from signal1d import Signal1D
from i18n import LocalizedError
from module_api import ModuleBase, Viewer


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Entrada WAV'
    category: ClassVar[str] = 'Entrada e saída'
    inputs: ClassVar[int] = 0
    has_output: ClassVar[bool] = True
    defaults: ClassVar[dict[str, int | float | str]] = {'arquivo': '', 'canal': 0}

    def funcao_executiva(self, entrada: Signal1D | None = None,
                         *outras: Signal1D, viewer: Viewer | None = None) -> Signal1D | None:
        p = self.params
        fs, y = wavfile.read(str(p['arquivo']))
        bits = y.dtype.itemsize * 8
        if y.ndim == 2:
            channel = int(p['canal'])
            if not 0 <= channel < y.shape[1]:
                raise LocalizedError('Canal inválido.')
            y = y[:, channel]
        if y.dtype.kind == 'u':
            y = (y.astype(float) - 2 ** (bits - 1)) / 2 ** (bits - 1)
        elif y.dtype.kind == 'i':
            y = y.astype(float) / 2 ** (bits - 1)
        return Signal1D(valores=y, intervalo=1 / fs, resolucao=bits, unidade='FS', ganho_amplificador=1.0)
