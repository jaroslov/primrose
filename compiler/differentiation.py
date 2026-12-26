"""Parameterized chapter practice for Calculus Made Easy, V–XVI."""

MODELS = {
    5: ('constants','Constants and powers','For y = 3x² + 7, the 7 stays fixed. The slope is 3(2x) = 6x.'),
    6: ('products','Sums, products and quotients','For y = x(x + 2), both factors vary. The slope is (x + 2) + x = 2x + 2.'),
    7: ('successive','Successive derivatives','Differentiate x³ once to get 3x², twice to get 6x, and three times to get 6.'),
    8: ('motion','When time varies','If position is s = 2t² metres at t seconds, velocity is 4t m/s and acceleration is 4 m/s².'),
    9: ('chain','The chain rule','For y = (2x + 1)³ set u = 2x + 1. Multiply 3u² by du/dx = 2 to get 6(2x + 1)².'),
    10: ('tangents','Tangent and normal lines','At x = 2 on y = x², the point is (2, 4) and the slope is 4. The tangent is y − 4 = 4(x − 2).'),
    11: ('extrema','Maxima and minima','For f(x) = x² − 6x, the slope 2x − 6 changes from negative to positive at x = 3. The minimum is −9.'),
    12: ('concavity','How the slope changes','For y = x³, the second derivative 6x changes sign at 0. The curve changes concavity there.'),
    13: ('inverse','Partial fractions and inverse functions','For f(x) = 2x + 1, f(3) = 7. At 7 the inverse has slope 1/2, the reciprocal of the original slope at 3.'),
    14: ('growth','Growth and decay','For y = 3e^(2t), the rate is 6e^(2t), twice the current value. A negative exponent coefficient gives decay.'),
    15: ('trigonometric','Sines and cosines','Use radians. The derivative of sin(3x) is 3 cos(3x). The derivative of cos(3x) is −3 sin(3x).'),
    16: ('partial','Partial derivatives','For z = x²y, varying x alone gives 2xy. Varying y alone gives x².'),
}


def tasks(chapter, seed):
    a = seed+2
    b = (seed*5)%7+2
    c = (seed*3)%5+1
    if chapter == 5:
        return [
            (f'Find dy/dx for y = {a}x³ + {b}. Which term disappears?',f'{3*a}x². The constant {b}.','Multiplies by 3.','Drops the constant.'),
            (f'Find the slope of y = {b} − {a}x² at x = {c}.',f'−{2*a*c}.','Keeps the minus sign.',f'Evaluates −{2*a}x at the point.'),
            (f'For x ≠ 0, differentiate {a}/x + {c}.',f'−{a}/x².','Uses a negative power or quotient rule.','Gets the sign and power.')]
    if chapter == 6:
        return [
            (f'Differentiate {a}x³ − {b}x + {c}.',f'{3*a}x² − {b}.','Differentiates termwise.','Handles both signs and the constant.'),
            (f'Differentiate (x + {a})(x² + {b}).',f'x² + {b} + 2x(x + {a}).','Includes both changes or expands.','Correct derivative.'),
            (f'Differentiate (x − {a})/(x + {b}) where defined.',f'{a+b}/(x + {b})².','Subtracts numerator times denominator derivative.','Squares denominator and simplifies.')]
    if chapter == 7:
        return [
            (f'Find the first two derivatives of {a}x³ − {b}x.',f'{3*a}x² − {b}, then {6*a}x.','Correct first derivative.','Differentiates again.'),
            (f'Find the third derivative of {a}x⁴ + {c}x².',f'{24*a}x.','Uses three successive powers.','Drops quadratic after three steps.'),
            (f'If y = {a}/x, compute the second derivative at x = 1.',f'{2*a}.',f'Finds −{a}/x² first.','Gets positive second derivative at 1.')]
    if chapter == 8:
        return [
            (f'Position is s(t) = {a}t² + {b}t metres, t in seconds. Find velocity at {c} s.',f'{2*a*c+b} m/s.','Differentiates position.','Evaluates with velocity units.'),
            (f'Velocity is v(t) = {a}t³ − {b} m/s, t in seconds. Find acceleration at 2 s.',f'{12*a} m/s².','Uses dv/dt.','Evaluates with acceleration units.'),
            (f'Height is h(t) = {2*a}t − t² metres for 0 ≤ t ≤ {2*a} seconds. When does the object turn around?',f'{a} s.','Sets velocity to zero.','Finds time and checks sign change.')]
    if chapter == 9:
        return [
            (f'Differentiate ({a}x + {b})³.',f'{3*a}({a}x + {b})².','Differentiates outer cube.','Includes inner factor.'),
            (f'Find dy/dx if y = 1/(x² + {a}).',f'−2x/(x² + {a})².','Differentiates reciprocal.','Includes 2x.'),
            (f'Find the slope of y = √({a}x + {c*c}) at x = 0.',f'{a}/{2*c}.','Uses derivative of square root.','Includes inner slope and evaluates.')]
    if chapter == 10:
        return [
            (f'Find the tangent to y = x² at x = {a}.',f'y − {a*a} = {2*a}(x − {a}).','Finds point and slope.','Writes a line through the point.'),
            (f'Find the normal to y = {a}x² at x = 1.',f'y − {a} = −(x − 1)/{2*a}.','Uses negative reciprocal slope.','Passes through the point.'),
            (f'Where on y = x² + {b} is the tangent parallel to y = {2*a}x?',f'({a}, {a*a+b}).','Equates slopes.','Finds both coordinates.')]
    if chapter == 11:
        return [
            (f'Find the minimum value of x² − {2*a}x + {a*a+b} and where it occurs.',f'{b} at x = {a}.','Finds the vertex.','Justifies minimum.'),
            (f'Find the maximum of {2*a}x − x² on [0, {2*a}].',f'{a*a} at x = {a}.','Finds critical point.','Checks boundary or concavity.'),
            (f'A rectangle has perimeter {4*a} cm. Which dimensions maximize its area?',f'{a} cm by {a} cm.',f'Uses area x({2*a} − x).','Justifies maximum.')]
    if chapter == 12:
        return [
            (f'For y = {a}x² − {b}x, find the second derivative and describe the concavity.',f'{2*a}, concave up.','Differentiates twice.','Interprets sign.'),
            (f'Where does y = (x − {a})³ change concavity? Explain.',f'({a}, 0).',f'Finds second derivative 6(x − {a}).','Checks both signs.'),
            (f'Is x = {a} an inflection point of y = (x − {a})⁴? Justify.',f'No. Second derivative 12(x − {a})².','Finds second derivative.','Checks no sign change.')]
    if chapter == 13:
        return [
            (f'Split {a*b}/[x(x + {b})] into partial fractions.',f'{a}/x − {a}/(x + {b}).','Uses both linear factors.','Verifies numerators.'),
            (f'Find the derivative of {a}/x − {a}/(x + {b}) where defined.',f'−{a}/x² + {a}/(x + {b})².','Handles first reciprocal.','Reverses second sign.'),
            (f'Let f(x) = {a}x² for x > 0. Find the slope of its inverse at input {a*c*c}.',f'1/{2*a*c}.',f'Locates x = {c} on f.','Uses reciprocal slope.')]
    if chapter == 14:
        return [
            (f'A culture has mass {a}e^(2t) grams at t hours. Find the initial growth rate.',f'{2*a} g/h.','Differentiates exponential.','Evaluates at zero with units.'),
            (f'For y = {a}e^(−{b}t), express dy/dt in terms of y.',f'−{b}y.','Includes negative rate.','Expresses result using y.'),
            (f'Differentiate ln(x² + {a}).',f'2x/(x² + {a}).','Uses reciprocal of argument.','Includes inner derivative.')]
    if chapter == 15:
        return [
            (f'Differentiate sin({a}x) with x in radians.',f'{a} cos({a}x).','Uses cosine.','Includes inner rate.'),
            (f'Find the slope of y = {a} cos(x) at x = π/2 radians.',f'−{a}.','Uses negative sine.','Evaluates at π/2.'),
            (f'Find the second derivative of y = sin({a}x), in radians. Express it in terms of y.',f'−{a*a}y.','Applies chain rule twice.','Reports negative multiple of y.')]
    if chapter == 16:
        return [
            (f'Find ∂z/∂x for z = {a}x²y + {b}y².',f'{2*a}xy.','Holds y constant.','Drops the y-only term.'),
            (f'Find ∂z/∂y for z = {a}x²y + {b}y².',f'{a}x² + {2*b}y.','Holds x constant.','Includes both terms.'),
            (f'For z = {a}xy², find the rate with respect to x alone at (1, {c}).',f'{a*c*c}.','Holds y fixed.','Evaluates at given point.')]
    raise ValueError(chapter)


def rooms(entries):
    return [dict(chapter=n,key=key,title=title,example=example,source=entries[n-1]['source'],
                 sheets=[tasks(n,seed) for seed in range(12)])
            for n,(key,title,example) in MODELS.items()]
