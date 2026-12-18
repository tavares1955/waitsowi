"""Regression tests with synthetic local records; no network or display."""
from datetime import date
import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import wfdb

from i18n import LocalizedError, set_language, tr
from library_catalog import grouped_plugins
from model import Graph
from modules import REGISTRY, ERRORS
from persistence import graph_from_dict, graph_to_dict
from plugins._hdf5 import load_signal, save_signal
from plugins.le_wfdb import Plugin


class WFDBTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='waitsowi wfdb ')
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.path = self.folder / 'synthetic.hea'
        # Independent handcrafted WFDB 16-bit multiplexed record with unequal gains.
        self.path.write_text(
            'synthetic 2 250 4 12:00:00 07/05/2020\n'
            'synthetic.dat 16 200(100)/mV 12 0 100 0 0 ECG\n'
            'synthetic.dat 16 10(-20)/uV 16 0 -20 0 0 EMG\n',
            encoding='ascii')
        np.array([[100, -20], [300, -10], [-100, 0], [500, -30]],
                 dtype='<i2').tofile(self.folder / 'synthetic.dat')

    def read(self, **params):
        return Plugin({**Plugin.defaults, 'arquivo': str(self.path), **params}).funcao_executiva()

    def test_calibration_and_metadata(self):
        first = self.read()
        second = self.read(canal=1)
        np.testing.assert_allclose(first.valores_calibrados, [0, 1, -1, 2])
        np.testing.assert_allclose(second.valores_calibrados, [0, 1, 2, -1])
        self.assertEqual((first.unidade, second.unidade), ('mV', 'uV'))
        self.assertEqual((first.resolucao, second.resolucao), (12, 16))
        self.assertEqual((first.inclinacao, first.offset), (1, 0))
        self.assertEqual(first.data_aquisicao, date(2020, 5, 7))
        self.assertEqual(first.identificacao, 'synthetic: ECG')
        self.assertEqual(first.dominio, 'tempo')
        self.assertEqual(first.unidade_eixo, 's')
        self.assertEqual(first.frequencia_amostragem, 250)
        self.assertTrue(all(np.isnan(getattr(first, k)) for k in
                            ('fc_pa', 'fc_pb', 'ganho_amplificador')))
        meta = json.loads(second.campo2)
        self.assertEqual((meta['channel'], meta['adc_gain'], meta['baseline']), (1, 10, -20))

    def test_range_and_basename(self):
        s = self.read(arquivo=str(self.path.with_suffix('')), canal=1,
                      quadro_inicial=1, quadro_final=3)
        np.testing.assert_array_equal(s.valores, [1, 2])
        np.testing.assert_allclose(s.eixo, [0.004, 0.008])
        self.assertEqual(s.duracao, 0.008)
        np.testing.assert_array_equal(self.read(quadro_inicial=3).valores, [2])

    def test_format_212(self):
        # Independent packed 12-bit pairs: (-1, 256), (-2047, 2047).
        self.path.write_text('synthetic 1 360 4\nsynthetic.dat 212 1(0)/mV 12 0\n')
        (self.folder / 'synthetic.dat').write_bytes(bytes([255, 31, 0, 1, 120, 255]))
        s = self.read()
        np.testing.assert_array_equal(s.valores, [-1, 256, -2047, 2047])
        self.assertEqual(s.data_aquisicao, date.min)
        self.assertIsNone(json.loads(s.campo2)['base_date'])

    def test_expanded_samples_per_frame(self):
        self.path.write_text('synthetic 2 100 2\n'
                             'synthetic.dat 16x2 1(0)/mV 16 0\n'
                             'synthetic.dat 16 1(0)/mV 16 0\n')
        np.array([1, 2, 10, 3, 4, 20], dtype='<i2').tofile(self.folder / 'synthetic.dat')
        s = self.read()
        np.testing.assert_array_equal(s.valores, [1, 2, 3, 4])
        self.assertEqual(s.frequencia_amostragem, 200)
        np.testing.assert_allclose(s.eixo, [0, .005, .01, .015])
        np.testing.assert_array_equal(self.read(canal=1).valores, [10, 20])
        s = self.read(quadro_inicial=1)
        np.testing.assert_allclose(s.eixo, [.01, .015])

    def test_separate_files_and_wfdb_writer(self):
        # A standard wfdb-generated record complements the independent fixtures.
        wfdb.wrsamp('written', fs=125, units=['mV', 'mV'], sig_name=['A', 'B'],
                    d_signal=np.array([[2, 6], [4, 8], [6, 10]]),
                    fmt=['16', '212'], adc_gain=[2., 2.], baseline=[0, 0],
                    write_dir=str(self.folder))
        s = self.read(arquivo=str(self.folder / 'written.hea'), canal=1)
        np.testing.assert_allclose(s.valores, [3, 4, 5])

    def test_validation(self):
        for params in ({'arquivo': ''}, {'arquivo': str(self.folder/'missing.hea')},
                       {'canal': -1}, {'canal': 2}, {'canal': 0.5},
                       {'quadro_inicial': -1}, {'quadro_inicial': 4},
                       {'quadro_inicial': 2, 'quadro_final': 2}, {'quadro_final': 5},
                       {'quadro_final': -1}, {'quadro_inicial': 1.5}):
            with self.subTest(params=params), self.assertRaises(LocalizedError):
                self.read(**params)
        (self.folder / 'synthetic.dat').unlink()
        with self.assertRaises(LocalizedError):
            self.read()

    def test_missing_sample(self):
        np.array([[100, -20], [-32768, -10], [-100, 0], [500, -30]],
                 dtype='<i2').tofile(self.folder / 'synthetic.dat')
        with self.assertRaisesRegex(LocalizedError, 'amostras ausentes'):
            self.read()
        np.testing.assert_array_equal(self.read(quadro_final=1).valores, [0])

    def test_multisegment_rejected(self):
        self.path.write_text('synthetic/2 1 250 4\npart1 2\npart2 2\n')
        with self.assertRaisesRegex(LocalizedError, 'multissegmento'):
            self.read()

    def test_discovery_help_translation_and_graph_hdf5(self):
        self.assertNotIn('le_wfdb.py', ERRORS)
        cls = REGISTRY['Lê WFDB']
        self.assertEqual((cls.inputs, cls.has_output), (0, True))
        self.assertIn(cls.kind, grouped_plugins(REGISTRY, 'physionet')['Entrada e saída'])
        set_language('en')
        self.addCleanup(set_language, 'pt')
        self.assertEqual(tr(cls.kind), 'Read WFDB')
        self.assertIn(cls.kind, grouped_plugins(REGISTRY, 'read wfdb')['Entrada e saída'])
        with self.assertRaisesRegex(LocalizedError, 'Invalid channel'):
            self.read(canal=2)
        g = Graph()
        source = g.add(cls.kind, 0, 0)
        source.params.update({'arquivo': str(self.path), 'canal': 1, 'quadro_inicial': 1})
        view = g.add('Visualizador', 0, 0)
        g.connect(source.id, view.id, 0)
        h = graph_from_dict(graph_to_dict(g))
        received = []
        h.execute(source.id, lambda signal, mode: received.append(signal))
        self.assertEqual(len(received), 1)
        s = received[0]
        np.testing.assert_array_equal(s.valores, [1, 2, -1])
        out = self.folder / 'export.h5'
        save_signal(out, s)
        r = load_signal(out)
        np.testing.assert_array_equal(r.valores, s.valores)
        np.testing.assert_array_equal(r.eixo, s.eixo)
        self.assertEqual(r.campo2, s.campo2)
        self.assertEqual(r.unidade, 'uV')


if __name__ == '__main__':
    unittest.main()
