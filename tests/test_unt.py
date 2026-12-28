import json
from pathlib import Path
import tempfile
import unittest

from compiler import unt


class UntTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.source = self.base / unt.SOURCE
        self.source.parent.mkdir(parents=True)
        self.assets = Path(__file__).resolve().parents[1] / 'assets'
        self.packet = json.loads((self.assets / unt.SOURCE).read_text())

    def test_published_crosswalk(self):
        packet, refs = unt.check(self.assets)
        self.assertEqual(refs[5], dict(reading=3, worksheet=2, key=2))
        self.assertEqual(refs[6], dict(reading=3, worksheet=3, key=2))
        self.assertEqual(len(unt.drills(packet['events'])), 12)

    def test_shifted_page_break(self):
        pages = self.packet['documents']['worksheet']['pages']
        pages[2].insert(0, pages[1].pop())
        self.source.write_text(json.dumps(self.packet))
        with self.assertRaisesRegex(ValueError, 'page boundaries'):
            unt.inventory(self.base)

    def test_missing_disposition(self):
        del self.packet['dispositions']['worksheet/4']
        self.source.write_text(json.dumps(self.packet))
        with self.assertRaisesRegex(ValueError, 'unaccounted'):
            unt.inventory(self.base)

    def test_stale_sheet(self):
        self.source.write_text(json.dumps(self.packet))
        for path, data in unt.generate(self.base).items():
            target = self.base / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(data)
        target.write_text('obsolete')
        with self.assertRaisesRegex(ValueError, 'Stale UNT'):
            unt.check(self.base)
