import unittest
import numpy as np
from scipy.signal import periodogram, welch
from signal1d import Signal1D
from modules import REGISTRY, ERRORS
from i18n import LocalizedError, tr, set_language
from model import Graph
from persistence import graph_to_dict, graph_from_dict

class PSDTests(unittest.TestCase):
    def setUp(self) -> None:
        self.fs = 1000.
        self.x = np.sin(2*np.pi*100*np.arange(5000)/self.fs)
        self.s = Signal1D(valores=self.x, intervalo=1/self.fs, inclinacao=2., offset=3.)

    def test_periodogram(self) -> None:
        y = REGISTRY['Periodograma']({}).funcao_executiva(self.s)
        f,p = periodogram(2*self.x+3, fs=self.fs, window='hann')
        np.testing.assert_allclose(y.valores,p)
        np.testing.assert_allclose(y.tempo,f)
        self.assertAlmostEqual(np.sum(y.valores)*y.intervalo,2.)
        self.assertEqual((y.dominio,y.unidade,y.inclinacao,y.offset),('frequencia','V²/Hz',1.,0.))
        self.assertAlmostEqual(y.tempo[np.argmax(y.valores)],100.)

    def test_welch(self) -> None:
        y = REGISTRY['PSD Welch']({}).funcao_executiva(self.s)
        f,p = welch(2*self.x+3,fs=self.fs,window='hann',nperseg=500,noverlap=250)
        np.testing.assert_allclose(y.valores,p)
        np.testing.assert_allclose(y.tempo,f)
        self.assertAlmostEqual(np.sum(y.valores)*y.intervalo,2.)

    def test_padding_and_short_signal(self) -> None:
        s=Signal1D(valores=[1,2,3], intervalo=.001)
        y=REGISTRY['PSD Welch']({'nfft_psd':8}).funcao_executiva(s)
        self.assertEqual(len(y.valores),5)
        self.assertEqual(y.intervalo,125.)

    def test_invalid(self) -> None:
        for kind, p in [('Periodograma',{'nfft_psd':4}),('PSD Welch',{'sobreposicao_psd':100}),('PSD Welch',{'duracao_segmento':0}),('Periodograma',{'tipo_janela':'bad'})]:
            with self.assertRaises(LocalizedError): REGISTRY[kind](p).funcao_executiva(self.s)
        for kind in ('Periodograma','PSD Welch'):
            for s in (Signal1D(valores=[1]),Signal1D(valores=[1,np.nan]),Signal1D(valores=[1,2],dominio='frequencia')):
                with self.assertRaises(LocalizedError): REGISTRY[kind]({}).funcao_executiva(s)

    def test_persistence_and_translation(self) -> None:
        g=Graph(); b=g.add('PSD Welch',0,0); b.params['duracao_segmento']=1.
        h=graph_from_dict(graph_to_dict(g)); self.assertEqual(h.blocks[b.id].params['duracao_segmento'],1.)
        self.assertNotIn('periodograma.py',ERRORS); self.assertNotIn('psd_welch.py',ERRORS)
        try:
            set_language('en'); self.assertEqual(tr('Periodograma'),'Periodogram'); self.assertEqual(tr('Sobreposição (%)'),'Overlap (%)')
        finally: set_language('pt')

if __name__=='__main__': unittest.main()
