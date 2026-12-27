import unittest

from compiler import writing
from graph import W, read_nodes, compile_graph
import publish


class WritingTests(unittest.TestCase):
    def test_workshops(self):
        for course in writing.BOOKS:
            book = publish.equations(publish.ROOT/'assets', name=course)
            self.assertEqual(book['subject'],'Language Arts')
            self.assertEqual(len(book['rooms']),3)
            for n,lesson in enumerate(writing.inventory(course),1):
                node = book['rooms'][lesson['skill']]
                self.assertEqual(node['reading']['url'],f'readings.html#{course}-{n}')
                self.assertEqual(node['writing'],writing.LEVELS)
                self.assertEqual(len(node['sheets']),12)
                self.assertEqual(node['remediation']['splice']['url'],'map.html#learner/punctuation/splice')
                self.assertNotIn('splice',node['prerequisites'])
                self.assertNotIn('splice',node['pass'])
                for tasks in node['sheets']:
                    self.assertEqual(len(tasks),3)
                    for prompt,rubric in tasks:
                        self.assertNotIn('{topic}',prompt)
                        self.assertIn('1)',rubric)
                        self.assertIn('2)',rubric)

    def test_invalid_practice_target(self):
        nodes = read_nodes(publish.ROOT/'assets','argument')
        edge = nodes['essay'].find(W+'remediation')
        for value in ['unknown','../punctuation']:
            edge.set('course',value)
            with self.assertRaisesRegex(ValueError,'remediation'):
                compile_graph('argument',nodes)
