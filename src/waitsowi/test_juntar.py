"""Regressões científicas e integração do módulo Juntar."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from i18n import LocalizedError, get_language, set_language, tr
from library_catalog import grouped_plugins
from model import Graph
from modules import REGISTRY, CATALOG, DEFAULTS
from persistence import graph_to_dict, graph_from_dict, load_graph
from plugins._hdf5 import save_signal, load_signal
from plugins._wavelet import cwt
from plugins.juntar import Plugin
from signal1d import Signal1D


class JoinTests(unittest.TestCase):
    def setUp(self):
        self.plugin = Plugin({})
        self.a = Signal1D(valores=[1, 2, 3], intervalo=.01, inicio_eixo=2,
                          inclinacao=2, offset=1, identificacao='A', unidade='mV')
        self.b = Signal1D(valores=[10, 20], intervalo=.01, inicio_eixo=90,
                          inclinacao=-.5, offset=2, identificacao='B', unidade='mV')

    def test_order_length_axis_and_calibration(self):
        y = self.plugin.funcao_executiva(self.a, self.b)
        self.assertIsInstance(y, Signal1D)
        np.testing.assert_array_equal(y.valores, [3, 5, 7, -3, -8])
        np.testing.assert_array_equal(y.valores_calibrados, [3, 5, 7, -3, -8])
        np.testing.assert_allclose(y.eixo, [2, 2.01, 2.02, 2.03, 2.04])
        self.assertEqual(y.numero_amostras, 5)
        self.assertAlmostEqual(y.duracao, .05)
        self.assertEqual((y.inclinacao, y.offset), (1., 0.))
        self.assertEqual(y.identificacao, 'A')
        self.assertEqual(y.unidade, 'mV')

    def test_reverse_and_inputs_not_mutated(self):
        y = self.plugin.funcao_executiva(self.b, self.a)
        np.testing.assert_array_equal(y.valores, [-3, -8, 3, 5, 7])
        self.assertEqual(y.inicio_eixo, 90)
        self.assertFalse(np.shares_memory(y.valores, self.a.valores))
        self.assertFalse(np.shares_memory(y.valores, self.b.valores))
        y.valores[:] = 0
        np.testing.assert_array_equal(self.a.valores, [1, 2, 3])
        np.testing.assert_array_equal(self.b.valores, [10, 20])
        self.assertEqual((self.a.inclinacao, self.b.inicio_eixo), (2, 90))

    def test_single_sample_and_spacing_tolerance(self):
        a = Signal1D(valores=[1], intervalo=.1)
        b = Signal1D(valores=[2], intervalo=.1 * (1 + 1e-10))
        y = self.plugin.funcao_executiva(a, b)
        np.testing.assert_array_equal(y.valores, [1, 2])
        np.testing.assert_allclose(y.eixo, [0, .1])

    def test_matching_non_temporal_domains(self):
        a = replace(self.a, dominio='frequencia', unidade_eixo='Hz')
        b = replace(self.b, dominio='frequencia', unidade_eixo='Hz')
        y = self.plugin.funcao_executiva(a, b)
        self.assertEqual((y.dominio, y.unidade_eixo), ('frequencia', 'Hz'))
        self.assertEqual(y.numero_amostras, 5)

    def test_missing_and_empty_inputs(self):
        for args in ((), (self.a,), (self.a, self.b, self.a),
                     (self.a, Signal1D()), (Signal1D(), self.b),
                     (self.a, cwt(Signal1D(valores=np.sin(np.arange(100)*.1)),
                                  10, 250, 8, 1.5, 1.))):
            with self.subTest(length=len(args)), self.assertRaises(LocalizedError):
                self.plugin.funcao_executiva(*args)

    def test_incompatible_signals(self):
        for b in (replace(self.b, intervalo=.02), replace(self.b, unidade='V'),
                  replace(self.b, unidade_eixo='ms'), replace(self.b, dominio='deslocamento')):
            with self.subTest(b=b), self.assertRaises(LocalizedError):
                self.plugin.funcao_executiva(self.a, b)
        with self.assertRaises(LocalizedError):
            self.plugin.funcao_executiva(replace(self.a, inicio_eixo=np.nan), self.b)

    def test_nan_sample_preserved(self):
        a = replace(self.a, valores=np.array([1., np.nan]))
        y = self.plugin.funcao_executiva(a, self.b)
        np.testing.assert_array_equal(y.valores, [3, np.nan, -3, -8])

    def test_catalog_and_i18n(self):
        self.addCleanup(set_language, get_language())
        self.assertEqual(CATALOG['Juntar'], 2)
        self.assertEqual(DEFAULTS['Juntar'], {})
        self.assertTrue(REGISTRY['Juntar'].has_output)
        for lang, name in (('pt', 'Juntar'), ('en', 'Join')):
            set_language(lang)
            self.assertEqual(tr('Juntar'), name)
            self.assertIn('Juntar', grouped_plugins(REGISTRY, 'join')['Pré-processamento'])
        with self.assertRaisesRegex(LocalizedError, 'Join requires two Signal1D signals'):
            self.plugin.funcao_executiva(self.a)

    def test_graph_execution_and_json_roundtrip(self):
        g = Graph()
        a = g.add('Gerador senoidal', 10, 10)
        b = g.add('Gerador quadrado', 10, 130)
        b.params['duração (s)'] = .4
        join = g.add('Juntar', 250, 70)
        viewer = g.add('Visualizador', 480, 70)
        g.connect(a.id, join.id, 0)
        g.connect(b.id, join.id, 1)
        g.connect(join.id, viewer.id, 0)
        original = graph_to_dict(g)
        g = graph_from_dict(original)
        self.assertEqual(graph_to_dict(g), original)
        out = []
        display = lambda s, m: out.append(s)
        # Input 2 arrives first, but the order must remain input 1, input 2.
        g.execute(b.id, display)
        self.assertEqual(out, [])
        self.assertEqual(g.correlation_status(join.id), 'waiting')
        g.execute(a.id, display)
        self.assertEqual(len(out), 1)
        expected = np.concatenate((g.blocks[a.id].funcao_executiva().valores,
                                   g.blocks[b.id].funcao_executiva().valores))
        np.testing.assert_array_equal(out[0].valores, expected)
        self.assertEqual(g.correlation_status(join.id), 'normal')

    def test_hdf5_roundtrip(self):
        y = self.plugin.funcao_executiva(self.a, self.b)
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / 'joined.h5'
            save_signal(p, y)
            z = load_signal(p)
        np.testing.assert_array_equal(z.valores_calibrados, y.valores_calibrados)
        np.testing.assert_array_equal(z.eixo, y.eixo)
        self.assertEqual(z.unidade, y.unidade)

    def test_example_workflow(self):
        path = Path(__file__).resolve().parents[2] / 'exemplos/juntar.json'
        g = load_graph(path)
        sources = [b for b in g.blocks.values() if b.inputs == 0]
        self.assertEqual(len(sources), 2)
        out = []
        for b in reversed(sources):
            g.execute(b.id, lambda s, m: out.append(s))
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0].numero_amostras, 1500)
        expected = np.concatenate([b.funcao_executiva().valores for b in sources])
        np.testing.assert_array_equal(out[0].valores, expected)


if __name__ == '__main__':
    unittest.main()
