from dataclasses import dataclass, field
from datetime import date

import numpy as np
from numpy.typing import NDArray

from i18n import LocalizedError


def _empty_values() -> NDArray[np.float64]:
    return np.empty(0, dtype=np.float64)


@dataclass(slots=True, eq=False)
class signal1D:
    #  indição de versão da classe
    versao: int = 1
    dominio: str = "tempo"

    # Dados adquiridos
    valores: NDArray[np.float64] = field(
        default_factory=_empty_values,
        repr=False
    )

    # Parâmetros de aquisição
    resolucao: int = 12
    intervalo: float = 0.001
    fc_pb: float = 5000.0  # Frequência de corte passa-baixas (Hz)
    fc_pa: float = 20.0    # Frequência de corte passa-altas (Hz)

    # para atender a autocorrelação e correlação
    inicio_eixo: float = 0.0
    unidade_eixo: str = ""
    # Parâmetros de calibração
    inclinacao: float = 1.0
    offset: float = 0.0
    unidade: str = "V"
    ganho_amplificador: float = 1000.0

    # Metadados
    data_aquisicao: date = field(default_factory=date.today)
    local_aquisicao: str = ""
    identificacao: str = ""
    pesquisador: str = ""

    # Campos de utilização livre
    campo1: str = ""
    campo2: str = ""
    campo3: str = ""

    def __post_init__(self) -> None:
        # Inferir a unidade apenas quando não foi informada explicitamente.
        if not self.unidade_eixo:
            self.unidade_eixo = {
                "tempo": "s",
                "frequencia": "Hz",
                "deslocamento": "s",
            }.get(self.dominio, "")

        self.valores = np.asarray(
            self.valores,
            dtype=np.float64
        )

        if self.valores.ndim != 1:
            raise LocalizedError("O sinal deve ser unidimensional.")

        if not np.isfinite(self.intervalo) or self.intervalo <= 0:
            raise LocalizedError("O intervalo deve ser positivo e finito.")

        if self.resolucao <= 0:
            raise LocalizedError("A resolução deve ser positiva.")

    @property
    def eixo(self) -> NDArray[np.float64]:
        return self.inicio_eixo + np.arange(
        self.numero_amostras,
        dtype=np.float64
        ) * self.intervalo


    @property
    def numero_amostras(self) -> int:
        """Número de amostras do sinal."""
        return self.valores.size

    @property
    def frequencia_amostragem(self) -> float:
        """Frequência de amostragem em Hz."""
        return 1.0 / self.intervalo

    @property
    def frequencia_nyquist(self) -> float:
        """Frequência de Nyquist em Hz."""
        return self.frequencia_amostragem / 2

    @property
    def duracao(self) -> float:
        """Duração nominal do registro em segundos."""
        return self.numero_amostras * self.intervalo

    @property
    def tempo(self) -> NDArray[np.float64]:
        return self.eixo


    @property
    def valores_calibrados(self) -> NDArray[np.float64]:
        """Valores convertidos para a grandeza física."""
        return self.inclinacao * self.valores + self.offset

    @property
    def data_formatada(self) -> str:
        """Data de aquisição no formato dd/mm/aa."""
        return self.data_aquisicao.strftime("%d/%m/%y")

# Nome público da API; o nome original permanece compatível.
Signal1D = signal1D
