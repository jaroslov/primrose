import math
from fractions import Fraction
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from scripts.classics import check_destinations

from compiler import precalculus as pre
import publish


def radians(label):
    if label=='0':
        return 0
    numerator,_,denominator = label.replace('−','-').partition('/')
    sign = -1 if numerator.startswith('-') else 1
    coefficient = int(numerator.strip('-π') or '1')
    return sign*coefficient*math.pi/int(denominator or '1')


def number(label):
    sign = -1 if label.startswith('−') else 1
    top,_,bottom = label.strip('−').partition('/')
    factor,_,square = top.partition('√')
    return sign*int(factor or '1')*math.sqrt(int(square or '1'))/int(bottom or '1')


class PrecalculusTests(unittest.TestCase):
    def test_reject_course_collision(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp)
            (dest/'curricula').mkdir()
            (dest/'curricula/planetrig.xml').write_text('<curriculum kind="placeholder"/>')
            with self.assertRaisesRegex(ValueError,'already belongs'):
                check_destinations(dest)

    def test_points_equations_and_principal_intervals(self):
        for i,deg in enumerate(pre.ANGLES):
            angle = math.radians(deg)
            for scale in (1,2*(i+2)):
                x,y = pre.point(deg,scale)
                self.assertAlmostEqual(number(x),scale*math.cos(angle))
                self.assertAlmostEqual(number(y),scale*math.sin(angle))
            for j, (function, inverse) in enumerate(((math.sin,math.asin),(math.cos,math.acos),(math.tan,math.atan))):
                value = pre.task('inverse',i,j)[1].split(' in ')[0]
                self.assertAlmostEqual(radians(value), inverse(function(angle)))
                solutions = pre.task('equations',i,j)[1].split(' and ')
                self.assertEqual(len(set(solutions)),2)
                trig = math.cos if j==1 else math.sin
                for solution in solutions:
                    self.assertTrue(0<=radians(solution)<2*math.pi)
                    self.assertAlmostEqual(trig(radians(solution)),trig(angle))

    def test_double_angles(self):
        for i in range(12):
            a,b,c = pre.TRIPLES[i%6]
            self.assertEqual(a*a+b*b,c*c)
            angle = math.atan2(a,b) if i<6 else math.atan2(b,a)
            for j,function in enumerate((math.sin,math.cos,math.tan)):
                self.assertAlmostEqual(float(Fraction(pre.task('double',i,j)[1])),function(2*angle))

    def test_local_readings_and_routes(self):
        for course,count in [('planetrig',12),('coordinates',6),('algebratools',6)]:
            book = publish.equations(publish.ROOT/'assets',name=course)
            self.assertEqual(book['level'],'Precalculus')
            self.assertEqual(len(book['rooms']),count)
            previous = []
            for n,(key,node) in enumerate(book['rooms'].items(),1):
                self.assertEqual(node['prerequisites'],previous)
                self.assertEqual(node['reading']['url'],f'readings.html#{course}-{n}')
                self.assertTrue(pre.source_link(node['url']))
                self.assertEqual(len({tuple(sorted(q[0] for q in sheet)) for sheet in node['sheets']}),12)
                previous = [key]
