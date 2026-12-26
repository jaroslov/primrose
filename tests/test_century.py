import unittest

from compiler import century


class CenturyTests(unittest.TestCase):
    def test_variants(self):
        room, = century.rooms()
        sheets = room['sheets']
        self.assertEqual(len({tuple(t[0] for t in sheet) for sheet in sheets}), 12)
        self.assertEqual(len({sheet[1][0] for sheet in sheets}), 5)
        self.assertEqual(len({sheet[2][0] for sheet in sheets}), 5)
        self.assertEqual(sum(sheet[0][1].startswith('Keep.') for sheet in sheets), 6)
        for judge, repair, combine in sheets:
            self.assertIn('Accept', judge[1])
            self.assertIn('Accept', repair[1])
            self.assertIn('Accept', combine[1])
            self.assertNotIn('in fact there', combine[1])
            self.assertNotIn('In fact there', repair[1])
            self.assertNotIn(repair[1].split('One option: ')[1].split(' Accept')[0], combine[0])

    def test_changed_boundary_requires_review(self):
        with self.assertRaises(ValueError):
            century.exercises('All was excitement. Test. [note] Exercise:\n' +
                               '\n'.join(f'{i}. Unknown.' for i in range(1, 6)))
