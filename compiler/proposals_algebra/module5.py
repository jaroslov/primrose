"""Three-task Algebra I Module 5 variants. Each key gives two grading checks."""
from random import Random


def poly(*terms):
    parts = []
    for degree, n in reversed(list(enumerate(reversed(terms)))):
        if n:
            sign = (' − ' if n < 0 else ' + ') if parts else ('−' if n < 0 else '')
            coeff = '' if degree and abs(n)==1 else str(abs(n))
            parts.append(sign + coeff + ('', 'x', 'x²', 'x³')[degree])
    return ''.join(parts) or '0'


def factor(root):
    return '(' + poly(1,-root) + ')'


def plane(*plots, bounds=(-6,6,-6,6)):
    return [dict(bounds=list(bounds), plots=list(plots))]


def parabola(a,h,k):
    return dict(kind='quadratic', a=a, h=h, k=k)


def generate(course, room, seed):
    r = Random(f'{course}/{room}/{seed}')
    h = r.choice([-3,-2,-1,1,2,3])
    k = r.choice([-2,-1,1,2])
    a = r.choice([-2,-1,1,2])
    d = r.choice([1,2,3])
    u,v = h-d,h+d
    vertex = f'({h}, {k})'
    opening = 'up' if a>0 else 'down'
    extremum = 'minimum' if a>0 else 'maximum'
    eq = (str(a) if abs(a)>1 else '−' if a<0 else '') + factor(h)+'²'+f' {k:+d}'
    eq = eq.replace('+','+ ').replace('-','− ')
    if course=='parabolas':
        if room=='explore':
            m = r.randint(4,20)
            return [
                (f'A wall forms one side of a rectangular pen. Use {4*m} m of fence on the other three. If each end is x m, find the opposite side and allowed x.',
                 f'Count two ends. Length {4*m} − 2x m, with 0 < x < {2*m}.', []),
                ('Write the area A(x) in standard form. What do the zeros mean here?',
                 f'A = {poly(-2,4*m,0)}. At 0 and {2*m} m one dimension vanishes.', []),
                ('What dimensions maximize the area? Explain why and give the area with units.',
                 f'Downward parabola with axis x = {m}. Dimensions {m} by {2*m} m, area {2*m*m} m².', [])]
        if room=='features':
            return [
                (f'For f(x) = {poly(a,-2*a*h,a*u*v)}, name the form and find the y-intercept.',
                 f'Standard form. Substitute zero to get (0, {a*u*v}).', []),
                (f'The same function is {a}{factor(u)}{factor(v)}. Find its zeros and axis of symmetry.',
                 f'Zeros {u} and {v}. Their midpoint gives x = {h}.', []),
                ('Find the vertex and classify the extremum. Use the grid to sketch the parabola.',
                 f'{extremum.title()} at ({h}, {-a*d*d}). Opens {opening} through both zeros.',
                 plane(bounds=(-7,7,-20,20)) if d==3 or abs(a*d*d)>6 else plane())]
        if room=='vertical':
            return [
                (f'Compare f(x) = x² with g(x) = {poly(a,0,k)}. Describe the changes in order.',
                 f'Multiply outputs by {a} including its sign. Then shift by {k} vertically.', []),
                (f'Write the point mapping. Where does ({d}, {d*d}) on f land on g?',
                 f'(x,y) → (x, {a}y + ({k})). Image ({d}, {a*d*d+k}).', []),
                ('Draw g. Label its vertex and two points equally far from the axis.',
                 f'Vertex (0, {k}). Check (±1, {a+k}) and opening {opening}.',plane())]
        if room=='vertex':
            return [
                (f'Given g(x) = {eq}, find the vertex and name the horizontal translation from y = x².',
                 f'Vertex {vertex}. Horizontal displacement {h}, with positive right.', []),
                ('Sketch g and mark the images of the parent points (−1, 1) and (1, 1).',
                 f'Opens {opening}. Images ({h-1}, {a+k}) and ({h+1}, {a+k}).',plane()),
                (f'For f(x) = x², rewrite f({d+1}x) as a multiple of f(x). Describe the horizontal scale.',
                 f'{(d+1)**2}f(x). Horizontal distances multiplied by 1/{d+1}.', [])]
    if course=='polynomials':
        b,c = r.randint(2,8),r.randint(2,8)
        if room=='combine':
            f,g = poly(a,h,b),poly(k,c,-d)
            return [
                (f'Let F(x) = {f} and G(x) = {g}. Write F + G in standard form.',
                 f'Combine like degrees. {poly(a+k,h+c,b-d)}.',[]),
                ('Find G − F. Show what happens to each sign when you remove parentheses.',
                 f'Negate every term of F. {poly(k-a,c-h,-d-b)}.',[]),
                (f'Expand {b}x({f}) and arrange by descending powers.',
                 f'Distribute to all terms. {poly(b*a,b*h,b*b,0)}.',[])]
        if room=='products':
            return [
                (f'Use an area model to multiply ({poly(a,b)})({poly(c,h)}).',
                 f'Four cells, middle coefficient {a*h+b*c}. {poly(a*c,a*h+b*c,b*h)}.',[]),
                (f'Expand ({poly(b,-d)})². Show the two cross products.',
                 f'Two terms of −{b*d}x. {poly(b*b,-2*b*d,d*d)}.',[]),
                (f'Multiply ({poly(1,h,k)})({poly(a,c)}). Show your partial products.',
                 f'Six cells before combining. {poly(a,c+h*a,h*c+k*a,k*c)}.',[])]
        if room=='divide':
            return [
                (f'Divide {poly(a,b-a*h,-h*b)} by {poly(1,-h)}. Show the leading term step.',
                 f'First term {poly(a,0)}. Quotient {poly(a,b)}, remainder 0.',[]),
                (f'Divide {poly(1,h-k,-h*k+d)} by {poly(1,-k)}. Verify by multiplication.',
                 f'Quotient {poly(1,h)}, remainder {d}. Multiply and add the remainder.',[]),
                (f'Divide {poly(a,c,b*a,b*c+h)} by {poly(1,0,b)}. Why can you stop?',
                 f'Quotient {poly(a,c)}, remainder {h}. Its degree is less than two.',[])]
    if course=='quadratics':
        if room=='solutions':
            rad = r.choice([2,3,5,6,7,8,10])
            return [
                (f'Use the graph of y = x² to solve x² = {d*d}. Draw the horizontal line and mark both points.',
                 f'y = {d*d} intersects at x = ±{d}. Both are {d} units from x = 0.',
                 plane(parabola(1,0,0), bounds=(-5,5,-2,10))),
                (f'Solve x² = {rad} exactly and explain the symmetry.',
                 f'±√{rad}. Opposite values at equal distance from zero.',[]),
                (f'Compare the numbers of real solutions of x² = 0 and x² = −{abs(h)}. Explain.',
                 'One at zero, none for a negative number. Real squares are nonnegative.',[])]
        if room=='vertexform':
            return [
                (f'Sketch y = {factor(h)}² − {d*d}. Mark the vertex and symmetry axis.',
                 f'Vertex ({h}, −{d*d}). Opens up about x = {h}.',plane(bounds=(-7,7,-10,4))),
                ('Solve for both zeros. How far is each from the axis?',
                 f'x = {h} ± {d}, giving {u} and {v}. Both distances are {d}.',[]),
                (f'How far must this graph move up to have one real zero? What if it moves farther?',
                 f'Up {d*d} gives a tangent at x = {h}. Farther up gives no real roots.',[])]
        if room=='factor':
            n = r.choice([2,3,5,6,7,10])
            return [
                (f'Factor and solve {poly(1,-2*h,u*v)} = 0.',
                 f'{factor(u)}{factor(v)} = 0. Roots {u}, {v}.',[]),
                (f'Complete the square to solve {poly(1,-2*h,h*h-n)} = 0 exactly.',
                 f'{factor(h)}² = {n}. Roots {h} ± √{n}.',[]),
                (f'Solve {poly(d+1,-(d+1)*k,0)} = 0 by taking out a common factor. Check both roots.',
                 f'Factor {d+1}x{factor(k)}. Roots 0 and {k} both give zero.',[])]
        if room=='formula':
            t,b = r.randint(2,6),r.randint(1,3)
            speed = 5*(t-b)
            return [
                (f'A ball starts {5*t*b} m high at signed velocity {speed} m/s. Gravity contributes −5t² m after t seconds. Set up the ground equation.',
                 f'{poly(-5,speed,5*t*b).replace("x","t")} = 0. Use height in m and time in s.',[]),
                ('Use the quadratic formula. Give both roots and explain which time represents impact.',
                 f'Discriminant {25*(t+b)**2}. Roots −{b} and {t}, only {t} s is after launch.',[]),
                (f'For {poly(1,-2*h,h*h+k)} = 0, use the discriminant to count real solutions.',
                 f'D = {-4*k}. There are {2 if k<0 else 0} distinct real roots.',[])]
        if room=='model':
            peak = r.randint(5,9)
            center = r.randint(2,4)
            pts = [[x,peak-(x-center)**2] for x in range(center-2,center+3)]
            return [
                ('Compare successive changes in the plotted data. Why choose a quadratic over a line?',
                 'Changes 3, 1, −1, −3. Constant second differences of −2 support a quadratic.',
                 plane(dict(kind='points',points=pts), bounds=(-1,7,-1,10))),
                ('Use the highest point and a neighbor to build a model in vertex form.',
                 f'Vertex ({center}, {peak}), scale −1. y = {peak} − {factor(center)}².',[]),
                (f'Estimate y at x = {center+0.5}. Would you trust the model at x = 30? Explain.',
                 f'Interpolation gives {peak-0.25}. 30 is outside the observed interval, so extrapolation is uncertain.',[])]
    raise ValueError((course, room))
