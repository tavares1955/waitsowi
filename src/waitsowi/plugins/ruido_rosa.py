"""Ruído rosa: PSD proporcional a f**(-1)."""
from typing import ClassVar
from module_api import Params
from plugins._noise import NoiseSource, COLORED


class Plugin(NoiseSource):
    kind: ClassVar[str] = 'Ruído rosa'
    keywords: ClassVar[tuple[str, ...]] = ('noise', 'pink', 'PSD')
    defaults: ClassVar[Params] = COLORED.copy()
    beta: ClassVar[float] = 1.0
