"""Ruído marrom: PSD proporcional a f**(-2)."""
from typing import ClassVar
from module_api import Params
from plugins._noise import NoiseSource, COLORED


class Plugin(NoiseSource):
    kind: ClassVar[str] = 'Ruído marrom'
    keywords: ClassVar[tuple[str, ...]] = ('noise', 'brown', 'PSD', 'marron', 'brownian', 'red noise', 'ruído vermelho')
    defaults: ClassVar[Params] = COLORED.copy()
    beta: ClassVar[float] = 2.0
