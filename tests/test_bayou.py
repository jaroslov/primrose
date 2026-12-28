import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from compiler import bayou
from compiler.archive import cached_pdf


class BayouTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(__file__).resolve().parents[1]/'assets'
        self.data = bayou.inventory(self.base)
        self.index = json.loads((self.base/bayou.SOURCE/'assessment.json').read_text())

    def test_assessment_links(self):
        rooms, packet = bayou.check(self.base)
        self.assertEqual(packet['license'], bayou.LICENSE)
        self.assertEqual(sum(len(c['items']) for c in self.index['chapters']),40)
        self.assertEqual(len(rooms),3)
        for room in rooms.values():
            self.assertEqual(len(room['practice']),2)
            self.assertTrue(room['sources'][-1]['url'].endswith('#page=98'))
        self.assertIn('unregulated', rooms['industry']['practice'][0][0]['answers'][0])

    def test_omitted_question(self):
        self.index['chapters'][0]['items'].pop()
        with self.assertRaisesRegex(ValueError,'item coverage'):
            bayou.generate(self.data,self.index)

    def test_misplaced_evidence(self):
        self.data['chapters'][1]['reader'].append(40)
        with self.assertRaisesRegex(ValueError,'reader outside chapter'):
            bayou.generate(self.data,self.index)

    def test_changed_source(self):
        self.data['documents']['teacher']['sha256'] = '0'*64
        with self.assertRaisesRegex(ValueError,'edition mismatch'):
            bayou.generate(self.data,self.index)

    def test_preserve_local_copy_on_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache = Path(tmp)
            doc = dict(url='https://example.org/source.pdf',sha256=hashlib.sha256(b'original').hexdigest())
            path = cache/'source.pdf'
            path.write_bytes(b'original')
            self.assertEqual(cached_pdf(cache,doc),path)
            path.write_bytes(b'another edition')
            with self.assertRaisesRegex(ValueError,'Checksum mismatch'):
                cached_pdf(cache,doc,True)
            self.assertEqual(path.read_bytes(),b'another edition')
