from typing import ClassVar
from module_api import ModuleBase, Viewer, Params, Signal
from signal2d import Signal2D
from i18n import LocalizedError
from plugins._memory import allocation_guard

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Visualiza escalograma'
    category: ClassVar[str] = 'Visualização'
    has_output: ClassVar[bool] = False
    defaults: ClassVar[Params] = {}
    @allocation_guard
    def funcao_executiva(self, entrada: Signal | None = None, *outras: Signal, viewer: Viewer | None = None) -> None:
        if not isinstance(entrada, Signal2D): raise LocalizedError('Operação exige Signal2D.')
        if viewer is None: raise LocalizedError('Visualizador indisponível.')
        viewer(entrada)
