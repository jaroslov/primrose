"""Selected public-domain readings with modern, parameterized practice."""
from fractions import Fraction as F
from math import comb, isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]/'assets/sources'
EDITIONS = {
    'planetrig': ('Plane Trigonometry', 'S. L. Loney (1893)', 'tZsBAAAAYAAJ'),
    'coordinates': ('The Elements of Coordinate Geometry', 'S. L. Loney (1896)', 'yMW9vRHYcIcC'),
    'algebratools': ('Higher Algebra', 'H. S. Hall and S. R. Knight (1894)', 'oB4PAAAAIAAJ'),
}
BOOKS = {k:(title,author,f'precalculus/{k}.txt') for k,(title,author,_) in EDITIONS.items()}
GUIDES = {
    'planetrig': ('Trigonometry','Connect angles, triangles and periodic functions.',
                      'Trace a point around a circle. When does its height change sign?',
                      'Mark the horizontal diameter and watch where the point crosses it.',
                      'Ask for the unit, quadrant and reference angle before calculating.'),
    'coordinates': ('Coordinate geometry','Translate between geometric conditions and equations.',
                    'How could you describe a circle without drawing it?',
                    'Name a center and hold the distance from it fixed.',
                    'Ask for a sketch and a point that satisfies the proposed equation.'),
    'algebratools': ('Algebra for calculus','Simplify expressions while preserving restrictions.',
                     'Why can a graph have a hole even when nearby values look ordinary?',
                     'Try cancelling a shared factor and note where it was zero.',
                     'Check the original domain separately from the limit.'),
}


def inventory(course):
    entries = []
    for number,line in enumerate((ROOT/BOOKS[course][2]).read_text().splitlines(),1):
        page,key,title,example,note = line.split('|')
        if entries and int(page)<entries[-1]['page']:
            raise ValueError(f'Out of order reading in {course}')
        source = f'https://books.google.com/books?id={EDITIONS[course][2]}&pg=PA{int(page)}'
        entries.append(dict(lesson=number, page=int(page), skill=key, title=title,
                            example=example, note=note, source=source))
    return entries


def pi(q):
    q = F(q)
    if not q:
        return '0'
    return (('−' if q<0 else '') + (str(abs(q.numerator)) if abs(q.numerator)!=1 else '')
            + 'π' + (f'/{q.denominator}' if q.denominator!=1 else ''))


def root(n):
    a = max(k for k in range(1,isqrt(n)+1) if n%(k*k)==0)
    b = n//(a*a)
    return str(a) if b==1 else (str(a) if a>1 else '')+f'√{b}'


ANGLES = (30,45,60,120,135,150,210,225,240,300,315,330)
TRIPLES = ((3,4,5),(5,12,13),(8,15,17),(7,24,25),(9,40,41),(12,35,37))


def point(deg, scale=1):
    def coord(square, negative):
        magnitude = root(square*(scale//2)**2) if scale%2==0 else root(square*scale*scale)+'/2'
        return ('−' if negative else '')+magnitude
    ref = min(deg%180,180-deg%180)
    s = {30:1,45:2,60:3}[ref]
    return coord(4-s,90<deg<270),coord(s,deg>180)


def task(key,i,j):
    """i selects the data. j selects the task within the three-item sheet."""
    n = i+2
    a,b,c = TRIPLES[i%6]
    if i>=6:
        a,b = b,a
    d = ANGLES[i]
    t = pi(F(d,180))
    x,y = point(d)
    if key=='radians':
        return [
            (f'Convert {d}° to radians.',t,'Uses π/180.','Simplifies exactly.'),
            (f'Convert {t} radians to degrees.',f'{d}°','Uses 180/π.','Gives degrees.'),
            (f'Find the arc length for radius {n} cm and angle {d}°.',pi(F(n*d,180))+' cm','Uses radians in rθ.','Gives a length.'),
        ][j]
    if key=='triangle':
        return (f'A right triangle has legs {a} and {b}. For the angle opposite {a}, find the hypotenuse and {("sine","cosine","tangent")[j]}.',
                f'{c} and {(F(a,c),F(b,c),F(a,b))[j]}','Uses the Pythagorean theorem.','Chooses the correct ratio.')
    if key=='circle':
        return [
            (f'Find the unit point at {d}°.',f'({x}, {y})','Uses exact magnitudes.','Gets both signs.'),
            (f'Give the quadrant and unit point at {t}.',f'Q{1+d//90}, ({x}, {y})','Locates quadrant.','Gives cosine then sine.'),
            (f'Which angle in [0°, 360°) gives ({x}, {y})?',f'{d}°','Identifies reference angle.','Selects correct quadrant.'),
        ][j]
    if key=='waves':
        amp,shift = 2+i%4, i%5+1
        expression = f'y = {amp} sin({n}x) + {shift}'
        return [
            (f'Find amplitude and period of {expression}.',f'{amp}, {pi(F(2,n))}','Identifies amplitude.','Divides 2π by frequency.'),
            (f'Find the midline and range of {expression}.',f'y = {shift}, [{shift-amp}, {shift+amp}]','Finds midline.','Uses both extrema.'),
            (f'Sketch one cycle of {expression} from x = 0. Label its first peak.',
             f'Peak ({pi(F(1,2*n))}, {shift+amp}). Cycle ends at {pi(F(2,n))}.','Draws one full sine cycle.','Labels the first peak.'),
        ][j]
    if key=='addition':
        u,v = F(a,c), F(b,c)
        return (f'A is acute with sin A = {u}. Find {("sin(A + 30°)","cos(A + 60°)","sin(A − 30°)")[j]}.',
                (f'({a}√3 + {b})/{2*c}',f'({b} − {a}√3)/{2*c}',f'({a}√3 − {b})/{2*c}')[j],
                f'Gets cos A = {v}.','Applies the correct sum or difference rule.')
    if key=='double':
        return (f'For acute A with tan A = {a}/{b}, find {("sin","cos","tan")[j]}(2A).',
                str((F(2*a*b,c*c),F(b*b-a*a,c*c),F(2*a*b,b*b-a*a))[j]),
                'Recovers the sides or uses tangent directly.','Uses the correct double-angle formula and sign.')
    if key=='identities':
        expr,answer,excluded = [
            (f'{n}(1 − cos² x)/sin x',f'{n} sin x','sin x'),
            (f'{n} tan x cos x',f'{n} sin x','cos x'),
            (f'{n}/(1 + tan² x)',f'{n} cos² x','cos x')][j]
        return (f'Simplify {expr}. State the original restrictions.',f'{answer} where {excluded} ≠ 0.',
                'Uses a valid identity.','Preserves excluded inputs.')
    if key=='equations':
        fun,value,other = ('cos',x,360-d) if j==1 else ('sin',y,(180-d)%360)
        angles = sorted((d,other))
        return (f'Solve {n} {fun} x = {n}({value}) for 0 ≤ x < 2π.',
                ' and '.join(pi(F(v,180)) for v in angles),'Isolates the ratio.','Gives both angles in radians.')
    if key=='oblique':
        if j==1:
            return (f'A = 30°, B = 45° and a = {n}. Find the opposite side b and angle C.',
                    f'{n}√2 and 105°','Matches opposite sides in the sine rule.','Computes the remaining angle.')
        sign = 1 if j==2 else -1
        return (f'Sides {n} and {n+2} enclose {120 if j==2 else 60}°. Find the third side.',
                root(n*n+(n+2)**2+sign*n*(n+2)),'Uses the cosine rule and included angle.','Takes the positive square root.')
    if key=='heights':
        rise = (f'{n}√3',str(3*n),f'{3*n}√3')[j]
        return (f'On level ground {3*n} m from a pole, the angle from eye level to the top is {(30,45,60)[j]}°. Eyes are 1.5 m high. Find the pole height.',
                f'({rise} + 1.5) m','Uses horizontal distance times tangent.','Adds eye height and gives units.')
    if key=='smallangles':
        if j==2:
            return (f'Find the limit of sin({n}x)/sin(3x) as x → 0 in radians.',
                    str(F(n,3)),'Rescales both sine terms.','Divides the limiting factors.')
        den = (1,2)[j]
        return (f'Find the limit of sin({n}x)/({den}x) as x → 0 in radians. Is the quotient defined at zero?',
                f'{F(n,den)}. Undefined at zero.','Rescales to sin t/t.','Separates limit from value.')
    if key=='inverse':
        arg = (f'arcsin(sin {t})',f'arccos(cos {t})',f'arctan(tan {t})')[j]
        value = ((d+90)%360-90 if d<90 or d>270 else 180-d,min(d,360-d),(d+90)%180-90)[j]
        return (f'Find {arg} in radians. State the principal range.',
                pi(F(value,180))+' in '+('[-π/2, π/2]','[0, π]','(−π/2, π/2)')[j],
                'States the range.','Selects the correct representative.')
    if key=='distance':
        if j==1:
            return (f'A segment starts at ({n}, −2) and has midpoint ({n+3}, {i}). Find its other endpoint.',
                    f'({n+6}, {2*i+2})','Doubles the midpoint.','Subtracts the starting coordinates.')
        if j==2:
            return (f'The distance from (0, 0) to ({a}, y) is {c}. Find every possible y.',
                    f'±{b}','Solves the squared distance equation.','Keeps both signs.')
        return (f'Find the distance and midpoint from ({n}, −2) to ({n+a}, {b-2}).',
                f'{c}, ({n+F(a,2)}, {F(b,2)-2})','Uses coordinate differences for distance.','Averages each coordinate.')
    if key=='locus':
        if j==1:
            return (f'For (x − {n})² + (y + 2)² = {c*c}, give the center and both points with x = {n+a}.',
                    f'({n}, −2), ({n+a}, {b-2}), ({n+a}, {-b-2})','Reads the center.','Solves for both heights.')
        if j==2:
            return (f'Write the circle with diameter endpoints ({n}, 0) and ({n+6}, 8).',
                    f'(x − {n+3})² + (y − 4)² = 25','Uses the midpoint.','Uses half the diameter as radius.')
        return (f'Write the circle with center ({n}, −{j+1}) and radius {c}. Give its rightmost point.',
                f'(x − {n})² + (y + {j+1})² = {c*c}. ({n+c}, −{j+1})','Sets up squared distance.','Moves one radius right.')
    if key=='lines':
        if j==2:
            return (f'On y = x² compare secant slopes from x = {n} to x = {n+1} and from x = {n} to x = {n}.5.',
                    f'{2*n+1} and {2*n}.5. The second is smaller by 0.5.','Uses the two different runs.','Compares slopes.')
        k = j+1
        return (f'Find the secant line on y = x² through the points at x = {n} and x = {n+k}.',
                f'y − {n*n} = {2*n+k}(x − {n})','Computes slope.','Gives a line through both points.')
    if key=='polar':
        X,Y = point(d,2*n)
        if j==1:
            return (f'Convert ({X}, {Y}) to polar form with r > 0 and 0 ≤ θ < 2π.',f'({2*n}, {t})','Gets radius.','Chooses the correct quadrant.')
        return (f'Convert polar (r, θ) = ({2*n}, {t}) to Cartesian coordinates.',f'({X}, {Y})','Uses r cos θ.','Uses r sin θ.')
    if key=='ellipse':
        if j==1:
            return (f'Eliminate t from x = {n} cos t and y = {n+1} sin t. Identify the longer axis.',
                    f'x²/{n*n} + y²/{(n+1)**2} = 1. Vertical.','Adds the normalized squares.','Compares semiaxes.')
        if j==2:
            return (f'Find the point on x = {2*n} cos t, y = {2*n+2} sin t at t = π/3.',
                    f'({n}, {n+1}√3)','Evaluates cosine and sine.','Scales the coordinates separately.')
        return (f'Parametrize x²/{(n+2)**2} + y²/{n*n} = 1 and find the intercepts.',
                f'({n+2} cos t, {n} sin t), (±{n+2}, 0), (0, ±{n}).','Provides a valid parametrization.','Finds all four intercepts.')
    if key=='hyperbola':
        if j==1:
            return (f'Find a horizontal hyperbola centered at the origin with vertices (±{n}, 0) and asymptotes y = ±2x.',
                    f'x²/{n*n} − y²/{4*n*n} = 1','Finds a from vertices.','Uses slope to find b.')
        if j==2:
            return (f'Which axis do the branches of y²/{n*n} − x²/9 = 1 open along? Find both vertices.',
                    f'Vertical. (0, ±{n})','Identifies the positive term.','Solves at x = 0.')
        return (f'Find the vertices and asymptotes of x²/{n*n} − y²/{(n+1)**2} = 1.',
                f'(±{n}, 0), y = ±({n+1}/{n})x','Finds vertices.','Gets both limiting slopes.')
    if key=='functions':
        side = '≤' if j==1 else '≥'
        sign = '−' if j==1 else '+'
        return (f'Find the inverse of f(x) = (x − {n})² + {j} for x {side} {n}. Give its domain.',
                f'{n} {sign} √(x − {j}), x ≥ {j}','Chooses correct square-root branch.','States inverse domain.')
    if key=='binomial':
        k = j+1
        return (f'Find the coefficient of x^({n+3-k}) in (x + {j+2})^({n+3}).',
                str(comb(n+3,k)*(j+2)**k),'Chooses the correct binomial coefficient.','Includes the constant power.')
    if key=='logs':
        if j==1:
            return (f'Combine log base 2 of x and log base 2 of {n} by addition. When is the sum defined?',
                    f'log base 2 of ({n}x), x > 0','Uses the product rule.','Requires positive input.')
        if j==2:
            return (f'Solve 2^(x + {n}) = 32. Check by substitution.',
                    f'x = {5-n}. The exponent becomes 5.','Equates exponents.','Verifies the original equation.')
        base = j+2
        return (f'Solve log base {base} of (x − {n}) = {j+2}. Check the domain.',
                f'x = {n+base**(j+2)}, x > {n}','Inverts the logarithm.','Checks positive argument.')
    if key=='series':
        ratio = (F(1,2),F(-1,3),F(3,2))[j]
        return (f'A geometric series starts at {n} with ratio {ratio}. Does it converge? If so, find its sum.',
                str(n/(1-ratio)) if abs(ratio)<1 else 'Diverges.','Tests absolute ratio against 1.','Gives the sum or explains divergence.')
    if key=='holes':
        if j==1:
            return (f'Which value of k makes (x² − k)/(x − {n}) have a removable hole at x = {n}? Explain.',
                    f'k = {n*n}. Numerator must vanish and contain the same linear factor.','Substitutes the missing input.','Explains cancellation.')
        if j==2:
            return (f'Can assigning a value at x = {n} make 1/(x − {n}) continuous there? Explain.',
                    'No. The one-sided values grow without bound with opposite signs.','Distinguishes an asymptote from a hole.','Explains why no finite limit exists.')
        return (f'Find the limit of (x² − {n*n})/(x − {n}) as x → {n}. What point is missing?',
                f'{2*n}. Hole at ({n}, {2*n}).','Factors and cancels away from the hole.','Gives limit and point.')
    if key=='quotient':
        return (f'For f(x) = x² + {j+1}x simplify [f({n} + h) − f({n})]/h. Find the limiting slope as h → 0.',
                f'{2*n+j+1} + h for h ≠ 0. Slope {2*n+j+1}.','Expands and cancels h correctly.','Takes the limit.')
    raise ValueError(key)


def rooms(course,entries):
    for entry in entries:
        key = entry['skill']
        yield dict(key=key, lesson=entry['lesson'], source=entry['source'], title=entry['title'],
                   example=entry['example'], parent=entry['note'],
                   sheets=[[task(key,(seed+offset)%12,j) for j,offset in enumerate((0,4,9))]
                           for seed in range(12)])


def source_link(url):
    return any(url.startswith(f'https://books.google.com/books?id={edition}&pg=PA')
               and url.split('=PA')[-1].isdigit() for _,_,edition in EDITIONS.values())


def illustration(skill):
    """Generate reference figures in the local reading, independent of external scans."""
    from math import pi as half_turn, sin
    if skill in ('circle','polar','triangle'):
        label = 'At 30 degrees, the horizontal leg is √3/2 and the vertical leg is 1/2.'
        drawing = """
        <circle cx="160" cy="120" r="96" fill="none" stroke="#8aa79e"/>
        <path d="M40 120H280 M160 10V230" stroke="#8aa79e"/>
        <path d="M160 120L243.14 72V120Z" fill="#e1f1e9" stroke="#18594b" stroke-width="2"/>
        <path d="M235 120V112H243" stroke="#18594b" fill="none"/>
        <text x="187" y="139">√3/2</text><text x="250" y="102">1/2</text>
        <text x="192" y="92">1</text><text x="201" y="116">30°</text>
        <text x="222" y="63">(√3/2, 1/2)</text>"""
    elif skill=='waves':
        label = 'One cycle of 3 sin(2x) + 1, with a peak of 4 and trough of −2.'
        points = ' '.join(f'{40+2*i},{110-72*sin(half_turn*i/60):.2f}' for i in range(121))
        drawing = f"""
        <path d="M40 20V200 M32 134H302" stroke="#728a81"/>
        <path d="M40 110H280" stroke="#8c5635" stroke-dasharray="4 4"/>
        <polyline points="{points}" fill="none" stroke="#18594b" stroke-width="2.5"/>
        <text x="20" y="43">4</text><text x="20" y="115">1</text><text x="10" y="187">−2</text>
        <text x="82" y="28">π/4</text><text x="139" y="156">π/2</text>
        <text x="193" y="206">3π/4</text><text x="276" y="155">π</text><text x="300" y="130">x</text>"""
    else:
        return ''
    return (f'<svg role="img" aria-label="{label}" viewBox="0 0 320 240" fill="#173e34" '
            f'font-family="Georgia,serif" font-size="15">{drawing}</svg>')
