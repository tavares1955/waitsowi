"""Deriva de linha de base sintético."""
from typing import ClassVar
from module_api import Params
from plugins._noise import NoiseSource, DRIFT


class Plugin(NoiseSource):
    kind: ClassVar[str] = 'Deriva de linha de base'
    keywords: ClassVar[tuple[str, ...]] = ('baseline wander', 'baseline drift', 'tendência', 'offset', 'ECG')
    defaults: ClassVar[Params] = DRIFT.copy()
    mode: ClassVar[str] = 'drift'
