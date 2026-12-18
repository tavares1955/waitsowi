"""One statistic per complete time window."""
from typing import ClassVar
from module_api import ModuleBase, Params
from temporal_stats import window_statistics

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Estatísticas por janelamento'
    category: ClassVar[str] = 'Análise temporal'
    keywords = ('window', 'sliding', 'janela', 'RMS', 'variância')
    defaults: ClassVar[Params] = {'duracao_janela': 0.1, 'passo_janela': 0.05, 'medida_temporal': 0}

    def funcao_executiva(self, entrada=None, *outras, viewer=None):
        p = self.defaults | self.params
        return window_statistics(entrada, p['duracao_janela'], p['passo_janela'], p['medida_temporal'])
