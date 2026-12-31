import json
import unittest
from compiler.translations import extract, translate
import publish


class TranslationTests(unittest.TestCase):
    def setUp(self):
        self.book, _ = publish.placeholder(publish.ROOT/'assets', name='integers')
        self.catalog = json.loads((publish.ROOT/'assets/translations/integers.json').read_text())

    def test_review_catalog(self):
        self.assertEqual(extract(self.book, self.catalog), self.catalog)
        self.book['rooms']['models']['title'] = 'New wording'
        updated = extract(self.book, self.catalog)
        self.assertEqual(updated['New wording'], {'es':'', 'vi':''})
        self.assertEqual(updated[self.book['title']], self.catalog[self.book['title']])

    def test_variants(self):
        for lang in ('vi','es'):
            localized = translate(self.book, self.catalog, lang)
            for key, room in self.book['rooms'].items():
                variants = localized['rooms'][key]['questions']
                self.assertEqual(len(variants), 12)
                for prompts, sheet in zip(variants, room['sheets']):
                    self.assertEqual([p.split(' ',1)[1] for p in prompts],
                                     [item[0].removeprefix('Evaluate ') for item in sheet])

    def test_changed_source(self):
        self.book['rooms']['models']['example'] = 'An edited question'
        with self.assertRaisesRegex(ValueError,'missing translation'):
            translate(self.book, self.catalog, 'es')

    def test_missing_expression(self):
        self.catalog['Evaluate {expression}']['vi'] = 'Tính'
        with self.assertRaisesRegex(ValueError,'expected one expression'):
            translate(self.book, self.catalog, 'vi')

    def test_english_only(self):
        self.book['subject'] = 'Language Arts'
        with self.assertRaisesRegex(ValueError,'outside worksheet translation scope'):
            translate(self.book, self.catalog, 'vi')
