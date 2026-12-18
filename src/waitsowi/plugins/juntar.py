"""Concatena dois Signal1D, em ordem de portas, sobre um único eixo uniforme."""

from dataclasses import replace
from typing import ClassVar

import numpy as np

from i18n import LocalizedError
from module_api import ModuleBase, Params, Signal, Viewer
from signal1d import Signal1D


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Juntar'
    category: ClassVar[str] = 'Pré-processamento'
    keywords: ClassVar[tuple[str, ...]] = (
        'concatenação', 'concatenar', 'concatenate', 'append', 'join', 'emendar',
    )
    inputs: ClassVar[int] = 2
    has_output: ClassVar[bool] = True
    defaults: ClassVar[Params] = {}

    def funcao_executiva(self, entrada: Signal | None = None,
                         *outras: Signal, viewer: Viewer | None = None) -> Signal1D:
        if (not isinstance(entrada, Signal1D) or len(outras) != 1
                or not isinstance(outras[0], Signal1D)):
            raise LocalizedError('Juntar exige dois sinais Signal1D.')
        segundo = outras[0]
        if not entrada.numero_amostras or not segundo.numero_amostras:
            raise LocalizedError('Sinal de entrada ausente ou vazio.')
        if (not np.isfinite(entrada.intervalo) or entrada.intervalo <= 0
                or not np.isfinite(segundo.intervalo) or segundo.intervalo <= 0
                or not np.isclose(entrada.intervalo, segundo.intervalo, rtol=1e-9, atol=0)):
            raise LocalizedError('Juntar exige intervalos de amostragem iguais.')
        if (entrada.dominio != segundo.dominio
                or entrada.unidade_eixo != segundo.unidade_eixo
                or entrada.unidade != segundo.unidade):
            raise LocalizedError('Juntar exige domínios e unidades iguais.')
        if not np.isfinite(entrada.inicio_eixo):
            raise LocalizedError('Juntar exige origem de eixo finita no primeiro sinal.')

        # Cada segmento tem sua própria calibração. A saída armazena os
        # valores físicos uma única vez, evitando aplicar a calibração de A a B.
        valores = np.concatenate((entrada.valores_calibrados,
                                  segundo.valores_calibrados))
        # O eixo de B é reposicionado para A.inicio_eixo + len(A) * A.intervalo.
        # Os demais metadados de aquisição vêm do primeiro sinal.
        return replace(entrada, valores=valores, inclinacao=1.0, offset=0.0)
