import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from compiler import civics


class CivicsTests(unittest.TestCase):
    def setUp(self):
        self.base=Path(__file__).resolve().parents[1]/'assets'
        root=self.base/civics.SOURCE
        self.data=json.loads((root/'review.json').read_text())
        self.entries=json.loads((root/'index.json').read_text())

    def test_two_editions(self):
        audit=list(civics.audit(self.data,self.entries))
        self.assertEqual(len({(role,page) for role,page,_ in audit}),352)
        self.assertEqual(len(audit),352)
        self.assertEqual({e['unit'] for e in self.entries},{1,2,3,4,5})
        self.assertEqual(sum('room' in e for e in self.entries),49)
        self.assertIn(('student',41,'pillars passage'),audit)
        self.assertIn(('teacher',33,'articles Q3'),audit)
        self.assertIn(('student',29,'articles Q3'),audit)

    def test_key_links(self):
        rooms,_=civics.check(self.base)
        self.assertEqual(list(rooms),[r['id'] for r in self.data['rooms']])
        for key,room in rooms.items():
            sheet=ET.parse(self.base/'worksheets/civics'/f'{key}.xml')
            self.assertEqual(len(sheet.findall('.//{*}item')),3)
            refs=sheet.findall('.//{*}assessment')
            self.assertEqual(len(refs),3)
            for ref in refs:
                self.assertEqual(int(ref.get('key'))-int(ref.get('page')),4)
                for attr,role in [('key','teacher'),('page','student')]:
                    target=self.data['documents'][role]['url']+'#page='+ref.get(attr)
                    self.assertTrue(any(s['url']==target and 'Q'+ref.get('id') in s['label']
                                        for s in room['sources']))

    def test_practice_uses_previous_sources(self):
        rooms,_=civics.check(self.base)
        titles=[]
        for r in self.data['rooms']:
            room=rooms[r['id']]
            if len(titles)<4:
                self.assertNotIn('practice',room)
            else:
                for deck in room['practice']:
                    self.assertEqual({card['answers'][0] for card in deck},set(titles[-4:]))
                    for card in deck:
                        self.assertEqual(set(card['answers']),set(titles[-4:]))
            titles.append(r['title'])

    def test_tables(self):
        rooms,_=civics.check(self.base)
        tables={key:r['evidenceTable'] for key,r in rooms.items() if 'evidenceTable' in r}
        self.assertEqual(set(tables),{'bills','privacy','turnout'})
        for key,table in tables.items():
            sheet=ET.parse(self.base/'worksheets/civics'/f'{key}.xml')
            self.assertEqual([[cell.text for cell in row] for row in sheet.find('{*}table')],table)
        next(r for r in self.data['rooms'] if 'table' in r)['table'][1].pop()
        with self.assertRaisesRegex(ValueError,'incomplete table'):
            civics.generate(self.data,self.entries)

    def test_missing_room(self):
        self.data['rooms'].pop()
        with self.assertRaisesRegex(ValueError,'coverage'):
            civics.generate(self.data,self.entries)

    def test_wrong_key(self):
        self.entries[0]['questions'][0]['key']='wrong answer'
        with self.assertRaisesRegex(ValueError,'question or key'):
            civics.generate(self.data,self.entries)

    def test_wrong_page(self):
        self.data['rooms'][1]['items'][0]['page']=15
        with self.assertRaisesRegex(ValueError,'question or key'):
            civics.generate(self.data,self.entries)

    def test_gap_in_deferred_material(self):
        self.entries[0]["end"]-=1
        with self.assertRaisesRegex(ValueError,'missing document or page'):
            civics.generate(self.data,self.entries)
