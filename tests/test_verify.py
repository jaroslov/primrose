import shutil
import tempfile
import unittest
from pathlib import Path

import publish
import verify


class VerifierTests(unittest.TestCase):
    def test_repair_cycles_can_recover(self):
        book = publish.equations(publish.ROOT/'assets')
        self.assertGreaterEqual(verify.explore('equations', book), len(book['rooms']))

    def test_repair_must_allow_successful_recovery(self):
        book = dict(entry='a', rooms={'a': {'back':'b'}, 'b': {'next':'c'},
                                      'c': {'next':'b', 'back':'a'}})
        with self.assertRaisesRegex(ValueError, 'no path.*a → repair → b'):
            verify.explore('addition', book)

    def test_unmet_prerequisite_on_entry(self):
        book = publish.equations(publish.ROOT/'assets')
        book['rooms'][book['entry']]['prerequisites'] = ['balance']
        with self.assertRaisesRegex(ValueError, 'without prerequisites.*balance'):
            verify.explore('equations', book)

    def test_graph_connected_but_room_masked_by_gate(self):
        book = publish.equations(publish.ROOT/'assets')
        book['rooms']['add']['pass'].append('optional')
        book['rooms']['optional'] = dict(prerequisites=[], requires=[], **{'pass':['finish']})
        with self.assertRaisesRegex(ValueError, 'unreachable under mastery gates.*optional'):
            verify.explore('equations', book)

    def test_transfer_bypass_after_repair(self):
        def node(targets, repairs=(), model=False):
            return {'pass':targets, 'repair':repairs, 'model':model}
        book = dict(entry='start', checkpoint='transfer', rooms={
            'start':node(['model','compare']),
            'model':node(['transfer'], model=True),
            'transfer':node(['compare']),
            'compare':node(['finish'])})
        self.assertEqual(verify.explore('ratios', book), 4)
        book['rooms']['transfer']['repair'] = ['start']
        with self.assertRaisesRegex(ValueError, 'finish skips.*transfer → repair → start.*finish'):
            verify.explore('ratios', book)

    def test_review_directory_is_read_only_and_collects_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = shutil.copytree(publish.ROOT/'assets', Path(tmp)/'edition')
            (base/'worksheets/addition/ten.xml').unlink()
            (base/'curricula/equations.xml').write_text('<broken>')
            (base/'extra.xml').write_text('<unsupported/>')
            def snapshot():
                return {p:p.read_bytes() for p in base.rglob('*') if p.is_file()}
            before = snapshot()
            with self.assertRaises(ValueError) as result:
                verify.verify(base)
            for detail in ('addition:', 'equations:', 'extra.xml'):
                self.assertIn(detail, str(result.exception))
            self.assertEqual(before, snapshot())
