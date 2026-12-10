from typing import ClassVar
import numpy as np
from signal1d import Signal1D
from i18n import LocalizedError
from module_api import ModuleBase, Viewer


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Entrada CSV'
    category: ClassVar[str] = 'Entrada e saída'
    inputs: ClassVar[int] = 0
    has_output: ClassVar[bool] = True
    defaults: ClassVar[dict[str, int | float | str]] = {'arquivo': '', 'amostragem (Hz)': 1000.0, 'separador': ',', 'coluna': 0, 'ignorar linhas': 0}

    def funcao_executiva(self, entrada: Signal1D | None = None,
                         *outras: Signal1D, viewer: Viewer | None = None) -> Signal1D | None:
        p = self.params
        fs = float(p['amostragem (Hz)'])
        if not np.isfinite(fs) or fs <= 0:
            raise LocalizedError('Amostragem ou duração inválida.')
        y = np.loadtxt(str(p['arquivo']), delimiter=str(p['separador']), usecols=int(p['coluna']), skiprows=int(p['ignorar linhas']), ndmin=1)
        return Signal1D(valores=y, intervalo=1 / fs, ganho_amplificador=1.0)
