"""Global descriptive statistics of a calibrated temporal signal."""
from typing import ClassVar
from module_api import ModuleBase, Params
from temporal_stats import statistics
from i18n import LocalizedError

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Estatísticas temporais'
    category: ClassVar[str] = 'Análise temporal'
    keywords = ('statistics', 'média', 'RMS', 'variância', 'descriptive')
    has_output = False
    defaults: ClassVar[Params] = {}

    def funcao_executiva(self, entrada=None, *outras, viewer=None):
        report = statistics(entrada)
        if viewer is None:
            raise LocalizedError('Visualizador indisponível.')
        viewer(report)
