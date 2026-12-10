"""Plugin Waitsowi para remoção da média das amostras de um sinal."""

from dataclasses import replace
from typing import Any, ClassVar

import numpy as np
from module_api import ModuleBase
from signal1d import Signal1D


class Plugin(ModuleBase):
    """Remove a componente contínua do vetor de amostras."""

    kind: ClassVar[str] = "Média zero"
    category: ClassVar[str] = 'Pré-processamento'
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = True
    defaults: ClassVar[dict[str, Any]] = {}

    def funcao_executiva(
        self,
        entrada: Signal1D | None = None,
        *outras: Signal1D | None,
        viewer: Any = None,
    ) -> Signal1D | None:

        if not isinstance(entrada, Signal1D):
            return None

        valores = np.asarray(
            entrada.valores,
            dtype=np.float64
        )

        if valores.size == 0:
            return replace(
                entrada,
                valores=valores.copy()
            )

        media = np.mean(valores, dtype=np.float64)

        valores_saida = valores - media

        return replace(
            entrada,
            valores=valores_saida
        )