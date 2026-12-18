from typing import ClassVar
from module_api import ModuleBase, Params, Signal, Viewer
from signal1d import Signal1D
from i18n import LocalizedError
from plugins._correlacao import DEFAULTS, correlacao

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Autocorrelação'
    category: ClassVar[str] = 'Análise temporal'
    defaults: ClassVar[Params] = DEFAULTS | {'lags_positivos': 0}

    def funcao_executiva(self, entrada: Signal | None = None, *outras: Signal,
                         viewer: Viewer | None = None) -> Signal1D:
        if not isinstance(entrada,Signal1D):
            raise LocalizedError('Sinal de entrada ausente ou vazio.')
        return correlacao(entrada,entrada,self.params,auto=True)
