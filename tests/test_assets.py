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

    def test_editorial_change_survives_proposal(self):
        publish.publish(self.base, self.web, False)
        original = publish.equations(self.base)
        files = proposals.equations(original['rooms'], original['credit'])
        name = 'worksheets/equations/add.xml'
        path = self.base/name
        tree = ET.parse(path)
        tree.find(publish.W+'example').text = 'Reviewed example'
        tree.write(path, encoding='utf-8')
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
            ('pass="bridge"', 'pass="small"', 'differs from curriculum'),
            ('inputs="small bridge"', 'inputs="small"', 'incoming links'),
            ('worksheet:1', 'worksheet:2', 'namespace'),
        ]:
            with self.subTest(message=message):
                self.assertIn(old, original)
                path.write_text(original.replace(old, new))
                with self.assertRaisesRegex(ValueError, message):
                    publish.publish(self.base, self.web, False)
                self.assertFalse(self.web.exists())
