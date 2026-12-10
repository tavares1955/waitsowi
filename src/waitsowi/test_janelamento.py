import unittest
import numpy as np
from scipy.signal.windows import get_window
from plugins.janelamento import Plugin, JANELAS, gera_janela
from signal1d import Signal1D
from i18n import LocalizedError, EN
from model import Graph
from persistence import graph_to_dict, graph_from_dict

class TestJanelamento(unittest.TestCase):
    def test_all_windows(self) -> None:
        x = Signal1D(valores=np.ones(128))
        for tipo in JANELAS:
            for periodic in (0,1):
                with self.subTest(tipo=tipo, periodic=periodic):
                    p = Plugin.defaults | {'tipo_janela':tipo, 'periodica':periodic}
                    y = Plugin(p).funcao_executiva(x)
                    self.assertEqual(y.numero_amostras,128)
                    self.assertTrue(np.all(np.isfinite(y.valores)))
                    np.testing.assert_array_equal(x.valores,np.ones(128))
        np.testing.assert_allclose(gera_janela(128,Plugin.defaults),get_window('hann',128))

    def test_normalizations(self) -> None:
        x = Signal1D(valores=np.ones(128))
        for modo in ('amplitude','potencia','energia'):
            y=Plugin(Plugin.defaults | {'normalizacao':modo}).funcao_executiva(x).valores
            if modo=='amplitude': self.assertAlmostEqual(float(y.mean()),1.)
            else: self.assertAlmostEqual(float(np.mean(y*y)),1.)
        x=Signal1D(valores=np.arange(128,dtype=float))
        y=Plugin(Plugin.defaults | {'normalizacao':'energia'}).funcao_executiva(x)
        self.assertAlmostEqual(float(np.linalg.norm(y.valores)),float(np.linalg.norm(x.valores)))

    def test_calibration(self) -> None:
        x=Signal1D(valores=np.arange(32,dtype=float),inclinacao=2.,offset=3.,identificacao='teste')
        y=Plugin(Plugin.defaults).funcao_executiva(x)
        np.testing.assert_allclose(y.valores_calibrados,x.valores_calibrados*get_window('hann',32))
        self.assertEqual(y.identificacao,x.identificacao)
        self.assertEqual(y.intervalo,x.intervalo)
        self.assertEqual(y.offset,0.)
        self.assertEqual(y.inclinacao,1.)

    def test_invalid(self) -> None:
        for tipo,key,val in [('tukey','alpha',1.1),('kaiser','beta',-1),('gaussian','sigma_relativo',0),('chebwin','atenuacao_db',20),('dpss','nw',100)]:
            with self.subTest(tipo=tipo), self.assertRaises(LocalizedError):
                Plugin(Plugin.defaults | {'tipo_janela':tipo,key:val}).funcao_executiva(Signal1D(valores=np.ones(32)))
        with self.assertRaises(LocalizedError):
            Plugin(Plugin.defaults).funcao_executiva(Signal1D())
        with self.assertRaises(LocalizedError):
            Plugin(Plugin.defaults).funcao_executiva(Signal1D(valores=np.ones(32),dominio='frequencia'))

    def test_cancel_and_save(self) -> None:
        p=Plugin(Plugin.defaults.copy())
        self.assertFalse(p.config(lambda kind,params: None))
        self.assertEqual(p.params,Plugin.defaults)
        self.assertTrue(p.config(lambda kind,params: params | {'tipo_janela':'tukey','alpha':0.5}))
        self.assertEqual(p.params['alpha'],0.5)

    def test_persistence(self) -> None:
        g=Graph(); b=g.add('Janelamento',0,0)
        b.params.update({'tipo_janela':'kaiser','beta':8.0})
        restored=graph_from_dict(graph_to_dict(g))
        self.assertEqual(restored.blocks[b.id].params,b.params)

    def test_translations(self) -> None:
        self.assertEqual(EN['Janelamento'],'Windowing')
        for name in JANELAS.values(): self.assertIn(name,EN)
