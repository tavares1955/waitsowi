"""Interactive Signal1D metadata editor (one input, one output)."""
from typing import ClassVar
from module_api import ModuleBase, Signal, Viewer, MetadataEditor, Params
from signal1d import Signal1D
from i18n import LocalizedError
from plugins._signal1d_editor import snapshots, apply_metadata


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Editor Signal1D'
    category: ClassVar[str] = 'Pré-processamento'
    keywords: ClassVar[tuple[str, ...]] = (
        'metadados', 'metadata', 'calibração', 'calibration', 'acquisition', 'aquisição')
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = True
    defaults: ClassVar[Params] = {}

    def execute_with_context(self, entrada=None, *outras, viewer=None, metadata_editor=None):
        return self.funcao_executiva(entrada, *outras, viewer=viewer,
                                     metadata_editor=metadata_editor)

    def funcao_executiva(self, entrada: Signal | None = None,
                         *outras: Signal, viewer: Viewer | None = None,
                         metadata_editor: MetadataEditor | None = None) -> Signal1D:
        if not isinstance(entrada, Signal1D):
            raise LocalizedError('Editor Signal1D exige uma entrada Signal1D.')
        if metadata_editor is None:
            raise LocalizedError('Diálogo de metadados indisponível.')
        editable, readonly = snapshots(entrada)
        edited = metadata_editor(editable, readonly)
        if edited is None:
            return entrada
        return apply_metadata(entrada, edited)
