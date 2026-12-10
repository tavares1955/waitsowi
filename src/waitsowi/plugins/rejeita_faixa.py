from typing import ClassVar
from dataclasses import replace
from scipy import signal
from signal1d import Signal1D
from module_api import ModuleBase, Viewer, samples


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Rejeita-faixa'
    category: ClassVar[str] = 'Filtros digitais'
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = True
    defaults: ClassVar[dict[str, int | float | str]] = {'corte inferior (Hz)': 10.0, 'corte superior (Hz)': 50.0, 'ordem': 4}

    def funcao_executiva(self, entrada: Signal1D | None = None,
                         *outras: Signal1D, viewer: Viewer | None = None) -> Signal1D | None:
        p = self.params
        x = samples(entrada, temporal=True)
        fs = entrada.frequencia_amostragem
        dt = entrada.intervalo
        typ = 'bandstop'
        cutoff = float(p['corte (Hz)']) if 'corte (Hz)' in p else [float(p['corte inferior (Hz)']), float(p['corte superior (Hz)'])]
        y = signal.sosfilt(signal.butter(int(p['ordem']), cutoff, btype=typ, fs=fs, output='sos'), x)
        return replace(entrada, valores=y, intervalo=dt, inclinacao=1., offset=0.)
