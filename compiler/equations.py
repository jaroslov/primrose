"""Small reviewed binding set and exact integer equation generator for Edition 1."""
from random import Random

# A title and a reflection phrase must both resolve within the specified grade.
# Prerequisites here are Primrose decisions. The source sequence alone is insufficient.
RULES = {
    'add': (6, 'Solving One-Step Addition Equations', 'using inverse operations',
            'Undo addition', 'Subtract the same number from both sides. If x + 5 = 12, subtract 5 to get x = 7. Check with 7 + 5 = 12.', []),
    'multiply': (6, 'Solving One-Step Multiplication Equations', 'using inverse operations',
                 'Undo multiplication', 'Divide both sides by the coefficient of x. For 4x = 20, divide by 4 to get x = 5. Check with 4 × 5 = 20.', ['add']),
    'twostep': (7, 'Using Inverse Operations to Solve Equations', 'properties of equality',
                'Solve in two steps', 'Undo addition or subtraction first. For 3x + 2 = 17, subtract 2 to get 3x = 15. Divide by 3 to get x = 5.', ['add','multiply']),
    'balance': (8, 'Equations with Variables on Both Sides', 'solving one-variable equations with variables',
                'Collect the variables', 'Subtract the smaller x term from both sides. For 5x + 3 = 2x + 15, this gives 3x + 3 = 15, so x = 4.', ['twostep']),
    'classify': (8, 'Analyzing and Solving Linear Equations', 'one solution, no solution',
                 'How many solutions?', 'Simplify both sides. If x cancels, a true statement like 4 = 4 means all real numbers work. A false statement means none work. Otherwise solve for x.', ['balance']),
}
SEEDS = 12


def expression(a, b):
    if a == 0:
        return str(b)
    term = 'x' if a == 1 else f'{a}x'
    if not b:
        return term
    return f"{term} {'+' if b > 0 else '−'} {abs(b)}"


def equation(a, b, c, d):
    """Classify ax + b = cx + d exactly. No text is evaluated."""
    if a == c:
        answer = 'all real numbers' if b == d else 'no solution'
    else:
        x, remainder = divmod(d-b, a-c)
        if remainder:
            raise ValueError('Nonintegral solution in integer practice')
        answer = f'x = {x}'
    return [f'{expression(a,b)} = {expression(c,d)}', answer]


def worksheet(room, seed):
    if room not in RULES or not 0 <= seed < SEEDS:
        raise ValueError(f'Use {list(RULES)} and a seed from 0 to {SEEDS-1}')
    rng = Random(f'primrose-equations-v1/{room}/{seed}')
    tasks = []
    for i,x in enumerate(rng.sample(range(2,14),3)):
        a, b = rng.randint(2,8), rng.randint(2,12)
        if room == 'add':
            a = 1
        if room == 'multiply':
            b = 0
        if i == 1:
            b = -b
        if room in ('twostep','balance','classify') and i == 2:
            x = -x
        c = rng.randint(1,5) if room in ('balance','classify') else 0
        d = b+a*x
        a += c
        if room == 'classify' and i != 2:
            # Distribute a factor so identities are not just identical strings.
            factor = rng.randint(2,5)
            d = factor*b + i
            task = equation(factor*a, factor*b, factor*a, d)
            task[0] = f'{factor}({expression(a,b)}) = {expression(factor*a,d)}'
        else:
            task = equation(a,b,c,d)
        tasks.append(task)
    if room == 'classify':
        rng.shuffle(tasks)
    return tasks


def link(db):
    rooms = {}
    for key,(grade, lesson, phrase, title, example, requires) in RULES.items():
        hits = db.execute("""SELECT lesson.id, lesson.pdf, skill.pdf, url, sha, license
            FROM lesson JOIN topic ON lesson.topic=topic.id
            JOIN book USING(grade,volume) JOIN skill ON skill.topic=topic.id
            WHERE grade=? AND lesson.title=? AND instr(lower(statement),?)>0""",
                          (grade,lesson,phrase)).fetchall()
        if len(hits) != 1:
            raise ValueError(f'{key}: expected one lesson/skill match, found {len(hits)}')
        ident, page, reflection, url, sha, license_url = hits[0]
        if any(dep not in rooms for dep in requires):
            raise ValueError(f'{key}: unresolved or cyclic prerequisites')
        db.execute("INSERT INTO edge VALUES(?,'supports',?)",(ident,key))
        for dep in requires:
            db.execute("INSERT INTO edge VALUES(?,'requires',?)",(key,dep))
        rooms[key] = dict(grade=grade, title=title, example=example, requires=requires,
                          lesson=ident, page=page, reflection=reflection, url=url, sha256=sha,
                          license=license_url, sheets=[worksheet(key,i) for i in range(SEEDS)])
    return rooms
