import re
import unittest
from pathlib import Path

import publish
from compiler.algebra_drills import bank, compile_links


class AlgebraDrills(unittest.TestCase):
    def test_every_link_and_sequence_family(self):
        base = Path(__file__).resolve().parents[1]/'assets'
        _, books, _, _ = publish.edition(base, publish.ROOM_ALLOWLIST)
        cards, reverse, coverage = compile_links(base, books)
        self.assertEqual(len(coverage), 46 * 3)
        self.assertTrue(all(reverse.values()))
        for course in books.values():
            if not course.get('tranche', '').startswith('AlgI-'):
                continue
            for room in course['rooms'].values():
                for seed, sheet in enumerate(room['sheets']):
                    links = room['practiceSets'][seed] if 'practiceSets' in room else room['practice']
                    self.assertEqual(len(links), len(sheet))
                    for item, link in zip(sheet, links):
                        self.assertIn(link.removeprefix('review/'), cards)
                        if link in ('geometric','arithmetic'):
                            self.assertEqual(link=='geometric', 'cells' in item[0])
                        if link in ('family','arithmetic_family') and 'practiceSets' in room:
                            self.assertEqual(link=='family', 'geometric' in item[1])

    def test_keys_and_diagrams(self):
        cards = bank()
        for family, deck in cards.items():
            self.assertEqual(len(deck), 8, family)
            for item in deck:
                self.assertTrue(item['hint'] and item['work'])
                self.assertEqual(len(set(item['answers'])), 4)
        for item in cards['symmetry']:
            curve = item['graph']['plots'][0]
            self.assertEqual(item['answers'][0], f"x = {curve['h']}")
        for item in cards['residual']:
            x,y = map(int, re.search(r'\((\d+), (\d+)\)', item['prompt']).groups())
            self.assertEqual(int(item['answers'][0]), y-(2*x+5))
        for item in cards['feasible']:
            x,y,c,d = map(int, re.findall(r'\d+',item['prompt'].replace('2x','xx')))
            label = {(True,True):'Both',(True,False):'First only',(False,True):'Second only',(False,False):'Neither'}
            self.assertEqual(item['answers'][0],label[x+y<c, 2*x-y<=d])
        for item in cards['remainder']:
            b,c,d = map(int, re.findall('[0-9]+',item['prompt']))
            self.assertEqual(int(item['answers'][0]), d*d-b*d+c)
        for item in cards['breakeven']:
            a,b,c,d = map(int, re.findall('[0-9]+',item['prompt']))
            correct = [int(m) for m in item['answers'] if a+b*int(m)==c+d*int(m)]
            self.assertEqual(correct, [int(item['answers'][0])])
