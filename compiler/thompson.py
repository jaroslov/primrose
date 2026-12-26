"""Index the 1914 LaTeX edition of Calculus Made Easy and build guided practice.

The chapter headings and numbered exercise counts are extracted. The exercises
below are authored models of selected ideas, not transcriptions of the problems.
"""
from pathlib import Path
from compiler import differentiation, integration, thompson_skills
import re

SOURCE = Path(__file__).resolve().parents[1] / 'assets/sources/thompson/33283-t.tex'
HTML = 'https://www.gutenberg.org/files/33283/33283-h/33283-h.htm#CHAPTER_'
NUMERALS = 'I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI'.split()


def inventory():
    text = SOURCE.read_text(encoding='utf-8').split(r'\ChapterStar{Epilogue')[0]
    headings = list(re.finditer(r'^\\Chapter(?:\[.*?\])?\s*\{([IVX]+)\}\{([^}]+)\}', text, re.M))
    if [h[1] for h in headings] != NUMERALS:
        raise ValueError('Unexpected Thompson chapter sequence')
    entries = []
    sets = []
    for i, heading in enumerate(headings, 1):
        body = text[heading.end():headings[i].start() if i < len(headings) else len(text)]
        groups = re.split(r'^\\Exercises(?:\[.*?\])?\{([IVX]+)\}', body, flags=re.M)
        count = 0
        for label, section in zip(groups[1::2], groups[2::2]):
            sets.append(label)
            numbers = re.findall(r'\\Item(?:\[.*?\])?\{\((\d+)\)\}', section)
            if not numbers or list(map(int, numbers)) != list(range(1, len(numbers)+1)):
                raise ValueError(f'Check numbered items in Thompson exercise set {label}')
            count += len(numbers)
        entries.append(dict(chapter=i, title=heading[2], source=HTML+heading[1], exercises=count))
    if sets != NUMERALS[:19]:
        raise ValueError('Unexpected Thompson exercise sequence')
    return entries


def power(n):
    return 'x' if n == 1 else 'x'+str(n).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))


def questions(key, a):
    b = 2 + a % 4
    if key == 'symbols':
        return [
            [f'At {a} m/s, what distance does a cart cover in dt seconds?',
             f'{a} dt metres.', 'Multiplies speed by time.', 'Uses distance units.'],
            [f'A strip is {a+1} cm tall and dx cm wide. Give its area.',
             f'{a+1} dx cm².', 'Multiplies dimensions.', 'Uses square units.'],
            [f'Water flows at {a} L/min. Explain ∫ {a} dt from t = 0 to t = {b} and evaluate it.',
             f'Total water delivered, {a*b} L.', 'Accumulates tiny volumes.', 'Multiplies rate by duration.'],
        ]
    if key == 'smallness':
        return [
            [f'A square of side {a} grows to side {a} + h. Find the exact increase in area.',
             f'{2*a}h + h².', 'Expands both sides of the product.', 'Subtracts the old area.'],
            [f'If h = 1/{a*10}, what fraction of h is h²?',
             f'1/{a*10}.', 'Divides h² by h.', 'Substitutes h.'],
            [f'As h approaches zero through positive values, what does ({2*a}h + h²)/h approach?',
             f'{2*a}.', 'Cancels h for h ≠ 0.', 'Lets the remaining h approach zero.'],
        ]
    if key == 'rates':
        return [
            [f'A cyclist travels {a*b} km in {b} h. What is the average speed?',
             f'{a} km/h.', 'Divides distance by time.', 'Gives correct units.'],
            [f'Each unit increase in x lowers y by {a}. Give the rate of y with respect to x.',
             f'−{a}.', 'Reports change per unit x.', 'Keeps the negative sign.'],
            [f'For y = x², find the average rate of change from x = {a} to x = {a+b}.',
             f'{2*a+b}.', 'Subtracts endpoint values.', 'Divides by interval length.'],
        ]
    if key == 'powers':
        return [
            [f'Differentiate y = {power(a)}.', f'{a}{power(a-1)}.',
             'Brings down the exponent.', 'Reduces it by one.'],
            [f'Find dy/dx if y = 1/{power(a)} and x > 0.', f'−{a}/{power(a+1)}.',
             'Uses a negative exponent.', 'Subtracts one from the exponent.'],
            [f'If y = {power(b)}, find dy/dx at x = {a}.', f'{b*a**(b-1)}.',
             'Differentiates before substitution.', 'Evaluates at the given x.'],
        ]
    if key == 'accumulation':
        return [
            [f'Sum {2*a} + {a} + {a}/2 + {a}/4 + … if each term halves forever.',
             f'{4*a}.', 'Recognizes ratio 1/2.', 'Finds the limiting total.'],
            [f'Find one function with derivative {2*a}x. Check by differentiating.',
             f'For example, {a}x².', 'Finds a quadratic.', 'Differentiates to recover the rate.'],
            [f'If dy/dx = {2*a}x + {b}, find all possible y.',
             f'{a}x² + {b}x + C.', 'Reverses each derivative.', 'Includes an arbitrary constant.'],
        ]
    if key == 'reverse':
        return [
            [f'Find ∫ {a*b}{power(b-1)} dx.', f'{a}{power(b)} + C.',
             'Adds one to the exponent and divides by it.', 'Includes + C.'],
            [f'Find ∫ ({a*b}/{power(b+1)}) dx for x > 0.', f'−{a}/{power(b)} + C.',
             'Integrates a negative power with the correct sign.', 'Includes + C.'],
            [f'Find F if F′(x) = {2*a}x + {b} and F(1) = {a+b+3}.',
             f'F(x) = {a}x² + {b}x + 3.', 'Integrates both terms.', 'Uses F(1) to fix the constant.'],
        ]
    if key == 'areas':
        return [
            [f'Find the area under y = {2*a}x from x = 0 to x = {b}.',
             f'{a*b*b} square units.', 'Uses a triangle or the integral.', 'Evaluates the area.'],
            [f'Integrate y = {3*a}x² from x = 1 to x = {b}.',
             f'{a*(b**3-1)}.', 'Finds a cubic antiderivative.', 'Subtracts the lower endpoint value.'],
            [f'Find the area between y = {2*a}x + {b} and y = {a}x on 0 ≤ x ≤ 2.',
             f'{2*a+2*b} square units.', 'Subtracts lower from upper.', 'Accumulates over the interval.'],
        ]
    if key == 'parts':
        return [
            [f'Use integration by parts to find ∫ {a}x sin x dx.',
             f'{a}(sin x − x cos x) + C.', 'Integrates sine with the correct sign.', 'Subtracts the remaining integral and includes C.'],
            [f'Find ∫ {a}x ln x dx for x > 0.',
             f'{a}x²(2 ln x − 1)/4 + C.', 'Differentiates ln x in the parts formula.', 'Integrates the remainder and includes C.'],
            [f'Find ∫ {a}x eˣ dx. Check by differentiating.',
             f'{a}(x − 1)eˣ + C.', 'Applies integration by parts and includes C.', 'Verifies with the product rule.'],
        ]
    if key == 'solutions':
        return [
            [f'Check whether y = {a} exp(−{b}x) solves y′ + {b}y = 0.',
             f'Yes, y′ = −{a*b} exp(−{b}x).', 'Uses the chain rule.', 'Substitutes and obtains zero.'],
            [f'Solve y′ = −{a}y with y(0) = {b}.',
             f'y = {b} exp(−{a}x).', 'Finds exponential decay.', 'Matches the initial value.'],
            [f'A culture starts with {a*100} cells and grows by N′ = N/{b} per hour. Find N after {b} hours.',
             f'{a*100}e cells.', 'Models N(t) with exponential growth.', 'Evaluates at the specified time.'],
        ]
    raise ValueError(key)


TOPICS = [
    (1,'symbols','Small changes and sums','At 3 L/s, each short interval dt contributes 3 dt litres.'),
    (2,'smallness','Degrees of smallness','If h = 0.01, then h² = 0.0001, just one hundredth of h.'),
    (3,'rates','Relative change','When x grows by 2 and y grows by 8, the average rate is 8/2 = 4.'),
    (4,'powers','Differentiating powers','For y = x³, bring down 3 and lower the exponent to get 3x².'),
    (17,'accumulation','From sums to integrals','Adding 1 + 1/2 + 1/4 + … approaches 2. An integral also takes a limit of sums.'),
    (18,'reverse','Reversing differentiation','∫ 6x² dx = 2x³ + C. Differentiate to check that the constant disappears.'),
    (19,'areas','Finding areas by integration','Under y = 2x from 1 to 3, the area is 3² − 1² = 8 square units.'),
    (20,'parts','Integration by parts','Use ∫ u dv = uv − ∫ v du. For x sin x, choose u = x and dv = sin x dx.'),
    (21,'solutions','Solving differential equations','If y′ = −2y, then y = C exp(−2x). The initial value y(0) gives C.'),
]


def rooms():
    chapters = inventory()
    practice = [dict(key=key, chapter=n, title=title, example=example, source=chapters[n-1]['source'],
                 sheets=[questions(key,a) for a in range(2,14)])
            for n,key,title,example in TOPICS]
    return sorted(practice + differentiation.rooms(chapters) + list(thompson_skills.rooms(chapters)) + list(integration.combined(chapters)), key=lambda r:r['chapter'])
