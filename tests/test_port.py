import unittest
from scripts.port import assignment


class AssignmentHeaderTests(unittest.TestCase):
    def test_footer_and_interleaved_header(self):
        header = 'MODULE 5 • TOPIC 3 • LESSON 1\nASSIGNMENT 841'
        body = 'Lesson 2 Assignment ' * 20
        self.assertTrue(assignment(body+header, 'm5t3', '1'))
        self.assertTrue(assignment(body+header+' Practice', 'm5t3', '1'))
        self.assertFalse(assignment(body+header, 'm5t3', '2'))
        self.assertFalse(assignment(body+header, 'm5t2', '1'))
        self.assertFalse(assignment(body, 'm5t3', '2'))

class AssignmentCoverageTests(unittest.TestCase):
    def test_room_specific_links_and_exclusions(self):
        from compiler.assignments import compare
        from scripts.coverage import gaps
        target = 'functions/quantities'
        scan = dict(room=target, book='1', embedded=60,
                    other_assignment_pages='61 62 63', check='matched')
        rows = [
            dict(book='1', page=60, uses=[dict(target=target, kind='embedded', audience='learner')]),
            dict(book='1', page=61, uses=[dict(target=target, kind='referenced', audience='both')]),
            dict(book='1', page=62, uses=[dict(target='functions/sorting', kind='referenced', audience='teacher')]),
            dict(book='1', page=63, uses=[], status='excluded'),
        ]
        check, = compare(rows, [scan])
        self.assertEqual(check['learner'], [60])
        self.assertEqual(check['linked'], [61])
        self.assertEqual(check['missing'], [62])
        self.assertEqual(check['excluded'], [63])
        result = dict(counts={'unaccounted':0}, lessons=[dict(rooms=[target])], assignments=[check])
        self.assertTrue(gaps(result))
        check['missing'].clear()
        self.assertFalse(gaps(result))
        self.assertTrue(gaps(result, learner=True))
        check['header']='review'
        self.assertTrue(gaps(result))
        check['header']='matched'
        result['lessons'][0]['rooms'].clear()
        self.assertTrue(gaps(result))
