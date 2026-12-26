from collections import Counter
import unittest
from xml.etree import ElementTree as ET

import tranches
from compiler.cartesian import W, read_sets
from compiler.source_index import assignment_runs


class HighSchoolTests(unittest.TestCase):
    def test_catalog_coverage(self):
        runs = {target: list(pages) for target, _, _, pages, _ in assignment_runs(tranches.ASSETS)}
        counts, pages = Counter(), Counter()
        for tranche, rows in tranches.plan(tranches.ASSETS).items():
            course = tranche.split('-')[0]
            if course not in ('Geometry','AlgII'):
                continue
            for row in rows:
                target = row['rooms']
                counts[course] += 1
                pages[course] += len(runs[target])
                node = ET.parse(tranches.ASSETS/'worksheets'/(target+'.xml'))
                if course=='Geometry':
                    self.assertEqual(row['status'],'embedded')
                    self.assertIn(int(row['exercise_pages']), runs[target])
                    items = node.findall(W+'work/'+W+'item')
                    self.assertEqual(len({item.text for item in items}),3)
                    continue
                self.assertEqual(row['status'],'native')
                sets = read_sets(node.find(W+'variants'))
                self.assertEqual(len(sets),12,target)
                self.assertEqual(len({repr([(q,g) for q,a,g in tasks]) for tasks in sets}),12,target)
                for tasks in sets:
                    self.assertEqual(len({q for q,a,g in tasks}),3,target)
                    for q,a,planes in tasks:
                        self.assertNotIn('{',q+a,target)
                        for plane in planes:
                            x0,x1,y0,y1 = plane['bounds']
                            for plot in plane['plots']:
                                for x,y in plot.get('points',[]):
                                    self.assertTrue(x0<=x<=x1 and y0<=y<=y1,(target,x,y))
        self.assertEqual(counts,{'Geometry':58,'AlgII':50})
        self.assertEqual(pages,{'Geometry':223,'AlgII':217})
        self.assertEqual(runs['euclidean/logic'],[78,79,80])
        self.assertEqual(runs['proofs/forms'],[560,561,562])

    def test_algebra_keys(self):
        import re
        from fractions import Fraction
        from compiler.proposals_algebra import algii_first, algii_last
        for seed in range(500):
            tasks = algii_first.generate('m1t2','3',seed)
            prompt, answer, _ = tasks[0]
            a,b,c,d,e = map(int,re.findall(r'-?\d+',prompt))
            x,y = map(int,re.findall(r'-?\d+',answer.split(' | ')[0]))
            self.assertNotEqual(a,2*b)
            self.assertEqual((a*x+b*y,d*x+y),(c,e))

            prompt, answer, _ = algii_first.generate('m1t2','2',seed)[0]
            a,b,limit = map(int,re.findall(r'≤(\d+)',prompt))
            best = max(3*x+2*y for x in range(a+1) for y in range(b+1) if x+y<=limit)
            self.assertIn(f'max={best}.',answer)

            for prompt,answer,_ in algii_last.generate('m4t1','4',seed):
                square,a,other,b = map(int,re.findall(r'\d+',prompt))
                self.assertEqual((square,other),(a*a,a))
                self.assertIn(f'x≠{a}, −{b}',answer)
                numerator,constant,denominator = map(int,re.findall(r'\d+',answer.split(' | ')[0]))
                for x in (-12,0,12):
                    left = Fraction(x*x-square,x-a)*Fraction(x-other,x+b)
                    right = Fraction((x-numerator)*(x+constant),x+denominator)
                    self.assertEqual(left,right)

            for prompt,answer,_ in algii_last.generate('m5t2','5',seed):
                values = list(map(int,re.findall(r'\d+',prompt.split('[')[1])))
                self.assertEqual(len(values),4)
                first = [b-a for a,b in zip(values, values[1:])]
                second = [b-a for a,b in zip(first,first[1:])]
                if len(set(first))==1:
                    kind='linear'
                elif len(set(second))==1:
                    kind='quadratic'
                else:
                    self.assertEqual(len({Fraction(b,a) for a,b in zip(values,values[1:])}),1)
                    kind='exponential'
                self.assertTrue(answer.startswith(kind),prompt)
