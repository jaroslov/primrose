"""Parameterized Algebra I practice. Each generator gives the key first.
The player shuffles choices and preserves distractor elimination priority.
"""


def card(prompt, answer, wrong, hint, work, *plots):
    result = dict(prompt=prompt, answers=[str(x) for x in [answer, *wrong]], hint=hint, work=work)
    if plots:
        result['graph'] = dict(bounds=[-5, 5, -5, 5], plots=list(plots))
    return result


def points(*pairs):
    return dict(kind='points', points=pairs)


def pair(x, y):
    return f'({x}, {y})'


def functions(i):
    a, b = i+3, 2+i%3
    yield 'input', card(f'A shop charges ${a} plus ${b} per print. Total cost depends on the number of prints. Which is the input?',
        'Number of prints', ['Total cost', 'Flat fee', 'Price per print'],
        'Which quantity can the customer vary?', f'In C(n) = {a} + {b}n, the customer chooses n. The two prices are fixed.')
    yield 'model', card(f'A colony starts with {a} cells and multiplies by {b} each hour. Which model gives the count after t hours?',
        f'{a} · {b}^t', [f'{b} · {a}^t', f'{a} + {b}t', f'{a} · {b}t'],
        'Check the value at hour zero, then the growth factor.', f'There are {a} cells at t = 0. Each hour contributes one more factor of {b}.')
    yield 'output', card(f'Weekly pay is ${10*a} plus ${b} per delivery. What is the output of the pay function?',
        'Weekly pay in dollars', ['Deliveries per week', 'Dollars per delivery', 'Weeks worked'],
        'Ask what the function calculates.', f'For d deliveries, P(d) = {10*a} + {b}d dollars. The input is a count and the result is money.')
    h = [-2, -1, 1, 2][i%4]
    v = 1 if i<4 else -1
    yield 'symmetry', card('Which vertical line divides the parabola into mirror images?',
        f'x = {h}', [f'y = {h}', f'x = {-h}', 'x = 0'],
        'Locate the turning point. A vertical line has a fixed x-coordinate.',
        f'The vertex is {pair(h,-2*v)}. The axis is x = {h}.',dict(kind='quadratic',a=v,h=h,k=-2*v))
    x, y = (1 if i%2 else -1), (1 if i%4<2 else -1)
    quad = {(1,1):'I',(-1,1):'II',(-1,-1):'III',(1,-1):'IV'}
    q = quad[x,y]
    yield 'quadrant', card('Which quadrant contains the entire segment?', q, [t for t in quad.values() if t!=q],
        'Read the signs of x and y along the segment.', f'Both endpoints have the signs of {pair(x,y)}. The segment stays in quadrant {q}.',
        dict(kind='segment',x1=x,y1=y*(i//4+1),x2=4*x,y2=3*y))
    missing = list(quad)[i%4]
    yield 'quadrants', card('Which quadrant has no plotted point?',quad[missing],[q for k,q in quad.items() if k!=missing],
        'Check each sign pair, starting at the upper right and moving counterclockwise.',
        f'No point has the signs of {pair(*missing)}. That leaves quadrant {quad[missing]} empty.',
        points(*[(u*(j+1),w*(2+i//4)) for j,(u,w) in enumerate(quad) if (u,w)!=missing]))


def statistics(i):
    s = 1 if i%2 else -1
    x, y = i%4+1, -(i//4+1)
    yield 'plot', card('Which ordered pair is plotted?', pair(x,y), [pair(y,x),pair(-x,y),pair(x,-y)],
        'Move horizontally first, then vertically.',f'Move {x} right and {-y} down to reach {pair(x,y)}.',points((x,y)))
    scatter = [(t,s*t) for t in (-4,-3,-2,-1,1,2,3,4)]
    scatter[i] = (scatter[i][0],scatter[i][1]-s*(1 if i>=4 else -1))
    yield 'trend', card('What pattern best describes the scatterplot?',
        'Positive linear trend' if s>0 else 'Negative linear trend',
        ['Negative linear trend' if s>0 else 'Positive linear trend','No association','A perfectly straight line'],
        'Read the cloud from left to right. Check whether every point lies on one line.',
        'The points generally '+('rise' if s>0 else 'fall')+' as x increases. One point departs from the line.',points(*scatter))
    r = s*(i//2+1)
    pred = 2*(i+1)+5
    yield 'residual',card(f'The fitted line is ŷ = 2x + 5. What is the residual for {pair(i+1,pred+r)}?',
        r,[-r,pred,pred+r], 'Residual = observed − predicted.',
        f'At x = {i+1}, the prediction is {pred}. Subtract to get {pred+r} − {pred} = {r}.')
    contexts = [('ice cream sales','sunburns','hot weather'),('shoe size','reading level','age'),
                ('fire engines sent','fire damage','fire size'),('umbrellas sold','wet roads','rain'),
                ('hot drink sales','heating costs','cold weather'),('park visits','sunscreen sales','sunshine'),
                ('library loans','school enrollment','town size'),('number of doctors','number of schools','population')]
    a,b,c = contexts[i]
    yield 'causation',card(f'A survey finds a strong positive correlation between {a} and {b}. What follows from that alone?',
        'Higher values tend to occur together.', ['The first causes the second.','The second causes the first.','Doubling one always doubles the other.'],
        'The study observed a pattern. Did it control other influences?',
        f'Both could be influenced by {c}. An association alone gives no causal direction.')
    n = (i+2)*10
    yield 'variance',card(f'In a simple linear regression with intercept, r = {s*n/100:g}. What percentage of variation in y is explained?',
        f'{n*n//100}%', [f'{n}%',f'{100-n*n//100}%',f'{n*n/10000:g}%'],
        'Square the correlation before converting to a percentage.',
        f'({s*n/100:g})² = {n*n/10000:g}, or {n*n//100}%. The sign of r describes direction.')


def changes(i):
    m, b = i+2, i+3
    yield 'stretch',card(f'For f(x) = x, what is the slope of g(x) = {m}f(x)?',m,[1,-m,f'1/{m}'],
        'Substitute x for f(x).',f'g(x) = {m}x. Every unit of run produces {m} units of rise.')
    yield 'scale',card(f'If f(2) = {b}, what is g(2) for g(x) = {m}f(x)?',m*b,[b,m+b,m*2],
        'Multiply the output, keeping the input fixed.',f'g(2) = {m} · {b} = {m*b}.')
    yield 'crossing',card(f'Which point is on both y = x + {b} and y = {m}x + {b}?',
        pair(0,b),[pair(b,0),pair(0,-b),pair(1,b+1)],
        'Look for the same y-intercept.',f'Setting x = 0 gives y = {b} on both lines. Their slopes differ.')
    yield 'shift',card(f'Which shift of the graph of f works for any function when g(x) = f(x − {m}) + {b}?',
        f'Right {m}, up {b}',[f'Left {m}, up {b}',f'Right {m}, down {b}',f'Left {m}, down {b}'],
        'Find the new input that produces f(0).',f'At x = {m}, g gives f(0) + {b}. Every point moves right {m} and up {b}.')
    yield 'intercept',card(f'For f(x) = x, find the y-intercept of g(x) = f(x − {m}) + {2*b}.',
        2*b-m,[2*b+m,-m,2*b], 'Set x = 0.',f'g(0) = −{m} + {2*b} = {2*b-m}.')
    yield 'domain',card(f'Walk {m*b} km at {m} km/h. Which time interval in hours models the trip from start through arrival?',
        f'[0, {b}]',[f'[0, {m*b}]',f'[0, {m}]',f'[{b}, ∞)'],
        'Time equals distance divided by speed.',f'Arrival is at {m*b} ÷ {m} = {b} hours. Include both endpoints.')
    yield 'perpendicular',card(f'What slope is perpendicular to a line of slope {m}?',f'−1/{m}',[f'1/{m}',-m,m],
        'The product of perpendicular finite nonzero slopes is −1.',f'{m} · (−1/{m}) = −1.')


def systems(i):
    a, b = i+2, i+3
    ops = ['≤','<','≥','>']
    descriptions = ['Solid, below','Dashed, below','Solid, above','Dashed, above']
    j = i%4
    yield 'boundary',card(f'How should you graph y {ops[j]} {a}x − 3?',descriptions[j],
        [d for d in descriptions if d!=descriptions[j]],'Equality includes the boundary. Compare y with the line height.',
        ('Equality is included. ' if j%2==0 else 'Equality is excluded. ')+('Smaller y lies below.' if j<2 else 'Larger y lies above.'))
    labels = ['Both','First only','Second only','Neither']
    p,q = a+b+(1 if j in (0,1) else 0),2*a-b-(1 if j in (1,3) else 0)
    yield 'feasible',card(f'At {pair(a,b)}, which inequalities hold? First x + y < {p}. Second 2x − y ≤ {q}.',
        labels[j],[d for d in labels if d!=labels[j]],'Test each expression separately. Check strict inequality at equality.',
        f'The first test is {a+b} < {p} ({a+b<p}). The second is {2*a-b} ≤ {q} ({2*a-b<=q}).')
    description=f'Plans cost A = {10+3*a} + 2m and B = 10 + 5m dollars.'
    yield 'breakeven',card(description+' At what m are costs equal?',a,[3*a,a+1,-a],
        'Set A equal to B and subtract 2m and 10 from both sides.',f'{3*a} = 3m, so m = {a}.')
    yield 'price',card(description+f' At m = {2*a}, how much more does B cost than A?',3*a,[6*a,10+7*a,10+10*a],
        'Evaluate each cost, then subtract A from B.',f'B − A = {10+10*a} − {10+7*a} = {3*a} dollars.')
    yield 'cheaper',card(description+' For nonnegative whole m, when is B strictly cheaper?',f'm < {a}',
        [f'm ≤ {a}',f'm > {a}',f'm ≥ {a}'],'Write B < A. Do not include the tie.',f'10 + 5m < {10+3*a} + 2m reduces to 3m < {3*a}. Divide by 3.')
    yield 'intersection',card(f'Find the intersection of y = x + {a} and y = {a+2*b} − x.',pair(b,a+b),
        [pair(a+b,b),pair(-b,a+b),pair(b,a)],'Set the two expressions for y equal.',
        f'2x = {2*b}, so x = {b}. Substitute to get y = {a+b}.')
    yield 'substitute',card(f'If y = {a}x and x + y = {b*b}, find x.', b,[a,b*b,b+1],
        'Replace y with its expression in x.',f'x + {a}x = {b*b}, so {b}x = {b*b}. Divide by {b}.')
    yield 'eliminate',card(f'Solve for x by adding {a}x + y = {a*b+2} and x − y = {b-2}.',b,
        [a,b*b,b*b+2],'Opposite coefficients cancel y.', f'Adding gives {b}x = {b*b}. Divide by {b} to get {b}.')
    yield 'limit',card(f'You have ${a*b}. A notebook costs ${a}. Which inequality describes how many notebooks n you can afford?',
        f'n ≤ {b}',[f'n < {b}',f'n ≥ {b}',f'n ≤ {a*b}'],'Spending exactly your budget is allowed.',
        f'{a}n ≤ {a*b}. Dividing by {a} gives n ≤ {b}.')


def division(i):
    a,b=i+2,i+3
    yield 'quotient',card(f'Divide (x² + {a+b}x + {a*b}) by (x + {a}).',
        f'x + {b}',[f'x − {b}',f'x + {a}',f'x + {a+b}'],'Divide the leading terms, then subtract x times the divisor.',
        f'The difference is {b}x + {a*b} = {b}(x + {a}). The quotient is x + {b}.')
    rem = i+1
    yield 'remainder',card(f'Find the remainder when x² + {a+b}x + {a*b+rem} is divided by x + {a}.',
        rem,[0,-rem,a*b+rem],'Evaluate the dividend at the zero of the divisor.',
        f'At x = −{a}, the result is {a*a} − {(a+b)*a} + {a*b+rem} = {rem}.')
    yield 'cubic',card(f'Divide x³ + {a}x² + {b}x + {a*b+2} by x² + {b}. What is the quotient, ignoring the remainder?',
        f'x + {a}', [f'x + {b}',f'x − {a}',f'x² + {a}'],'Start with x³ ÷ x². Stop when the remainder has degree below two.',
        f'(x + {a})(x² + {b}) gives all but 2 of the dividend. The remainder 2 has degree zero.')


def sequences(i):
    a,d = i+5,i+2
    r = 2+i%3
    values = ', '.join(str(a+j*d) for j in range(4))
    yield 'difference',card(f'Find the common difference of {values}, …',d,[-d,a,a+4*d],
        'Subtract a term from the next one.',f'{a+d} − {a} = {d}. Each step adds {d}.')
    yield 'decreasing',card(f'Find the common difference of {a}, {a-d}, {a-2*d}, {a-3*d}, …',-d,
        [d,a,-a],'Subtract the earlier term from the next one.',f'{a-d} − {a} = −{d}. Each step subtracts {d}.')
    yield 'arithmetic',card(f'An arithmetic sequence begins {values}, … Which rule starts at n = 1?',
        f'{a} + {d}(n − 1)',[f'{a} + {d}n',f'{d} + {a}(n − 1)',f'{a} · {d}^(n − 1)'],
        'Count how many steps it takes to reach term n from term 1.', f'Start at {a} and take n − 1 steps of size {d}.')
    yield 'geometric',card(f'A geometric sequence begins {a}, {a*r}, {a*r*r}, … Which rule starts at n = 1?',
        f'{a} · {r}^(n − 1)',[f'{a} · {r}^n',f'{r} · {a}^(n − 1)',f'{a} + {r}(n − 1)'],
        'Divide successive terms. At n = 1 the power should be zero.', f'The ratio is {a*r} ÷ {a} = {r}. Multiply {a} by {r} exactly n − 1 times.')
    yield 'family',card(f'Which description fits {a}, {a*r}, {a*r*r}, {a*r**3}, …?',
        f'Geometric, ratio {r}',[f'Arithmetic, difference {a*r-a}',f'Geometric, ratio {a}','Neither arithmetic nor geometric'],
        'Compare differences and ratios.',f'The first two differences are {a*r-a} and {a*r*r-a*r}. Each term divided by its predecessor gives {r}.')
    yield 'arithmetic_family',card(f'Which description fits {values}, …?',
        f'Arithmetic, difference {d}',[f'Geometric, ratio {d}',f'Arithmetic, difference {a}','Neither arithmetic nor geometric'],
        'Look at consecutive differences.',f'Each difference is {d}. The sequence is arithmetic.')
    yield 'negative',card(f'Write {a}^(-{d}) using only positive exponents.',f'1/{a}^{d}',
        [f'−{a}^{d}',f'{a}^{d}',f'−1/{a}^{d}'],'A negative exponent takes a reciprocal.',
        f'{a}^(-{d}) · {a}^{d} = 1. Divide by {a}^{d}.')
    yield 'root',card(f'Simplify √{2*a*a}.',f'{a}√2',[f'2√{a*a}',f'{a*a}√2',f'{2*a}√2'],
        'Find the largest perfect square factor.', f'{2*a*a} = {a}² · 2. Take {a} outside the radical.')
    yield 'rational',card(f'For x > 0, write the square root of x^{2*d+1} as a power.',
        f'x^({2*d+1}/2)',[f'x^(2/{2*d+1})',f'x^{2*d+3}',f'x^{2*d-1}'],
        'A square root raises its argument to the power 1/2.', f'Multiply the exponent {2*d+1} by 1/2.')
    yield 'compound',card(f'${100*a} earns {d}% interest compounded annually. Which expression gives the balance after t years?',
        f'{100*a}({1+d/100:.2f})^t',[f'{100*a}({d/100:.2f})^t',f'{100*a} + {a*d}t',f'{100*a}({1-d/100:.2f})^t'],
        'Each year the balance keeps 100% and adds the interest rate.',f'The annual factor is {1+d/100:.2f}. Apply that factor t times.')
    yield 'decay',card(f'An item worth ${100*a} loses {d}% each year. What is its value after one year?',
        a*(100-d),[a*d,a*(100+d),100*a-d],'Keep the fraction remaining after the loss.',
        f'It retains {100-d}% of its value. Multiply {100*a} by {1-d/100:.2f}.')


def models(i):
    a,b=i+2,i+3
    yield 'vertex',card(f'Find the vertex of y = (x − {a})² + {b}.', pair(a,b),
        [pair(-a,b),pair(a,-b),pair(b,a)],'Make the squared term zero.',
        f'The square is least at x = {a}. At that input the height is {b}.')
    yield 'parabola',card(f'A pen uses {4*a} m of fencing on three sides against a wall. Each side perpendicular to the wall is x m. Find its area.',
        f'x({4*a} − 2x)',[f'x({4*a} − x)',f'2x({4*a} − 2x)',f'x({2*a} − x)'],
        'Subtract the two equal sides from the available fencing.',f'The third side measures {4*a} − 2x. Multiply this length by x.')
    yield 'second_difference',card(f'At equally spaced inputs, outputs are 0, {a}, {4*a}, {9*a}. Which differences are constant and nonzero?',
        f'Second differences of {2*a}',[f'First differences of {a}',f'Second differences of {a}',f'First differences of {2*a}'],
        'Compute the changes, then the changes of the changes.',f'The first differences are {a}, {3*a}, {5*a}. The second differences are both {2*a}.')
    yield 'inequality',card(f'Solve −{a}x ≤ −{a*b}.', f'x ≥ {b}',[f'x ≤ {b}',f'x ≥ −{b}',f'x ≤ −{b}'],
        'Dividing by a negative number reverses the inequality.',f'Divide by −{a}. The quotient is {b} and ≤ becomes ≥.')
    yield 'parallel',card(f'How are the lines y = {a}x + {b} and y = {a}x − {b} related?', 'Parallel and distinct',
        ['The same line','Perpendicular','Intersect once at the origin'],'Compare slopes first, then intercepts.',
        f'Both slopes equal {a}. The intercepts {b} and −{b} differ, so the lines never meet.')
    yield 'point_slope',card(f'Which line has slope {a} and passes through (1, {b})?',f'y − {b} = {a}(x − 1)',
        [f'y + {b} = {a}(x − 1)', f'y − {b} = {a}(x + 1)',f'y − {a} = {b}(x − 1)'],
        'Use y − y₁ = m(x − x₁).',f'Subtract {b} from y and 1 from x. The multiplier is {a}.')
    yield 'simple',card(f'How much interest does ${100*a} earn in two years at {b}% simple annual interest?',
        2*a*b,[a*b,100*a+2*a*b,100*a],'Simple interest uses the original principal each year.',
        f'One year earns ${a*b}. Two years earn ${2*a*b}.')
    yield 'equivalence',card(f'How many real solutions does {a}(x + {b}) = {a}x + {a*b+i%2} have?',
        'None' if i%2 else 'Infinitely many',['Infinitely many' if i%2 else 'None','Exactly one','Exactly two'],
        'Distribute, then cancel the variable terms.',f'This leaves {a*b} = {a*b+i%2}, which is '+('always false.' if i%2 else 'always true.'))


def algebra(i):
    a, b = i+2, i+3
    yield 'linear', card(f'Solve {a}x + 3 = {a*b+3}.',b,[a*b,-b,b+1],
        'Subtract 3 before dividing.',f'{a}x = {a*b}. Divide both sides by {a}.')
    yield 'literal',card(f'In {a}x + y = C, solve for x.', f'(C − y)/{a}',
        [f'C − y/{a}',f'(C + y)/{a}',f'{a}(C − y)'],'Isolate the entire x term first.',
        f'Subtract y from both sides. Divide all of C − y by {a}.')
    yield 'slope',card(f'Find the slope from (1, 2) to {pair(3,2+2*a)}.',a,[2*a,-a,f'1/{a}'],
        'Divide rise by run.',f'Rise = {2*a}. Run = 2. The quotient is {a}.')
    yield 'power',card(f'Simplify (x^{a})^{b}.',f'x^{a*b}',[f'x^{a+b}',f'x^{b}',f'x^{a}'],
        'A power of a power multiplies exponents.',f'There are {b} factors of x^{a}, giving x^{a*b}.')
    yield 'product',card(f'Simplify (x^{a})(x^{b}).',f'x^{a+b}',[f'x^{a*b}', 'x','x²'],
        'Count factors of the common base.',f'Add the exponents to get {a} + {b} = {a+b}.')
    yield 'collect',card(f'Simplify {b}x² − {a}x + {b}x.',f'{b}x² + x',
        [f'{b}x² − x', f'{b}x² + {a+b}x',f'{b+1}x²'],'Group terms with the same power.',
        f'The x coefficient is {b} − {a} = 1. Leave the x² term alone.')
    yield 'expand',card(f'Expand (x + {a})(x − {b}).',f'x² − x − {a*b}',
        [f'x² + x − {a*b}', f'x² − x + {a*b}', f'x² − {a*b}'],'Multiply all four pairs, including the cross terms.',
        f'The middle terms add to ({a} − {b})x = −x. The constant is −{a*b}.')
    yield 'factor',card(f'Factor x² − {a+b}x + {a*b}.',f'(x − {a})(x − {b})',
        [f'(x + {a})(x + {b})',f'(x − {a})(x + {b})',f'(x + {a})(x − {b})'],
        'Find two numbers with positive product and negative sum.',f'−{a} and −{b} multiply to {a*b} and add to −{a+b}.')
    yield 'zeros',card(f'Find all real solutions of (x − {a})² = {b*b}.',f'−1 and {a+b}',
        [f'{a+b} only','−1 only', f'1 and −{a+b}'],'Take both square roots.',
        f'x − {a} = ±{b}. Add {a} to each value.')
    yield 'discriminant',card(f'Find the discriminant of x² + {2*a}x + {a*a+b} = 0.',-4*b,
        [4*b, 4*a*a+4*(a*a+b), 4*a*a],'Compute the square of the linear coefficient minus four times the leading and constant coefficients.',
        f'{4*a*a} − {4*(a*a+b)} = −{4*b}. A negative discriminant means no real roots.')
    yield 'square',card(f'Complete the square for x² + {2*a}x + {a*a+b}.',f'(x + {a})² + {b}',
        [f'(x − {a})² + {b}',f'(x + {a})² − {b}',f'(x + {2*a})² + {b}'],
        'Halve the coefficient of x, then square it.',f'The square (x + {a})² contributes {a*a} to the constant. Add {b} more.')
    family = ['Linear','Quadratic','Exponential','Absolute value']
    rule = [f'{a}x + {b}',f'{a}x² + {b}',f'{a} · {b}^x',f'{a}|x| + {b}'][i%4]
    clue = ['The variable has degree one.','The leading term has degree two.','The variable is in the exponent.','The bars take the absolute value of x.'][i%4]
    yield 'classify',card(f'Which family contains f(x) = {rule}?',family[i%4],
        [name for name in family if name!=family[i%4]],'Look at how the rule uses x.',clue)
    yield 'vertical',card(f'If f(x) = x² and g(x) = −{a}f(x), where does the point (2, 4) move?',
        pair(2,-4*a),[pair(2,4*a),pair(-2,4),pair(2,4-a)],'Keep x unchanged and multiply the output.',
        f'g(2) = −{a} · 4 = −{4*a}.')


def bank():
    result = {}
    for i in range(8):
        for generator in (functions, statistics, changes, systems, division, sequences, models, algebra):
            for key, item in generator(i):
                answers = item['answers']
                if len(answers) != 4 or len(set(answers)) != 4 or not all(answers):
                    raise ValueError(f'{key} variant {i}: invalid choices {answers}')
                family = result.setdefault(key, [])
                if i != len(family) or any(old['prompt'] == item['prompt'] and
                                           old.get('graph') == item.get('graph') for old in family):
                    raise ValueError(f'{key} variant {i}: duplicate generator or prompt')
                family.append(item)
    return result


def compile_links(base, books):
    """Resolve links in both directions for the selected edition."""
    import json
    from .sequences import is_geometric
    catalog = json.loads((base/'catalogs/algebra-drills.json').read_text())
    cards = bank()
    reverse = {name: set() for name in cards}
    coverage = {}
    for course, book in books.items():
        if not book.get('tranche', '').startswith('AlgI-'):
            continue
        for key, room in book['rooms'].items():
            path = course + '/' + key
            spec = catalog.get(course, {}).get(key)
            if not spec:
                raise ValueError(f'{path}: missing drill mapping')
            sets = []
            for seed, sheet in enumerate(room['sheets']):
                if course == 'sequences' and isinstance(spec, dict):
                    routes = [spec['geometric' if is_geometric(key, seed, i) else 'arithmetic']
                              for i in range(len(sheet))]
                else:
                    routes = spec
                if not isinstance(routes, list) or len(routes) != len(sheet):
                    raise ValueError(f'{path}: expected one drill per question')
                for i, route in enumerate(routes, 1):
                    name = route.removeprefix('review/')
                    if name not in cards:
                        raise ValueError(f'{path} question {i}: unknown drill {route}')
                    slot = f'{path}/{i}'
                    reverse[name].add(slot)
                    coverage[slot] = 'direct' if name == route else 'review'
                sets.append(routes)
            if isinstance(spec, dict):
                room['practiceSets'] = sets
            else:
                room['practice'] = spec
    return {name: cards[name] for name, slots in reverse.items() if slots}, reverse, coverage
