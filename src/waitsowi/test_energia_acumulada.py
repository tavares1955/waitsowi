import unittest

import numpy as np
from i18n import LocalizedError, set_language, tr
from modules import REGISTRY, ERRORS
from library_catalog import grouped_plugins
from signal1d import Signal1D
from plugins.energia_acumulada import Plugin


class EnergiaAcumuladaTests(unittest.TestCase):
    def run_signal(self, valores, **kwargs):
        return Plugin({}).funcao_executiva(Signal1D(valores=valores, **kwargs))

    def test_constant(self):
        y = self.run_signal([2]*5, intervalo=0.25)
        np.testing.assert_allclose(y.valores, [0, 1, 2, 3, 4])
        self.assertEqual(y.unidade, '(V)²·s')

    def test_calibration_and_metadata(self):
        x = Signal1D(valores=[0, 1, 2], intervalo=0.5, inclinacao=2,
                     offset=1, unidade='mV', pesquisador='teste', campo1='abc')
        y = Plugin({}).funcao_executiva(x)
        np.testing.assert_allclose(y.valores, [0, 2.5, 11])
        np.testing.assert_array_equal(x.valores, [0, 1, 2])
        self.assertEqual((y.inclinacao, y.offset, y.intervalo), (1, 0, 0.5))
        self.assertEqual((y.pesquisador, y.campo1, y.unidade), ('teste', 'abc', '(mV)²·s'))

    def test_pulse_plateau(self):
        y = self.run_signal([0, 0, -2, 0, 0, 0], intervalo=1)
        np.testing.assert_allclose(y.valores, [0, 0, 2, 4, 4, 4])

    def test_sine(self):
        t = np.linspace(0, 1, 1001)
        y = self.run_signal(np.sin(2*np.pi*10*t), intervalo=0.001)
        self.assertAlmostEqual(y.valores[-1], 0.5, places=12)
        self.assertTrue(np.all(np.diff(y.valores) >= 0))

    def test_zero_and_single(self):
        np.testing.assert_array_equal(self.run_signal([0]*5).valores, np.zeros(5))
        np.testing.assert_array_equal(self.run_signal([5]).valores, [0])

    def test_invalid(self):
        for x in (None, Signal1D(), Signal1D(valores=[np.nan]),
                  Signal1D(valores=[np.inf]), Signal1D(valores=[1e308]),
                  Signal1D(valores=[1], dominio='frequencia')):
            with self.subTest(x=x), self.assertRaises(LocalizedError):
                Plugin({}).funcao_executiva(x)
        with self.assertRaises(LocalizedError):
            self.run_signal([1e154]*5, intervalo=10)

    def test_discovery_and_translation(self):
        self.assertNotIn('energia_acumulada.py', ERRORS)
        cls = REGISTRY['Energia Acumulada']
        self.assertEqual((cls.inputs, cls.has_output, cls.defaults), (1, True, {}))
        self.assertIn(cls.kind, grouped_plugins(REGISTRY, 'cumulative energy')['Análise temporal'])
        self.addCleanup(set_language, 'pt')
        set_language('en')
        self.assertEqual(tr(cls.kind), 'Cumulative Energy')
        self.assertEqual(cls({}).funcao_executiva(Signal1D(valores=[1])).identificacao, 'Cumulative Energy')


if __name__ == '__main__':
    unittest.main()
