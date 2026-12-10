import tempfile
import unittest
from datetime import date
from dataclasses import fields
from pathlib import Path
from unittest.mock import patch
import h5py
import numpy as np
from signal1d import Signal1D
from model import Graph
from plugins._hdf5 import save_signal, load_signal
from i18n import LocalizedError

class HDF5Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'sinal.h5'

    def test_roundtrip(self):
        s = Signal1D(valores=[1., -2., np.nan, np.inf], dominio='frequencia',
            resolucao=16, intervalo=.125, fc_pb=3.5, fc_pa=123.5,
            inclinacao=2.5, offset=-3., unidade='µV', ganho_amplificador=50.,
            data_aquisicao=date(2025, 5, 1), local_aquisicao='São Paulo',
            identificacao='A1', pesquisador='José', campo1='α', campo2='β', campo3='γ')
        save_signal(self.path, s)
        r = load_signal(self.path)
        for field in fields(s):
            if field.name == 'valores': np.testing.assert_array_equal(r.valores, s.valores)
            else: self.assertEqual(getattr(r, field.name), getattr(s, field.name))
        np.testing.assert_array_equal(r.valores_calibrados, s.valores_calibrados)

    def test_graph(self):
        g = Graph()
        a = g.add('Gerador senoidal', 0, 0)
        b = g.add('Salva HDF5', 0, 0)
        b.params['arquivo'] = str(self.path)
        g.connect(a.id, b.id, 0)
        g.execute(a.id, lambda s,m: None)
        c = g.add('Lê HDF5', 0, 0)
        c.params['arquivo'] = str(self.path)
        d = g.add('Visualizador', 0, 0)
        g.connect(c.id, d.id, 0)
        out = []
        g.execute(c.id, lambda s,m: out.append(s))
        np.testing.assert_allclose(out[0].valores, np.sin(2*np.pi*10*np.arange(1000)/1000), atol=1e-12)

    def test_empty(self):
        save_signal(self.path, Signal1D())
        self.assertEqual(load_signal(self.path).numero_amostras, 0)

    def test_invalid(self):
        with h5py.File(self.path, 'w'): pass
        with self.assertRaises(LocalizedError): load_signal(self.path)
        save_signal(self.path, Signal1D())
        with h5py.File(self.path, 'a') as f: del f['signal1d'].attrs['intervalo']
        with self.assertRaises(LocalizedError): load_signal(self.path)

    def test_atomic(self):
        save_signal(self.path, Signal1D(valores=[1]))
        with patch('plugins._hdf5.os.replace', side_effect=OSError('test')):
            with self.assertRaises(OSError): save_signal(self.path, Signal1D(valores=[2]))
        np.testing.assert_array_equal(load_signal(self.path).valores, [1])
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])
