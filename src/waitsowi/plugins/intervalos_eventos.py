"""Descriptive statistics and histogram of intervals between event markers."""
from typing import ClassVar
from module_api import ModuleBase, Params
from temporal_stats import interval_statistics
from i18n import LocalizedError

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Análise de intervalos entre eventos'
    category: ClassVar[str] = 'Análise temporal'
    keywords = ('interval', 'IPI', 'RR', 'pulso', 'histograma', 'histogram')
    has_output = False
    defaults: ClassVar[Params] = {}

    def funcao_executiva(self, entrada=None, *outras, viewer=None):
        report = interval_statistics(entrada)
        if viewer is None:
            raise LocalizedError('Visualizador indisponível.')
        viewer(report)
