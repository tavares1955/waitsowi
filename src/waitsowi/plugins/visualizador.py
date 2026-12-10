from typing import ClassVar
from signal1d import Signal1D
from i18n import LocalizedError
from module_api import ModuleBase, Viewer, samples


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Visualizador'
    category: ClassVar[str] = 'Visualização'
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = False
    defaults: ClassVar[dict[str, int | float | str]] = {'modo': 'grafico'}

    def funcao_executiva(self, entrada: Signal1D | None = None,
                         *outras: Signal1D, viewer: Viewer | None = None) -> Signal1D | None:
        x = samples(entrada)
        if viewer is None:
            raise LocalizedError('Visualizador indisponível.')
        viewer(entrada)
        return None
