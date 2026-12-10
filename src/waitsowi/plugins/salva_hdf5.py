from typing import ClassVar
from signal1d import Signal1D
from module_api import ModuleBase, Viewer, Signal
from i18n import LocalizedError
from plugins._hdf5 import save_signal


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Salva HDF5'
    category: ClassVar[str] = 'Entrada e saída'
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = False
    defaults: ClassVar[dict[str, int | float | str]] = {'arquivo': ''}

    def funcao_executiva(self, entrada: Signal | None = None,
                         *outras: Signal, viewer: Viewer | None = None) -> None:
        if entrada is None:
            raise LocalizedError('Sinal de entrada ausente ou inválido.')
        path = str(self.params['arquivo'])
        if not path.strip():
            raise LocalizedError('Configure o nome do arquivo HDF5.')
        save_signal(path, entrada)
