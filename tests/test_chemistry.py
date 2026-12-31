import json
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from compiler import chemistry
from compiler.translations import translate


class ChemistryTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(__file__).resolve().parents[1]/'assets'
        root = self.base/chemistry.SOURCE
        self.data = json.loads((root/'chemistry.json').read_text())
        self.fields = json.loads((root/'chemistry-fields.json').read_text())

    def test_coverage(self):
        audit = list(chemistry.audit(self.data))
        self.assertEqual(len(audit),566)
        self.assertEqual(len({(code,p) for code,p,_ in audit}),566)
        self.assertIn('different temperatures',dict(((c,p),v) for c,p,v in audit)['SWP',23])
        rooms,_ = chemistry.check(self.base)
        self.assertEqual(len(rooms),9)
        for key,room in rooms.items():
            sheet = ET.parse(self.base/'worksheets/chemistry'/f'{key}.xml')
            self.assertEqual(len(sheet.findall('.//{*}item')),3)
            refs = sheet.findall('.//{*}assessment')
            self.assertEqual(len(refs),3)
            for ref in refs:
                self.assertTrue(any(link['url'].endswith('#page='+ref.get('key')) and
                                    'Q'+ref.get('id') in link['label'] for link in room['sources']))
            table = [[c.text for c in row] for row in sheet.find('{*}table')]
            self.assertEqual(table,room['evidenceTable'])
        self.assertEqual([r[1] for r in rooms['powder']['evidenceTable'][1:]],['2.20','1.66','1.70'])

    def test_atom_counts(self):
        rooms,_ = chemistry.check(self.base)
        counts = {'H₂O':1,'NaHCO₃':3,'C₆H₈O₇':7,'Na₃C₆H₅O₇':7,'NaNO₃':3,'NH₄NO₃':3,
                  'CaN₂O₆':6,'CaSO₄':4,'CO₂':2}
        seen = set()
        for room in rooms.values():
            for deck in room.get('practice',[]):
                for card in deck:
                    formula = card['prompt'].split()[-1].rstrip('?')
                    seen.add(formula)
                    self.assertEqual(len(set(card['answers'])),4)
                    self.assertEqual(int(card['answers'][0]),counts[formula])
        self.assertEqual(seen,set(counts))

    def test_changed_data_needs_key_review(self):
        self.fields['unknownDensity']='1.66'
        with self.assertRaisesRegex(ValueError,'review source fields'):
            chemistry.generate(self.data,self.fields)

    def test_uncited_formula(self):
        self.data['rooms'][3]['table'][1][1]='{ammonium}'
        with self.assertRaisesRegex(ValueError,'uncited data'):
            chemistry.generate(self.data,self.fields)

    def test_broken_table(self):
        self.data['rooms'][0]['table'][1].pop()
        with self.assertRaisesRegex(ValueError,'incomplete table'):
            chemistry.generate(self.data,self.fields)

    def test_broken_key(self):
        self.data['rooms'][0]['keyPages'][1]=316
        with self.assertRaisesRegex(ValueError,'question key'):
            chemistry.generate(self.data,self.fields)

    def test_formula_drift(self):
        cat = json.loads((self.base/'translations/chemistry.json').read_text())
        text = self.data['rooms'][5]['context']
        cat[text]['es']=cat[text]['es'].replace('NaHCO₃','NaHCO₂')
        with self.assertRaisesRegex(ValueError,'Changed chemistry data'):
            translate(dict(id='chemistry',subject='Science',rooms={},title=text),cat,'es')
