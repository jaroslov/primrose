"""Seeded native proposals for Algebra I equation, system, power, and growth rooms.

The four course names and 17 room names mirror ``assets/worksheets``.  Each
task is a ``(prompt, answer, graphs)`` tuple; graphs are compact, exact models
that a consumer can render as a prompt visual.
"""

from __future__ import annotations

import random
import re
import math
from fractions import Fraction


# XML titles, objectives, book IDs, and assignment pages ground each task.
_SOURCES = {
    "solving": {
        "linear": ("21754941", "Solve linear equations", "Use equality properties; classify equation solutions.", 400),
        "literal": ("21754941", "Rearrange formulas", "Isolate a requested variable in a literal equation.", 414),
        "limits": ("21754941", "Model a linear inequality", "Model fixed and variable costs; interpret a budget limit.", 428),
    },
    "systems": {
        "graphing": ("21754941", "Solve systems by graphing", "Graph two time models and interpret their intersection.", 453),
        "substitution": ("21754941", "Solve by substitution", "Substitute an equivalent expression and check both equations.", 472),
        "eliminate": ("21754941", "Eliminate a variable", "Scale and combine equations to cancel one variable.", 490),
        "halfplanes": ("21754941", "Graph inequalities", "Choose a boundary style and shade the solution side.", 510),
        "constraints": ("21754941", "Combine constraints", "Translate limits into simultaneous inequalities and test points.", 524),
        "decisions": ("21754941", "Choose a model for a decision", "Compare total costs over whole-number inputs.", 538),
    },
    "powers": {
        "integer": ("21754939", "Integer exponents", "Connect negative exponents to reciprocals and simplify powers.", 64),
        "properties": ("21754939", "Analyze properties of powers", "Apply product, quotient, and power-of-a-power rules.", 78),
        "geometric": ("21754939", "Geometric sequences and exponential functions", "Use a constant ratio to model growth or decay.", 94),
        "roots": ("21754939", "Rewrite square roots", "Extract perfect-square factors and simplify radicals.", 106),
        "rational": ("21754939", "Rational exponents and radicals", "Convert between radical and rational-exponent notation.", 126),
    },
    "growth": {
        "interest": ("21754939", "Exponential equations for growth and decay", "Distinguish fixed simple interest from compound interest.", 148),
        "parameters": ("21754939", "Analyze equations and graphs of exponential functions", "Interpret decay factors and asymptotes.", 162),
        "fit": ("21754939", "Write exponential functions from data", "Use data patterns and context to choose a model.", 174),
    },
}


def _task(page: int, prompt: str, criteria: str, graphs=()):
    prompt = prompt.replace("<=", "≤").replace(">=", "≥").replace("!=", "≠").replace("+-", "−")
    if len(prompt) >= 115:
        raise ValueError(f"prompt too long ({len(prompt)}): {prompt}")
    if len(criteria) >= 140:
        raise ValueError(f"grading key too long ({len(criteria)}): {criteria}")
    return prompt, criteria, list(graphs)


def _line(m: int, b: int):
    return {"kind": "line", "m": int(m), "b": int(b)}


def _points(points):
    return {"kind": "points", "points": [[int(x), int(y)] for x, y in points]}


def _graph(*plots, label=None):
    graph = {"bounds": [-5, 5, -5, 5], "plots": list(plots)}
    if label is not None:
        graph["label"] = label
    return [graph]


def _solving_linear(rng, page):
    out = []
    for _ in range(2):
        x = rng.randint(-4, 4)
        a, c = rng.choice([2, 3, 4, 5]), rng.choice([1, 2, 3])
        if a == c:
            c = 1 if a != 1 else 2
        k = rng.randint(-5, 5)
        d = a * (x + k) - c * x
        out.append(_task(page, f"Solve {a}(x+({k}))={c}x+({d}).", f"x={x}; substitution makes both sides equal."))
    # A classification item covers identity versus contradiction.
    n = rng.randint(2, 9)
    delta = rng.choice([-3, -2, 0, 0, 2, 3])
    out.append(_task(page, f"Classify {n}(x+2)={n}x+{2*n+delta}.", "No solution; equal x-terms leave unequal constants." if delta else "All real numbers. Both sides expand to the same expression."))
    return out


def _solving_literal(rng, page):
    a = rng.choice([2, 3, 4, 5]); b = rng.choice([2, 3, 5]); c = rng.randint(-9, 9)
    # Ensure the displayed standard-form equation has integral coefficients.
    prompts = [
        _task(page, f"Solve {a}x+{b}y={c} for y.",
              f"y=({c}-{a}x)/{b}; isolate y and preserve equivalent sides."),
        _task(page, f"Rewrite y={a}x+({c}) in standard form.",
              f"{a}x-y={-c}; variables on left and constant on right."),
        _task(page, f"Solve A=P(1+rt) for t.",
              "t=(A/P-1)/r; isolate t and retain P,r nonzero."),
    ]
    return prompts


def _solving_limits(rng, page):
    a = rng.randint(2, 8); fixed = rng.choice([20, 30, 40, 50]); budget = fixed + a * rng.randint(5, 25)
    rate = rng.randint(2, 9); gallons = (budget - fixed) // rate
    shift, rhs = rng.randint(-8,8), rng.randint(-8,8)
    bound = Fraction(shift-rhs,a)
    bound_text = str(bound.numerator) if bound.denominator == 1 else f"{bound.numerator}/{bound.denominator}"
    return [
        _task(page, f"Solve -{a}x+{shift}<={rhs}.",
              f"x>={bound_text}; reverse the sign when dividing by a negative."),
        _task(page, f"Trip cost is ${fixed} plus ${rate} per gallon. Write C(g).",
              f"C(g)={fixed}+{rate}g; fixed cost is intercept and rate is slope."),
        _task(page, f"At ${rate}/gal, after ${fixed} fixed cost, budget is ${budget}. Max whole gallons?",
              f"{gallons} gallons; solve fixed+rate·g<=budget and use whole gallons."),
    ]


def _systems_graphing(rng, page):
    # Two line models have an integer intersection in the displayed grid.
    x, y = rng.randint(-2, 2), rng.randint(-2, 2)
    m1, m2 = rng.choice([-3, -2, -1, 1, 2, 3]), rng.choice([-3, -2, -1, 1, 2, 3])
    while m1 == m2:
        m2 = rng.choice([-3, -2, -1, 1, 2, 3])
    b1, b2 = y - m1*x, y - m2*x
    crossing = rng.randint(2,6); r1, r2 = rng.randint(1,3), rng.randint(1,3)
    while r1 == r2:
        r2 = rng.randint(1,3)
    slow, fast = min(r1,r2), max(r1,r2)
    start_a = (fast-slow)*crossing + rng.randint(3,8)
    start_b = start_a - (fast-slow)*crossing
    parallel_b1, parallel_b2 = rng.randint(-3,3), rng.randint(-3,3)
    while parallel_b1 == parallel_b2:
        parallel_b2 = rng.randint(-3,3)
    slope = rng.choice([-3,-2,-1,1,2,3])
    return [
        _task(page, "Find the intersection and classify this line system.",
              f"({x},{y}); one intersection means consistent and independent.",
              _graph(_line(m1,b1), _line(m2,b2))),
        _task(page, f"Methods take {start_a}+{slow}n and {start_b}+{fast}n min. At what n are times equal?",
              f"n={crossing}; substitution gives equal total minutes."),
        _task(page, f"Classify y={slope}x+({parallel_b1}) and y={slope}x+({parallel_b2}).",
              "No solution; distinct parallel lines never intersect.",
              _graph(_line(slope,parallel_b1), _line(slope,parallel_b2))),
    ]


def _systems_substitution(rng, page):
    ratio = rng.choice([2, 3, 4]); x = rng.randint(4, 12); total = (ratio+1)*x
    c, d = rng.randint(2,5), rng.randint(2,5)
    return [
        _task(page, f"A {total}-oz mix has oil y and lemon x, with y={ratio}x. Solve the system.",
              f"x={x} oz, y={ratio*x} oz; total and ratio both check."),
        _task(page, f"Solve y={ratio}x and {c}x+y={c*x+ratio*x} by substitution.",
              f"x={x}, y={ratio*x}; substitute into both original equations."),
        _task(page, f"Solve y={ratio}x+1 and {d}x+y={d*x+ratio*x+1}.",
              f"x={x}, y={ratio*x+1}; both equations hold."),
    ]


def _systems_eliminate(rng, page):
    x, y = rng.randint(3, 12), rng.randint(4, 15)
    a, b, c, d = 2, 3, 4, 1
    e1, e2 = a*x+b*y, c*x+d*y
    return [
        _task(page, f"Solve {a}x+{b}y={e1}; {c}x+{d}y={e2} by elimination.",
              f"x={x}, y={y}; substitution verifies both totals."),
        _task(page, f"For {a}x+{b}y={e1}; {c}x+{d}y={e2}, which row scale cancels x?",
              "Scale the first row by 2 and the second by -1; x cancels."),
        _task(page, f"If 3v+6b={3*x+6*y} and 6v+7b={6*x+7*y}, find van and bus seats.",
              f"v={x}, b={y}; both school totals verify."),
    ]


def _systems_halfplanes(rng, page):
    m, b = rng.choice([-3,-2,-1,1,2,3]), rng.randint(-3,3)
    op = rng.choice(["<", "<=", ">", ">="])
    side = "above" if op[0] == ">" else "below"
    style = "solid" if "=" in op else "dashed"
    return [
        _task(page, f"Graph y{op}{m}x+({b}). Name boundary style and shaded side.",
              f"{style}; shade {side} the line; strictness controls boundary." , _graph()),
        _task(page, "Does (2,1) satisfy x+y<5 and 2x-y<=4?",
              "Yes; 3<5 and 3<=4."),
        _task(page, "Does (4,2) satisfy x+y<5 and 2x-y<=4?",
              "No; 6 is not less than 5, so it is outside the overlap."),
    ]


def _systems_constraints(rng, page):
    area = rng.choice([1000, 1200, 1600, 2000]); budget = rng.choice([6000, 8000, 10000, 12000])
    carpet, hardwood = rng.choice([200,300,400,500]), rng.choice([400,600,800,1000])
    area_ok = carpet + hardwood <= area
    spend = 4*carpet + 8*hardwood
    budget_ok = spend <= budget
    equal_allocation_cost = 6*area
    return [
        _task(page, f"Carpet x and wood y: at most {area} ft², $4/$8 per ft², budget ${budget}. Write constraints.",
              f"x+y<={area}; 4x+8y<={budget}; x,y>=0."),
        _task(page, f"Test ({carpet},{hardwood}) ft² against area {area} and ${budget} budget at $4/$8 per ft².",
              f"{'Feasible' if area_ok and budget_ok else 'Not feasible'}; area {carpet+hardwood}, cost ${spend}."),
        _task(page, f"At most {area} ft² and ${budget}: test ({area//2},{area//2}) at $4/$8 per ft².",
              f"{'Feasible' if equal_allocation_cost <= budget else 'Not feasible'}; area {area}, cost ${equal_allocation_cost}."),
    ]


def _systems_decisions(rng, page):
    crossing = rng.randint(2,5); low = rng.randint(1,3); high = low + rng.randint(1,3)
    a_start = high*crossing + rng.randint(1,4)
    # B starts lower but grows faster, so the costs cross at the selected count.
    b_start = a_start - (high-low)*crossing
    return [
        _task(page, f"Plan A costs {a_start}+{low}m; B costs {b_start}+{high}m. Break-even m?",
              f"m={crossing}; the two totals are both ${a_start+low*crossing}."),
        _task(page, f"At m={crossing+1}, compare A={a_start}+{low}m with B={b_start}+{high}m.",
              f"Plan A is cheaper; A=${a_start+low*(crossing+1)}, B=${b_start+high*(crossing+1)}."),
        _task(page, f"For whole m, when is B cheaper than A: {a_start}+{low}m vs {b_start}+{high}m?",
              f"m<{crossing}; for whole uses, m<={crossing-1}."),
    ]


def _powers_integer(rng, page):
    a = rng.choice([2,3,5,7]); m,n = rng.randint(2,6), rng.randint(1,4)
    odd = rng.choice([3,5]); q = rng.choice([2,3,4])
    return [
        _task(page, f"Simplify {a}^-{m} using a positive exponent.", f"1/{a**m}; negative exponent means reciprocal."),
        _task(page, f"Evaluate (-{q})^-{odd}.", f"-1/{q**odd}; odd power keeps negative sign, then invert."),
        _task(page, f"Simplify {a}^{m}/{a}^(−{n}). Write the exponent subtraction.", f"{a}^{m+n}; {m} − (−{n}) = {m+n}."),
    ]


def _powers_properties(rng, page):
    a,b = rng.randint(2,6),rng.randint(1,4)
    p,q,r = rng.randint(3,5),rng.randint(2,4),rng.randint(1,3)
    return [
        _task(page, f"Simplify (x^{a})^{b}.", f"x^{a*b}; power of a power multiplies exponents."),
        _task(page, f"Simplify (m^{p})(m^{q}).", f"m^{p+q}; same-base product adds exponents."),
        _task(page, f"For x≠0, simplify (x^{p})(x^{q})/(x^{r}).", f"x^{p+q-r}; add product exponents, then subtract quotient exponent."),
    ]


def _powers_geometric(rng, page):
    start, ratio = rng.choice([3,5,8,10,12]), rng.choice([2,3,4])
    vals = [start*ratio**k for k in range(4)]
    return [
        _task(page, f"Sequence {vals[0]}, {vals[1]}, {vals[2]}. Give its common ratio and next term.",
              f"r={ratio}; next term {vals[3]}; divide consecutive terms."),
        _task(page, f"Population starts {start} and multiplies by {ratio} yearly. Write P(t).",
              f"P(t)={start}·{ratio}^t; start is value at t=0, ratio is yearly multiplier."),
        _task(page, f"Does {start}, {start+ratio}, {start+2*ratio} have a constant ratio?",
              "No; consecutive quotients differ, so it is arithmetic, not geometric."),
    ]


def _powers_roots(rng, page):
    square, rad = rng.choice([(4,3),(9,2),(16,5),(25,2),(36,7)])
    k, n = rng.choice([(2,3),(3,5),(4,7),(5,6)])
    product = k*n
    outside = max(i for i in range(1,math.isqrt(product)+1) if product % (i*i) == 0)
    inside = product//(outside*outside)
    coeff, rad = rng.choice([2,3,4,5]), rng.choice([2,3,5,7])
    return [
        _task(page, f"Simplify sqrt({square*rad}).", f"{int(square**0.5)}sqrt({rad}); extract the largest square factor."),
        _task(page, f"Simplify sqrt({k})sqrt({n}).", f"{'sqrt('+str(inside)+')' if outside == 1 else str(outside)+'sqrt('+str(inside)+')'}; combine radicands and extract squares."),
        _task(page, f"Simplify sqrt({coeff}^2·{rad}).", f"{coeff}sqrt({rad}); extract the perfect-square factor."),
    ]


def _powers_rational(rng, page):
    ordinal = {2:'square',3:'cube',4:'fourth',5:'fifth'}
    exponent = rng.choice([2,3,4,5]); power = rng.choice([1,2,3])
    n = rng.choice([2,3,4,5]); a = rng.choice([2,3,4])
    root = rng.choice([2,3,4,5]); base = root**n
    rational_exponent = Fraction(power,exponent)
    return [
        _task(page, f"For x>=0, rewrite the {ordinal[exponent]} root of x^{power} as a rational power.", f"x^({rational_exponent}); root index is denominator, power is numerator."),
        _task(page, f"Evaluate {base}^(2/{n}).",
            f"{root**2}; take the {ordinal[n]} root first, then square."),
        _task(page, f"For a≥0, write a^(1/{a}) in radical form.", f"the {ordinal[a]} root of a; denominator gives radical index."),
    ]


def _growth_interest(rng, page):
    principal = rng.choice([1000,1500,2000,2500]); simple = rng.choice([3,4,5,6]); compound = rng.choice([2,3,4,5])
    years = rng.randint(2,4)
    simple_balance = principal*(1+simple*years/100)
    compound_balance = principal*(1+compound/100)**years
    return [
        _task(page, f"${principal} earns {simple}% annual simple interest. Write B(t).",
              f"B(t)={principal}(1+{simple}t/100); fixed yearly interest makes a linear model."),
        _task(page, f"${principal} earns {compound}% compounded yearly. Write B(t).",
              f"B(t)={principal}(1+{compound}/100)^t; balance is multiplied yearly."),
        _task(page, f"Simple {simple}% vs compound {compound}%: larger balance after {years} years, to cents?",
              f"Simple ${simple_balance:.2f}; compound ${compound_balance:.2f}; compare rounded balances."),
    ]


def _growth_parameters(rng, page):
    start = rng.choice([10000,12000,15000,18000,20000]); rate = rng.choice([10,20,25]); years = rng.randint(1,4)
    after = Fraction(start) * Fraction(100-rate,100) ** years
    return [
        _task(page, f"A ${start} car loses {rate}% value yearly. Write V(t) and name its asymptote.",
              f"V(t)={start}(1-{rate}/100)^t; horizontal asymptote y=0."),
        _task(page, f"Find value at t={years} for V(t)={start}(1-{rate}/100)^t.",
              f"${after}; substitute t={years} into the decay model."),
        _task(page, f"Can a positive model V(t)={start}(1-{rate}/100)^t ever equal $0?",
              "No; positive powers stay positive and approach zero without reaching it."),
    ]


def _growth_fit(rng, page):
    # Values are in thousands so the exact scatterplot fits the required grid.
    start, ratio = rng.randint(1,4), rng.randint(2,5)
    values = [start*ratio**i for i in range(3)]
    return [
        _task(page, f"Data (thousands) at t=0,1,2 are {values}. Find both successive ratios.",
              f"r={ratio}; consecutive outputs divide to the same multiplier."),
        _task(page, f"Build a model for those data. Predict the value at t=3.",
              f"y={start}·{ratio}^t; prediction {start*ratio**3} thousand."),
        _task(page, f"Would a line also fit all three points? Justify using differences.",
              "No. Differences grow while ratios stay constant."),
    ]


_BUILDERS = {
    ("solving", "linear"): _solving_linear,
    ("solving", "literal"): _solving_literal,
    ("solving", "limits"): _solving_limits,
    ("systems", "graphing"): _systems_graphing,
    ("systems", "substitution"): _systems_substitution,
    ("systems", "eliminate"): _systems_eliminate,
    ("systems", "halfplanes"): _systems_halfplanes,
    ("systems", "constraints"): _systems_constraints,
    ("systems", "decisions"): _systems_decisions,
    ("powers", "integer"): _powers_integer,
    ("powers", "properties"): _powers_properties,
    ("powers", "geometric"): _powers_geometric,
    ("powers", "roots"): _powers_roots,
    ("powers", "rational"): _powers_rational,
    ("growth", "interest"): _growth_interest,
    ("growth", "parameters"): _growth_parameters,
    ("growth", "fit"): _growth_fit,
}


def generate(course: str, room: str, seed: int) -> list[tuple[str, str, list[dict]]]:
    """Generate exactly three compact ``(prompt, answer, graphs)`` tasks."""
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an integer")
    key = (course, room)
    if key not in _BUILDERS:
        raise ValueError("course/room must identify a worksheet XML in the four Algebra I suites")
    book, title, objective, page = _SOURCES[course][room]
    rng = random.Random((seed ^ int(book[-3:]) * 7919) + sum(map(ord, room)))
    # title/objective are kept here as explicit source anchors for each builder.
    _ = (title, objective)
    result = _BUILDERS[key](rng, page)
    if len(result) != 3:
        raise AssertionError(f"{course}/{room} emitted {len(result)} tasks")
    return [(prompt, answer, graphs) for prompt, answer, graphs in result]


def check() -> None:
    """Independent deterministic and graph/schema checks over 1,000 seeds/room."""
    seen = {key: set() for key in _BUILDERS}
    for (course, room) in _BUILDERS:
        for seed in range(1000):
            tasks = generate(course, room, seed)
            assert tasks == generate(course, room, seed)
            assert len(tasks) == 3
            for prompt, answer, graphs in tasks:
                assert isinstance(prompt, str) and len(prompt) < 115
                assert isinstance(answer, str) and len(answer) < 140

                assert answer not in prompt
                assert isinstance(graphs, list) and len(graphs) <= 2
                for graph in graphs:
                    bounds = graph["bounds"]
                    assert len(bounds) == 4 and all(isinstance(x,int) for x in bounds)
                    assert bounds[0] <= 0 <= bounds[1] and bounds[2] <= 0 <= bounds[3]
                    assert bounds[1]-bounds[0] <= 20 and bounds[3]-bounds[2] <= 20
                    assert isinstance(graph["plots"],list)
                    for plot in graph["plots"]:
                        if plot["kind"] == "line":
                            assert isinstance(plot["m"],int) and isinstance(plot["b"],int)
                        elif plot["kind"] == "points":
                            assert all(len(point)==2 and all(isinstance(v,int) for v in point)
                                       for point in plot["points"])
                            assert all(bounds[0] <= x <= bounds[1] and bounds[2] <= y <= bounds[3]
                                       for x,y in plot["points"])
                        else:
                            raise AssertionError(f"unknown plot kind: {plot}")
                seen[(course,room)].add(answer)
    # Distinct numerical variants must appear in every room, except rooms whose
    # exact instruction is intentionally invariant; those still vary elsewhere.
    assert all(len(values) > 1 for values in seen.values())
    # Independent spot checks for affine-system arithmetic and core exponent rules.
    for seed in range(1000):
        for course, room in (("systems","graphing"),("systems","substitution"),
                             ("systems","eliminate"),("systems","decisions")):
            for prompt, answer, graphs in generate(course,room,seed):
                if graphs and graphs[0]["plots"] and len(graphs[0]["plots"]) == 2:
                    (l1,l2)=graphs[0]["plots"]
                    if l1["m"] != l2["m"]:
                        x=Fraction(l2["b"]-l1["b"],l1["m"]-l2["m"])
                        y=l1["m"]*x+l1["b"]
                        assert x.denominator == 1 and y.denominator == 1
                        assert f"({x.numerator},{y.numerator})" in answer
        prompt,key,_ = generate("powers","integer",seed)[2]
        a,m,base,n = map(int,re.findall(r"\d+",prompt))
        assert a==base and key.startswith(f"{a}^{m+n};")
        for prompt,answer,_ in generate("systems","substitution",seed)[1:]:
            ratio,constant,coeff,total = re.match(
                r"Solve y=(\d+)x(\+1)? and (\d+)x\+y=(\d+)", prompt).groups()
            x,y = map(int,re.findall(r"\d+",answer.split(';')[0]))
            assert int(coeff)*x+y==int(total) and y==int(ratio)*x+int(bool(constant))
    try:
        generate("solving", "missing", 0)
    except ValueError:
        pass
    else:
        raise AssertionError("unknown room must fail")


__all__ = ["generate", "check"]
