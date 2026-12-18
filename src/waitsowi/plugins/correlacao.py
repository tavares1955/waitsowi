from typing import ClassVar
from module_api import ModuleBase, Params, Signal, Viewer
from signal1d import Signal1D
from i18n import LocalizedError
from plugins._correlacao import DEFAULTS, correlacao

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Correlação'
    category: ClassVar[str] = 'Análise temporal'
    keywords = ('cross correlation', 'cross-correlation', 'correlação cruzada')
    inputs: ClassVar[int] = 2
    defaults: ClassVar[Params] = DEFAULTS.copy()

    def funcao_executiva(self, entrada: Signal | None = None, *outras: Signal,
                         viewer: Viewer | None = None) -> Signal1D:
        if not isinstance(entrada, Signal1D) or len(outras)!=1 or not isinstance(outras[0],Signal1D):
            raise LocalizedError('São necessários dois sinais.')
        return correlacao(entrada,outras[0],self.params)
