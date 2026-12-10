import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
from model import Graph, CATALOG
from persistence import graph_to_dict, graph_from_dict, load_graph, save_graph
from i18n import LocalizedError, set_language
from signal1d import Signal1D


class PersistenceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.graph = Graph()
        self.a = self.graph.add('Gerador senoidal', 50, 80)
        self.b = self.graph.add('Ganho', 400, 120)
        self.c = self.graph.add('Visualizador', 800, 60)
        self.b.params['ganho'] = 3.5
        self.edge = self.graph.connect(self.a.id, self.b.id, 0)
        self.edge.c1 = (123.5, -40)
        self.edge.c2 = (-80, 30)
        self.graph.connect(self.b.id, self.c.id, 0)

    def test_roundtrip_and_execution(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'diagrama.json'
            save_graph(self.graph, path)
            recovered = load_graph(path)
            self.assertEqual(graph_to_dict(self.graph), graph_to_dict(recovered))
            self.assertEqual(recovered.edges[self.edge.id].points(recovered.blocks), self.edge.points(self.graph.blocks))
            out: list[Signal1D] = []
            recovered.execute(self.a.id, lambda s, m: out.append(s))
            np.testing.assert_allclose(out[0].valores, 3.5*np.sin(2*np.pi*10*np.arange(1000)/1000), atol=1e-12)

    def test_all_catalog_and_language(self) -> None:
        g = Graph()
        try:
            set_language('en')
            for kind in CATALOG:
                g = Graph()
                g.add(kind, 20, 40)
                data = graph_to_dict(g)
                self.assertEqual(graph_to_dict(graph_from_dict(data)), data)
        finally:
            set_language('pt')

    def test_buffers_not_saved(self) -> None:
        self.graph.buffers[self.b.id] = {0: Signal1D(valores=np.array([1.]))}
        recovered = graph_from_dict(graph_to_dict(self.graph))
        self.assertEqual(recovered.buffers, {})

    def test_invalid(self) -> None:
        original = graph_to_dict(self.graph)
        variants = []
        for field, value in [('version', 99), ('format', 'other')]:
            d = copy.deepcopy(original); d[field] = value; variants.append(d)
        for field, value in [('x', float('nan')), ('params', {'bad': 3})]:
            d = copy.deepcopy(original); d['blocks'][0][field] = value; variants.append(d)
        for field, value in [('target', 'unknown'), ('input_index', 9), ('c1', [1]), ('source', self.c.id)]:
            d = copy.deepcopy(original); d['connections'][0][field] = value; variants.append(d)
        d = copy.deepcopy(original); d['blocks'].append(d['blocks'][0]); variants.append(d)
        d = copy.deepcopy(original); d['connections'].append(d['connections'][0]); variants.append(d)
        for data in variants:
            with self.subTest(data=data), self.assertRaises(LocalizedError):
                graph_from_dict(data)
        self.assertEqual(graph_to_dict(self.graph), original)

    def test_cycle_and_occupied_input(self) -> None:
        g = Graph(); a = g.add('Ganho', 0, 0); b = g.add('Ganho', 0, 0)
        g.connect(a.id, b.id, 0)
        data = graph_to_dict(g)
        data['connections'].append({'id':'extra','source':b.id,'target':a.id,'input_index':0,'c1':None,'c2':None})
        with self.assertRaises(LocalizedError): graph_from_dict(data)
        data = graph_to_dict(g)
        data['connections'].append({**data['connections'][0], 'id':'extra'})
        with self.assertRaises(LocalizedError): graph_from_dict(data)

    def test_failed_save_preserves_previous_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'programa.json'
            save_graph(self.graph, path)
            before = path.read_bytes()
            self.b.params['ganho'] = 10.
            with patch('persistence.os.replace', side_effect=OSError('simulated failure')):
                with self.assertRaises(OSError): save_graph(self.graph, path)
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(list(Path(directory).iterdir()), [path])

    def test_bad_json(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'bad.json'
            path.write_text('{bad', encoding='utf-8')
            with self.assertRaises(json.JSONDecodeError): load_graph(path)

    def test_empty_diagram(self) -> None:
        self.assertEqual(graph_to_dict(graph_from_dict(graph_to_dict(Graph()))), graph_to_dict(Graph()))

if __name__ == '__main__': unittest.main()
