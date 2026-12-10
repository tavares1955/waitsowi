"""Seleciona um intervalo temporal de um Signal1D."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from math import ceil, floor, inf, isfinite, nextafter
from typing import ClassVar

from i18n import LocalizedError
from module_api import ModuleBase
from signal1d import Signal1D


class Plugin(ModuleBase):

    kind: ClassVar[str] = "Seleciona intervalo"
    category: ClassVar[str] = 'Pré-processamento'
    inputs: ClassVar[int] = 1
    has_output: ClassVar[bool] = True

    defaults: ClassVar[dict[str, int | float | str]] = {
        "tempo_minimo": 0.0,
        "tempo_maximo": 1.0,
    }

    def funcao_executiva(
        self,
        entrada: Signal1D | None = None,
        *outras: Signal1D,
        viewer: Callable[[Signal1D], None] | None = None,
    ) -> Signal1D:

        if not isinstance(entrada, Signal1D):
            raise LocalizedError(
                "Sinal de entrada ausente."
            )

        if entrada.dominio == "frequencia":
            raise LocalizedError(
                "O sinal deve estar no domínio do tempo."
            )

        t_min = float(self.params["tempo_minimo"])
        t_max = float(self.params["tempo_maximo"])

        dt = float(entrada.intervalo)

        if not all(isfinite(v) for v in (t_min, t_max, dt)):
            raise LocalizedError(
                "Os tempos devem ser finitos."
            )

        if dt <= 0 or t_min < 0 or t_max < t_min:
            raise LocalizedError(
                "Intervalo de tempo inválido."
            )

        n = len(entrada.valores)

        if n == 0:
            raise LocalizedError(
                "Sinal de entrada vazio."
            )

        # Limita o intervalo ao registro disponível.
        ultimo = (n - 1) * dt

        if t_min > nextafter(ultimo, inf):
            raise LocalizedError(
                "Nenhuma amostra no intervalo selecionado."
            )

        t_max = min(t_max, ultimo)

        # Calcula os índices corrigindo pequenos erros
        # de arredondamento em ponto flutuante.

        inicio = max(
            0,
            ceil(nextafter(t_min / dt, -inf))
        )

        fim = min(
            n - 1,
            floor(nextafter(t_max / dt, inf))
        )

        if inicio > fim:
            raise LocalizedError(
                "Nenhuma amostra no intervalo selecionado."
            )

        # Cria um novo Signal1D preservando os metadados.

        return replace(
            entrada,
            valores=entrada.valores[inicio:fim + 1].copy()
        )