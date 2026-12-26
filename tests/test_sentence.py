import unittest
import xml.etree.ElementTree as ET

from compiler import reed, sentence


class SentenceTests(unittest.TestCase):
    def test_baselines_accounted_for(self):
        records = list(reed.diagram_records())
        for book, entries in reed.inventory().items():
            lines = reed._lines(book)
            found = [r for r in records if r['book']==book]
            for i in range(entries[0]['start'],entries[-1]['end']+1):
                if '===' in lines[i-1]:
                    self.assertEqual(sum(r['start']<=i<=r['end'] for r in found),1)
        models = {(r['book'],r['lesson']):r['diagram'] for r in records if 'diagram' in r}
        self.assertEqual(set(models),{('graded',n) for n in (7,11,20,24)} | {('higher',4),('higher',12)})
        self.assertEqual(models['graded',20]['subjectModifiers'],'The genial summer')
        self.assertEqual(models['graded',24],dict(subject='letters',predicate='were carved',
                                                 subjectModifiers='The',predicateModifiers='rudely'))
        self.assertTrue(any(r['lesson']==25 and 'review' in r for r in records))

    def test_no_partial_diagrams(self):
        for block in [[' X | Y','===|===','   |','    \\nested'],
                      [' X | Y','===|===','  |'],
                      [' X | Y | Z','===|======','   |']]:
            with self.assertRaises(ValueError):
                sentence.parse(block)

    def test_reverse_questions_preserve_words(self):
        for room in reed.diagram_rooms():
            for seed, sheet in enumerate(room['sheets']):
                model = room['visuals'][seed,2]
                svg = ET.fromstring(sentence.svg(model))
                labels = ' '.join(svg.itertext()).split()
                self.assertCountEqual(labels,sheet[1][1].split('.')[0].split())
                self.assertNotIn('===',sentence.svg(model))
                self.assertNotIn(sheet[1][1].split('.')[0],sheet[0][0])
