"""Peak and threshold-crossing detection with a uniform binary output."""
from typing import ClassVar
from module_api import ModuleBase, Params
from temporal_stats import detect

class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Detecção de eventos'
    category: ClassVar[str] = 'Análise temporal'
    keywords = ('peak', 'picos', 'pulso', 'threshold', 'limiar', 'crossing')
    defaults: ClassVar[Params] = {'modo_eventos': 0, 'polaridade_eventos': 1,
                                  'limiar_relativo': 0.2, 'prominencia_relativa': 0.1,
                                  'refratario_ms': 1., 'limiar_absoluto': 0.}

    def funcao_executiva(self, entrada=None, *outras, viewer=None):
        p = self.defaults | self.params
        return detect(entrada, p['modo_eventos'], p['polaridade_eventos'], p['limiar_relativo'],
                      p['prominencia_relativa'], p['refratario_ms'], p['limiar_absoluto'])
