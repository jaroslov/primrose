"""Matched problems for independent selection, setup and execution practice."""
from typing import NamedTuple


class Problem(NamedTuple):
    integral: str
    method: str
    clue: str
    setup: str
    answer: str


# References are to the narrative outline, not assertions of exact exercise ports.
METHODS = {
    'direct': ('Direct integration', 18, 'powersint standard', 'Move constant factors outside and separate sums. Check for the special power −1.'),
    'parts': ('Integration by parts', 20, 'parts', 'Use ∫ u dv = uv − ∫ v du. Pick a u that gets simpler when differentiated.'),
    'identity': ('Trigonometric identities', 20, 'squares', 'In radians, sin² t = (1 − cos(2t))/2 and cos² t = (1 + cos(2t))/2.'),
    'repeated': ('Repeated integration by parts', 20, 'repeated', 'Differentiate the polynomial once per step. Keep the minus sign on the entire remaining integral.'),
    'substitute': ('u-substitution', 20, 'substitute', 'Look for a function and its derivative. Replace every occurrence of x, including the differential.'),
    'fractions': ('Partial fractions', 20, 'linear quadratic repeatedfactor integratefractions', 'Factor the denominator. Find the coefficients of the simpler fractions and check by recombining.'),
    'trigsub': ('Trig substitution · supplement', 20, 'radical', 'Primrose extension. Choose an angle range so the radical has the correct sign. Work in radians.'),
}
STAGES = {
    'strategy': ('Choose a strategy', 'Name a method and explain why it fits. Stop there.',
                 'More than one method can work. Give a feature of the integrand that supports your choice.'),
    'setup': ('Set up the integral', 'Write the transformed integral. For repeated parts, set up both steps. Stop before evaluating.',
              'Show the substitution, identity, decomposition or parts formula and account for every factor.'),
    'execute': ('Finish a supplied setup', 'Finish from the given setup. Return to x and include the integration constant.',
                'Use the supplied transformation. Check the result by differentiating with respect to x.'),
}


def problem(kind, n):
    a = n + 2 if kind in ('identity','repeated') else n//3 + 2
    b = a + 1
    case = n % 3
    if kind == 'direct':
        return [
            Problem(f'∫ ({3*a}x² + {b}) dx','direct','Sum of powers.',
                    f'{3*a}∫ x² dx + {b}∫ 1 dx',f'{a}x³ + {b}x + C'),
            Problem(f'∫ ({a}/x − {b}) dx','direct','Reciprocal and constant.',
                    f'{a}∫ dx/x − {b}∫ 1 dx',f'{a} ln|x| − {b}x + C'),
            Problem(f'∫ ({a} cos x + {b}eˣ) dx','direct','Two standard derivatives.',
                    f'{a}∫ cos x dx + {b}∫ eˣ dx',f'{a} sin x + {b}eˣ + C')][case]
    if kind == 'parts':
        return [
            Problem(f'∫ {a}x cos x dx','parts','Differentiating x leaves a constant.',
                    f'u = {a}x, dv = cos x dx → {a}x sin x − {a}∫ sin x dx',f'{a}(x sin x + cos x) + C'),
            Problem(f'∫ {a}x eˣ dx','parts','Linear factor vanishes after two derivatives.',
                    f'u = {a}x, dv = eˣ dx → {a}x eˣ − {a}∫ eˣ dx',f'{a}(x − 1)eˣ + C'),
            Problem(f'∫ {a} ln x dx, x > 0','parts','A factor of x cancels the derivative of ln x.',
                    f'u = ln x, dv = {a} dx → {a}x ln x − {a}∫ 1 dx',f'{a}x(ln x − 1) + C')][case]
    if kind == 'identity':
        sign = '−' if n%2 else '+'
        trig = 'sin' if n%2 else 'cos'
        return Problem(f'∫ {trig}²({a}x) dx','identity','A double-angle identity removes the square.',
                       f'½ ∫ (1 {sign} cos({2*a}x)) dx',f'x/2 {sign} sin({2*a}x)/{4*a} + C')
    if kind == 'repeated':
        if n%2:
            return Problem(f'∫ {a}x² sin x dx','repeated','Two reductions lower the quadratic to a constant.',
                           f'u = {a}x², dv = sin x dx → −{a}x² cos x + {2*a}(x sin x − ∫ sin x dx)',
                           f'{a}(−x² cos x + 2x sin x + 2 cos x) + C')
        return Problem(f'∫ {a}x² eˣ dx','repeated','Two reductions lower the quadratic to a constant.',
                       f'u = {a}x², dv = eˣ dx → {a}x² eˣ − {2*a}(x eˣ − ∫ eˣ dx)',f'{a}eˣ(x² − 2x + 2) + C')
    if kind == 'substitute':
        return [
            Problem(f'∫ 2x cos(x² + {a}) dx','substitute','2x is the inner derivative.',
                    f'u = x² + {a}, du = 2x dx → ∫ cos u du',f'sin(x² + {a}) + C'),
            Problem(f'∫ {a}eˣ/(eˣ + {b}) dx','substitute','Denominator derivative matches eˣ.',
                    f'u = eˣ + {b}, du = eˣ dx → {a}∫ du/u',f'{a} ln(eˣ + {b}) + C'),
            Problem(f'∫ (ln x + {a})² dx/x, x > 0','substitute','dx/x is the differential of ln x.',
                    f'u = ln x + {a}, du = dx/x → ∫ u² du',f'(ln x + {a})³/3 + C')][case]
    if kind == 'fractions':
        if case==1:
            return Problem(f'∫ (2x² + {a+b}x + {a*b})/[x²(x + {b})] dx','fractions',
                           'Repeated factor x² calls for both reciprocal powers.',
                           f'∫ [1/x + {a}/x² + 1/(x + {b})] dx',f'ln|x| − {a}/x + ln|x + {b}| + C')
        if case==2:
            return Problem(f'∫ (x² + {a}x + 1)/[x(x² + 1)] dx','fractions',
                           'Linear and irreducible quadratic factors.',
                           f'∫ [1/x + {a}/(x² + 1)] dx',f'ln|x| + {a} arctan x + C')
        return Problem(f'∫ ({a+1}x + {a*b-1})/[(x − 1)(x + {b})] dx','fractions',
                       'Proper rational function with distinct linear factors.',
                       f'∫ [{a}/(x − 1) + 1/(x + {b})] dx',f'{a} ln|x − 1| + ln|x + {b}| + C')
    if kind == 'trigsub':
        return [
            Problem(f'∫ √({a*a} − x²) dx','trigsub','Sine turns the difference into a cosine square.',
                    f'x = {a} sin θ, |θ| < π/2 → {a*a}∫ cos² θ dθ',
                    f'[x√({a*a} − x²) + {a*a} arcsin(x/{a})]/2 + C'),
            Problem(f'∫ dx/({a*a} + x²)','trigsub','Tangent turns the sum into a secant square.',
                    f'x = {a} tan θ, |θ| < π/2 → (1/{a})∫ 1 dθ',f'arctan(x/{a})/{a} + C'),
            Problem(f'∫ dx/[x√(x² − {a*a})], x > {a}','trigsub','Secant turns the difference into a tangent square.',
                    f'x = {a} sec θ, 0 < θ < π/2 → (1/{a})∫ 1 dθ',f'arccos({a}/x)/{a} + C')][case]
    raise ValueError(kind)


def task(stage, p):
    title = METHODS[p.method][0].split(' ·')[0]
    if stage=='strategy':
        return (p.integral, f'{title}. {p.clue}', 'Any viable method.', 'Justifies it with a specific feature.')
    if stage=='setup':
        return (f'{title} — {p.integral}', p.setup, 'Valid first transformation.',
                'Equivalent integral with correct factors. No evaluation required.')
    if stage=='execute':
        return (p.setup, p.answer, 'Correct integration from supplied work.', 'Back in x with + C.')
    raise ValueError(stage)


def mixed_method(seed, index):
    keys = tuple(METHODS)
    return keys[(seed*3+index) % len(keys)]


def sheet(stage, kind, seed):
    # Each set pairs the same three cases across all stages, including mixed review.
    return [task(stage,problem(kind or mixed_method(seed,j),seed*3+j)) for j in range(3)]


def rooms(entries, stage):
    _,direction,example = STAGES[stage]
    for kind in ([] if stage=='strategy' else list(METHODS)) + [None]:
        if kind:
            name, chapter, refs, model = METHODS[kind]
        else:
            name, chapter, model = 'Mixed integrals', 20, example
            refs = ' '.join(m[2] for m in METHODS.values())
        yield dict(key=kind or 'mixed', chapter=chapter, title=name, example=model,
                   direction=direction, source=entries[chapter-1]['source'], refs=refs,
                   sheets=[sheet(stage,kind,i) for i in range(12)])


def combined(entries):
    """Chapter XX in book order, followed by the explicitly labeled extension."""
    for kind in ('identity','repeated','substitute','fractions','trigsub'):
        name, chapter, refs, model = METHODS[kind]
        sheets = []
        for seed in range(12):
            tasks = []
            for j in range(3):
                p = problem(kind,seed*3+j)
                tasks.append((p.integral, p.answer, 'Valid transformation.', 'Antiderivative in x with + C.'))
            sheets.append(tasks)
        yield dict(key=kind,chapter=chapter,title=name,example=model,refs=refs,
                   direction='Show the setup and finish each integral. Include the constant of integration.',
                   source=entries[chapter-1]['source'],sheets=sheets)
