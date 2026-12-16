import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'compiler'))
from secondary import SCHEMA, parse, skills
from equations import equation, link, worksheet


class CompilerTest(unittest.TestCase):
    def test_extract_and_skip_course_guide(self):
        db = sqlite3.connect(':memory:')
        db.executescript(SCHEMA)
        parse(db, 8, 2, [
            '1 Sample OBJECTIVES MODULE 1 • TOPIC 1 • LESSON 1 4 COURSE GUIDE FM-9',
            '1 Collecting Terms OBJECTIVE • Practice MODULE 4 • TOPIC 1 • LESSON 1 57',
            'TOPIC 1 SELF-REFLECTION Name: Algebra When you reflect\nof Topic Topic Topic\n'
            'solving equations.\n explaining solutions.\nMODULE 4 • TOPIC 1 • SELF-REFLECTION 58',
        ])
        self.assertEqual(db.execute('SELECT id,pdf FROM lesson').fetchall(), [('g8m4t1l1',2)])
        self.assertEqual(db.execute('SELECT count(*) FROM skill').fetchone()[0], 2)
        with self.assertRaisesRegex(ValueError,'expected one lesson'):
            link(db)

    def test_no_trailing_period_required(self):
        self.assertEqual(skills('of Topic Topic Topic\nreading graphs\n\nwriting equations'),
                         ['reading graphs','writing equations'])

    def test_reject_out_of_domain(self):
        with self.assertRaises(ValueError):
            equation(2,0,0,3)
        with self.assertRaises(ValueError):
            worksheet('balance',12)
