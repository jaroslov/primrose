from unittest import TestCase

from compiler.thompson import inventory, rooms


class ThompsonTests(TestCase):
    def test_1914_source(self):
        chapters = inventory()
        self.assertEqual([c['chapter'] for c in chapters], list(range(1,22)))
        self.assertEqual(sum(c['exercises'] for c in chapters), 223)
        self.assertEqual(chapters[16]['title'], 'Integration')
        self.assertEqual([c['exercises'] for c in chapters[16:]], [5,18,16,14,0])
        self.assertTrue(chapters[17]['source'].endswith('#CHAPTER_XVIII'))

    def test_practice(self):
        chapters = inventory()
        practice = rooms()
        self.assertEqual(sorted({r['chapter'] for r in practice}), list(range(1,22)))
        self.assertEqual(len(practice),41)
        for room in practice:
            with self.subTest(key=room['key']):
                self.assertEqual(room['source'], chapters[room['chapter']-1]['source'])
                sets = room['sheets']
                self.assertEqual(len(sets), 12)
                self.assertEqual(len({frozenset(t[0] for t in sheet) for sheet in sets}), 12)
                for sheet in sets:
                    self.assertEqual(len(sheet), 3)
                    for task in sheet:
                        self.assertEqual(len(task), 4)
                        self.assertTrue(all(t.strip() for t in task))

    def test_antiderivative_initial_values(self):
        import re
        reverse = next(r for r in rooms() if r['key']=='reverse')
        for tasks in reverse['sheets']:
            prompt,answer,*_ = tasks[2]
            linear,constant,at_one = map(int,re.fullmatch(
                r'Find F if F′\(x\) = (\d+)x \+ (\d+) and F\(1\) = (\d+)\.',prompt).groups())
            a,b,c = map(int,re.fullmatch(
                r'F\(x\) = (\d+)x² \+ (\d+)x \+ (\d+)\.',answer).groups())
            self.assertEqual((2*a,b,a+b+c),(linear,constant,at_one))
