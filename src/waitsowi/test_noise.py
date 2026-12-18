"""Scientific regression tests for the seven synthetic noise sources."""
from pathlib import Path
import unittest

import numpy as np

from i18n import EN, LocalizedError, get_language, set_language, tr
from library_catalog import grouped_plugins
from model import Graph
from modules import REGISTRY, DEFAULTS, ERRORS
from persistence import graph_from_dict, graph_to_dict, load_graph
from signal1d import Signal1D

COLORS = {'Ruído branco': 0, 'Ruído rosa': -1, 'Ruído marrom': -2,
          'Ruído azul': 1, 'Ruído violeta': 2}
KINDS = (*COLORS, 'Ruído impulsivo', 'Deriva de linha de base')


def run(kind, **params):
    cls = REGISTRY[kind]
    return cls(cls.defaults | params).funcao_executiva()


class NoiseTests(unittest.TestCase):
    def test_catalog_and_translation(self):
        self.addCleanup(set_language, get_language())
        self.assertEqual(grouped_plugins(REGISTRY)['Ruído'], list(KINDS))
        for lang in ('pt', 'en'):
            set_language(lang)
            self.assertEqual(tr('Ruído'), 'Ruído' if lang == 'pt' else 'Noise')
            for kind in KINDS:
                self.assertEqual(REGISTRY[kind].inputs, 0)
                self.assertTrue(REGISTRY[kind].has_output)
                self.assertIn(kind, EN)
                self.assertIn(kind, grouped_plugins(REGISTRY, EN[kind])['Ruído'])
                self.assertTrue(all(k in EN for k in DEFAULTS[kind]))
        self.assertIn('Ruído marrom', grouped_plugins(REGISTRY, 'marron')['Ruído'])
        self.assertFalse(any('ruido_' in name or name == 'deriva_linha_base.py' for name in ERRORS))

    def test_axis_and_metadata(self):
        for kind in KINDS:
            with self.subTest(kind=kind):
                s = run(kind, **{'amostragem (Hz)': 800., 'duração (s)': 2.5, 'unidade_ruido': 'mV'})
                self.assertIsInstance(s, Signal1D)
                self.assertEqual(s.numero_amostras, 2000)
                self.assertEqual(s.dominio, 'tempo')
                self.assertEqual((s.unidade, s.unidade_eixo), ('mV', 's'))
                self.assertEqual((s.inclinacao, s.offset, s.inicio_eixo), (1., 0., 0.))
                self.assertAlmostEqual(s.intervalo, 1/800)
                self.assertAlmostEqual(s.eixo[-1], 1999/800)
                self.assertTrue(np.isfinite(s.valores).all())
                self.assertTrue(np.isnan(s.fc_pa) and np.isnan(s.fc_pb))

    def test_colored_rms_mean_and_odd_length(self):
        for kind in COLORS:
            s = run(kind, **{'amostragem (Hz)': 1001., 'duração (s)': 1.,
                            'rms_ruido': 2.5, 'semente_ruido': 21})
            self.assertEqual(s.numero_amostras, 1001)
            self.assertAlmostEqual(float(s.valores.mean()), 0., places=12)
            self.assertAlmostEqual(float(np.sqrt(np.mean(s.valores**2))), 2.5, places=12)
            self.assertFalse(run(kind, rms_ruido=0.).valores.any())

    def test_power_spectral_slopes(self):
        # Log-binned mean periodogram reduces stochastic scatter.
        n = 65536
        boundaries = np.geomspace(8, n//4, 26).astype(int)
        for kind, target in COLORS.items():
            with self.subTest(kind=kind):
                x = run(kind, **{'amostragem (Hz)': float(n), 'duração (s)': 1.,
                                 'semente_ruido': 123}).valores
                psd = np.abs(np.fft.rfft(x))**2
                fx = [np.sqrt(a*b) for a,b in zip(boundaries[:-1],boundaries[1:])]
                py = [np.mean(psd[a:b]) for a,b in zip(boundaries[:-1],boundaries[1:])]
                slope = np.polyfit(np.log(fx), np.log(py), 1)[0]
                self.assertAlmostEqual(slope, target, delta=.15)

    def test_random_seed(self):
        for kind in (*COLORS, 'Ruído impulsivo'):
            a = run(kind, semente_ruido=42).valores
            np.testing.assert_array_equal(a, run(kind, semente_ruido=42).valores)
            self.assertFalse(np.array_equal(a, run(kind, semente_ruido=43).valores))
            self.assertFalse(np.array_equal(run(kind).valores, run(kind).valores))

    def test_impulse_amplitude_and_probability(self):
        p = {'amostragem (Hz)': 100000., 'duração (s)': 1., 'semente_ruido': 77,
             'amplitude_impulso': 3.5, 'probabilidade_impulso': .02}
        y = run('Ruído impulsivo', **p).valores
        self.assertEqual(set(np.unique(y)), {-3.5, 0., 3.5})
        self.assertAlmostEqual(np.count_nonzero(y)/y.size, .02, delta=.002)
        self.assertAlmostEqual(np.mean(y[y != 0] > 0), .5, delta=.06)
        self.assertFalse(run('Ruído impulsivo', **(p | {'probabilidade_impulso': 0})).valores.any())
        np.testing.assert_array_equal(np.abs(run('Ruído impulsivo', **(p | {'probabilidade_impulso': 1})).valores), 3.5)

    def test_drift_formula_and_zero(self):
        s = run('Deriva de linha de base', amplitude_deriva=.7,
                frequencia_deriva=.3, taxa_deriva=-.02)
        np.testing.assert_allclose(s.valores, .7*np.sin(2*np.pi*.3*s.eixo)-.02*s.eixo, atol=1e-14)
        self.assertFalse(run('Deriva de linha de base', amplitude_deriva=0., taxa_deriva=0.).valores.any())

    def test_invalid_parameters(self):
        for kind in KINDS:
            for p in ({'amostragem (Hz)': 0}, {'duração (s)': float('inf')},
                      {'duração (s)': 0}, {'duração (s)': 1e9}, {'unidade_ruido': ' '}):
                with self.subTest(kind=kind,p=p), self.assertRaises(LocalizedError):
                    run(kind, **p)
        for kind, invalid in (
            ('Ruído rosa', [{'semente_ruido': -2}, {'semente_ruido': 2.5}, {'rms_ruido': -1},
                            {'rms_ruido': float('nan')}, {'duração (s)': .002}]),
            ('Ruído impulsivo', [{'probabilidade_impulso': 1.1}, {'probabilidade_impulso': -1},
                                 {'amplitude_impulso': float('inf')}]),
            ('Deriva de linha de base', [{'frequencia_deriva': 500}, {'frequencia_deriva': 0},
                                         {'taxa_deriva': float('nan')}, {'amplitude_deriva': -1}])):
            for p in invalid:
                with self.subTest(kind=kind,p=p), self.assertRaises(LocalizedError):
                    run(kind, **p)

    def test_config_transaction(self):
        cls = REGISTRY['Ruído branco']
        plugin = cls(cls.defaults.copy())
        old = plugin.params.copy()
        self.assertFalse(plugin.config(lambda k,p: None))
        with self.assertRaises(LocalizedError):
            plugin.config(lambda k,p: p | {'rms_ruido': -1})
        self.assertEqual(plugin.params, old)
        self.assertTrue(plugin.config(lambda k,p: p | {'rms_ruido': .2}))
        self.assertEqual(plugin.params['rms_ruido'], .2)

    def test_legacy(self):
        g = Graph()
        a = g.add('Gerador de ruído', 0, 0)
        self.assertNotIn('Gerador de ruído', grouped_plugins(REGISTRY).get('Geradores', []))
        recovered = graph_from_dict(graph_to_dict(g))
        self.assertFalse(recovered.blocks[a.id].is_stub)
        self.assertEqual(recovered.blocks[a.id].params, a.params)
        self.assertEqual(recovered.blocks[a.id].funcao_executiva().numero_amostras, 1000)

    def test_example_and_sum_graph(self):
        g = load_graph(Path(__file__).resolve().parents[2] / 'exemplos/ruido.json')
        original = graph_to_dict(g)
        g = graph_from_dict(original)
        self.assertEqual(graph_to_dict(g), original)
        sources = [b for b in g.blocks.values() if b.inputs == 0]
        self.assertEqual(len(sources), 2)
        outputs = []
        for b in sources:
            g.execute(b.id, lambda s,m: outputs.append(s))
        # Example sends the sum to time viewer and Welch PSD viewer.
        self.assertEqual(len(outputs), 2)
        time = next(s for s in outputs if s.dominio == 'tempo')
        np.testing.assert_allclose(time.valores, sum(b.funcao_executiva().valores for b in sources))


if __name__ == '__main__':
    unittest.main()
