from typing import ClassVar
import numpy as np
from signal1d import Signal1D
from i18n import LocalizedError
from module_api import ModuleBase, Viewer

try:
    from thunderlab.dataloader import load_data, metadata
    from audioio import get_number   # see audioio.audiometadata for more

    class Plugin(ModuleBase):
        kind: ClassVar[str] = 'Entrada Arquivo'
        category: ClassVar[str] = 'Entrada e saída'
        inputs: ClassVar[int] = 0
        has_output: ClassVar[bool] = True
        defaults: ClassVar[dict[str, int | float | str]] = {'arquivo': '', 'coluna': 0}

        def funcao_executiva(self, entrada: Signal1D | None = None,
                             *outras: Signal1D, viewer: Viewer | None = None) -> Signal1D | None:
            p = self.params
            data, rate, unit, amax = load_data(str(p['arquivo']))
            y = data[:, int(p['coluna'])]
            md = metadata(str(p['arquivo']))
            gain = get_number(md, '', ['gain', 'ganho'], default=1.0)
            return Signal1D(valores=y, intervalo=1 / rate, unidade=unit,
                            ganho_amplificador=gain)

except ImportError:
    raise LocalizedError('thunderlab not installed. Install via "pip install thunderlab".')
