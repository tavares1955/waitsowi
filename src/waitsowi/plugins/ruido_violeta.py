"""Ruído violeta: PSD proporcional a f**(2)."""
from typing import ClassVar
from module_api import Params
from plugins._noise import NoiseSource, COLORED


class Plugin(NoiseSource):
    kind: ClassVar[str] = 'Ruído violeta'
    keywords: ClassVar[tuple[str, ...]] = ('noise', 'violet', 'PSD', 'purple noise')
    defaults: ClassVar[Params] = COLORED.copy()
    beta: ClassVar[float] = -2.0
