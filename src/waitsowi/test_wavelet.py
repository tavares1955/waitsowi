import tempfile
import unittest
from pathlib import Path
from dataclasses import fields
import numpy as np
from signal1d import Signal1D
from signal2d import Signal2D
from plugins._wavelet import cwt, inversa, potencia
from plugins._hdf5 import save_signal, load_signal
from model import Graph
from i18n import LocalizedError

class WaveletTests(unittest.TestCase):
    def test_inverse_and_hdf5(self) -> None:
        for n in (1000,1001):
            t=np.arange(n)/1000
            x=2+np.sin(2*np.pi*100*t)+.3*np.cos(2*np.pi*450*t)+.1*np.random.default_rng(42).normal(size=n)
            s=Signal1D(valores=x,inclinacao=2.5,offset=-3.,identificacao='Peixe',unidade='mV')
            w=cwt(s,30,200,64,1.5,1.)
            self.assertEqual(w.origem.numero_amostras,0)
            with tempfile.TemporaryDirectory() as d:
                path=Path(d)/'signal.h5'; save_signal(path,w); r=load_signal(path)
                self.assertIsInstance(r,Signal2D)
                for name in ('valores','residual','frequencias','escalas'):
                    np.testing.assert_array_equal(getattr(w,name),getattr(r,name))
                result=inversa(r)
                np.testing.assert_allclose(result.valores,x,atol=1e-11)
                for f in fields(s):
                    if f.name!='valores': self.assertEqual(getattr(result,f.name),getattr(s,f.name))
    def test_frequency_and_power(self) -> None:
        t=np.arange(2000)/1000
        s=Signal1D(valores=np.sin(2*np.pi*100*t))
        w=cwt(s,20,250,128,1.5,1.)
        peak=w.frequencias[np.argmax(np.mean(abs(w.valores)**2,axis=1))]
        self.assertLess(abs(peak-100),10)
        p=potencia(w,80,120)
        self.assertTrue(np.all(p.valores>=0)); self.assertEqual(p.numero_amostras,s.numero_amostras)
        self.assertGreater(p.valores.mean(),potencia(w,150,220).valores.mean()*10)
    def test_graph(self) -> None:
        g=Graph(); a,b,c,d,e=[g.add(k,0,0) for k in ('Gerador senoidal','Wavelet CWT','Visualiza escalograma','Reconstrói wavelet','Visualizador')]
        for x,y in ((a,b),(b,c),(b,d),(d,e)): g.connect(x.id,y.id,0)
        out=[]; g.execute(a.id,lambda s,m:out.append(s))
        self.assertIsInstance(out[0],Signal2D)
        np.testing.assert_allclose(out[1].valores,np.sin(2*np.pi*10*np.arange(1000)/1000),atol=1e-11)
    def test_invalid(self) -> None:
        with self.assertRaises(LocalizedError): cwt(Signal1D(valores=[1,2]),10,600,32,1.5,1.)

if __name__=='__main__': unittest.main()
