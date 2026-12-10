from typing import ClassVar
from module_api import ModuleBase, Viewer, Params, Signal
from signal2d import Signal2D
from plugins._wavelet import cwt

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Wavelet CWT'
    category: ClassVar[str] = 'Análise tempo-frequência'
    defaults: ClassVar[Params] = {'frequencia_minima': 10., 'frequencia_maxima': 0., 'escalas': 128, 'B': 1.5, 'C': 1.0}
    def funcao_executiva(self, entrada: Signal | None = None, *outras: Signal, viewer: Viewer | None = None) -> Signal2D:
        from signal1d import Signal1D
        from i18n import LocalizedError
        if not isinstance(entrada, Signal1D): raise LocalizedError('Operação exige Signal1D temporal não vazio.')
        p=self.params
        return cwt(entrada,float(p['frequencia_minima']),float(p['frequencia_maxima']) or entrada.frequencia_nyquist/2,int(p['escalas']),float(p['B']),float(p['C']))
