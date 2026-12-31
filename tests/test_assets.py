import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import xml.etree.ElementTree as ET

import publish
from compiler import proposals


class AssetTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.base = shutil.copytree(publish.ROOT/'assets', root/'assets')
        self.web = root/'web'

    def test_checked_in_browser_data(self):
        publish.publish(self.base, publish.ROOT/'web', True)

    def translate_edit(self, source, es, vi):
        from compiler.math_languages import template
        path = self.base/'translations/math.json'
        catalog = json.loads(path.read_text())
        key, _ = template(source)
        catalog[key] = dict(es=es, vi=vi)
        path.write_text(json.dumps(catalog))

    def test_generated_room_map(self):
        folder = self.base/'worksheets/addition'
        worksheet = ET.parse(folder/'ten.xml')
        worksheet.find(publish.W+'title').text = 'Ten & <more>'
        worksheet.write(folder/'ten.xml')
        self.translate_edit('Ten & <more>', 'Diez & {0}más>', 'Mười & {0}nữa>')
        worksheet.getroot().set('id', 'extra')
        worksheet.write(folder/'extra.xml')

        publish.publish(self.base, self.web, False)
        page = (self.web/'map.html').read_text()
        textbooks = sum(len(publish.equations(self.base,name=name)['rooms'])
                        for name,keys in publish.ROOM_ALLOWLIST.items() if keys is None)
        self.assertEqual(page.count('class="room"'), 325 + textbooks)
        self.assertIn('Ten &amp; &lt;more&gt;', page)
        self.assertNotIn('data-key="extra"', page)
        self.assertNotIn('"extra"', (self.web/'addition-rooms.js').read_text())
        self.assertTrue((self.web/'map.js').is_file())
        self.assertTrue((self.web/'index.html').is_file())
        (self.web/'map.html').write_text('stale')
        with self.assertRaisesRegex(ValueError, 'Stale asset'):
            publish.publish(self.base, self.web, True)

    def test_editorial_change_survives_proposal(self):
        publish.publish(self.base, self.web, False)
        original = publish.equations(self.base)
        files = proposals.equations(original['rooms'], original['credit'])
        name = 'worksheets/equations/add.xml'
        path = self.base/name
        tree = ET.parse(path)
        tree.find(publish.W+'example').text = 'Reviewed example'
        tree.write(path, encoding='utf-8')
        self.translate_edit('Reviewed example', 'Ejemplo revisado', 'Ví dụ đã duyệt')
        with patch.object(proposals, 'PROPOSALS', self.base.parent/'proposals'):
            proposals.propose(files)
            proposals.propose(files, check=True)
            self.assertNotEqual(path.read_text(), (proposals.PROPOSALS/name).read_text())
        with self.assertRaisesRegex(ValueError, 'Stale asset'):
            publish.publish(self.base, self.web, True)
        publish.publish(self.base, self.web, False)
        self.assertIn('Reviewed example', (self.web/publish.SECONDARY/'equations-data.js').read_text())

    def test_validation_precedes_writes(self):
        path = self.base/'worksheets/addition/ten.xml'
        original = path.read_text()
        for old, new, message in [
            ('after="small"', 'after="bridge"', 'competency cycle'),
            ('after="small"', 'after="missing"', 'missing predecessor'),
            ('worksheet:1', 'worksheet:2', 'namespace'),
        ]:
            with self.subTest(message=message):
                self.assertIn(old, original)
                path.write_text(original.replace(old, new))
                with self.assertRaisesRegex(ValueError, message):
                    publish.publish(self.base, self.web, False)
                self.assertFalse(self.web.exists())

    def test_tranche_coverage(self):
        book, _ = publish.placeholder(self.base, 'powers')
        self.assertEqual([r['page'] for r in book['rooms'].values()], [64, 78, 94, 106, 126])
        (self.base/'worksheets/powers/rational.xml').unlink()
        with self.assertRaisesRegex(ValueError, 'missing lesson openings'):
            publish.placeholder(self.base, 'powers')

    def test_catalog_coverage(self):
        for course, count in [('8', 50), ('AlgI', 46)]:
            with self.subTest(course=course):
                self.check_coverage(course, count)

    def check_coverage(self, course, count):
        import catalog
        source = catalog.read(self.base/'catalogs/math.xml')
        algebra = next(c for c in source['courses'] if c['id'] == course)
        expected = {(b['url'], int(l['page'])) for b in algebra['books'] for l in b['lessons']}
        outputs = publish.artifacts(self.base, publish.ROOM_ALLOWLIST)
        import json
        data = json.loads(outputs['math-catalog.js'].split('const mathCatalog = ')[1].rstrip(';\n'))
        result = next(c for c in data['courses'] if c['id'] == course)
        linked = {(b['url'], int(l['page'])) for b in result['books'] for l in b['lessons'] if l.get('practice')}
        self.assertEqual(len(expected), count)
        self.assertEqual(linked, expected)
