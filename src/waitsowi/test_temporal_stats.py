import unittest
import numpy as np
from dataclasses import replace
from signal1d import Signal1D
from temporal_stats import statistics, window_statistics, detect, event_statistics, interval_statistics
from model import Graph
from modules import REGISTRY
from library_catalog import grouped_plugins
from persistence import graph_to_dict, graph_from_dict
from i18n import EN, tr, set_language, LocalizedError
from pulse_stats import PulseStats

class TemporalTests(unittest.TestCase):
    def test_global_calibration(self):
        s = Signal1D(valores=[0,1,2], inclinacao=2, offset=1, unidade='mV')
        r = statistics(s)
        self.assertEqual(r.rows['Média'], 3.)
        self.assertAlmostEqual(r.rows['Variância populacional'], 8/3)
        self.assertAlmostEqual(r.rows['RMS'], np.sqrt(35/3))
        self.assertEqual(r.rows['Amplitude pico a pico'], 4.)
        self.assertIsNone(r.rows['Excesso de curtose (Kurtosis)'])
        self.assertTrue(all(k in EN for k in r.rows))
        self.assertEqual(r.unit, 'mV')
        self.assertIsNone(statistics(Signal1D(valores=np.sin(2*np.pi*np.arange(100)/100))).rows['Coeficiente de variação (%)'])

    def test_window_axis_and_units(self):
        s = Signal1D(valores=np.arange(8), intervalo=.1, inicio_eixo=10., inclinacao=2, offset=1, unidade='mV')
        r = window_statistics(s, .4, .2, 0)
        np.testing.assert_allclose(r.valores, [4,8,12])
        np.testing.assert_allclose(r.eixo, [10.15,10.35,10.55])
        self.assertEqual((r.inclinacao,r.offset,r.unidade),(1.,0.,'mV'))
        v=window_statistics(s,.4,.4,2)
        np.testing.assert_allclose(v.valores,[5,5])
        self.assertEqual(v.unidade,'(mV)²')
        a=window_statistics(s,.1,.1,10)
        self.assertTrue(np.isnan(a.valores).all())

    def test_sine_and_crossings(self):
        t=np.arange(1000)*.001
        s=Signal1D(valores=np.cos(2*np.pi*10*t), intervalo=.001, inicio_eixo=12)
        m=detect(s,0,1,.2,.1,10,0)
        np.testing.assert_array_equal(np.flatnonzero(m.valores),np.arange(100,1000,100))
        r=interval_statistics(m)
        np.testing.assert_allclose(r.intervals,100)
        self.assertEqual(r.rows['Eventos detectados'],9)
        self.assertAlmostEqual(r.rows['Frequência pelo intervalo médio (Hz)'],10)
        self.assertAlmostEqual(r.rows['Variabilidade local (LV)'],0)
        for method in [1,2]:
            m=detect(s,method,1,.2,.1,10,0)
            self.assertEqual(np.count_nonzero(m.valores),10)
            np.testing.assert_allclose(interval_statistics(m).intervals,100,atol=1.)
        self.assertEqual(m.inicio_eixo,12)
        self.assertEqual(m.unidade,'1')

    def test_events_calibrated_and_empty(self):
        s=Signal1D(valores=[0,2,0,4,0], intervalo=.01, inclinacao=-2, offset=1, unidade='mV')
        m=detect(s,0,-1,.1,.1,0,0)
        r=event_statistics(s,m)
        self.assertEqual(r.rows['Eventos detectados'],2)
        self.assertEqual(r.rows['Média'],-5)
        self.assertEqual(r.rows['Taxa de eventos (Hz)'],40)
        empty=replace(m,valores=np.zeros(5))
        self.assertIsNone(event_statistics(s,empty).rows['Média'])
        self.assertIsNone(interval_statistics(empty).rows['Intervalo médio (ms)'])
        one=replace(m,valores=[0,1,0,0,0])
        self.assertEqual(interval_statistics(one).intervals.size,0)

    def test_hdf5_outputs(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from plugins._hdf5 import save_signal, load_signal
        s=Signal1D(valores=[0,1,0,2,0,3,0], intervalo=.01, inicio_eixo=5.)
        outputs=[detect(s,0,1,.1,.1,0,0), window_statistics(s,.03,.02,4)]
        with TemporaryDirectory() as tmp:
            for output in outputs:
                path=Path(tmp)/'output.h5'
                save_signal(path,output)
                r=load_signal(path)
                np.testing.assert_array_equal(r.valores,output.valores)
                np.testing.assert_allclose(r.eixo,output.eixo)
                self.assertEqual(r.unidade,output.unidade)
            save_signal(path,outputs[0])
            np.testing.assert_allclose(interval_statistics(load_signal(path)).intervals,[20,20])

    def test_refractory(self):
        s=Signal1D(valores=[-1,1,-1,1,-1,1], intervalo=.001)
        m=detect(s,1,1,.2,.1,4,0)
        np.testing.assert_array_equal(np.flatnonzero(m.valores),[1,5])

    def test_invalid(self):
        s=Signal1D(valores=[1,2,3])
        for a in [None, replace(s,dominio='frequencia'), replace(s,valores=[1,np.nan]), replace(s,valores=[])]:
            with self.assertRaises(LocalizedError): statistics(a)
        for duration,hop,index in [(0,1,0),(1,1,0),(.001,0,0),(.001,.001,99)]:
            with self.assertRaises(LocalizedError): window_statistics(s,duration,hop,index)
        with self.assertRaises(LocalizedError): detect(s,9,1,.2,.1,0,0)
        with self.assertRaises(LocalizedError): interval_statistics(s)
        with self.assertRaises(LocalizedError): event_statistics(s,replace(s,valores=[0,1,0],unidade='1',inicio_eixo=1))

    def test_catalog_and_legacy(self):
        order=['Estatísticas temporais','Estatísticas por janelamento','Detecção de eventos',
               'Estatísticas de eventos','Análise de intervalos entre eventos','Energia Acumulada',
               'Potência móvel','Correlação','Autocorrelação']
        self.addCleanup(set_language,'pt')
        for lang in ['pt','en']:
            set_language(lang)
            groups=grouped_plugins(REGISTRY)
            self.assertEqual(groups['Análise temporal'],order)
            self.assertNotIn('Correlação',groups)
            self.assertNotIn('Estatística',groups)
            self.assertNotIn('Estatísticas de pulsos',sum(groups.values(),[]))
            for query in ('cross-correlation','cross correlation','correlação cruzada'):
                self.assertIn('Correlação',grouped_plugins(REGISTRY,query)['Análise temporal'])
        set_language('pt')
        self.assertEqual(tr('Correlação'),'Correlação cruzada')
        g=Graph(); a=g.add('Gerador de pulsos',0,0); b=g.add('Estatísticas de pulsos',0,0)
        g.connect(a.id,b.id,0)
        data=graph_to_dict(g); h=graph_from_dict(data)
        self.assertEqual(graph_to_dict(h),data)
        out=[]; h.execute(a.id,lambda s,m:out.append(s))
        self.assertIsInstance(out[0],PulseStats)

    def test_graph_new_chain_roundtrip(self):
        g=Graph()
        src,det,stats,ipi,window,view = [g.add(k,0,0) for k in (
            'Gerador senoidal','Detecção de eventos','Estatísticas de eventos',
            'Análise de intervalos entre eventos','Estatísticas por janelamento','Visualizador')]
        g.connect(src.id,det.id,0)
        g.connect(src.id,stats.id,0)
        g.connect(det.id,stats.id,1)
        g.connect(det.id,ipi.id,0)
        g.connect(src.id,window.id,0)
        g.connect(window.id,view.id,0)
        data=graph_to_dict(g); h=graph_from_dict(data)
        self.assertEqual(data,graph_to_dict(h))
        out=[]; h.execute(src.id,lambda s,m:out.append(s))
        self.assertEqual(len(out),3)
        self.assertTrue(any(getattr(r,'title','')=='Estatísticas de eventos' for r in out))
        self.assertTrue(any(getattr(r,'title','')=='Análise de intervalos entre eventos' for r in out))

if __name__=='__main__': unittest.main()
