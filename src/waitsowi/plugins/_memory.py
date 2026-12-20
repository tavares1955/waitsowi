"""Best-effort RAM budget for wavelet work; no additional dependencies."""
import ctypes
from functools import wraps
import logging
from pathlib import Path
import re
import subprocess
import sys

from i18n import LocalizedError

MIB = 1024**2
MAX_CWT_BYTES = 2 * 1024**3
COMPLEX_BYTES = 16


def matrix_bytes(samples: int, scales: int) -> int:
    return int(samples) * int(scales) * COMPLEX_BYTES


def check_matrix(samples: int, scales: int) -> int:
    size = matrix_bytes(samples, scales)
    if size > MAX_CWT_BYTES:
        raise LocalizedError('Matriz CWT excede 2 GiB; reduza escalas ou duração.')
    return size


def _linux_available() -> int | None:
    with open('/proc/meminfo', encoding='ascii') as src:
        available = next((int(line.split()[1]) * 1024 for line in src
                          if line.startswith('MemAvailable:')), None)
    # On a standard cgroup v2 mount, also respect finite ancestor limits.
    # Missing/nonstandard mounts are not fatal: this remains an estimate.
    try:
        group = next(line.split(':', 2)[2] for line in
                     Path('/proc/self/cgroup').read_text().splitlines()
                     if line.startswith('0::'))
        root = Path('/sys/fs/cgroup')
        path = root / group.lstrip('/')
        for directory in (path, *path.parents):
            if directory != root and root not in directory.parents:
                break
            try:
                maximum = (directory / 'memory.max').read_text().strip()
                if maximum != 'max':
                    remaining = max(0, int(maximum) -
                                    int((directory / 'memory.current').read_text()))
                    available = remaining if available is None else min(available, remaining)
            except (OSError, ValueError):
                continue
    except (OSError, StopIteration, IndexError):
        pass
    return available


def _windows_available() -> int | None:
    class MemoryStatus(ctypes.Structure):
        _fields_ = [('length', ctypes.c_ulong), ('load', ctypes.c_ulong)] + [
            (name, ctypes.c_ulonglong) for name in
            ('total_phys', 'avail_phys', 'total_page', 'avail_page',
             'total_virtual', 'avail_virtual', 'extended_virtual')]
    status = MemoryStatus()
    status.length = ctypes.sizeof(status)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        return None
    # Available physical memory, also bounded by commit/address space headroom.
    return min(status.avail_phys, status.avail_page, status.avail_virtual)


def _mac_available() -> int | None:
    # Conservative estimate: free, speculative and inactive pages. Not a
    # guarantee that every inactive page can be reclaimed immediately.
    output = subprocess.check_output(['/usr/bin/vm_stat'], text=True,
                                     timeout=2, stderr=subprocess.DEVNULL)
    size = re.search(r'page size of (\d+) bytes', output)
    if not size:
        return None
    values = dict((name, int(n)) for name, n in
                  re.findall(r'^Pages (free|inactive|speculative):\s*(\d+)\.', output, re.M))
    if 'free' not in values:
        return None
    return int(size[1]) * sum(values.values())


def available_bytes() -> int | None:
    """Available RAM estimate, or None if the OS cannot supply it."""
    try:
        if sys.platform.startswith('linux'):
            return _linux_available()
        if sys.platform == 'win32':
            return _windows_available()
        if sys.platform == 'darwin':
            return _mac_available()
    except (OSError, ValueError, AttributeError, subprocess.SubprocessError):
        pass
    return None


# Additional allocation estimates, not total working-set measurements.
# Leave room for FFT temporaries, HDF5 buffers, plot copies and Python/GUI.
def check_workspace(samples: int, scales: int, extra_bytes: int) -> int:
    size = check_matrix(samples, scales)
    estimate = int(extra_bytes) + int(extra_bytes)//4 + 64*MIB
    available = available_bytes()
    if available is None:
        logging.debug('Available memory could not be determined; retaining hard CWT cap.')
    elif estimate > available:
        raise LocalizedError(
            'Memória insuficiente para operação wavelet.\n'
            'Amostras: {samples}; escalas: {scales}.\n'
            'Matriz: {matrix:.1f} MiB; memória adicional estimada: {required:.1f} MiB; '
            'disponível: {available:.1f} MiB.\n'
            'Reduza escalas ou duração, ou libere memória.',
            samples=samples, scales=scales, matrix=size/MIB,
            required=estimate/MIB, available=available/MIB)
    return estimate


def allocation_guard(func):
    """Convert Python/NumPy allocation failures into a translatable error."""
    @wraps(func)
    def guarded(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except MemoryError:
            pass
        # Outside the handler: do not retain the failed allocation's traceback
        # (and its potentially huge local arrays) while the GUI shows the error.
        raise LocalizedError(
            'Não foi possível alocar memória. Reduza escalas ou duração, ou libere memória.')
    return guarded
