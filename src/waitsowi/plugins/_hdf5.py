"""Formatos HDF5 Signal1D e Signal2D, versão 1."""
from dataclasses import fields
from datetime import date
from pathlib import Path
import os
import tempfile

import h5py
import numpy as np
from signal1d import Signal1D
from signal2d import Signal2D
from module_api import Signal
from i18n import LocalizedError
from plugins._memory import allocation_guard, check_workspace, matrix_bytes, MIB

FORMAT = 'waitsowi.signal1d'
VERSION = 1
UNKNOWN_ACQUISITION_FIELDS = frozenset(('fc_pb', 'fc_pa', 'ganho_amplificador'))


@allocation_guard
def save_signal(path: str | Path, signal: Signal) -> None:
    if not isinstance(signal, (Signal1D, Signal2D)):
        raise LocalizedError('Sinal de entrada ausente ou inválido.')
    if isinstance(signal, Signal2D):
        check_workspace(signal.numero_amostras, signal.escalas.size, 32*MIB)
    target = Path(path).expanduser()
    fd, name = tempfile.mkstemp(prefix='.signal-', suffix='.h5', dir=target.parent)
    os.close(fd)
    try:
        with h5py.File(name, 'w') as f:
            if isinstance(signal, Signal2D):
                _write_2d(f, signal)
            else:
                _write_1d(f, signal)
        # Windows requires a writable descriptor for os.fsync (CRT _commit).
        with open(name, 'r+b') as stream:
            os.fsync(stream.fileno())
        os.replace(name, target)
    finally:
        Path(name).unlink(missing_ok=True)

def _write_1d(f: h5py.Group, signal: Signal1D) -> None:
    f.attrs['format'] = FORMAT
    f.attrs['format_version'] = VERSION
    g = f.create_group('signal1d')
    values = np.asarray(signal.valores, dtype=np.float64)
    if values.ndim != 1:
        raise ValueError('Signal1D must be one-dimensional')
    options = dict(compression='gzip', compression_opts=4, shuffle=True, fletcher32=True) if values.size else {}
    g.create_dataset('valores', data=values, **options)
    for field in fields(signal):
        if field.name == 'valores':
            continue
        value = getattr(signal, field.name)
        if isinstance(value, date):
            value = value.isoformat()
        g.attrs[field.name] = value
@allocation_guard
def load_signal(path: str | Path) -> Signal:
    with h5py.File(Path(path).expanduser(), 'r') as f:
        if f.attrs.get('format') == 'waitsowi.signal2d':
            return _read_2d(f)
        return _read_1d(f)

def _read_1d(f: h5py.Group) -> Signal1D:
    if f.attrs.get('format') != FORMAT or f.attrs.get('format_version') != VERSION:
        raise LocalizedError('Formato HDF5 Signal1D não suportado.')
    g = f['signal1d']
    d = g['valores']
    if not isinstance(d, h5py.Dataset) or d.ndim != 1 or d.dtype.kind != 'f' or d.dtype.itemsize != 8:
        raise LocalizedError('Vetor HDF5 inválido.')
    kwargs = {}
    for field in fields(Signal1D):
        name = field.name
        if name == 'valores':
            continue
        if name not in g.attrs:
            if name in ('inicio_eixo', 'unidade_eixo'):
                continue  # arquivos anteriores à generalização do eixo
            if name in UNKNOWN_ACQUISITION_FIELDS:
                kwargs[name] = float('nan')  # unknown, not current acquisition defaults
                continue
            raise LocalizedError('Metadados HDF5 incompletos.')
        value = g.attrs[name]
        if isinstance(value, np.generic):
            value = value.item()
        if field.type is date:
            value = date.fromisoformat(value)
        elif field.type is str:
            if isinstance(value, bytes): value = value.decode('utf-8')
            if not isinstance(value, str): raise ValueError(f'Invalid string: {name}')
        elif field.type is int:
            if type(value) is not int: raise ValueError(f'Invalid integer: {name}')
        elif field.type is float:
            if type(value) not in (float, int): raise ValueError(f'Invalid number: {name}')
            value = float(value)
        kwargs[name] = value
    return Signal1D(valores=d[...], **kwargs)


def _write_2d(f: h5py.Group, s: Signal2D) -> None:
    f.attrs['format'] = 'waitsowi.signal2d'
    f.attrs['format_version'] = 1
    g = f.create_group('signal2d')
    for name in ('valores', 'frequencias', 'escalas', 'residual'):
        g.create_dataset(name, data=getattr(s,name), compression='gzip', compression_opts=4, shuffle=True, fletcher32=True)
    for name in ('b','c','versao','metodo'):
        g.attrs[name] = getattr(s,name)
    _write_1d(g.create_group('origem'), s.origem)


def _read_2d(f: h5py.Group) -> Signal2D:
    if f.attrs.get('format_version') != 1:
        raise LocalizedError('Formato HDF5 Signal2D não suportado.')
    try:
        g = f['signal2d']
        d = g['valores']
        if not isinstance(d, h5py.Dataset) or d.ndim != 2 or min(d.shape) < 2 or d.dtype.kind != 'c' or d.dtype.itemsize != 16:
            raise ValueError('invalid CWT matrix')
        for name, kind, shape in [('frequencias','f',(d.shape[0],)),('escalas','f',(d.shape[0],)),('residual','c',(d.shape[1]//2+1,))]:
            a=g[name]
            if not isinstance(a, h5py.Dataset) or a.dtype.kind != kind or a.shape != shape: raise ValueError(name)
        origin_values = g['origem/signal1d/valores']
        if not isinstance(origin_values, h5py.Dataset) or origin_values.shape != (0,):
            raise ValueError('Signal2D origin must contain metadata only')
        n, samples = d.shape
        auxiliary = sum(g[name].size * max(g[name].dtype.itemsize, 16)
                        for name in ('frequencias', 'escalas', 'residual'))
        check_workspace(samples, n, matrix_bytes(samples,n) + auxiliary + 64*samples + 32*MIB)
        return Signal2D(d[...],g['frequencias'][...],g['escalas'][...],g['residual'][...],_read_1d(g['origem']),float(g.attrs['b']),float(g.attrs['c']),int(g.attrs['versao']),str(g.attrs['metodo']))
    except LocalizedError:
        raise
    except (KeyError, TypeError, ValueError) as exc:
        raise LocalizedError('Signal2D HDF5 inválido.') from exc
