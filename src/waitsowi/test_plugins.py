import tempfile
import shutil
import unittest
from pathlib import Path
import numpy as np
from modules import discover, PLUGIN_DIR, CATALOG, ERRORS
from model import Graph
from persistence import graph_to_dict, graph_from_dict
from signal1d import Signal1D
from i18n import LocalizedError

class PluginTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        for p in PLUGIN_DIR.glob('*.py'): shutil.copy(p, self.dir)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(discover)

    def test_remove_restore_and_roundtrip(self):
        g=Graph(); a,b,c=[g.add(k,0,0) for k in ('Gerador senoidal','Ganho','Visualizador')]
        b.params['ganho']=3.
        g.connect(a.id,b.id,0); g.connect(b.id,c.id,0)
        data=graph_to_dict(g)
        (self.dir/'ganho.py').unlink(); discover(self.dir)
        self.assertNotIn('Ganho', CATALOG)
        recovered=graph_from_dict(data)
        self.assertTrue(recovered.blocks[b.id].is_stub)
        self.assertEqual(recovered.blocks[b.id].label,'Nenhum processamento')
        self.assertEqual(graph_to_dict(recovered),data)
        out=[]; recovered.execute(a.id,lambda s,m:out.append(s))
        np.testing.assert_allclose(out[0].valores,np.sin(2*np.pi*10*np.arange(1000)/1000),atol=1e-12)
        shutil.copy(PLUGIN_DIR/'ganho.py', self.dir); discover(self.dir)
        recovered.blocks[b.id].refresh_plugin()
        self.assertFalse(recovered.blocks[b.id].is_stub)
        out=[]; recovered.execute(a.id,lambda s,m:out.append(s))
        np.testing.assert_allclose(out[0].valores,3*np.sin(2*np.pi*10*np.arange(1000)/1000),atol=1e-12)

    def test_new_and_broken(self):
        (self.dir/'novo.py').write_text('from module_api import ModuleBase\nclass Plugin(ModuleBase):\n    kind="Novo"\n    def funcao_executiva(self, entrada=None, *outras, viewer=None): return entrada\n')
        (self.dir/'broken.py').write_text('!bad syntax')
        discover(self.dir)
        self.assertIn('Novo',CATALOG); self.assertIn('broken.py',ERRORS)
        b=Graph().add('Novo',0,0); s=Signal1D(valores=[1,2]); self.assertIs(b.funcao_executiva(s),s)

    def test_legacy_missing_multi_source_sink(self):
        g=Graph(); a,b,c=[g.add(k,0,0) for k in ('Gerador senoidal','Somador','Visualizador')]
        g.connect(a.id,b.id,0); g.connect(b.id,c.id,0)
        data=graph_to_dict(g); data['version']=1
        for row in data['blocks']: row.pop('inputs'); row.pop('has_output')
        for name in ('somador','visualizador'): (self.dir/(name+'.py')).unlink()
        discover(self.dir); h=graph_from_dict(data)
        self.assertEqual(h.blocks[b.id].inputs,2); self.assertFalse(h.blocks[c.id].has_output)
        h.execute(a.id,lambda s,m:self.fail('missing viewer should not display'))
        s=Signal1D(valores=[1,2],inclinacao=2,offset=3)
        self.assertIs(h.blocks[b.id].funcao_executiva(s),s)
        (self.dir/'senoidal.py').unlink(); discover(self.dir)
        h=graph_from_dict(data)
        with self.assertRaises(LocalizedError): h.execute(a.id,lambda s,m:None)

if __name__=='__main__': unittest.main()
