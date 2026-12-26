import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

from compiler.cartesian import W, read_sets
from compiler.proposals_algebra import eight_numbers
from compiler.source_index import assignment_runs

BASE = Path(__file__).resolve().parents[1]/'assets'


class GradeEightTests(unittest.TestCase):
    def test_published_sets(self):
        rooms=0
        for course in (BASE/'curricula').glob('*.xml'):
            if ET.parse(course).getroot().get('level')!='Grade 8':
                continue
            for path in (BASE/'worksheets'/course.stem).glob('*.xml'):
                sets=read_sets(ET.parse(path).find(W+'variants'))
                self.assertEqual(len(sets),12,path)
                self.assertEqual(len({repr([(q,g) for q,a,g in tasks]) for tasks in sets}),12,path)
                for tasks in sets:
                    for prompt,answer,planes in tasks:
                        self.assertNotIn('{',prompt+answer,path)
                        for plane in planes:
                            x0,x1,y0,y1=plane['bounds']
                            for plot in plane['plots']:
                                for x,y in plot.get('points',[]):
                                    self.assertTrue(x0<=x<=x1 and y0<=y<=y1,(path,x,y))
                rooms+=1
        self.assertEqual(rooms,48)

    def test_assignment_runs(self):
        rows=list(assignment_runs(BASE))
        self.assertEqual(len(rows),315)
        self.assertEqual(sum(len(pages) for _,_,_,pages,_ in rows),1162)
        self.assertEqual(sum(len(exclusions) for *_,exclusions in rows),132)

    def test_numbers(self):
        for seed in range(1000):
            for course in ('realnumbers','finance'):
                for path in (BASE/'worksheets'/course).glob('*.xml'):
                    tasks=eight_numbers.generate(course,path.stem,seed)
                    self.assertEqual(len(tasks),3)
                    self.assertEqual(tasks,eight_numbers.generate(course,path.stem,seed))
                    for question,answer,graphs in tasks:
                        self.assertTrue(question and answer)
                        self.assertFalse(graphs)
