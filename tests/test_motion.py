import json
import unittest
from pathlib import Path
from compiler import motion


class MotionTests(unittest.TestCase):
    def setUp(self):
        self.base = Path(__file__).resolve().parents[1]/'assets'
        self.index = json.loads((self.base/motion.SOURCE/'examples.json').read_text())

    def test_coverage(self):
        rooms,_ = motion.check(self.base)
        self.assertEqual(sum(len(room['sources']) for room in rooms.values()),14)
        del self.index['2.4.2']
        with self.assertRaisesRegex(ValueError,'coverage'):
            motion.generate(self.index)

    def test_graph_keys(self):
        for key in ('velocity','position'):
            for seed in range(12):
                tasks,figure = motion.problems(key,seed)
                segment = figure['plots'][0]
                start,end,t = (segment[k] for k in ('y1','y2','x2'))
                self.assertTrue(0<start<=16 and 0<end<=16 and 0<t<=8)
                slope = (end-start)/t
                if key=='velocity':
                    self.assertIn(f'= {slope:.3g} m/s²',tasks[1][1])
                    self.assertIn(f'= {(start+end)*t//2} m east',tasks[2][1])
                else:
                    self.assertIn(f'= {slope:.3g} m/s',tasks[2][1])
                    self.assertIn('east' if end>start else 'west',tasks[2][1])

    def test_distinct_sets(self):
        for key in motion.LESSONS:
            self.assertEqual(12,len({json.dumps(motion.problems(key,i)) for i in range(12)}))

    def test_nested_solution(self):
        parser = motion.Examples()
        parser.feed('<div class="worked-example" id="a"><div>Worked Example</div>'
                    '<details data-type="solution" id="b">Solution</details></div>other')
        self.assertEqual(parser.rows,[dict(anchor='a',solution='b',text=['Worked Example','Solution'])])
