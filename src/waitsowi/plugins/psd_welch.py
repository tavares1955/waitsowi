"""Densidade espectral de potência pelo método de Welch."""
from typing import ClassVar
from module_api import Params
from plugins._psd import PSDBase, COMMON

class Plugin(PSDBase):
    kind: ClassVar[str] = 'PSD Welch'
    category: ClassVar[str] = 'Análise espectral'
    is_welch: ClassVar[bool] = True
    defaults: ClassVar[Params] = COMMON | {'duracao_segmento': 0.5,
        'sobreposicao_psd': 50.0, 'media_psd': 'mean'}
