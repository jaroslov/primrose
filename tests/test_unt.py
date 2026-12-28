import json
from pathlib import Path
import tempfile
import unittest

from compiler import unt, unt_source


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


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.packet, _ = unt.inventory(Path(__file__).resolve().parents[1]/'assets')
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        for role, doc in self.packet['documents'].items():
            pages = []
            for ids in doc['pages']:
                rows = []
                for i in ids:
                    event = self.packet['events'][i-1]
                    name = event.get('source_name', event['name'])
                    date = event['date']
                    heading = event.get('reading_date', date)
                    ordinal = unt_source.ORDINALS[i-1].title()
                    rows.append({
                        'reading': f'{i})The {name} – {heading}\nGrade Level\n' + 'word '*15,
                        'worksheet': f'{ordinal} Signi\ufffdicant\nEvent(s) The {name}\n'
                                     'When: What happened? A) One B) Two',
                        'key': f'{i}. The {name}\na. When: {date}\nb. What happened: Detail '
                               'c. Significance: Explanation',
                    }[role])
                pages.append('\n'.join(rows) or 'Part II: Comprehension Questions')
            (self.directory/doc['file']).with_suffix('.txt').write_text('\f'.join(pages)+'\f\n')

    def inspect(self):
        return unt_source.inspect_packet(self.directory, self.packet, '.txt')

    def change(self, role, old, new):
        path = (self.directory/unt.FILES[role][0]).with_suffix('.txt')
        path.write_text(path.read_text().replace(old, new, 1))

    def test_source_join(self):
        self.change('key', 'October', 'Oct.')
        report = self.inspect()
        self.assertEqual(report['reading'][2]['events'][0]['date'], 'January–April 1836')
        self.assertEqual(report['key'][1]['events'][0]['date'], 'March–April 1836')
        self.assertIsNone(report['key'][1]['events'][0]['significance_choice'])
        self.assertEqual(report['worksheet'][1]['events'][-1]['room'], 'flight')

    def test_changed_key(self):
        self.change('key', 'October 2', 'October 3')
        with self.assertRaisesRegex(ValueError, 'key p.1: review event 1'):
            self.inspect()

    def test_changed_reading(self):
        self.change('reading', 'January', 'February')
        with self.assertRaisesRegex(ValueError, 'reading p.3: review event 5'):
            self.inspect()

    def test_swapped_event(self):
        self.change('worksheet', 'Consultation', 'Alamo')
        with self.assertRaisesRegex(ValueError, 'expected Consultation'):
            self.inspect()

    def test_missing_choice(self):
        self.change('worksheet', 'B) Two', '')
        with self.assertRaisesRegex(ValueError, 'incomplete event 1 chart'):
            self.inspect()

    def test_missing_deferred_material(self):
        self.change('worksheet', 'Part II:', 'Appendix:')
        with self.assertRaisesRegex(ValueError, 'missing Part II'):
            self.inspect()
