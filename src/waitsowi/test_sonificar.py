import tempfile
from pathlib import Path
import unittest
from unittest.mock import Mock, patch
import wave

import numpy as np

from i18n import LocalizedError, set_language, tr
from library_catalog import grouped_plugins
from model import Graph
from modules import REGISTRY
from persistence import graph_from_dict, graph_to_dict, load_graph
from plugins._audio import DEFAULTS, MAX_SECONDS, Playback, RATE, to_pcm, validate, write_wave
from signal1d import Signal1D


class AudioTests(unittest.TestCase):
    def test_pitch_duration_volume_and_calibration(self):
        raw = np.sin(2*np.pi*440*np.arange(8000)/4000)
        source = Signal1D(valores=raw.copy(), intervalo=1/4000, inclinacao=-2, offset=3)
        for speed in (0.5, 1., 2.):
            with self.subTest(speed=speed):
                pcm = to_pcm(source, DEFAULTS | {'velocidade_audio': speed})
                self.assertEqual(pcm.dtype, np.dtype('<i2'))
                self.assertEqual(pcm.size, round(2*RATE/speed))
                spectrum = np.abs(np.fft.rfft(pcm.astype(float)))
                freq = np.fft.rfftfreq(pcm.size, 1/RATE)[np.argmax(spectrum)]
                self.assertAlmostEqual(freq, 440*speed, delta=1)
                self.assertLessEqual(np.max(np.abs(pcm)), round(32767*.2))
                self.assertEqual(pcm[0], 0)
                self.assertEqual(pcm[-1], 0)
        positive = to_pcm(Signal1D(valores=raw, intervalo=1/4000), DEFAULTS)
        np.testing.assert_array_equal(to_pcm(source, DEFAULTS), -positive)
        np.testing.assert_array_equal(source.valores, raw)

    def test_zero_constant_and_downsample(self):
        for raw in ([0, 0], [5, 5], [1]):
            self.assertFalse(to_pcm(Signal1D(valores=raw), DEFAULTS).any())
        self.assertFalse(to_pcm(Signal1D(valores=[1, -1]), DEFAULTS | {'volume_audio': 0}).any())
        t = np.arange(96000)/96000
        signal = Signal1D(valores=np.sin(2*np.pi*1000*t)+np.sin(2*np.pi*30000*t),
                          intervalo=1/96000)
        pcm = to_pcm(signal, DEFAULTS)
        freq = np.fft.rfftfreq(pcm.size, 1/RATE)
        spectrum = np.abs(np.fft.rfft(pcm.astype(float)))
        self.assertEqual(freq[np.argmax(spectrum)], 1000)
        ultrasonic = Signal1D(valores=np.sin(2*np.pi*30000*t), intervalo=1/96000)
        self.assertFalse(to_pcm(ultrasonic, DEFAULTS).any())
        self.assertLess(spectrum[freq > 10000].max()/spectrum.max(), 0.001)

    def test_invalid(self):
        for sig in (None, Signal1D(), Signal1D(valores=[np.nan]),
                    Signal1D(valores=[np.inf]),
                    Signal1D(valores=[1], dominio='frequencia'),
                    Signal1D(valores=[1], unidade_eixo='ms'),
                    Signal1D(valores=[1,2], intervalo=301)):
            with self.subTest(signal=sig), self.assertRaises(LocalizedError):
                to_pcm(sig, DEFAULTS)
        for params in ({'volume_audio': -1}, {'volume_audio': 1.1},
                       {'volume_audio': np.nan}, {'velocidade_audio': 0},
                       {'velocidade_audio': 1001}, {'velocidade_audio': np.inf}):
            with self.subTest(params=params), self.assertRaises(LocalizedError):
                validate(DEFAULTS | params)

    def test_duration_limit(self):
        self.assertEqual(MAX_SECONDS, 600)
        for duration in (599, 600):
            with self.subTest(duration=duration):
                # Silence still produces the full PCM buffer, not a truncated one.
                sig = Signal1D(valores=[0], intervalo=duration)
                pcm = to_pcm(sig, DEFAULTS)
                self.assertEqual(pcm.size, duration * RATE)
                self.assertEqual(pcm.dtype, np.dtype('<i2'))
                self.assertFalse(pcm.any())
        # The limit concerns playback duration, not the original record length.
        sig = Signal1D(valores=[1, -1], intervalo=601)
        self.addCleanup(set_language, 'pt')
        for lang, expected in (('pt', 'Áudio excede 600 s.'),
                               ('en', 'Audio exceeds 600 s.')):
            with self.subTest(lang=lang):
                set_language(lang)
                with self.assertRaisesRegex(LocalizedError, expected):
                    to_pcm(sig, DEFAULTS | {'velocidade_audio': 2})
        set_language('pt')

    def test_full_length_nonconstant_audio(self):
        # A 1200 s input played at 2x generates 600 s of real audio.
        fs = 1000
        raw = np.sin(2*np.pi*220*np.arange(1200*fs)/fs)
        sig = Signal1D(valores=raw, intervalo=1/fs)
        pcm = to_pcm(sig, DEFAULTS | {'velocidade_audio': 2})
        self.assertEqual(pcm.size, 600*RATE)
        self.assertEqual(pcm.dtype, np.dtype('<i2'))
        self.assertEqual((pcm[0], pcm[-1]), (0, 0))
        # Check the middle of the record without a second large FFT.
        segment = pcm[300*RATE:301*RATE].astype(float)
        spectrum = np.abs(np.fft.rfft(segment))
        self.assertEqual(np.argmax(spectrum), 440)
        self.assertLessEqual(np.max(np.abs(pcm)), round(32767*.2))
        self.assertGreater(np.max(np.abs(segment)), 0)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'audio.wav'
            write_wave(path, pcm)
            with wave.open(str(path), 'rb') as f:
                self.assertEqual(f.getnframes(), 600*RATE)
                self.assertEqual((f.getnchannels(), f.getsampwidth(), f.getframerate()), (1,2,RATE))
            self.assertEqual(path.stat().st_size, 44 + 600*RATE*2)

    def test_wav(self):
        pcm = np.array([-32767,0,32767], dtype='<i2')
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'audio.wav'
            write_wave(path, pcm)
            with wave.open(str(path), 'rb') as f:
                self.assertEqual((f.getnchannels(), f.getsampwidth(), f.getframerate()), (1,2,RATE))
                np.testing.assert_array_equal(np.frombuffer(f.readframes(3), dtype='<i2'), pcm)

    def test_lifecycle(self):
        manager = Playback()
        self.addCleanup(manager.stop)
        process = Mock()
        process.poll.return_value = None
        with patch.dict(Playback.play.__globals__, {'_command': Mock(return_value=(['player'], {}))}), \
             patch.object(Playback.play.__globals__['subprocess'], 'Popen', return_value=process):
            manager.play(np.zeros(10, dtype='<i2'))
            folder = Path(manager.temp.name)
            self.assertTrue((folder/'audio.wav').exists())
            self.assertTrue(manager.active)
            self.assertFalse(manager.poll())
            manager.stop()
            process.terminate.assert_called_once()
            self.assertFalse(folder.exists())
            manager.play(np.zeros(10, dtype='<i2'))
            folder = Path(manager.temp.name)
            process.poll.return_value = 0
            self.assertTrue(manager.poll())
            self.assertFalse(folder.exists())
            manager.play(np.zeros(10, dtype='<i2'))
            process.poll.return_value = 1
            with self.assertRaises(LocalizedError):
                manager.poll()
            self.assertFalse(manager.active)

    def test_native_commands(self):
        from plugins._audio import _command
        path = Path('audio example.wav')
        for platform, exe in [('linux', 'paplay'), ('win32', 'powershell.exe'), ('darwin', 'afplay')]:
            with self.subTest(platform=platform), patch('plugins._audio.sys.platform', platform), \
                 patch('plugins._audio.shutil.which', return_value=exe):
                args, kwargs = _command(path)
                self.assertEqual(args[0], exe)
                if platform == 'win32':
                    self.assertEqual(kwargs['env']['WAITSOWI_AUDIO_FILE'], str(path))
                    self.assertIn('PlaySync()', args[-1])
                else:
                    self.assertEqual(args[1], str(path))

    def test_missing_player(self):
        manager = Playback()
        with patch('plugins._audio.sys.platform', 'linux'), patch('plugins._audio.shutil.which', return_value=None):
            with self.assertRaises(LocalizedError):
                manager.play(np.zeros(10, dtype='<i2'))
        self.assertFalse(manager.active)
        self.assertIsNone(manager.temp)

    def test_graph_config_and_translations(self):
        cls = REGISTRY['Sonificar']
        self.assertEqual((cls.inputs, cls.has_output), (1, False))
        self.assertEqual(grouped_plugins(REGISTRY, 'sonify'), {'Entrada e saída': ['Sonificar']})
        self.addCleanup(set_language, 'pt')
        set_language('en')
        self.assertEqual(tr('Sonificar'), 'Sonify')
        set_language('pt')
        self.assertEqual(tr('Sonificar'), 'Sonificar')
        plugin = cls(cls.defaults.copy())
        self.assertFalse(plugin.config(lambda k,p: None))
        with self.assertRaises(LocalizedError):
            plugin.config(lambda k,p: p | {'volume_audio': 3.})
        self.assertEqual(plugin.params, cls.defaults)
        g = load_graph(Path(__file__).resolve().parents[2]/'exemplos/sonificar.json')
        g = graph_from_dict(graph_to_dict(g))
        source = next(b for b in g.blocks.values() if b.inputs == 0)
        with patch('plugins._audio.PLAYBACK.play') as play:
            g.execute(source.id, lambda s,m: self.fail('no viewer output'))
        play.assert_called_once()
        self.assertEqual(play.call_args.args[0].size, 2*RATE)


if __name__ == '__main__':
    unittest.main()
