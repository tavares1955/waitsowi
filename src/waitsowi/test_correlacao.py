import unittest
import tempfile
from pathlib import Path
import numpy as np
import h5py
from signal1d import Signal1D
from plugins.correlacao import Plugin
from plugins.autocorrelacao import Plugin as Auto
from plugins._hdf5 import save_signal, load_signal
from model import Graph
from i18n import LocalizedError

class CorrelationTests(unittest.TestCase):
    def test_raw_unequal(self):
        a=Signal1D(valores=[0,0,2,0], intervalo=.01)
        b=Signal1D(valores=[1,0], intervalo=.01)
        r=Plugin({'metodo':'bruta','remover_media':0}).funcao_executiva(a,b)
        np.testing.assert_allclose(r.valores,np.correlate(a.valores,b.valores,'full'))
        np.testing.assert_allclose(r.eixo,[-.01,0,.01,.02,.03])
        self.assertAlmostEqual(r.eixo[np.argmax(r.valores)],.02)
    def test_auto(self):
        a=Signal1D(valores=np.sin(np.arange(100)*.2))
        r=Auto({}).funcao_executiva(a)
        self.assertAlmostEqual(r.valores[99],1)
        np.testing.assert_allclose(r.valores,r.valores[::-1],atol=1e-12)
        r=Auto({'lags_positivos':1,'lag_maximo':.01}).funcao_executiva(a)
        self.assertEqual(r.numero_amostras,11)
    def test_local(self):
        a=Signal1D(valores=[1,2,3,4,5]); b=Signal1D(valores=[3,5,7])
        r=Plugin({'metodo':'pearson_local','remover_media':0}).funcao_executiva(a,b)
        self.assertTrue(np.isnan(r.valores[0])); self.assertAlmostEqual(r.valores[2],1)
    def test_graph(self):
        g=Graph(); a,b,c,d=[g.add(k,0,0) for k in ('Gerador senoidal','Gerador senoidal','Correlação','Visualizador')]
        g.connect(a.id,c.id,0);g.connect(b.id,c.id,1);g.connect(c.id,d.id,0)
        out=[]; g.execute(b.id,lambda s,m:out.append(s)); self.assertEqual(g.correlation_status(c.id),'waiting'); self.assertFalse(out)
        g.execute(a.id,lambda s,m:out.append(s)); self.assertEqual(g.correlation_status(c.id),'normal');self.assertEqual(len(out),1)
    def test_hdf(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.h5'; s=Signal1D(valores=[1,2],dominio='deslocamento',inicio_eixo=-1)
            save_signal(p,s); np.testing.assert_array_equal(load_signal(p).eixo,s.eixo)
            save_signal(p,Signal1D(valores=[1],dominio='frequencia'))
            with h5py.File(p,'a') as f:
                for k in ('inicio_eixo','unidade_eixo'): del f['signal1d'].attrs[k]
            self.assertEqual(load_signal(p).unidade_eixo,'Hz')
    def test_incompatible(self):
        with self.assertRaises(LocalizedError): Plugin({}).funcao_executiva(Signal1D(valores=[1,2]),Signal1D(valores=[1,2],intervalo=.2))
