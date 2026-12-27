from pathlib import Path
import unittest

import publish
import verify
from scripts.classics import compile_books, GUIDES

BASE = Path(__file__).resolve().parents[1]/'assets'


class ClassicTests(unittest.TestCase):
    def test_regeneration(self):
        catalog, files = compile_books()
        self.assertEqual([len(b['entries']) for b in catalog.values()], [21,100,168,1,12,6,6,3,3])
        for name, content in files.items():
            self.assertEqual((BASE/name).read_text(),content,name)

    def test_readings_and_routes(self):
        practice = {name: publish.equations(BASE,name=name) for name in GUIDES}
        for name,book in practice.items():
            self.assertGreaterEqual(verify.explore(name,book),len(book['rooms']))
            self.assertEqual(book['rooms'][book['entry']]['prerequisites'], [])
            labels = [int(r['lesson'].split()[1]) for r in book['rooms'].values()]
            self.assertEqual(labels,sorted(labels))
            self.assertEqual(labels[0],{'diagrams':20,'punctuation':18,'strategy':20,'setup':18,'execute':18,'integration':17}.get(name,1))
        html = publish.readings(BASE,practice)
        self.assertEqual(html.count('map.html#learner/'),sum(len(b['rooms']) for b in practice.values()))
        practice['grammar']['rooms']['diagram']['url'] = 'https://www.gutenberg.org/'
        with self.assertRaisesRegex(ValueError,'Reading mismatch'):
            publish.readings(BASE,practice)
