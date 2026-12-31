import json
from pathlib import Path
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET

import merge
import publish
from compiler import proposals


class MergeTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.base = shutil.copytree(publish.ROOT/'assets', root/'base')
        self.ours = shutil.copytree(self.base, root/'ours')
        self.theirs = shutil.copytree(self.base, root/'theirs')
        catalog = self.ours/'translations/math.json'
        localized = json.loads(catalog.read_text())
        localized.update({'New title':dict(es='Título nuevo', vi='Tiêu đề mới'),
                          'ours':dict(es='nuestro', vi='của chúng ta'),
                          'theirs':dict(es='suyo', vi='của họ')})
        catalog.write_text(json.dumps(localized))
        self.out = root/'review'
        self.name = 'worksheets/equations/add.xml'

    def run_merge(self):
        merge.merge(self.base, self.ours, self.theirs, self.out)

    def test_variant_identity_and_conflicts(self):
        for side,seed,value in [(self.ours,0,'ours'),(self.theirs,1,'theirs')]:
            tree = ET.parse(side/self.name)
            work = tree.find(publish.W+'work')
            work[seed][0].text = value
            if side == self.theirs:
                work[:] = list(reversed(work))
            tree.write(side/self.name, encoding='utf-8')
        self.run_merge()
        sheets = publish.equations(self.out)['rooms']['add']['sheets']
        self.assertEqual([s[0][0] for s in sheets[:2]], ['ours','theirs'])
        with self.assertRaisesRegex(ValueError,'new output'):
            self.run_merge()
        self.out = self.out.parent/'conflict'
        work[-1][0].text = 'also theirs'
        tree.write(self.theirs/self.name, encoding='utf-8')
        with self.assertRaisesRegex(ValueError,r'variant\[0\]/item\[1\]/text'):
            self.run_merge()
        self.assertFalse(self.out.exists())

    def test_compiler_update_preserves_editorial_fields(self):
        original = publish.equations(self.ours)
        for folder in [self.base,self.theirs]:
            shutil.rmtree(folder)
            if folder == self.theirs:
                original['rooms']['add']['title'] = 'New title'
            for name,data in proposals.equations(original['rooms'],original['credit']).items():
                path = folder/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(data)
        self.run_merge()
        room = publish.equations(self.out)['rooms']['add']
        self.assertEqual(room['title'], 'New title')
        self.assertEqual(room['parent'],original['rooms']['add']['parent'])

    def test_grid_patch_and_independent_change(self):
        name = 'worksheets/ratios/graph.xml'
        tree = ET.parse(self.ours/name)
        tree.find(publish.W+'work').attrib.update(surface='grid',columns='24',rows='16')
        tree.write(self.ours/name,encoding='utf-8')
        tree = ET.parse(self.theirs/name)
        tree.find(publish.W+'teacher').text = 'Updated guidance'
        tree.write(self.theirs/name,encoding='utf-8')
        self.run_merge()
        room = publish.ratios(self.out)[1]['rooms']['graph']
        self.assertEqual((room['teacher'],room['surface'],room['columns']),
                         ('Updated guidance','grid',24))
        self.assertEqual(publish.ratios(self.theirs)[1]['rooms']['graph']['surface'],'blank')

    def test_deleted_file_against_edit(self):
        (self.theirs/self.name).unlink()
        path = self.ours/self.name
        path.write_text(path.read_text().replace('<w:title>','<w:title>Updated '))
        with self.assertRaisesRegex(ValueError,'deletion versus edit'):
            self.run_merge()
        self.assertFalse(self.out.exists())

    def test_invalid_connectivity_stops_merge(self):
        path = self.theirs/'worksheets/addition/ten.xml'
        path.write_text(path.read_text().replace('after="small"', 'after="bridge"'))
        with self.assertRaisesRegex(ValueError,'competency cycle'):
            self.run_merge()
        self.assertFalse(self.out.exists())

    def test_conflicting_source_notes_stop_merge(self):
        source = 'sources/unt/revolution.json'
        (self.ours/source).write_text('{"revision":1}')
        (self.theirs/source).write_text('{"revision":2}')
        with self.assertRaisesRegex(ValueError, 'conflicting JSON changes'):
            self.run_merge()
        self.assertFalse(self.out.exists())
