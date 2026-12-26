"""Focused follow-up practice, kept separate from the original saved sheets."""

SKILLS = {
    'fractional': (4, 'Fractional powers', 'For x > 0, √x = x^(1/2). Its derivative is 1/(2√x).'),
    'productrule': (6, 'The product rule', 'For uv the rate is u′v + uv′. Both factors get a turn.'),
    'quotient': (6, 'The quotient rule', 'For u/v use (u′v − uv′)/v² where v ≠ 0. Keep the subtraction in order.'),
    'nested': (9, 'Nested changes', 'If y depends on u, u on v and v on x, multiply dy/du, du/dv and dv/dx at the same point.'),
    'decompose': (13, 'Distinct linear factors', 'Write 3/[x(x + 3)] as A/x + B/(x + 3). Clearing denominators gives 3 = A(x + 3) + Bx.'),
    'denominators': (13, 'Repeated and quadratic factors', 'Include a term for each power of a repeated factor. Over an irreducible quadratic use a linear numerator.'),
    'logarithms': (14, 'Natural logarithms', 'For positive f, the derivative of ln f is f′/f. For ln(3x), this gives 3/(3x) = 1/x.'),
    'decay': (14, 'Exponential decay', 'For y = 8 exp(−2t), the rate is −2y. After half a time unit the value is 8/e.'),
    'stationary': (16, 'Two-variable minima', 'For z = x² + y² both partial derivatives vanish at (0, 0). The sum of squares proves a minimum.'),
    'initial': (17, 'Recovering a curve from a slope', 'If y′ = 2x, then y = x² + C. Passing through (1, 4) fixes C = 3.'),
    'expand': (18, 'Expand before integrating', 'Expand (x + 1)² to x² + 2x + 1. Integrate each term separately.'),
    'standard': (18, 'Standard antiderivatives', 'The power rule for integration excludes −1. On an interval away from zero, ∫ dx/x = ln|x| + C.'),
    'volume': (19, 'Volumes by slicing', 'For circular slices of radius r(x), add the disk areas πr(x)² times the thickness dx.'),
    'means': (19, 'Mean and root mean square', 'Average a function by dividing its integral by interval length. For RMS, average its square and take the square root.'),
    'forced': (21, 'Approaching equilibrium', 'For y′ = 6 − 2y, the equilibrium is 3. The difference y − 3 decays exponentially.'),
}


def question(key, a, j):
    b = a+1
    if key=='fractional':
        n = j+2
        return (f'Differentiate {a*n}x^(1/{n}) for x > 0.',f'{a}x^(−{n-1}/{n}).','Multiplies by the exponent.','Subtracts one from it.')
    if key=='productrule':
        n = j+2
        return (f'Use the product rule on (x + {a})(x^{n} − {b}).',f'x^{n} − {b} + {n}x^{n-1}(x + {a}).','Keeps each undifferentiated factor.','Adds both terms.')
    if key=='quotient':
        k = j+1
        return (f'Differentiate ({k}x − {a})/(x + {b}) where defined.',f'{k*b+a}/(x + {b})².','Subtracts in order.','Squares denominator and simplifies.')
    if key=='nested':
        n = j+2
        return (f'Let v = {a}x, u = v² + 1 and y = u^{n}. Find dy/dx in terms of x.',
                f'{2*n*a*a}x({a*a}x² + 1)^{n-1}.','Includes all three factors.','Replaces both inner variables.')
    if key=='decompose':
        k = j+2
        return (f'Split ({a+k}x + {a*b})/[x(x + {b})] into partial fractions.',f'{a}/x + {k}/(x + {b}).','Clears both factors.','Coefficients reproduce numerator.')
    if key=='denominators':
        factor = ['x²',f'(x + {a})²',f'(x + {a})³'][j]
        return (f'Write the partial fraction form for 1/[{factor}(x² + {b})]. Leave coefficients unknown.',
                [f'A/x + B/x² + (Cx + D)/(x² + {b}).',f'A/(x + {a}) + B/(x + {a})² + (Cx + D)/(x² + {b}).',
                 f'A/(x + {a}) + B/(x + {a})² + C/(x + {a})³ + (Dx + E)/(x² + {b}).'][j],
                'Includes each repeated power.','Uses a linear numerator over the quadratic.')
    if key=='logarithms':
        n = j+2
        return (f'Differentiate ln(x^{n} + {a}) for x > 0.',f'{n}x^{n-1}/(x^{n} + {a}).','Differentiates argument.','Divides by argument.')
    if key=='decay':
        n = j+2
        return (f'For y = {a} exp(−{n}t), find y′(0) and the time when y = {a}/e.',
                f'−{n*a} and 1/{n}.','Negative initial rate.','Sets exponent to −1.')
    if key=='stationary':
        n = j+2
        return (f'Minimize z = x² − {2*a}x + y² + {2*n}y. Use partial derivatives and justify.',
                f'At ({a}, −{n}), z = −{a*a+n*n}.','Sets both partials to zero.','Proves minimum and evaluates.')
    if key=='initial':
        n = j+1
        return (f'Find the curve with dy/dx = {2*a}x + {b} passing through ({n}, {a*n*n+b*n+j+1}).',
                f'y = {a}x² + {b}x + {j+1}.','Recovers both terms.','Uses point to fix constant.')
    if key=='expand':
        n = j+1
        return (f'Integrate (x + {a})(x + {n}) with respect to x.',f'x³/3 + {a+n}x²/2 + {a*n}x + C.','Expands product.','Integrates termwise with C.')
    if key=='standard':
        return [(f'Find ∫ dx/(x + {a}).',f'ln|x + {a}| + C.','Uses logarithm.','Includes absolute value and C.'),
                (f'Find ∫ cos({a}x) dx.',f'sin({a}x)/{a} + C.','Finds sine.','Scales and adds C.'),
                (f'Find ∫ exp({a}x) dx.',f'exp({a}x)/{a} + C.','Keeps exponential.','Scales and adds C.')][j]
    if key=='volume':
        n = j+1
        return (f'Rotate the region under y = {a}x^{n} on [0, 1] about the x-axis. Find its volume.',
                f'{a*a}π/{2*n+1}.','Integrates πy².','Applies bounds.')
    if key=='means':
        n = j+1
        return (f'Find the mean and RMS of {a}x^{n} on [0, 1].',f'{a}/{n+1} and {a}/√{2*n+1}.','Finds ordinary mean.','Takes root of mean square.')
    if key=='forced':
        n = j+2
        return (f'Solve y′ = {a*n} − {n}y, y(0) = {a+b}.',f'y = {a} + {b} exp(−{n}t).','Finds equilibrium.','Matches initial gap and decay rate.')
    raise ValueError(key)


def rooms(entries):
    for key,(chapter,title,example) in SKILLS.items():
        yield dict(key=key, chapter=chapter, title=title, example=example, source=entries[chapter-1]['source'],
                   sheets=[[question(key,2+(seed+5*j)%12,j) for j in range(3)] for seed in range(12)])
