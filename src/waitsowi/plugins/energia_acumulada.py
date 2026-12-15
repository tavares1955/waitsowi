"""Integral acumulada do quadrado do sinal temporal calibrado."""

from dataclasses import replace
from typing import ClassVar

import numpy as np
from i18n import LocalizedError, tr
from module_api import ModuleBase, Params, Signal, Viewer, samples
from signal1d import Signal1D


class Plugin(ModuleBase):
    kind: ClassVar[str] = "Energia Acumulada"
    category: ClassVar[str] = "Análise temporal"
    keywords: ClassVar[tuple[str, ...]] = ("integral", "energy", "energia", "cumulative")
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = True
    defaults: ClassVar[Params] = {}

    def funcao_executiva(
        self,
        entrada: Signal | None = None,
        *outras: Signal,
        viewer: Viewer | None = None,
    ) -> Signal1D:
        # Integração trapezoidal nos instantes originais: E(0) = 0.
        if not isinstance(entrada, Signal1D):
            raise LocalizedError("Sinal de entrada ausente ou vazio.")
        dt = float(entrada.intervalo)
        if not np.isfinite(dt) or dt <= 0:
            raise LocalizedError("O intervalo deve ser positivo e finito.")
        try:
            with np.errstate(over="raise", invalid="raise"):
                x = samples(entrada, temporal=True)
                if not np.isfinite(x).all():
                    raise LocalizedError("O sinal calibrado contém valores não finitos.")
                q = np.square(x)
                energia = np.zeros(x.size, dtype=np.float64)
                np.cumsum((0.5 * q[:-1] + 0.5 * q[1:]) * dt,
                          out=energia[1:])
        except FloatingPointError as exc:
            raise LocalizedError("A energia acumulada excede a faixa numérica.") from exc
        if not np.isfinite(energia).all():
            raise LocalizedError("A energia acumulada excede a faixa numérica.")
        nome = tr(self.kind)
        return replace(
            entrada,
            valores=energia,
            inclinacao=1.0,
            offset=0.0,
            unidade=f"({entrada.unidade})²·s" if entrada.unidade else "s",
            identificacao=f"{entrada.identificacao} - {nome}" if entrada.identificacao else nome,
        )
