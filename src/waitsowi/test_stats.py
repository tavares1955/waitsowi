import unittest
import numpy as np
from pulse_stats import analyze, PulseStats
from signal1d import Signal1D
from model import Graph
from i18n import LocalizedError, EN

class StatsTests(unittest.TestCase):
    def test_known_intervals(self):
        x = np.zeros(100); x[[5,15,35,65,85]] = 2
        r = analyze(Signal1D(valores=x, intervalo=.001))
        np.testing.assert_allclose(r.intervals,[10,20,30,20])
        self.assertAlmostEqual(r.rows['Intervalo médio (ms)'],20)
        self.assertAlmostEqual(r.rows['Desvio padrão amostral (ms)'],np.std([10,20,30,20],ddof=1))
        self.assertAlmostEqual(r.rows['Variabilidade local (LV)'],1/9+2/25)
        self.assertEqual(r.rows['Amplitude interquartil (ms)'],5)
        self.assertTrue(all(k in EN for k in r.rows))
    def test_negative_and_biphasic(self):
        x=np.zeros(100); x[[10,40,70]]=-3; x[[11,41,71]]=2
        for polarity in (-1,0,1):
            r=analyze(Signal1D(valores=x),polarity=polarity,refractory_ms=3)
            np.testing.assert_allclose(r.intervals,[30,30])
            self.assertIsNone(r.rows['Assimetria (Skewness)'])
    def test_empty_detection(self):
        r=analyze(Signal1D(valores=np.zeros(20)))
        self.assertEqual(r.rows['Pulsos detectados'],0)
        self.assertIsNone(r.rows['Intervalo médio (ms)'])
    def test_invalid(self):
        with self.assertRaises(LocalizedError): analyze(Signal1D(valores=[0,np.nan,0]))
        with self.assertRaises(LocalizedError): analyze(Signal1D(valores=[0,1,0]),threshold=0)
    def test_graph(self):
        g=Graph(); a=g.add('Gerador de pulsos',0,0); b=g.add('Estatísticas de pulsos',0,0)
        g.connect(a.id,b.id,0); out=[]; g.execute(a.id,lambda s,m:out.append(s))
        self.assertIsInstance(out[0],PulseStats)
        self.assertGreater(out[0].indices.size,1)
