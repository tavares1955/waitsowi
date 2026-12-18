"""Ruído branco: PSD proporcional a f**(0)."""
from typing import ClassVar
from module_api import Params
from plugins._noise import NoiseSource, COLORED


class Plugin(NoiseSource):
    kind: ClassVar[str] = 'Ruído branco'
    keywords: ClassVar[tuple[str, ...]] = ('noise', 'white', 'PSD')
    defaults: ClassVar[Params] = COLORED.copy()
    beta: ClassVar[float] = 0.0
