"""Count, rate and calibrated amplitudes at event markers."""
from typing import ClassVar
from module_api import ModuleBase, Params
from temporal_stats import event_statistics
from i18n import LocalizedError

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Estatísticas de eventos'
    category: ClassVar[str] = 'Análise temporal'
    keywords = ('event', 'peak', 'amplitude', 'count', 'taxa')
    inputs = 2
    has_output = False
    defaults: ClassVar[Params] = {}

    def funcao_executiva(self, entrada=None, *outras, viewer=None):
        if len(outras) != 1:
            raise LocalizedError('São necessários dois sinais.')
        report = event_statistics(entrada, outras[0])
        if viewer is None:
            raise LocalizedError('Visualizador indisponível.')
        viewer(report)
