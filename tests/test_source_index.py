from pathlib import Path
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET

from scripts.coverage import report, lookup
from compiler.source_index import S


class SourceCoverageTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = shutil.copytree(Path(__file__).resolve().parents[1]/'assets', Path(temp.name)/'assets')
        self.path = self.base/'sources/functions.xml'

    def test_overlapping_references_and_continuation(self):
        result = report(self.base, 'AlgI-m1t1')
        self.assertEqual(result['counts'], {'native':4, 'referenced':222, 'assignment':6, 'excluded':2})
        pages = {r['page']:r for r in result['pages'] if r['book']=='21754941'}
        self.assertEqual({u['kind'] for u in pages[60]['uses']}, {'native','referenced','assignment'})
        self.assertEqual(pages[61]['uses'][0]['target'], 'functions/quantities')
        self.assertNotIn(124, pages)
        forward = list(lookup(result, room='functions/quantities'))
        self.assertTrue(any('21754941/60–62' in line for line in forward))
        self.assertTrue(any('Family guide' in line for line in forward))
        self.assertFalse(any('21754941/78' in line for line in forward))
        reverse = list(lookup(result, page='21754941/60'))
        self.assertEqual(len(reverse), 4)
        self.assertEqual(len(result['lessons']), 4)
        self.assertEqual(result['lessons'][0]['rooms'], ['functions/quantities'])
        uses = result['targets']['functions/quantities']
        self.assertTrue(any(r['book']=='21754941' and r['page']==61 for r in uses))
        self.assertTrue(any(r['audience']=='teacher' and r['page']==33 for r in uses))

    def test_gap_and_invalid_bounds(self):
        tree = ET.parse(self.path)
        assignment = tree.find(f".//{S}range[@first='48']")
        assignment.set('last','56')
        tree.write(self.path)
        result = report(self.base, 'AlgI-m1t1')
        self.assertEqual([r['page'] for r in result['pages'] if r['status']=='unaccounted'], [57,58,59])
        assignment.set('last','124')
        tree.write(self.path)
        with self.assertRaisesRegex(ValueError,'Invalid source pages'):
            report(self.base, 'AlgI-m1t1')

    def test_exclusion_needs_reason_and_cannot_hide_use(self):
        tree = ET.parse(self.path)
        scope = tree.find(S+'scope')
        exclusion = ET.SubElement(scope, S+'exclude', first='48', last='60')
        tree.write(self.path)
        with self.assertRaisesRegex(ValueError,'missing description'):
            report(self.base, 'AlgI-m1t1')
        exclusion.text = 'Blank'
        tree.write(self.path)
        with self.assertRaisesRegex(ValueError,'also used'):
            report(self.base, 'AlgI-m1t1')

    def test_assignment_index_cannot_claim_a_different_edition_or_lesson(self):
        path = self.base/'sources/assignments.xml'
        original = path.read_text()
        for field, value, message in [
            ('sha256','0'*64,'edition'), ('opening','49','lesson'),
            ('last','64','Invalid source pages'), ('id','functions/notaroom','source mismatch')]:
            with self.subTest(field=field):
                tree=ET.ElementTree(ET.fromstring(original))
                entry=tree.find(f".//{S}assignment[@id='functions/quantities']")
                entry.set(field,value)
                tree.write(path)
                with self.assertRaisesRegex(ValueError,message):
                    report(self.base, 'AlgI-m1t1')
