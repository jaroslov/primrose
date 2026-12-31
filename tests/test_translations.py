import re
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


class MathTranslationTests(unittest.TestCase):
    def test_notation_and_ratio_slots(self):
        from compiler.math_languages import render
        catalog = {'Solve {0}.': {'vi': 'Giải {0}.'},
                   'Use {0} and {1}.': {'es': 'Usa {0} y {1}.'}}
        self.assertEqual(render('Solve −2(x+3)≤4.', catalog, 'vi'), 'Giải −2(x+3)≤4.')
        self.assertEqual(render('Use {aDouble} and {b}.', catalog, 'es'), 'Usa {aDouble} y {b}.')
        self.assertEqual(render('∫ (6x² + 3) dx', {}, 'es'), '∫ (6x² + 3) dx')

    def test_invalid_slots_and_missing_text(self):
        from compiler.math_languages import render
        for value in ('', 'Usa {1} y {0}', 'Usa {0} y {0}', 'Usa {0} y {1} + 7'):
            with self.assertRaisesRegex(ValueError, 'math translation'):
                render('Use 4 and 5.', {'Use {0} and {1}.':{'es':value}}, 'es')

    def test_drill_distractor_collision(self):
        from compiler.math_languages import localize
        card = dict(prompt='1 + 2', answers=['Both','Neither','3','4'], hint='1', work='2')
        catalog = {key:dict(vi='Cả hai') for key in ['Both','Neither']}
        with self.assertRaisesRegex(ValueError, 'duplicate vi'):
            localize({}, {}, {'demo':[card]}, catalog, 'vi')


class SubjectTranslationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = publish.ROOT/'assets'
        books = publish.edition(base, publish.ROOM_ALLOWLIST)[2]
        cls.books = {n:c for n,c in books.items() if c.get('subject') in ('Science','Social Studies')}
        cls.catalogs = {n:json.loads((base/'translations'/(n+'.json')).read_text()) for n in cls.books}

    def test_complete_catalogs_and_practice(self):
        for name,book in self.books.items():
            catalog = self.catalogs[name]
            self.assertEqual(extract(book,catalog),catalog)
            for lang in ('es','vi'):
                course=translate(book,catalog,lang)
                for key,room in book['rooms'].items():
                    fields=course['rooms'][key]
                    for sheet,questions in zip(room['sheets'],fields['questions']):
                        self.assertEqual(len(sheet),len(questions))
                        if name.startswith('ushistory'):
                            for item,answer in zip(sheet,questions):
                                labels=[line[:4] for line in item[0].splitlines()[1:]]
                                self.assertIn(len(labels),(4,5,6))
                                self.assertEqual([line[:4] for line in answer.splitlines()[1:]],labels)
                    for source,localized in zip(room.get('practice',[]),fields.get('practice',[])):
                        if not source:
                            self.assertIsNone(localized)
                            continue
                        self.assertEqual(len(source),len(localized))
                        if name.startswith('ushistory'):
                            for a,b in zip(source,localized):
                                self.assertEqual(b['answers'],[catalog[x][lang] for x in a['answers']])
                                self.assertEqual(b['work'],b['answers'][0])

    def test_physics_parameters(self):
        book=self.books['motion']
        catalog=self.catalogs['motion']
        for lang in ('es','vi'):
            course=translate(book,catalog,lang)
            for key,room in book['rooms'].items():
                for variant,questions in zip(room['sheets'],course['rooms'][key]['questions']):
                    for item,prompt in zip(variant,questions):
                        self.assertEqual(re.findall(r'\d+\s*(?:km|m/s|m|s)\b',item[0]),
                                         re.findall(r'\d+\s*(?:km|m/s|m|s)\b',prompt))
        key=next(k for k in catalog if '{1}' in k)
        broken={**catalog,key:{'vi':catalog[key]['vi'].replace('{1}','{0}')}}
        with self.assertRaisesRegex(ValueError,'slots'):
            translate(book,broken,'vi')

    def test_lost_selection_count(self):
        catalog=self.catalogs['ushistorycolonies']
        key=next(k for k in catalog if 'Select the three' in k)
        broken={**catalog,key:{'vi':catalog[key]['vi'].replace('ba đáp án','hai đáp án')}}
        with self.assertRaisesRegex(ValueError,'selection count'):
            translate(self.books['ushistorycolonies'],broken,'vi')

    def test_changed_date_rejected(self):
        catalog=self.catalogs['ushistoryprimary']
        key=next(k for k in catalog if '1773' in k)
        broken={**catalog,key:{'es':catalog[key]['es'].replace('1773','1774')}}
        with self.assertRaisesRegex(ValueError,'changed numbers'):
            translate(self.books['ushistoryprimary'],broken,'es')
