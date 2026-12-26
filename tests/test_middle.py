from collections import Counter
from fractions import Fraction
import re
import unittest
from xml.etree import ElementTree as ET

import tranches
from compiler.assignments import assignment
from compiler.cartesian import read_sets, W
from compiler.proposals_algebra import seven
from compiler.source_index import assignment_runs


class MiddleSchoolTests(unittest.TestCase):
    def test_lesson_inventory(self):
        runs = {target: list(pages) for target, _, _, pages, _ in assignment_runs(tranches.ASSETS)}
        lessons, pages, generated = Counter(), Counter(), Counter()
        for key, rows in tranches.plan(tranches.ASSETS).items():
            grade = key.split('-')[0]
            if grade not in ('6','7'):
                continue
            for row in rows:
                target = row['rooms']
                self.assertEqual(row['status'], 'native', target)
                lessons[grade] += 1
                pages[grade] += len(runs[target])
                if target.startswith('equations/'):
                    continue
                generated[grade] += 1
                node = ET.parse(tranches.ASSETS/'worksheets'/(target+'.xml'))
                sets = read_sets(node.find(W+'variants'))
                self.assertEqual(len(sets), 12, target)
                self.assertEqual(len({repr([(q,g) for q,a,g in tasks]) for tasks in sets}),12,target)
                for tasks in sets:
                    self.assertEqual(len({q for q,a,g in tasks}), 3, target)
                    for q,a,graphs in tasks:
                        self.assertNotIn('{',q+a,target)
                        for graph in graphs:
                            x0,x1,y0,y1 = graph['bounds']
                            for plot in graph['plots']:
                                for x,y in plot.get('points',[]):
                                    self.assertTrue(x0<=x<=x1 and y0<=y<=y1,target)
        self.assertEqual(lessons,{'6':59,'7':52})
        self.assertEqual(generated,{'6':57,'7':51})
        self.assertEqual(pages,{'6':211,'7':192})

    def test_assignment_text_and_boundaries(self):
        text = 'MODULE 1 MODULE 1 • TOPIC 3 TOPIC 3 • LESSON 2 LESSON 2 ASSIGNMENT'
        self.assertTrue(assignment(text,'m1t3','2'))
        self.assertFalse(assignment(text,'m1t3','1'))
        runs = {target:(list(pages),set(skips)) for target,_,_,pages,skips in assignment_runs(tranches.ASSETS)}
        self.assertEqual(runs['angles/pairs'],([370,371,372],{369,373}))
        self.assertIn(213,runs['decimals/order'][0])
        self.assertIn(97,runs['fractions/benchmarks'][0])

    def test_percent_and_probability_keys(self):
        for seed in range(500):
            question, answer, _ = seven.generate('m2t1','1',seed)[2]
            base, part = map(Fraction,re.findall(r'\d+(?:\.\d+)?',question))
            self.assertEqual(part*100/base, Fraction(answer.split('%')[0]))
            question, answer, _ = seven.generate('m4t1','4',seed)[2]
            trials, hits = map(int,re.findall(r'\d+',question))
            self.assertLessEqual(hits,trials)
            self.assertEqual(Fraction(hits,trials),Fraction(answer.split('.')[0]))
            self.assertNotIn('Factor 0x',seven.generate('m3t1','6',seed)[1][0])
