from random import Random
import unittest
from xml.etree import ElementTree as ET

from compiler.cartesian import read_plane, write_plane
from compiler.geometry import validate_figures
from compiler.proposals_algebra.geo_proofs import FACTS, pair


class GeometryTests(unittest.TestCase):
    def test_marked_triangles(self):
        for rule in FACTS:
            for seed in range(50):
                _,_,figures = pair(Random(seed),rule)
                root = ET.Element('item')
                for i,figure in enumerate(figures):
                    write_plane(root,i,figure)
                parsed = [read_plane(el) for el in root]
                self.assertEqual(parsed,figures)
                validate_figures(parsed)

    def test_contradictions(self):
        for rule,field,value in [
            ('SSS','ticks','AZ'),('ASA','arcs','XX'),('HL','points',[[6,-6],[-7,-6],[7,7]]),
            ('SSS','points',[[6,-6],[-7,-6],[3,7]]),('AAA','points',[[6,-6],[-7,-6],[3,7]]),
            ('SAS','points',[[0,0],[1,1],[2,2]]),('SSS','points',[[0,0],[3,1],[4,11]])]:
            _,_,figures=pair(Random(1),rule)
            figures[1]['plots'][0][field]=value
            with self.subTest(rule=rule,field=field), self.assertRaises(ValueError):
                validate_figures(figures)
