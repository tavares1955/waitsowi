"""Periodograma unilateral do sinal calibrado."""
from typing import ClassVar
from module_api import Params
from plugins._psd import PSDBase, COMMON

class Plugin(PSDBase):
    kind: ClassVar[str] = 'Periodograma'
    category: ClassVar[str] = 'Análise espectral'
    defaults: ClassVar[Params] = COMMON.copy()
