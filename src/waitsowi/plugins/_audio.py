"""Conversion and one-shot playback on the default system audio output."""
import atexit
import logging
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

import numpy as np
from scipy.signal import resample

from i18n import LocalizedError
from module_api import Params, samples, Signal

RATE = 44100
MAX_SECONDS = 600
DEFAULTS: Params = {'volume_audio': 0.2, 'velocidade_audio': 1.0}


def validate(params: Params) -> tuple[float, float]:
    try:
        volume = float(params['volume_audio'])
        speed = float(params['velocidade_audio'])
    except (ValueError, TypeError, KeyError, OverflowError):
        raise LocalizedError('Volume ou velocidade de áudio inválidos.') from None
    if not (0 <= volume <= 1 and 0.01 <= speed <= 1000):
        raise LocalizedError('Volume ou velocidade de áudio inválidos.')
    return volume, speed


def to_pcm(signal: Signal | None, params: Params) -> np.ndarray:
    """Return bounded little-endian mono PCM16, without modifying the input."""
    volume, speed = validate(params)
    with np.errstate(over='ignore', invalid='ignore'):
        x = samples(signal, temporal=True)
    if signal.unidade_eixo != 's':
        raise LocalizedError('Sonificação exige eixo temporal em segundos.')
    if not np.all(np.isfinite(x)):
        raise LocalizedError('Sonificação exige amostras calibradas finitas.')
    duration = signal.duracao / speed
    if not math.isfinite(duration) or duration > MAX_SECONDS:
        raise LocalizedError('Áudio excede 600 s. Selecione um intervalo ou aumente a velocidade.')
    count = max(1, round(duration * RATE))
    peak = float(np.max(np.abs(x)))
    if volume == 0 or peak == 0 or np.min(x) == np.max(x):
        return np.zeros(count, dtype='<i2')
    # Scale before centering to avoid overflow in the mean or subtraction.
    y = x / peak
    y -= np.mean(y)
    centered_peak = float(np.max(np.abs(y)))
    if centered_peak == 0:
        return np.zeros(count, dtype='<i2')
    y /= centered_peak
    # Fourier resampling removes frequencies beyond the target Nyquist rate
    # during downsampling. The finite record is treated as periodic.
    if count != len(y):
        y = resample(y, count)
    y -= np.mean(y)
    peak = float(np.max(np.abs(y)))
    if peak == 0:
        return np.zeros(count, dtype='<i2')
    # Do not amplify numerical residue left by removal of out-of-band content.
    if peak <= 1e-10:
        return np.zeros(count, dtype='<i2')
    y *= (volume / peak)
    fade = min(round(0.005 * RATE), count // 4)
    if fade:
        ramp = np.linspace(0, 1, fade)
        y[:fade] *= ramp
        y[-fade:] *= ramp[::-1]
    return np.rint(np.clip(y, -1, 1) * 32767).astype('<i2')


def write_wave(path: Path, pcm: np.ndarray) -> None:
    with wave.open(str(path), 'wb') as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(pcm.astype('<i2', copy=False).tobytes())


def _command(path: Path) -> tuple[list[str], dict]:
    """Use native playback tools, never a shell or an external media player UI."""
    if sys.platform.startswith('linux'):
        exe = shutil.which('paplay')
        if not exe:
            raise LocalizedError('Reprodutor paplay ausente. Instale pulseaudio-utils.')
        return [exe, str(path)], {}
    if sys.platform == 'win32':
        exe = shutil.which('powershell.exe')
        if not exe:
            raise LocalizedError('Windows PowerShell não encontrado.')
        env = os.environ.copy()
        env['WAITSOWI_AUDIO_FILE'] = str(path)
        script = ("$ErrorActionPreference = 'Stop'; "
                  "$p = New-Object System.Media.SoundPlayer; "
                  "$p.SoundLocation = $env:WAITSOWI_AUDIO_FILE; "
                  "$p.PlaySync(); $p.Dispose()")
        return [exe, '-NoProfile', '-NonInteractive', '-Command', script], {
            'env': env, 'creationflags': getattr(subprocess, 'CREATE_NO_WINDOW', 0)}
    if sys.platform == 'darwin':
        exe = shutil.which('afplay')
        if exe:
            return [exe, str(path)], {}
    raise LocalizedError('Reprodução de áudio indisponível neste sistema.')


class Playback:
    """Single active playback. Poll on the GUI thread; no GUI dependency."""
    def __init__(self):
        self.process = None
        self.temp = None

    def _cleanup(self):
        self.process = None
        if self.temp is not None:
            try:
                self.temp.cleanup()
            except OSError:
                logging.warning('Could not remove temporary audio directory', exc_info=True)
            self.temp = None

    def play(self, pcm: np.ndarray) -> None:
        self.stop()
        try:
            self.temp = tempfile.TemporaryDirectory(prefix='waitsowi-audio-')
            path = Path(self.temp.name) / 'audio.wav'
            write_wave(path, pcm)
            args, kwargs = _command(path)
            self.process = subprocess.Popen(args, stdin=subprocess.DEVNULL,
                                            stdout=subprocess.DEVNULL,
                                            stderr=subprocess.DEVNULL, **kwargs)
        except LocalizedError:
            self._cleanup()
            raise
        except (OSError, ValueError) as exc:
            self._cleanup()
            raise LocalizedError('Não foi possível iniciar a reprodução de áudio.') from exc

    @property
    def active(self) -> bool:
        return self.process is not None

    def poll(self) -> bool:
        """Return True once playback completes; report a device/player error."""
        if not self.active:
            return False
        code = self.process.poll()
        if code is None:
            return False
        self._cleanup()
        if code != 0:
            raise LocalizedError('Falha na reprodução. Verifique o dispositivo de áudio padrão.')
        return True

    def stop(self) -> None:
        if self.process is not None:
            try:
                if self.process.poll() is None:
                    self.process.terminate()
                    try:
                        self.process.wait(timeout=1)
                    except subprocess.TimeoutExpired:
                        self.process.kill()
                        self.process.wait()
            except ProcessLookupError:
                pass
        self._cleanup()


PLAYBACK = Playback()
atexit.register(PLAYBACK.stop)
