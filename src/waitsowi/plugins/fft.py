from dataclasses import replace
from typing import ClassVar

import numpy as np
from module_api import ModuleBase, Viewer, samples
from signal1d import Signal1D


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'FFT'
    category: ClassVar[str] = 'Análise espectral'
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = True
    defaults: ClassVar[dict[str, int | float | str]] = {}

    def funcao_executiva(self, entrada: Signal1D | None = None,
                         *outras: Signal1D, viewer: Viewer | None = None) -> Signal1D | None:
        x = samples(entrada, temporal=True)
        fs = entrada.frequencia_amostragem
        y = np.abs(np.fft.rfft(x)) / x.size
        if x.size > 1:
            y[1:-1 if x.size % 2 == 0 else None] *= 2
        return replace(entrada, valores=y, intervalo=fs / x.size, inclinacao=1.0, offset=0.0, dominio='frequencia', inicio_eixo=0.0, unidade_eixo='Hz')

