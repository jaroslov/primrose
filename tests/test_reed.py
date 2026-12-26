import unittest

from compiler import reed


class ReedTests(unittest.TestCase):
    def test_source_order_and_spans(self):
        books = reed.inventory()
        for book, count in [('graded', 100), ('higher', 168)]:
            entries = books[book]
            self.assertEqual([x['lesson'] for x in entries], list(range(1, count+1)))
            lines = reed._lines(book)
            for entry in entries:
                n = entry['lesson']
                self.assertRegex(lines[entry['start']-1], rf'^LESSON +{n}\.?$')
                self.assertGreater(entry['end'], entry['start'])
                self.assertTrue(entry['title'])
                if n < count:
                    self.assertEqual(entry['end']+1, entries[n]['start'])
            lines[entries[0]['start']-1] = 'LESSON 2.'
            with self.assertRaises(ValueError):
                reed.index_book(book, lines)

    def test_native_practice(self):
        lessons = reed.rooms()
        self.assertEqual([r['lesson'] for r in lessons], list(range(1, 13)))
        self.assertEqual(len({r['key'] for r in lessons}), 12)
        for room in lessons:
            sets = room['sheets']
            self.assertEqual(len(sets), 12)
            self.assertEqual(len({tuple(t[0] for t in sheet) for sheet in sets}), 12)
            for sheet in sets:
                self.assertEqual(len({t[0] for t in sheet}), 3)
                for task in sheet:
                    self.assertEqual(len(task), 4)
                    self.assertTrue(all(isinstance(s,str) and s.strip() for s in task))

    def test_diagrams_reconstruct_sentences(self):
        for room in reed.rooms():
            if room['lesson'] not in (7, 11):
                continue
            self.assertEqual(len(room['diagram']), 2)
            for sheet in room['sheets']:
                for question, answer, *_ in sheet:
                    subject, predicate = answer.split(' | ')
                    self.assertIn(f'“{subject} {predicate}.”', question)
                    if room['lesson'] == 11:
                        self.assertIn(' ', predicate)

    def test_helping_verb_agreement(self):
        for sheet in reed.rooms()[-1]['sheets']:
            for _, answer, *_ in sheet:
                number, noun, auxiliary, *_ = answer.split()
                self.assertIn(auxiliary, {'One': ('is', 'has'), 'Two': ('are', 'have')}[number])
