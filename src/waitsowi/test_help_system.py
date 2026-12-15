import unittest
from unittest.mock import patch
from help_system import available_topics, read_topic, module_topic, PAGES
from i18n import get_language, set_language
from modules import REGISTRY

class HelpTests(unittest.TestCase):
    def test_coverage(self):
        for lang in ('pt','en'):
            keys = dict(available_topics(lang))
            for topic in PAGES:
                self.assertIn(topic, keys)
            for cls in REGISTRY.values():
                self.assertIn(module_topic(cls), keys)
    def test_language(self):
        previous = get_language()
        try:
            set_language('pt')
            self.assertTrue(read_topic('modulos/energia_acumulada').startswith('# Energia Acumulada'))
            set_language('en')
            self.assertTrue(read_topic('modulos/energia_acumulada').startswith('# Cumulative Energy'))
        finally:
            set_language(previous)
    def test_invalid_path(self):
        for topic in ('../version','/etc/passwd','modulos/../../version'):
            with self.assertRaises(ValueError): read_topic(topic,'pt')
        with self.assertRaises(ValueError): read_topic('index','xx')
    def test_missing(self):
        with self.assertRaises(FileNotFoundError): read_topic('modulos/nonexistent','en')
    def test_custom_id(self):
        class Custom: HELP_ID = 'modulos/custom'
        self.assertEqual(module_topic(Custom),'modulos/custom')
