import unittest
import numpy as np
from model import Graph
from signal1d import Signal1D
from signal2d import Signal2D
from plugins._wavelet import cwt
from i18n import LocalizedError

class Tests(unittest.TestCase):
    def test_chain(self) -> None:
        g = Graph()
        a,b,c = [g.add(k,0,0) for k in ('Gerador senoidal','Ganho','Visualizador')]
        g.connect(a.id,b.id,0); g.connect(b.id,c.id,0)
        out: list[Signal1D] = []
        g.execute(a.id, lambda s,m: out.append(s))
        np.testing.assert_allclose(out[0].valores,2*np.sin(2*np.pi*10*np.arange(1000)/1000),atol=1e-12)
    def test_two_inputs(self) -> None:
        g=Graph()
        a,b,c,d=[g.add(k,0,0) for k in ('Gerador senoidal','Gerador senoidal','Somador','Visualizador')]
        g.connect(a.id,c.id,0); g.connect(b.id,c.id,1); g.connect(c.id,d.id,0)
        out: list[Signal1D]=[]
        g.execute(a.id,lambda s,m:out.append(s)); self.assertEqual(len(out),0)
        g.execute(b.id,lambda s,m:out.append(s)); self.assertEqual(len(out),1)
    def test_cycle(self) -> None:
        g=Graph(); a=g.add('Ganho',0,0); b=g.add('Offset',0,0)
        g.connect(a.id,b.id,0)
        with self.assertRaises(LocalizedError): g.connect(b.id,a.id,0)
    def test_catalog(self) -> None:
        from model import CATALOG
        from modules import DEFAULTS
        src=Signal1D(valores=np.sin(np.arange(1000)*.1))
        for k,n in CATALOG.items():
            if 'arquivo' in DEFAULTS[k]: continue  # File I/O uses dedicated fixture tests.
            b=Graph().add(k,0,0)
            entrada = cwt(src,10,250,32,1.5,1.) if k in ('Potência wavelet','Reconstrói wavelet','Visualiza escalograma') else src
            if k in ('Estatísticas de eventos', 'Análise de intervalos entre eventos'):
                from plugins.detecta_eventos import Plugin
                markers = Plugin(Plugin.defaults).funcao_executiva(src)
                args = [src, markers] if n == 2 else [markers]
            else:
                args = [entrada]*n
            if b._plugin.kind == 'Sonificar':
                from unittest.mock import patch
                plugin_globals = (
                    b._plugin.funcao_executiva.__func__.__globals__
                )
                playback = plugin_globals['PLAYBACK']
                with patch.object(playback, 'play') as play:
                    result = b.funcao_executiva(*args, viewer=lambda s: None)
                play.assert_called_once()
            elif k == 'Editor Signal1D':
                result = b.funcao_executiva(*args, metadata_editor=lambda fields, readonly: None)
            else:
                result = b.funcao_executiva(*args, viewer=lambda s: None)
            if k=='Wavelet CWT': self.assertIsInstance(result,Signal2D)
            elif not b.has_output: self.assertIsNone(result)
            else: self.assertIsInstance(result,Signal1D)

if __name__=='__main__': unittest.main()
