import re
import unittest
from unittest.mock import patch
from pathlib import Path
from zipfile import ZipFile

import publish
from compiler import thompson_reader as reader
from compiler.thompson_index import check, outline

BASE = Path(__file__).resolve().parents[1]/'assets'


class ReaderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.practice = {name:publish.equations(BASE,name=name) for name in
                        ('calculus','integration','strategy','setup','execute')}
        cls.files = reader.render(BASE,cls.practice)

    def test_every_reading_has_local_media_and_links(self):
        files = self.files
        with ZipFile(reader.ARCHIVE) as z:
            self.assertEqual(files['thompson/'+reader.BOOK],z.read(reader.BOOK))
        for key,s in outline().items():
            body = files[f'thompson/{key}.html']
            for src in re.findall('(?:src|href)="([^"]+)"',body):
                if src.startswith(('#','../')):
                    continue
                self.assertTrue('thompson/'+src.split('#')[0] in files,src)
            if s['skill']:
                self.assertIn('('+key.split('-')[1]+')',body)
                self.assertIn('class="prompt"',body)
        self.assertIn('Find the differential coefficients of',files['thompson/III-9.html'])
        self.assertNotIn('Find the differential coefficients of',files['thompson/III-6.html'])
        self.assertIn('id="p2"',files['thompson/substitute.html'])

    def test_room_links(self):
        for course,book in self.practice.items():
            for key,node in book['rooms'].items():
                self.assertIn(f'map.html#learner/{course}/{key}',self.files[node['reading']['url']])
        self.assertEqual(self.practice['setup']['rooms']['fractions']['focus'],'integratefractions')
        self.assertEqual(self.practice['calculus']['rooms']['inverse']['focus'],'inverse')
        node = self.practice['setup']['rooms']['fractions']
        with patch.dict(node,focus='XIX-9'):
            with self.assertRaisesRegex(ValueError,'source mismatch'):
                check(BASE,self.practice)
