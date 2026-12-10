from typing import ClassVar
from signal1d import Signal1D
from module_api import ModuleBase, Viewer, Signal
from i18n import LocalizedError
from plugins._hdf5 import load_signal


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Lê HDF5'
    category: ClassVar[str] = 'Entrada e saída'
    inputs: ClassVar[int] = 0
    has_output: ClassVar[bool] = True
    defaults: ClassVar[dict[str, int | float | str]] = {'arquivo': ''}

    def funcao_executiva(self, entrada: Signal | None = None,
                         *outras: Signal, viewer: Viewer | None = None) -> Signal:
        path = str(self.params['arquivo'])
        if not path.strip():
            raise LocalizedError('Configure o nome do arquivo HDF5.')
        return load_signal(path)
