import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from compiler import matter
from compiler.proposals import S, W


class MatterTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(__file__).resolve().parents[1]/'assets'
        self.data = matter.inventory(self.base)
        self.index = json.loads((self.base/matter.SOURCE/'assessment.json').read_text())

    def test_points_and_citations(self):
        rooms,_ = matter.check(self.base)
        totals = {}
        for key,room in rooms.items():
            node = ET.parse(self.base/'worksheets/matter'/f'{key}.xml')
            links = {s['url'] for s in room['sources']}
            for ref in node.findall('.//'+S+'assessment'):
                number = ref.get('id').rstrip('abcdef')
                totals[number] = totals.get(number,0)+int(ref.get('points'))
                for field,attr in [('promptPage','page'),('answerPage','key')]:
                    page = self.index[number][field]
                    self.assertEqual(int(ref.get(attr)),page)
                    self.assertIn(self.data['url']+f'#page={page}',links)
        self.assertEqual([totals[str(i)] for i in range(1,13)],[2,5,5,4,10,5,3,3,5,1,2,5])
        self.assertEqual(rooms['particles']['practice'][0][0]['answers'][0],self.index['10']['choices']['b'])

    def test_rock_key(self):
        files,_ = matter.generate(self.data,self.index)
        node = ET.fromstring(files['worksheets/matter/properties.xml'])
        prompt = node.find(".//"+W+"item[@id='2']").text
        self.assertNotIn('thermal',prompt)
        self.assertIn('electrical conductivity',prompt)

    def test_moved_weight(self):
        self.data['rooms'][1]['items'][1][1] += 1
        with self.assertRaisesRegex(ValueError,'weighting'):
            matter.generate(self.data,self.index)

    def test_missing_subpart(self):
        self.data['rooms'][2]['items'][0][0] = '5d'
        with self.assertRaisesRegex(ValueError,'coverage'):
            matter.generate(self.data,self.index)
