import unittest
from library_catalog import grouped_plugins
from module_api import ModuleBase
from i18n import set_language

class Example(ModuleBase):
    kind = 'Média móvel'
    category = 'Filtros digitais'
    keywords = ('smooth',)
    def funcao_executiva(self, entrada=None, *outras, viewer=None):
        return entrada

class Legacy(Example):
    kind = 'Legacy'
    category = 'Não classificados'

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.registry = {c.kind: c for c in (Example, Legacy)}
        self.addCleanup(set_language, 'pt')

    def test_bilingual_accent_and_keywords(self):
        for query in ('media movel', 'moving average', 'smooth filtros', 'digital filters'):
            self.assertEqual(grouped_plugins(self.registry, query), {'Filtros digitais': ['Média móvel']})
        set_language('en')
        self.assertEqual(grouped_plugins(self.registry, 'média'), {'Filtros digitais': ['Média móvel']})

    def test_legacy_and_empty(self):
        self.assertIn('Não classificados', grouped_plugins(self.registry))
        self.assertEqual(grouped_plugins(self.registry, 'xyzxyz'), {})

    def test_dynamic_registry(self):
        self.registry.pop('Legacy')
        self.assertNotIn('Não classificados', grouped_plugins(self.registry))
