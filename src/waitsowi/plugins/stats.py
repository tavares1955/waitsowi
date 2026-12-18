"""Estatísticas dos intervalos entre pulsos de um Signal1D."""
from typing import ClassVar
from module_api import ModuleBase, Params, Signal, Viewer
from pulse_stats import analyze, PulseStats
from i18n import LocalizedError

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Estatísticas de pulsos'
    category: ClassVar[str] = 'Estatística'
    hidden_from_catalog = True  # Legacy JSON identifier and execution remain available.
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = False
    defaults: ClassVar[Params] = {'polaridade_pulsos': 0, 'limiar_relativo': 0.2,
                                  'prominencia_relativa': 0.1, 'refratario_ms': 1.0}

    def calculate(self, entrada: Signal | None) -> PulseStats:
        p = self.defaults | self.params
        return analyze(entrada, int(p['polaridade_pulsos']), float(p['limiar_relativo']),
                       float(p['prominencia_relativa']), float(p['refratario_ms']))

    def funcao_executiva(self, entrada: Signal | None = None, *outras: Signal,
                         viewer: Viewer | None = None) -> None:
        report = self.calculate(entrada)
        if viewer is None:
            raise LocalizedError('Visualizador indisponível.')
        viewer(report)
