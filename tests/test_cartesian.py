from pathlib import Path
import re
import unittest
from xml.etree import ElementTree as ET

from compiler.cartesian import read_plane, write_plane, read_sets, W
from compiler.proposals_algebra.module5 import generate
from scripts.algebra import MODULES

ROOT = Path(__file__).resolve().parents[1]


class CartesianTests(unittest.TestCase):
    def test_vocabulary(self):
        graph = dict(bounds=[-5, 5, -5, 5], plots=[
            dict(kind='line', m=-1, b=2),
            dict(kind='ellipse', cx=0, cy=0, rx=3, ry=1),
            dict(kind='points', points=[[-1,2],[2,-1]])])
        el = ET.Element('test')
        write_plane(el, 0, graph)
        self.assertEqual(read_plane(el[0]),graph)
        for attr,value in [('m','nan'),('b','inf'),('onload','alert(1)')]:
            with self.subTest(attr=attr), self.assertRaises(ValueError):
                node=ET.fromstring(ET.tostring(el[0]))
                node[0].set(attr,value)
                read_plane(node)

    def test_sets(self):
        rooms = 0
        for module, courses in MODULES.values():
            for course in courses.split():
                for path in (ROOT/'assets/worksheets'/course).glob('*.xml'):
                    sets = read_sets(ET.parse(path).find(W+'variants'))
                    self.assertEqual(len(sets),12,path)
                    self.assertEqual(len({repr([(q,g) for q,a,g in s]) for s in sets}),12,path)
                    rooms += 1
        self.assertEqual(rooms,43)

    def test_module_five(self):
        for seed in range(1000):
            for course in ('parabolas','polynomials','quadratics'):
                for key in self.rooms[course]:
                    tasks=generate(course,key,seed)
                    self.assertEqual(len(tasks),3)
                    for prompt,key_text,plots in tasks:
                        self.assertTrue(prompt and key_text)
                        for graph in plots:
                            write_plane(ET.Element('task'),0,graph)
            flight, roots, _ = generate('quadratics','formula',seed)
            height, velocity = map(int,re.findall(r'-?\d+',flight[0])[:2])
            disc, neg, pos = map(int,re.findall(r'-?\d+',roots[1].replace('−','-'))[:3])
            self.assertEqual(disc,velocity**2+20*height)
            self.assertLess(neg,0)
            self.assertGreater(pos,0)
            for t in (neg,pos):
                self.assertEqual(height+velocity*t-5*t*t,0)
            scatter=generate('quadratics','model',seed)[0][2][0]
            points=scatter['plots'][0]['points']
            self.assertEqual([b[1]-a[1] for a,b in zip(points,points[1:])],[3,1,-1,-3])
            for x,y in points:
                l,r,b,t=scatter['bounds']
                self.assertTrue(l<x<r and b<y<t)

    rooms={course:[p.stem for p in (ROOT/'assets/worksheets'/course).glob('*.xml')]
           for course in MODULES[5][1].split()}
