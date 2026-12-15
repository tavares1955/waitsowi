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

    def test_default_cutoffs(self):
        s = Signal1D()
        self.assertEqual(s.fc_pa, 20.0)
        self.assertEqual(s.fc_pb, 5000.0)
        save_signal(self.path, s)
        restored = load_signal(self.path)
        self.assertEqual(restored.fc_pa, 20.0)
        self.assertEqual(restored.fc_pb, 5000.0)

    def test_legacy_missing_acquisition_and_axis(self):
        s = Signal1D(valores=[1., 2., 3.], inclinacao=2., offset=3.)
        save_signal(self.path, s)
        with h5py.File(self.path, 'a') as f:
            for name in ('fc_pb', 'fc_pa', 'ganho_amplificador', 'inicio_eixo', 'unidade_eixo'):
                del f['signal1d'].attrs[name]
        original = self.path.read_bytes()
        r = load_signal(self.path)
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual(r.unidade_eixo, 's')
        self.assertEqual(r.inicio_eixo, 0.)
        np.testing.assert_array_equal(r.valores_calibrados, [5., 7., 9.])
        for name in ('fc_pb', 'fc_pa', 'ganho_amplificador'):
            self.assertTrue(np.isnan(getattr(r, name)))
        copy = self.path.with_name('copy.h5')
        save_signal(copy, r)
        restored = load_signal(copy)
        for name in ('fc_pb', 'fc_pa', 'ganho_amplificador'):
            self.assertTrue(np.isnan(getattr(restored, name)))

    def test_legacy_partial_metadata(self):
        save_signal(self.path, Signal1D(dominio='frequencia', fc_pb=20., fc_pa=5000., ganho_amplificador=42.))
        with h5py.File(self.path, 'a') as f:
            del f['signal1d'].attrs['fc_pb']
            del f['signal1d'].attrs['unidade_eixo']
        r = load_signal(self.path)
        self.assertTrue(np.isnan(r.fc_pb))
        self.assertEqual(r.fc_pa, 5000.)
        self.assertEqual(r.ganho_amplificador, 42.)
        self.assertEqual(r.unidade_eixo, 'Hz')

    def test_legacy_editor(self):
        from edita_hdf5 import EditorHDF5
        save_signal(self.path, Signal1D(fc_pa=float('nan'), fc_pb=float('nan')))
        with h5py.File(self.path, 'a') as f:
            del f['signal1d'].attrs['ganho_amplificador']
        editor = EditorHDF5(self.path)
        self.assertIsNone(editor.consultar('ganho_amplificador'))
        self.assertTrue(np.isnan(editor.consultar('fc_pa')))
        editor.atualizar('fc_pa', 'nan')
        self.assertEqual(editor.alterados, ())
        editor.atualizar('fc_pa', 20.)
        editor.atualizar('ganho_amplificador', 42.)
        editor.salvar()
        r = load_signal(self.path)
        self.assertEqual(r.fc_pa, 20.)
        self.assertEqual(r.ganho_amplificador, 42.)
        self.assertTrue(np.isnan(r.fc_pb))
        with self.assertRaises(ValueError):
            editor.atualizar('intervalo', 'nan')
        with self.assertRaises(ValueError):
            editor.atualizar('fc_pb', 'inf')

    def test_legacy_wavelet_origin(self):
        from plugins._wavelet import cwt, inversa
        s = Signal1D(valores=np.sin(2*np.pi*100*np.arange(1000)/1000))
        save_signal(self.path, cwt(s, 30, 200, 16, 1.5, 1.))
        with h5py.File(self.path, 'a') as f:
            for name in ('fc_pb', 'fc_pa', 'ganho_amplificador'):
                del f['signal2d/origem/signal1d'].attrs[name]
        r = inversa(load_signal(self.path))
        np.testing.assert_allclose(r.valores, s.valores, atol=1e-11)
        self.assertTrue(np.isnan(r.ganho_amplificador))

    def test_unknown_schema_rejected(self):
        save_signal(self.path, Signal1D())
        with h5py.File(self.path, 'a') as f:
            f.attrs['format_version'] = 999
        with self.assertRaises(LocalizedError):
            load_signal(self.path)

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
