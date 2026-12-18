from typing import ClassVar
import numpy as np
from signal1d import Signal1D
from i18n import LocalizedError
from module_api import ModuleBase, Viewer


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Gerador de ruído'
    category: ClassVar[str] = 'Geradores'
    hidden_from_catalog = True  # Preserve legacy JSON and original Gaussian behavior.
    inputs: ClassVar[int] = 0
    has_output: ClassVar[bool] = True
    defaults: ClassVar[dict[str, int | float | str]] = {'amplitude': 1.0, 'amostragem (Hz)': 1000.0, 'duração (s)': 1.0}

    def funcao_executiva(self, entrada: Signal1D | None = None,
                         *outras: Signal1D, viewer: Viewer | None = None) -> Signal1D | None:
        p = self.params
        fs, duration = (float(p['amostragem (Hz)']), float(p['duração (s)']))
        if not np.isfinite(fs * duration) or fs <= 0 or duration <= 0 or (not 1 <= fs * duration <= 10000000):
            raise LocalizedError('Amostragem ou duração inválida.')
        t = np.arange(int(fs * duration)) / fs
        a = float(p['amplitude'])
        y = a * np.random.default_rng().standard_normal(t.size)
        return Signal1D(valores=y, intervalo=1/fs, ganho_amplificador=1.)
