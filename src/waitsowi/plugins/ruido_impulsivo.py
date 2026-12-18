"""Ruído impulsivo sintético."""
from typing import ClassVar
from module_api import Params
from plugins._noise import NoiseSource, IMPULSE


class Plugin(NoiseSource):
    kind: ClassVar[str] = 'Ruído impulsivo'
    keywords: ClassVar[tuple[str, ...]] = ('impulse noise', 'spike', 'impulsos', 'outliers')
    defaults: ClassVar[Params] = IMPULSE.copy()
    mode: ClassVar[str] = 'impulse'
