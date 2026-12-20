"""Headless metadata editor, graph integration and dialog callback tests."""
from dataclasses import fields, replace
from datetime import date
from pathlib import Path
import importlib.util
import tempfile
import types
import unittest
from unittest.mock import patch

import numpy as np
from i18n import LocalizedError, get_language, set_language, tr
from signal1d import Signal1D
from plugins._signal1d_editor import EDITABLE, READONLY, snapshots, apply_metadata, parse_metadata
from plugins.editor_signal1d import Plugin
from model import Graph
from modules import REGISTRY
from persistence import graph_to_dict, graph_from_dict, load_graph
from library_catalog import grouped_plugins


class EditorTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_language, get_language())
        set_language('pt')
        self.signal = Signal1D(valores=[1, -2, np.nan, np.inf],
            intervalo=.025, fc_pb=float('nan'), fc_pa=30, ganho_amplificador=float('nan'),
            identificacao='Registro', data_aquisicao=date(2026, 2, 1))
        self.plugin = Plugin({})

    def test_field_coverage_and_no_samples(self):
        editable, readonly = snapshots(self.signal)
        self.assertEqual(set(EDITABLE), {f.name for f in fields(Signal1D)}-{'valores','intervalo'})
        self.assertEqual(set(editable), set(EDITABLE))
        self.assertEqual(set(readonly), set(READONLY))
        self.assertEqual(readonly['numero_amostras'], '4')
        self.assertEqual(float(readonly['intervalo']), .025)
        self.assertEqual(float(readonly['frequencia_amostragem']), 40)
        self.assertEqual(float(readonly['frequencia_nyquist']), 20)
        self.assertEqual(float(readonly['duracao']), .1)
        self.assertTrue(all(isinstance(v,str) for v in (*editable.values(),*readonly.values())))
        for s in (replace(self.signal,dominio='frequencia',unidade_eixo='Hz'),
                  replace(self.signal,unidade_eixo='ms')):
            _, ro = snapshots(s)
            self.assertEqual(ro['frequencia_amostragem'],tr('Não se aplica'))
        self.assertNotIn('valores',editable)
        self.assertNotIn('valores',readonly)

    def test_all_fields_update_and_preservation(self):
        edits = dict(versao='2', dominio='deslocamento', resolucao='16', fc_pb='500',
            fc_pa='20,5', inicio_eixo='-2.5', unidade_eixo='ms', inclinacao='-2',
            offset='4.5', unidade='mV', ganho_amplificador='nan',
            data_aquisicao='20/12/2026', local_aquisicao='Lago',
            identificacao='Peixe', pesquisador='Roberto', campo1='a\nb', campo2='b',
            campo3='c')
        self.assertEqual(set(edits),set(EDITABLE))
        original = self.signal.valores.copy()
        out = self.plugin.funcao_executiva(self.signal, metadata_editor=lambda _,__: edits)
        expected = parse_metadata(edits)
        for k, v in expected.items():
            if isinstance(v,float) and np.isnan(v): self.assertTrue(np.isnan(getattr(out,k)))
            else: self.assertEqual(getattr(out,k),v)
        self.assertEqual(out.intervalo,self.signal.intervalo)
        self.assertEqual(out.frequencia_amostragem,self.signal.frequencia_amostragem)
        self.assertEqual(out.numero_amostras,self.signal.numero_amostras)
        np.testing.assert_array_equal(out.valores,original)
        np.testing.assert_array_equal(self.signal.valores,original)
        self.assertFalse(np.shares_memory(out.valores,self.signal.valores))
        self.assertEqual(self.signal.identificacao,'Registro')
        self.assertEqual(self.signal.data_aquisicao,date(2026,2,1))

    def test_cancel_and_missing_callback(self):
        def cancel(editable, readonly):
            editable['identificacao']='Não salvar'
            readonly['intervalo']='1'
            return None
        out=self.plugin.funcao_executiva(self.signal,metadata_editor=cancel)
        self.assertIs(out,self.signal)
        self.assertEqual(out.identificacao,'Registro')
        self.assertEqual(out.intervalo,.025)
        with self.assertRaises(LocalizedError): self.plugin.funcao_executiva(self.signal)
        with self.assertRaises(LocalizedError): self.plugin.funcao_executiva(None,metadata_editor=cancel)
        empty=Signal1D()
        self.assertEqual(self.plugin.funcao_executiva(empty,metadata_editor=lambda e,r:e).numero_amostras,0)

    def test_validation(self):
        editable,_=snapshots(self.signal)
        for key,value in [('intervalo','1'),('valores','123'),('numero_amostras','999'),
                          ('versao','0'),('resolucao','2.5'),('fc_pb','-1'),
                          ('fc_pa','inf'),('inclinacao','nan'),('offset','inf'),
                          ('inicio_eixo','invalid'),('data_aquisicao','2026-02-30'),
                          ('campo1','\x00')]:
            with self.subTest(key=key), self.assertRaises(LocalizedError):
                apply_metadata(self.signal,editable | {key:value})
        missing=editable.copy(); del missing['campo1']
        with self.assertRaises(LocalizedError): apply_metadata(self.signal,missing)
        set_language('en')
        with self.assertRaisesRegex(LocalizedError,'Invalid value in field'):
            parse_metadata(editable | {'resolucao':'0'})
        self.assertEqual(tr('Editor Signal1D'),'Signal1D Editor')
        self.assertEqual(tr('Atualizar'),'Update')

    def test_graph_branch_and_json(self):
        graph=load_graph(Path(__file__).resolve().parents[2]/'exemplos/editor_signal1d.json')
        graph=graph_from_dict(graph_to_dict(graph))
        self.assertEqual(grouped_plugins(REGISTRY,'signal1d editor'),
                         {'Pré-processamento':['Editor Signal1D']})
        source=next(b for b in graph.blocks.values() if b.inputs==0)
        # Additional branch must not receive metadata changes.
        original_view=graph.add('Visualizador',0,0)
        graph.connect(source.id,original_view.id,0)
        output=[]
        def edit(e,r):
            self.assertEqual(r['numero_amostras'],'1000')
            return e | {'identificacao':'Editado','inclinacao':'2'}
        graph.execute(source.id,lambda s,m:output.append(s),metadata_editor=edit)
        self.assertEqual(len(output),2)
        changed=next(s for s in output if s.identificacao=='Editado')
        original=next(s for s in output if s.identificacao!='Editado')
        np.testing.assert_array_equal(changed.valores,original.valores)
        self.assertEqual(changed.intervalo,original.intervalo)
        self.assertEqual(changed.inclinacao,2)
        self.assertEqual(original.inclinacao,1)
        output.clear()
        graph.execute(source.id,lambda s,m:output.append(s),metadata_editor=lambda e,r:None)
        self.assertEqual(len(output),2)
        self.assertTrue(all(s.identificacao!='Editado' for s in output))
        self.assertEqual(next(b for b in graph.blocks.values() if b.kind=='Editor Signal1D').params,{})

    @unittest.skipUnless(importlib.util.find_spec('h5py'), 'h5py not installed')
    def test_hdf5_roundtrip(self):
        from plugins._hdf5 import save_signal, load_signal
        e,_=snapshots(self.signal)
        out=apply_metadata(self.signal,e | {'identificacao':'Novo','versao':'2'})
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'edited.h5'
            save_signal(path,out)
            r=load_signal(path)
            self.assertEqual(r.identificacao,'Novo')
            self.assertEqual(r.versao,2)
            self.assertEqual(r.intervalo,self.signal.intervalo)
            np.testing.assert_array_equal(r.valores,self.signal.valores)
            self.assertTrue(np.isnan(r.fc_pb))


class DialogTests(unittest.TestCase):
    def test_buttons_and_validation_without_gui(self):
        # Minimal widget doubles exercise the form's callbacks without a display.
        from importlib.util import spec_from_file_location, module_from_spec
        path=Path(__file__).parent/'plugins/_signal1d_editor_dialog.py'
        form_spec=spec_from_file_location('test_editor_dialog_impl',path)
        mod=module_from_spec(form_spec)
        buttons={}; entries=[]; textboxes=[]; windows=[]
        class Widget:
            def __init__(self,*args,**kwargs):
                self.value=''; self.closed=False; self.state=None
            def grid(self,**kwargs): pass
            def grid_columnconfigure(self,*args,**kwargs): pass
            def grid_rowconfigure(self,*args,**kwargs): pass
            def title(self,*args): pass
            def transient(self,*args): pass
            def geometry(self,*args): pass
            def minsize(self,*args): pass
            def protocol(self,*args): pass
            def bind(self,*args): pass
            def wait_visibility(self): pass
            def grab_set(self): pass
            def destroy(self): self.closed=True
            def insert(self,index,text): self.value=text
            def get(self,*args): return self.value
            def configure(self,**kwargs):
                if 'state' in kwargs: self.state=kwargs['state']
        def window(*a,**kw):
            w=Widget(); windows.append(w); return w
        def entry(*a,**kw):
            w=Widget(); entries.append(w); return w
        def textbox(*a,**kw):
            w=Widget(); textboxes.append(w); return w
        def button(*a,**kw):
            buttons[kw['text']]=kw['command']; return Widget()
        fake=types.SimpleNamespace(CTkToplevel=window, CTkLabel=Widget,
            CTkScrollableFrame=Widget, CTkEntry=entry, CTkTextbox=textbox,
            CTkFrame=Widget, CTkButton=button, CTkFont=lambda **kw: None)
        class Parent:
            def winfo_screenwidth(self): return 1200
            def winfo_screenheight(self): return 900
            def wait_window(self, w):
                self.action(w)
        with patch.dict('sys.modules',{'customtkinter':fake}):
            form_spec.loader.exec_module(mod)
        editable,readonly=snapshots(Signal1D(valores=[1,2]))
        old=get_language(); set_language('pt'); self.addCleanup(set_language,old)
        parent=Parent()
        def update(w):
            self.assertTrue(all(e.state=='disabled' for e in entries[:len(READONLY)]))
            # First editable entry is metadata version.
            entries[len(READONLY)].value='0'
            buttons['Atualizar'](); self.assertFalse(w.closed)
            entries[len(READONLY)].value='3'
            buttons['Atualizar'](); self.assertTrue(w.closed)
        parent.action=update
        result=mod.edit_metadata(parent,editable,readonly)
        self.assertEqual(result['versao'],'3')
        parent.action=lambda w: (buttons['Cancelar'](),self.assertTrue(w.closed))
        self.assertIsNone(mod.edit_metadata(parent,editable,readonly))


if __name__=='__main__': unittest.main()
