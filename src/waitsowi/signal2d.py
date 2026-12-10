"""Coeficientes CWT complexos e canal complementar para inversão."""
from dataclasses import dataclass
import numpy as np
from numpy.typing import NDArray
from signal1d import Signal1D
from i18n import LocalizedError

@dataclass(slots=True, eq=False)
class Signal2D:
    valores: NDArray[np.complex128]
    frequencias: NDArray[np.float64]
    escalas: NDArray[np.float64]
    residual: NDArray[np.complex128]
    origem: Signal1D  # somente metadados; vetor vazio
    b: float = 1.5
    c: float = 1.0
    versao: int = 1
    metodo: str = 'morlet_fft_periodico_v1'

    def __post_init__(self) -> None:
        self.valores = np.asarray(self.valores, dtype=np.complex128)
        self.frequencias = np.asarray(self.frequencias, dtype=np.float64)
        self.escalas = np.asarray(self.escalas, dtype=np.float64)
        self.residual = np.asarray(self.residual, dtype=np.complex128)
        if (self.valores.ndim != 2 or self.valores.shape[0] < 2 or self.valores.shape[1] < 2
            or self.frequencias.shape != (self.valores.shape[0],) or self.escalas.shape != self.frequencias.shape
            or self.residual.shape != (self.valores.shape[1]//2+1,)
            or not isinstance(self.origem, Signal1D) or self.origem.numero_amostras != 0
            or self.origem.dominio != 'tempo' or not np.isfinite(self.origem.inclinacao)
            or self.origem.inclinacao == 0 or not np.isfinite(self.origem.offset)
            or not np.isfinite([self.b,self.c]).all() or min(self.b,self.c) <= 0
            or not np.isfinite(self.frequencias).all() or not np.isfinite(self.escalas).all()
            or not np.all(np.diff(self.frequencias)>0) or not np.all(np.diff(self.escalas)<0)
            or not np.all(self.escalas>0) or not np.all(self.frequencias>0)
            or self.frequencias[-1] > self.origem.frequencia_nyquist
            or not np.allclose(self.escalas*self.frequencias,self.c/self.origem.intervalo)
            or not np.isfinite(self.residual).all() or self.metodo != 'morlet_fft_periodico_v1' or self.versao != 1):
            raise LocalizedError('Signal2D inválido.')

    @property
    def numero_amostras(self) -> int:
        return self.valores.shape[1]

    @property
    def intervalo(self) -> float:
        return self.origem.intervalo

    @property
    def tempos(self) -> NDArray[np.float64]:
        return np.arange(self.numero_amostras)*self.intervalo

    @property
    def unidade(self) -> str:
        return self.origem.unidade

    @property
    def identificacao(self) -> str:
        return self.origem.identificacao
