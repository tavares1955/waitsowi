"""Direct temporal-waveform sonification."""
from typing import ClassVar

from module_api import ModuleBase, Dialog, Params, Signal, Viewer
from plugins._audio import DEFAULTS, PLAYBACK, to_pcm, validate


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Sonificar'
    category: ClassVar[str] = 'Entrada e saída'
    keywords: ClassVar[tuple[str, ...]] = ('áudio', 'audio', 'som', 'sound', 'playback')
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = False
    defaults: ClassVar[Params] = DEFAULTS.copy()

    def config(self, dialog: Dialog) -> bool:
        values = dialog(self.kind, self.params.copy())
        if values is None:
            return False
        validate(values)
        self.params.update(values)
        return True

    def funcao_executiva(self, entrada: Signal | None = None,
                         *outras: Signal, viewer: Viewer | None = None) -> None:
        PLAYBACK.play(to_pcm(entrada, self.params))
