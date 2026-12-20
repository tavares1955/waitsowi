"""CWT Morlet analítica, discretização FFT periódica e inversão por frame dual.
O canal complementar conserva DC e frequências mal cobertas pela CWT.
"""
from dataclasses import replace
import numpy as np
from signal1d import Signal1D
from signal2d import Signal2D
from i18n import LocalizedError
from plugins._memory import allocation_guard, check_workspace, matrix_bytes


def pesos(a: np.ndarray) -> np.ndarray:
    # quadratura trapezoidal em escala, em ordem decrescente
    d = -np.diff(a)
    return np.r_[d[0]/2, (d[:-1]+d[1:])/2, d[-1]/2]/a**2


def resposta(a: float, f: np.ndarray, b: float, c: float) -> np.ndarray:
    u = a*f
    h = np.sqrt(a)*(np.exp(-np.pi**2*b*(u-c)**2) - np.exp(-np.pi**2*b*c*c)*np.exp(-np.pi**2*b*u*u))
    h[0] = 0.0
    return h


@allocation_guard
def cwt(s: Signal1D, fmin: float, fmax: float, n: int, b: float, c: float) -> Signal2D:
    if not isinstance(s, Signal1D) or s.dominio != 'tempo' or s.numero_amostras < 2:
        raise LocalizedError('Operação exige Signal1D temporal não vazio.')
    if (not np.isfinite([fmin,fmax,b,c,s.inclinacao,s.offset]).all() or not 0<fmin<fmax<=s.frequencia_nyquist
        or not 2<=n<=2048 or min(b,c)<=0 or s.inclinacao==0):
        raise LocalizedError('Parâmetros CWT inválidos.')
    N=s.numero_amostras
    check_workspace(N, n, matrix_bytes(N,n) + 192*N + 128*n)
    x=s.valores_calibrados
    if not np.isfinite(x).all():
        raise LocalizedError('O sinal calibrado contém valores não finitos.')
    freqs=np.geomspace(fmin,fmax,n); a=c/(freqs*s.intervalo)
    f=np.fft.rfftfreq(N); X=np.fft.rfft(x); q=pesos(a)
    coverage=np.zeros(f.size); w=np.empty((n,N),complex); z=np.zeros(N,complex)
    for i,scale in enumerate(a):
        h=resposta(scale,f,b,c); coverage += q[i]*h*h
        z[:f.size]=X*h
        w[i]=np.fft.ifft(z)
    r=(coverage < max(1e-6, float(coverage.max())*1e-3)).astype(float)
    return Signal2D(w,freqs,a,X*r,replace(s,valores=np.empty(0)),b,c)


@allocation_guard
def inversa(s: Signal2D) -> Signal1D:
    N=s.numero_amostras
    check_workspace(N, s.escalas.size, 192*N + 128*s.escalas.size)
    f=np.fft.rfftfreq(N); q=pesos(s.escalas)
    coverage=np.zeros(f.size); X=np.zeros(f.size,complex)
    for i,a in enumerate(s.escalas):
        h=resposta(a,f,s.b,s.c); coverage+=q[i]*h*h
        X+=q[i]*h*np.fft.fft(s.valores[i])[:f.size]
    r=(coverage < max(1e-6, float(coverage.max())*1e-3)).astype(float)
    x=np.fft.irfft((X+r*s.residual)/(coverage+r*r),n=N)
    return replace(s.origem,valores=(x-s.origem.offset)/s.origem.inclinacao)


@allocation_guard
def potencia(s: Signal2D, fmin: float, fmax: float) -> Signal1D:
    if not np.isfinite([fmin,fmax]).all() or fmin<0 or fmax<0 or (fmax and fmax<=fmin):
        raise LocalizedError('Parâmetros CWT inválidos.')
    mask=(s.frequencias>=fmin)&((s.frequencias<=fmax) if fmax else True)
    idx=np.flatnonzero(mask)
    if idx.size<2: raise LocalizedError('Selecione pelo menos duas escalas.')
    check_workspace(s.numero_amostras, s.escalas.size, 48*s.numero_amostras + 128*s.escalas.size)
    # Quadratura em escala: potência relativa, sem normalização física absoluta.
    p=np.zeros(s.numero_amostras)
    for i,q in zip(idx,pesos(s.escalas[idx])):
        p+=q*np.abs(s.valores[i])**2
    return replace(s.origem,valores=p,inclinacao=1.,offset=0.,
                   unidade=f'({s.unidade})²' if s.unidade else '',
                   identificacao=s.identificacao+' - Potência wavelet relativa')
