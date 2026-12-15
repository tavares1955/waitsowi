import unittest
import numpy as np
from signal1d import Signal1D
from modules import REGISTRY, DEFAULTS
from library_catalog import grouped_plugins
from i18n import LocalizedError


class GainTests(unittest.TestCase):
    def test_calibration_and_metadata(self):
        s = Signal1D(valores=[1, 2, 3], inclinacao=2., offset=3.,
                     intervalo=.002, inicio_eixo=.4, unidade='mV',
                     identificacao='teste', ganho_amplificador=123.)
        result = REGISTRY['Ganho']({'ganho': 2.5}).funcao_executiva(s)
        np.testing.assert_allclose(result.valores, [12.5, 17.5, 22.5])
        np.testing.assert_array_equal(result.eixo, s.eixo)
        self.assertEqual((result.inclinacao, result.offset), (1., 0.))
        for field in ('intervalo', 'inicio_eixo', 'unidade_eixo', 'unidade',
                      'identificacao', 'ganho_amplificador', 'data_aquisicao'):
            self.assertEqual(getattr(result, field), getattr(s, field))
        np.testing.assert_array_equal(s.valores, [1, 2, 3])
        self.assertEqual((s.inclinacao, s.offset), (2., 3.))

    def test_negative_and_zero_gain(self):
        s = Signal1D(valores=[-1, 0, 2])
        for k in (-3., 0., 1.):
            with self.subTest(gain=k):
                result = REGISTRY['Ganho']({'ganho': k}).funcao_executiva(s)
                np.testing.assert_allclose(result.valores_calibrados, k*s.valores)

    def test_registration(self):
        cls = REGISTRY['Ganho']
        self.assertEqual((cls.inputs, cls.has_output), (1, True))
        self.assertEqual(DEFAULTS['Ganho'], {'ganho': 2.0})
        self.assertIn('Ganho', grouped_plugins(REGISTRY, 'Gain')['Pré-processamento'])

    def test_missing_or_empty_input(self):
        plugin = REGISTRY['Ganho']({'ganho': 2.})
        for signal in (None, Signal1D()):
            with self.subTest(signal=signal), self.assertRaises(LocalizedError):
                plugin.funcao_executiva(signal)
