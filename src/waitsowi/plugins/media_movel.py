from typing import ClassVar
from dataclasses import replace
import numpy as np
from scipy import signal
from signal1d import Signal1D
from i18n import LocalizedError
from module_api import ModuleBase, Viewer, samples


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Média móvel'
    category: ClassVar[str] = 'Filtros digitais'
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = True
    defaults: ClassVar[dict[str, int | float | str]] = {'janela': 5}

    def funcao_executiva(self, entrada: Signal1D | None = None,
                         *outras: Signal1D, viewer: Viewer | None = None) -> Signal1D | None:
        p = self.params
        x = samples(entrada)
        dt = entrada.intervalo
        n = int(p['janela'])
        if not 1 <= n <= x.size:
            raise LocalizedError('Janela inválida.')
        y = signal.lfilter(np.ones(n) / n, [1.0], x)
        return replace(entrada, valores=y, intervalo=dt, inclinacao=1., offset=0.)
