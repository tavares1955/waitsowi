"""Janelas temporais para análise espectral; parâmetros persistíveis em JSON."""
from dataclasses import replace
from typing import ClassVar
import numpy as np
from numpy.typing import NDArray
from scipy.signal.windows import get_window
from module_api import ModuleBase, Params, Signal, Viewer, samples
from signal1d import Signal1D
from i18n import LocalizedError

# Identificadores estáveis, independentes do idioma da interface.
JANELAS: dict[str, str] = {
    'boxcar': 'Retangular', 'hann': 'Hann', 'hamming': 'Hamming',
    'blackman': 'Blackman', 'blackmanharris': 'Blackman-Harris',
    'flattop': 'Flat Top', 'bartlett': 'Bartlett', 'kaiser': 'Kaiser',
    'tukey': 'Tukey', 'gaussian': 'Gaussiana', 'nuttall': 'Nuttall',
    'chebwin': 'Chebyshev', 'dpss': 'DPSS',
}
ESPECIFICOS: dict[str, str] = {
    'kaiser': 'beta', 'tukey': 'alpha', 'gaussian': 'sigma_relativo',
    'chebwin': 'atenuacao_db', 'dpss': 'nw',
}
NORMALIZACOES: dict[str, str] = {
    'nenhuma': 'Nenhuma', 'amplitude': 'Correção de amplitude',
    'potencia': 'Correção de potência', 'energia': 'Energia preservada',
}
PERIODICIDADE: dict[int, str] = {1: 'Periódica (FFT)', 0: 'Simétrica'}


def valida_parametros(p: Params, n: int | None = None) -> None:
    tipo = p['tipo_janela']
    if tipo not in JANELAS or p['normalizacao'] not in NORMALIZACOES or p['periodica'] not in PERIODICIDADE:
        raise LocalizedError('Configuração de janelamento inválida.')
    if tipo in ESPECIFICOS:
        v = float(p[ESPECIFICOS[str(tipo)]])
        if not np.isfinite(v):
            raise LocalizedError('Os parâmetros devem ser finitos.')
        if tipo == 'kaiser' and not 0 <= v <= 100:
            raise LocalizedError('Beta deve estar entre 0 e 100.')
        if tipo == 'tukey' and not 0 <= v <= 1:
            raise LocalizedError('Alpha deve estar entre 0 e 1.')
        if tipo == 'gaussian' and not 0 < v <= 1:
            raise LocalizedError('Sigma relativo deve ser maior que 0 e menor ou igual a 1.')
        if tipo == 'chebwin' and not 45 <= v <= 300:
            raise LocalizedError('A atenuação deve estar entre 45 e 300 dB.')
        if tipo == 'dpss' and (v <= 0 or (n is not None and n > 1 and v >= n / 2)):
            raise LocalizedError('NW deve ser positivo e menor que metade do número de amostras.')


def gera_janela(n: int, p: Params) -> NDArray[np.float64]:
    valida_parametros(p, n)
    tipo = str(p['tipo_janela'])
    if n == 1:
        return np.ones(1, dtype=np.float64)
    spec: str | tuple[str, float] = tipo
    if tipo in ESPECIFICOS:
        v = float(p[ESPECIFICOS[tipo]])
        spec = (tipo, v * n if tipo == 'gaussian' else v)
    w = np.asarray(get_window(spec, n, fftbins=bool(p['periodica'])), dtype=np.float64)
    if not np.all(np.isfinite(w)):
        raise LocalizedError('A janela contém valores não finitos.')
    return w


class Plugin(ModuleBase):
    kind: ClassVar[str] = 'Janelamento'
    category: ClassVar[str] = 'Pré-processamento'
    defaults: ClassVar[Params] = {
        'tipo_janela': 'hann', 'normalizacao': 'nenhuma', 'periodica': 1,
        'beta': 6.0, 'alpha': 0.25, 'sigma_relativo': 0.15,
        'atenuacao_db': 80.0, 'nw': 2.5,
    }

    def funcao_executiva(self, entrada: Signal | None = None,
                         *outras: Signal, viewer: Viewer | None = None) -> Signal1D:
        if not isinstance(entrada, Signal1D):
            raise LocalizedError('Operação exige Signal1D temporal não vazio.')
        x = samples(entrada, temporal=True)
        if not np.all(np.isfinite(x)):
            raise LocalizedError('O sinal contém valores não finitos.')
        p = self.defaults | self.params
        w = gera_janela(x.size, p)
        y = x * w
        modo = p['normalizacao']
        if modo == 'amplitude':
            divisor = float(np.mean(w))
            numerador = 1.0
        elif modo == 'potencia':
            divisor = float(np.sqrt(np.mean(w**2)))
            numerador = 1.0
        elif modo == 'energia':
            # Escala comum para evitar overflow no cálculo das normas.
            escala = float(np.max(np.abs(x)))
            numerador = float(np.linalg.norm(x / escala)) if escala else 0.0
            divisor = float(np.linalg.norm(y / escala)) if escala else 0.0
        else:
            numerador = divisor = 1.0
        if numerador != 0:
            if abs(divisor) <= np.finfo(float).eps:
                raise LocalizedError('Não é possível normalizar esta janela para o sinal.')
            y *= numerador / divisor
        if not np.all(np.isfinite(y)):
            raise LocalizedError('O sinal contém valores não finitos.')
        return replace(entrada, valores=y, inclinacao=1.0, offset=0.0)
