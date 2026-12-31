import json
from pathlib import Path
import unittest

from compiler import history


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(__file__).resolve().parents[1]/'assets'
        self.data = json.loads((self.base/history.SOURCE/'catalog.json').read_text())

    def test_us_coverage(self):
        units = self.data['us']
        self.assertEqual(len(units),26)
        self.assertEqual(sum(len(u['chapters']) for u in units),61)
        for unit in units:
            history.validate(unit)
            expected = {(n,i['number']) for n,c in enumerate(unit['chapters'],1)
                        for i in c['items'] if 'prompt' in i}
            covered = set()
            for _,_,items in history.groups([unit]):
                refs = {(n,i['number']) for n,c,i in items}
                self.assertEqual(len(refs),3)
                covered.update(refs)
            self.assertEqual(covered,expected)

    def test_multi_answer_key(self):
        item=dict(prompt='Which? Select the two correct answers.',
                  choices=list('ABCDE'),key='a,e')
        self.assertEqual(history.selection(item),['A','E'])
        for key in ('a','a,a','a,f','a,b,e'):
            with self.assertRaisesRegex(ValueError,'selection count'):
                history.selection(dict(item,key=key))

    def test_reviewed_passage(self):
        unit=next(u for u in self.data['us'] if u['grade']==6)
        papers=list(history.groups([unit]))
        items=papers[-1][2]
        self.assertIn('Mayflower Compact',items[0][2]['evidence'])
        self.assertEqual([i['key'] for _,_,i in items],['b','b,c,e','c,d'])
        files,rooms,_=history.generate(self.base,'ushistorycolonies')
        sheet=files['worksheets/ushistorycolonies/unitac.xml']
        self.assertIn(items[0][2]['evidence'],sheet)
        self.assertIn('without extras',sheet)
        self.assertIn('E.  Albany',sheet)
        for (_,_,item),deck in zip(items,rooms['unitac']['practice']):
            self.assertFalse(any(card['prompt']==item['prompt'] for card in deck))
        with self.assertRaisesRegex(ValueError,'missing passage'):
            history.reviewed({'defer':'source or context review'},'Use the map to answer the question.',
                             list('abcd'),list('ABCD'))

    def test_misplaced_key(self):
        unit = self.data['us'][0]
        unit['chapters'][0]['items'][0]['keyPage'] = 1
        with self.assertRaisesRegex(ValueError,'reference'):
            history.validate(unit)

    def test_lost_disposition(self):
        unit = self.data['us'][0]
        del unit['chapters'][0]['items'][0]['prompt']
        with self.assertRaisesRegex(ValueError,'disposition'):
            history.validate(unit)

    def test_review_rooms(self):
        for name,grade in history.COURSES.items():
            rooms,packet = history.check(self.base,name)
            for key,room in rooms.items():
                self.assertTrue(room['sources'])
                if grade:
                    self.assertEqual(len(room['practice']),3)
                    for deck in room['practice']:
                        for card in deck:
                            self.assertEqual(len(set(card['answers'])),4)
                else:
                    self.assertNotIn('practice',room)

    def test_source_parser(self):
        teacher=['Assessment: Chapter 1—Test\nA. Choose.\n1. Who arrived? (6.4)\na) One\nb) Two\nc) Three\nd) Four\n'
                 '2. Use the map to answer the question.\na) A\nb) B\nc) C\nd) D\nB. On your own paper, write.',
                 'Performance Task', 'Chapter Assessments\nChapter 1\nA. 1. b', '2. c\nB. Responses']
        ch, = history.us_chapters(teacher,['Chapter 1\nStory'])
        self.assertEqual(ch['items'][0]['keyPage'],3)
        self.assertEqual(ch['items'][1]['keyPage'],4)
        self.assertIn('defer',ch['items'][1])
        teacher[3]='3. c\nB. Responses'
        with self.assertRaisesRegex(ValueError,'item'):
            list(history.us_chapters(teacher,['Chapter 1\nStory']))
