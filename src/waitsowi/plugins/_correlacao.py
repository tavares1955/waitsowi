"""Correlação linear de sinais reais, com convenção scipy.signal.correlate(x,y)."""
from dataclasses import replace
import numpy as np
from scipy.signal import correlate, correlation_lags
from signal1d import Signal1D
from module_api import Params, samples
from i18n import LocalizedError

METODOS = ('bruta', 'normalizada_global', 'normalizada_local', 'pearson_local')
DEFAULTS: Params = {'metodo': 'normalizada_global', 'remover_media': 1,
                    'lag_maximo': 0.0, 'sobreposicao_minima': 3}

def correlacao(a: Signal1D, b: Signal1D, params: Params, auto: bool = False) -> Signal1D:
    x, y = samples(a, temporal=True), samples(b, temporal=True)
    if not np.isclose(a.intervalo, b.intervalo, rtol=1e-9, atol=0) or a.unidade_eixo != 's' or b.unidade_eixo != 's':
        raise LocalizedError('Intervalos de amostragem incompatíveis.')
    if not np.all(np.isfinite(x)) or not np.all(np.isfinite(y)):
        raise LocalizedError('O sinal contém valores não finitos.')
    p = DEFAULTS | params
    metodo = p['metodo']; limite = float(p['lag_maximo']); minimo = int(p['sobreposicao_minima'])
    if metodo not in METODOS or not np.isfinite(limite) or limite < 0 or minimo < 1 or p['remover_media'] not in (0,1):
        raise LocalizedError('Parâmetro de correlação inválido.')
    if p['remover_media']:
        x, y = x - x.mean(), y - y.mean()
    # Normalização prévia evita overflow das energias.
    if metodo != 'bruta':
        sx, sy = np.max(np.abs(x)), np.max(np.abs(y))
        if not sx or not sy:
            raise LocalizedError('Correlação normalizada indefinida para sinal sem energia.')
        x, y = x/sx, y/sy
    r = correlate(x,y,mode='full',method='auto')
    k = correlation_lags(x.size,y.size,mode='full')
    lo = np.maximum(0,k); hi = np.minimum(x.size,y.size+k)
    n = hi-lo
    if metodo == 'normalizada_global':
        r /= np.linalg.norm(x)*np.linalg.norm(y)
    elif metodo in ('normalizada_local','pearson_local'):
        def soma(v: np.ndarray, i: np.ndarray, j: np.ndarray) -> np.ndarray:
            c = np.r_[0.,np.cumsum(v,dtype=np.float64)]
            return c[j]-c[i]
        ex = soma(x*x,lo,hi); ey = soma(y*y,lo-k,hi-k)
        if metodo == 'pearson_local':
            mx = soma(x,lo,hi); my = soma(y,lo-k,hi-k)
            r -= mx*my/n
            ex -= mx*mx/n; ey -= my*my/n
        den = np.sqrt(np.maximum(ex,0)*np.maximum(ey,0))
        valid = (den > np.finfo(float).eps * max(x.size,y.size)) & (n >= max(minimo,2 if metodo=='pearson_local' else 1))
        r = np.divide(r,den,out=np.full_like(r,np.nan),where=valid)
    if metodo != 'bruta':
        r = np.clip(r,-1,1)
    # Lag relativo às coordenadas originais, inclusive sinais recortados.
    origem = 0.0 if auto else a.inicio_eixo-b.inicio_eixo
    lags = k*a.intervalo+origem
    mask = np.ones(k.size,dtype=bool)
    if limite:
        mask &= np.abs(lags) <= limite + a.intervalo*1e-9
    if auto and p.get('lags_positivos',0):
        mask &= k>=0
    if not np.any(mask):
        raise LocalizedError('Nenhuma amostra no intervalo selecionado.')
    if not np.any(np.isfinite(r[mask])):
        raise LocalizedError('Correlação indefinida no intervalo selecionado.')
    return replace(a,valores=r[mask],dominio='deslocamento',inicio_eixo=float(lags[mask][0]),
                   unidade_eixo='s',inclinacao=1.,offset=0.,
                   unidade=f'{a.unidade} × {b.unidade}' if metodo=='bruta' else '1')
