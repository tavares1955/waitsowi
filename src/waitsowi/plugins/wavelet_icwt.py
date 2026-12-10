from typing import ClassVar
from module_api import ModuleBase, Viewer, Params, Signal
from signal1d import Signal1D
from signal2d import Signal2D
from i18n import LocalizedError
from plugins._wavelet import inversa

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Reconstrói wavelet'
    category: ClassVar[str] = 'Análise tempo-frequência'
    defaults: ClassVar[Params] = {}
    def funcao_executiva(self, entrada: Signal | None = None, *outras: Signal, viewer: Viewer | None = None) -> Signal1D:
        if not isinstance(entrada, Signal2D): raise LocalizedError('Operação exige Signal2D.')
        return inversa(entrada)
