"""Gerador de pulsos periódicos para o Waitsowi."""

from __future__ import annotations

from typing import ClassVar, Callable
from math import isfinite

import numpy as np

from module_api import ModuleBase
from signal1d import Signal1D
from i18n import LocalizedError


class Plugin(ModuleBase):

    kind: ClassVar[str] = "Gerador de pulsos"
    category: ClassVar[str] = 'Geradores'
    inputs: ClassVar[int] = 0
    has_output: ClassVar[bool] = True

    defaults: ClassVar[dict[str, int | float | str]] = {
        "frequência (Hz)": 10.0,
        "relação marca/espaço": 0.1,
        "duração (s)": 1.0,
        "amplitude": 1.0,
        "amostragem (Hz)": 10000.0,
    }

    def funcao_executiva(
        self,
        entrada: Signal1D | None = None,
        *outras: Signal1D,
        viewer: Callable[[Signal1D], None] | None = None,
    ) -> Signal1D:

        frequencia = float(
            self.params["frequência (Hz)"]
        )

        relacao = float(
            self.params["relação marca/espaço"]
        )

        duracao = float(
            self.params["duração (s)"]
        )

        amplitude = float(
            self.params["amplitude"]
        )

        fs = float(
            self.params["amostragem (Hz)"]
        )

        # Verifica se todos os parâmetros são finitos.

        if not all(
            isfinite(v)
            for v in (
                frequencia,
                relacao,
                duracao,
                amplitude,
                fs,
            )
        ):
            raise LocalizedError(
                "Os parâmetros devem ser finitos."
            )

        # Validação dos parâmetros.

        if frequencia <= 0:
            raise LocalizedError(
                "Frequência fora da faixa válida."
            )

        if not 0.01 <= relacao <= 1.0:
            raise LocalizedError(
                "A relação marca/espaço deve estar entre 0.01 e 1.0."
            )

        if fs <= 0 or duracao <= 0:
            raise LocalizedError(
                "Amostragem ou duração inválida."
            )

        if amplitude <= 0:
            raise LocalizedError(
                "A amplitude deve ser positiva."
            )

        # Calcula o ciclo de trabalho.

        duty_cycle = relacao / (1.0 + relacao)

        # Calcula o período e a largura do pulso.

        periodo = 1.0 / frequencia

        largura_pulso = periodo * duty_cycle

        intervalo = 1.0 / fs

        # Verifica se existem pelo menos cinco
        # amostras durante cada pulso.

        if largura_pulso * fs < 5.0:
            raise LocalizedError(
                "Frequência de amostragem insuficiente "
                "para representar os pulsos."
            )

        # Limita o número de amostras.

        total = duracao * fs

        if not isfinite(total) or not 1 <= total <= 10_000_000:
            raise LocalizedError(
                "Número de amostras fora da faixa permitida."
            )

        numero_amostras = int(total)

        # Gera a fase normalizada de cada amostra.
        # A fase varia entre 0 e 1.

        fase = np.arange(
            numero_amostras,
            dtype=np.float64,
        )

        fase *= frequencia / fs

        np.remainder(fase, 1.0, out=fase)

        # Gera os pulsos retangulares.

        valores = (
            fase < duty_cycle
        ).astype(np.float64)

        valores *= amplitude

        # Cria o objeto Signal1D de saída.

        return Signal1D(
            valores=valores,
            dominio="tempo",
            intervalo=intervalo,
            inclinacao=1.0,
            offset=0.0,
            ganho_amplificador=1.0,
            unidade="V",
            identificacao=self.kind,
        )