from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

import publish
from compiler import integration as it, thompson_index as index
from compiler.proposals import S

BASE = Path(__file__).resolve().parents[1]/'assets'


class ParallelPractice(unittest.TestCase):
    def test_same_problems_independent_marks(self):
        books = {name:publish.equations(BASE,name=name) for name in it.STAGES}
        for seed in range(12):
            selection,setup,execution = [b['rooms']['mixed']['sheets'][seed] for b in books.values()]
            methods=set()
            for (bare,reason),(given,transformed),(start,answer) in zip(selection,setup,execution):
                self.assertTrue(given.endswith(' — '+bare))
                methods.add(given.split(' — ')[0])
                self.assertTrue(transformed.startswith(start+' ·'))
                self.assertIn('viable method',reason)
                self.assertIn('+ C',answer)
                self.assertNotIn('+ C',transformed)
            self.assertEqual(len(methods),3)

    def test_sources(self):
        practice = {name:publish.equations(BASE,name=name)
                    for name in ('calculus','integration',*it.STAGES)}
        sections,reverse = index.check(BASE,practice)
        spans = [(int(s['first']),int(s['last'])) for s in sections.values()]
        self.assertEqual((spans[0][0],spans[-1][1]),(1118,9910))
        self.assertTrue(all(b+1==c for (a,b),(c,d) in zip(spans,spans[1:])))
        self.assertEqual(sum(bool(s['skill']) for s in sections.values()),223)
        self.assertIn('setup/fractions',sections['XIX-9']['targets'])
        self.assertIn('linear',reverse['setup/fractions'])
        self.assertIn('integratefractions',reverse['setup/fractions'])
        self.assertFalse(sections['wave']['targets'])
        with tempfile.TemporaryDirectory() as tmp:
            dest=Path(tmp)/'catalogs/classics.xml'
            dest.parent.mkdir()
            tree=ET.parse(BASE/'catalogs/classics.xml')
            tree.find(f".//{S}segment[@id='XIX-9']").set('rooms','')
            tree.write(dest)
            with self.assertRaisesRegex(ValueError,'source mismatch'):
                index.check(Path(tmp),practice)
        practice['setup']['rooms']['fractions']['segments'].remove('linear')
        with self.assertRaisesRegex(ValueError,'source mismatch'):
            index.check(BASE,practice)
