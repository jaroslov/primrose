import unittest
import xml.etree.ElementTree as ET

from graph import W, compile_graph, read_nodes
from publish import ROOT


class GraphTests(unittest.TestCase):
    def test_original_hierarchy(self):
        for name, order, entry in [
            ('addition', 'small ten bridge', 'ten'),
            ('ratios', 'start scale table lines graph transfer compare', 'start'),
            ('equations', 'add multiply twostep balance classify', 'add'),
        ]:
            graph = compile_graph(name, read_nodes(ROOT/'assets', name))
            self.assertEqual(graph['entry'], entry)
            self.assertEqual(list(graph['rooms']), order.split())
            self.assertEqual(graph['warnings'], [])

    def test_parallel_levels_and_shared_providers(self):
        nodes = {}
        for key, level, after in [('intro', 'basic', ''), ('left', 'a', 'basic'),
                                  ('right', 'b', 'basic'), ('other', 'a', 'basic'),
                                  ('final', 'advanced', 'a b')]:
            node = ET.Element(W+'worksheet', id=key)
            ET.SubElement(node, W+'gate', competency='sample', level=level, after=after,
                          entry='yes' if key == 'intro' else 'no')
            nodes[key] = node
        graph = compile_graph('sample', nodes)
        self.assertIn('tied priorities', graph['warnings'][0])
        rooms = graph['rooms']
        self.assertEqual(rooms['intro']['pass'], ['left', 'other', 'right'])
        self.assertEqual(rooms['final']['inputs'], ['left', 'other', 'right'])
        self.assertEqual(rooms['final']['pass'], ['finish'])
        self.assertEqual(rooms['other']['repair'], ['intro'])
        self.assertEqual(graph, compile_graph('sample', dict(reversed(list(nodes.items())))))

    def test_invalid_gate(self):
        for field, value, error in [('entry', 'no', 'one entry'),
                                    ('pass', 'unknown', 'unknown gate level'),
                                    ('pass', 'finish', 'unreachable rooms')]:
            nodes = read_nodes(ROOT/'assets', 'addition')
            nodes['ten'].find(W+'gate').set(field, value)
            with self.assertRaisesRegex(ValueError, error):
                compile_graph('addition', nodes)

    def test_closed_route_cycle(self):
        nodes = read_nodes(ROOT/'assets', 'addition')
        nodes['bridge'].find(W+'gate').set('pass', 'ten')
        with self.assertRaisesRegex(ValueError, 'no route to finish'):
            compile_graph('addition', nodes)

    def test_remediation_is_outside_progression(self):
        nodes = read_nodes(ROOT/'assets', 'powers')
        room = compile_graph('powers', nodes)['rooms']['integer']
        self.assertEqual(set(room['remediation']), {'signs', 'reciprocal'})
        self.assertEqual(room['pass'], ['properties'])
        self.assertEqual(room['repair'], [])
        self.assertEqual(room['prerequisites'], [])
        nodes['integer'].find(W+'remediation').set('id', 'unknown')
        with self.assertRaisesRegex(ValueError, 'Unknown remediation'):
            compile_graph('powers', nodes)
