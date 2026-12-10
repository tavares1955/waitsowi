from typing import ClassVar
from module_api import ModuleBase, Viewer, Params, Signal
from signal1d import Signal1D
from signal2d import Signal2D
from i18n import LocalizedError
from plugins._wavelet import potencia

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Potência wavelet'
    category: ClassVar[str] = 'Análise tempo-frequência'
    defaults: ClassVar[Params] = {'frequencia_minima': 0., 'frequencia_maxima': 0.}
    def funcao_executiva(self, entrada: Signal | None = None, *outras: Signal, viewer: Viewer | None = None) -> Signal1D:
        if not isinstance(entrada, Signal2D): raise LocalizedError('Operação exige Signal2D.')
        return potencia(entrada,float(self.params['frequencia_minima']),float(self.params['frequencia_maxima']))
