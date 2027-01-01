import json
from pathlib import Path
import unittest

from compiler import earth


class EarthTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(__file__).resolve().parents[1]/'assets'
        root = self.base/earth.SOURCE
        self.data = json.loads((root/'earth.json').read_text())
        self.index = json.loads((root/'earth-index.json').read_text())

    def test_course_and_sources(self):
        rooms,_ = earth.check(self.base)
        pages = {(book,n):reason for book,n,reason in earth.audit(self.data)}
        self.assertEqual(len(pages),1464)
        self.assertEqual(len(rooms),14)
        for i,r in enumerate(self.data['rooms']):
            key = r['id']
            self.assertEqual('practice' in rooms[key],i>=4)
            self.assertEqual(len(r['items']),3)
            for code,n,_ in r['refs']:
                self.assertIn(key,pages[code,n])
                url = self.data['documents'][code]['url']+f'#page={n}'
                self.assertIn(url,[ref['url'] for ref in rooms[key]['sources']])

    def test_measurement_drift(self):
        for key,column in [('everest',2),('mitchell',0),('risk',1)]:
            with self.subTest(key=key):
                original = self.index['tables'][key][column]
                self.index['tables'][key][column]='wrong'
                with self.assertRaisesRegex(ValueError,'measurement drift'):
                    earth.generate(self.data,self.index)
                self.index['tables'][key][column]=original

    def test_missing_guide(self):
        self.data['rooms'][0]['refs'].pop()
        with self.assertRaisesRegex(ValueError,'evidence and guide'):
            earth.generate(self.data,self.index)

    def test_mountain_units(self):
        rooms={r['id']:r for r in self.data['rooms']}
        for key,factor,expected in [('everest',1000,10700),('mitchell',10,-40)]:
            r=rooms[key]
            uplift,erosion=[float(row[1]) for row in r['table'][1:]]
            self.assertAlmostEqual((uplift-erosion)*factor,expected)
        self.assertIn('10.7 m.',rooms['everest']['items'][2][1])
        self.assertIn('−40 mm',rooms['mitchell']['items'][2][1])
