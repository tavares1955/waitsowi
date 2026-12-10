"""Plugin Waitsowi: potência média em janela móvel centralizada."""

import math
from dataclasses import replace
from typing import Any, ClassVar

import numpy as np
from i18n import LocalizedError
from module_api import ModuleBase
from scipy.ndimage import uniform_filter1d
from signal1d import Signal1D


class Plugin(ModuleBase):
    """Calcula o valor quadrático médio do sinal calibrado."""

    kind: ClassVar[str] = "Potência móvel"
    category: ClassVar[str] = 'Análise temporal'
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = True
    defaults: ClassVar[dict[str, int | float | str]] = {
        "janela_segundos": 0.01,
    }

    def funcao_executiva(
        self,
        entrada: Signal1D | None = None,
        *outras: Signal1D | None,
        viewer: Any = None,
    ) -> Signal1D | None:
        if not isinstance(entrada, Signal1D):
            return None

        janela = float(self.params["janela_segundos"])
        dt = float(entrada.intervalo)

        if not math.isfinite(janela) or janela <= 0:
            raise LocalizedError("A janela deve ser positiva e finita.")
        if not math.isfinite(dt) or dt <= 0:
            raise LocalizedError("O intervalo deve ser positivo e finito.")

        valores = np.asarray(entrada.valores, dtype=np.float64)
        if valores.ndim != 1 or valores.size == 0:
            raise LocalizedError("O sinal deve ser unidimensional e não vazio.")

        m = max(1, round(janela / dt))
        if m % 2 == 0:
            m += 1
        if m > valores.size:
            raise LocalizedError("A janela efetiva excede o tamanho do sinal.")

        # Aplica a calibração antes da operação não linear.
        with np.errstate(over="raise", invalid="raise"):
            quadrado = np.square(
                valores * entrada.inclinacao + entrada.offset
            )
        if not np.isfinite(quadrado).all():
            raise LocalizedError("O sinal calibrado contém valores não finitos.")

        potencia = uniform_filter1d(
            quadrado, size=m, mode="reflect"
        )
        # Elimina pequenos resíduos negativos de arredondamento.
        np.maximum(potencia, 0.0, out=potencia)

        return replace(
            entrada,
            valores=potencia,
            inclinacao=1.0,
            offset=0.0,
            unidade=f"({entrada.unidade})²" if entrada.unidade else "",
            identificacao=f"{entrada.identificacao} - Potência móvel",
        )
