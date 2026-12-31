import copy
from pathlib import Path
import unittest

import publish
from compiler import language_arts


class LanguageArtsTests(unittest.TestCase):
    base = Path(__file__).resolve().parents[1]/'assets'

    def setUp(self):
        self.books = {name:publish.equations(self.base,name=name) for name in
                      ('grammar','diagrams','punctuation','composition','argument','earnest')}

    def test_inventory_and_map(self):
        graph = language_arts.inventory(self.base)
        english = graph['en']
        self.assertEqual(set(english['foundations']['native']['courses']),{'grammar','diagrams','punctuation'})
        self.assertEqual(english['foundations']['esl']['courses'],[])
        self.assertEqual(set(english['advanced']['courses']),{'composition','argument','earnest'})
        self.assertTrue(all(b['instructionLanguage']==b['targetLanguage']=='en' for b in self.books.values()))
        output = publish.room_map(self.books)
        self.assertIn('English <span>25 rooms',output)
        self.assertIn('Advanced <span>10 rooms',output)
        for marker in ('data-pathway="esl"','data-target="es"','data-target="vi"'):
            self.assertNotIn(marker,output)

    def test_alternative_path_and_distinct_target(self):
        # Reuse the grammar fixture without creating any publishable ESL material.
        esl = copy.deepcopy(self.books['grammar'])
        esl.update(id='englishpractice',instructionLanguage='vi',entryPathway='esl')
        self.books['englishpractice'] = esl
        spanish = copy.deepcopy(self.books['grammar'])
        spanish.update(id='spanishpractice',instructionLanguage='es',targetLanguage='es')
        self.books['spanishpractice'] = spanish
        graph = language_arts.compile_paths(self.books)
        english = graph['en']
        for path in english['foundations'].values():
            self.assertEqual(path['provides'],english['advanced']['buildsOn'])
        self.assertNotEqual(graph['es']['advanced']['buildsOn'],english['advanced']['buildsOn'])
        self.assertEqual(english['foundations']['esl']['courses'],['englishpractice'])
        output = publish.room_map(self.books)
        self.assertIn('data-pathway="esl"',output)
        self.assertIn('data-target="es"',output)
        self.assertNotIn('data-target="vi"',output)
        for course in self.books:
            self.assertEqual(output.count(f'data-course="{course}"'),1)
        self.assertIn('Advanced <span>10 rooms',output)

    def test_invalid_routes(self):
        for name,change in [('grammar',dict(targetLanguage='fr')),
                            ('grammar',dict(instructionLanguage='')),
                            ('grammar',dict(entryPathway='')),
                            ('grammar',dict(targetLanguage='es',entryPathway='esl')),
                            ('composition',dict(entryPathway='native')),
                            ('composition',dict(stage='other'))]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                publish.room_map({name:{**self.books[name],**change}})
