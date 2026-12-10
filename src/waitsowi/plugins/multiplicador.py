from typing import ClassVar
from dataclasses import replace
from signal1d import Signal1D
from module_api import ModuleBase, Viewer, samples, second_samples


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Multiplicador'
    category: ClassVar[str] = 'Operações matemáticas'
    inputs: ClassVar[int] = 2
    has_output: ClassVar[bool] = True
    defaults: ClassVar[dict[str, int | float | str]] = {}

    def funcao_executiva(self, entrada: Signal1D | None = None,
                         *outras: Signal1D, viewer: Viewer | None = None) -> Signal1D | None:
        x = samples(entrada)
        dt = entrada.intervalo
        z = second_samples(entrada, outras)
        y = x * z
        return replace(entrada, valores=y, intervalo=dt, inclinacao=1., offset=0., unidade=entrada.unidade+'²')
