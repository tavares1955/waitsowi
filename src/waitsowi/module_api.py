"""Contrato público dos plugins, independente da interface gráfica."""
from typing import Callable, TypeAlias, ClassVar
from abc import ABC, abstractmethod
import numpy as np
from signal1d import Signal1D
from signal2d import Signal2D
Signal: TypeAlias = Signal1D | Signal2D
from i18n import LocalizedError

Value: TypeAlias = int | float | str
Params: TypeAlias = dict[str, Value]
Dialog: TypeAlias = Callable[[str, Params], Params | None]
from pulse_stats import PulseStats
from temporal_stats import TemporalReport
DisplayData: TypeAlias = Signal | PulseStats | TemporalReport
Viewer: TypeAlias = Callable[[DisplayData], None]
# Runtime UI receives editable and read-only text snapshots, not signal arrays.
MetadataEditor: TypeAlias = Callable[[dict[str, str], dict[str, str]], dict[str, str] | None]

class ModuleBase(ABC):
    kind: str
    category: ClassVar[str] = "Não classificados"
    keywords: ClassVar[tuple[str, ...]] = ()
    inputs: int = 1
    has_output: bool = True
    defaults: ClassVar[Params] = {}

    def __init__(self, params: Params):
        self.params = params

    def config(self, dialog: Dialog) -> bool:
        values = dialog(self.kind, self.params.copy())
        if values is None:
            return False
        self.params.update(values)
        return True

    def execute_with_context(self, entrada: Signal | None = None,
                             *outras: Signal, viewer: Viewer | None = None,
                             metadata_editor: MetadataEditor | None = None) -> Signal | None:
        """Optional runtime UI context; legacy plugins keep their signatures."""
        return self.funcao_executiva(entrada, *outras, viewer=viewer)

    @abstractmethod
    def funcao_executiva(self, entrada: Signal | None = None,
                         *outras: Signal, viewer: Viewer | None = None) -> Signal | None:
        pass

class Stub(ModuleBase):
    kind = 'Nenhum processamento'

    def config(self, dialog: Dialog) -> bool:
        dialog(self.kind, {})
        return False

    def funcao_executiva(self, entrada=None, *outras, viewer=None):
        if entrada is None:
            raise LocalizedError('Módulo ausente: não é possível gerar um sinal.')
        return entrada


def samples(entrada: Signal | None, temporal: bool = False):
    if not isinstance(entrada, Signal1D) or not entrada.numero_amostras:
        raise LocalizedError('Sinal de entrada ausente ou vazio.')
    if temporal and entrada.dominio != 'tempo':
        raise LocalizedError('Operação exige sinal temporal.')
    return entrada.valores_calibrados


def second_samples(entrada, outras):
    if len(outras) != 1:
        raise LocalizedError('São necessários dois sinais.')
    b = outras[0]
    if (not isinstance(b, Signal1D) or b.numero_amostras != entrada.numero_amostras or
        not np.isclose(b.intervalo, entrada.intervalo, rtol=1e-9, atol=0) or
        b.unidade != entrada.unidade or b.dominio != entrada.dominio):
        raise LocalizedError('Sinais incompatíveis.')
    return b.valores_calibrados
