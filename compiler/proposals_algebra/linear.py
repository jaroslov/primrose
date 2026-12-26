"""Native, deterministic practice proposals for Algebra I linear modules.

The public API intentionally returns only three task tuples per room. Graph
objects use integer line/point data and can be handed to a future renderer.
"""

from __future__ import annotations

from random import Random


SOURCES = {
    "linear": {
        "arithmetic": {"title": "Sequences as linear functions", "objective": "Rewrite a first-term formula in slope-intercept form and locate its discrete points.", "page": 224, "exercise": 240},
        "correlation": {"title": "Interpret correlation", "objective": "Separate the direction and strength of an association from a claim of causation.", "page": 208, "exercise": 220},
        "graphlines": {"title": "Graph linear equations", "objective": "Locate one point from the given form and use the slope to locate a second point.", "page": 260, "exercise": 278},
        "pointslope": {"title": "Point-slope form", "objective": "Write a line from a known point and rate. Substitute the original point to check the signs.", "page": 244, "exercise": 258},
        "regression": {"title": "Fit a regression line", "objective": "Plot the observations before fitting a line. Use the scatter to explain what the model misses.", "page": 190, "exercise": 203},
        "represent": {"title": "Represent a linear function", "objective": "Compare rates across intervals of different sizes. Use a zero to write a factored form.", "page": 282, "exercise": 298},
    },
    "linechanges": {
        "compare": {"title": "Compare two linear functions", "objective": "Read the units on a graph and in a table before comparing their slopes.", "page": 362, "exercise": 370},
        "perpendicular": {"title": "Perpendicular slopes", "objective": "Use a consistent coordinate direction to calculate slopes and distinguish parallel and perpendicular lines.", "page": 348, "exercise": 358},
        "transform": {"title": "Transform a line", "objective": "Compare output values at the same input to recognize vertical scaling.", "page": 312, "exercise": 328},
        "translations": {"title": "Translate a linear model", "objective": "Connect changes in a walking model to the graph and its practical limits.", "page": 330, "exercise": 346},
    },
}


def _graph(*plots: dict, label: str | None = None) -> dict:
    graph = {"bounds": [-5, 5, -10, 10], "plots": list(plots)}
    if label:
        graph["label"] = label
    return graph


def _line(m: int, b: int) -> dict:
    return {"kind": "line", "m": m, "b": b}


def _points(points: list[list[int]]) -> dict:
    return {"kind": "points", "points": points}


def _term(m: int, variable: str = "x") -> str:
    if m == 1:
        return variable
    if m == -1:
        return f"−{variable}"
    return f"{m}{variable}"


def _task(prompt: str, key: str, c1: str, c2: str, graphs: list[dict] | None = None) -> tuple:
    # Keep one compact grading string with two clearly separated criteria.
    return (prompt, f"{key} | {c1} | {c2}", [] if graphs is None else graphs)


def _arithmetic(rng: Random) -> list[tuple]:
    first = rng.choice([-2, -1, 0, 1, 2])
    difference = rng.choice([-2, -1, 1, 2])
    constant = first - difference
    pts = [[n, first + (n - 1) * difference] for n in range(1, 5)]
    return [
        _task(f"For a_n={first}+{difference}(n−1), what does the common difference mean?",
              f"Each step in n changes a_n by {difference}.", "Names the common difference as slope.", "Connects one input step to the signed output change."),
        _task(f"Rewrite a_n={first}+{difference}(n−1) as f(n)=mn+b.",
              f"f(n)={_term(difference, 'n')}{constant:+d}.", "Distributes the common difference.", "Combines constants with correct signs."),
        _task(f"Graph the first four terms of a_n={first}+{difference}(n−1).",
              f"{pts}; f(n)={_term(difference, 'n')}{constant:+d}.",
              "Four points correct.", "Integer n only.", [_graph(label="sequence")]),
    ]


def _correlation(rng: Random) -> list[tuple]:
    sign = rng.choice([-1, 1])
    label = "positive" if sign > 0 else "negative"
    pts = [[x, sign * x + rng.choice([-1, 0, 0, 1])] for x in range(-4, 5, 2)]
    shown = ", ".join(f"({x},{y})" for x, y in pts)
    r = rng.choice([0.72, 0.81, 0.9]) * sign
    r2 = round(r * r, 4)
    return [
        _task(f"Plot {shown}; describe the association's direction.",
              f"{label} association.", "Plots every supplied pair accurately.", "Identifies the overall direction from the scatter.",
              [_graph(label="observations")]),
        _task("A strong association appears in a study. Does that alone establish causation?",
              "No; correlation alone is not causation.", "Rejects a causal claim.", "Names a confounder."),
        _task(f"For r={r:.2f}, interpret its sign and the variance share r²={r2:.4f}.",
              f"r shows {label}; r²={r2:.4f} ({r2*100:g}% variance share).",
              "Sign gives direction.", "r² gives variance share."),
    ]


def _graphlines(rng: Random) -> list[tuple]:
    m1, b1 = rng.choice([(-2, 1), (-1, 2), (1, -2), (2, -1)])
    m2, b2 = rng.choice([(-2, -1), (-1, -2), (1, 2), (2, 1)])
    return [
        _task("How can slope-intercept, point-slope, and standard forms each locate points?",
              "Slope-intercept: read b,m; point-slope: read point,m; standard: find intercepts.",
              "Correct feature per form.", "Uses slope/intercepts."),
        _task(f"Graph y={_term(m1)}{b1:+d} and y={_term(m2)}{b2:+d} using each y-intercept and slope.",
              f"First: (0,{b1}), then rise/run {m1}; second: (0,{b2}), then rise/run {m2}.",
              "Both intercepts correct.", "Signed slopes used.",
              [_graph(label="first"), _graph(label="second")]),
        _task("A line passes through (−2,3) and (2,−1). Give its slope and another point.",
              "Slope −1; for example, (0,1).", "Computes the signed slope from the two points.", "Gives a point satisfying the same line."),
    ]


def _pointslope(rng: Random) -> list[tuple]:
    m = rng.choice([-2, -1, 1, 2])
    x0 = rng.choice([-2, -1, 1, 2])
    y0 = rng.choice([-2, -1, 1, 2])
    b = y0 - m * x0
    return [
        _task(f"Write point-slope form for slope {m} through ({x0},{y0}), then check the point.",
              f"y−({y0})={m}(x−({x0})); substitution gives 0=0.", "Uses the supplied point and slope.", "Substitutes the original point successfully."),
        _task(f"Convert y−({y0})={m}(x−({x0})) to slope-intercept form.",
              f"y={_term(m)}{b:+d}.", "Distributes the slope with correct signs.", "Combines constants correctly."),
        _task(f"Graph y−({y0})={m}(x−({x0})); mark the given point and one more.",
              f"Given point ({x0},{y0}); another point ({x0+1},{y0+m}).",
              "Given point correct.", "Rise/run correct.", [_graph(label="line")]),
    ]


def _regression(rng: Random) -> list[tuple]:
    offset = rng.randint(-4, 3)
    sign = rng.choice([-1, 1])
    # Residuals [1,-1,-1,1,0,0] are orthogonal to both the constant
    # column and x, so least squares is exactly y=x+(1+offset).
    points = [[-2, offset], [-1, -1+offset], [0, offset], [1, 3+offset], [2, 3+offset], [3, 4+offset]]
    points = [[x, y*sign] for x,y in points]
    intercept = (1 + offset)*sign
    fit = f"y={_term(sign)}{intercept:+d}"
    return [
        _task("Plot " + ", ".join(f"({x},{y})" for x, y in points) + ".",
              f"{points}.", "Six points correct.", "Coordinates in order.",
              [_graph(label="observations")]),
        _task("Describe the scatter's overall direction and one feature a line may miss.",
              "Upward trend; sharp rise then plateau." if sign>0 else "Downward trend; sharp fall then plateau.",
              "Correct direction.", "Notes local change.", [_graph(_points(points), label="observations")]),
        _task(f"For the least-squares fit {fit}, find the residual at x=1.",
              f"Observed y={sign*(3+offset)}; predicted y={sign*(2+offset)}; residual={sign}.",
              "Observed minus predicted.", "Correct signed residual.", [_graph(_points(points), _line(sign, intercept), label="fit and data")]),
    ]


def _represent(rng: Random) -> list[tuple]:
    m = rng.choice([-2, -1, 1, 2])
    zero = rng.choice([-2, -1, 1, 2])
    b = -m * zero
    return [
        _task("A linear model changes 6 units over 3 input units. What is its rate per input unit?",
              "2 output units per input unit.", "Uses change in output over change in input.", "Includes the rate's units."),
        _task(f"For f(x)={_term(m)}{b:+d}, give its zero and factored form.",
              f"Zero x={zero}; f(x)={m}(x−({zero})).", "Solves f(x)=0 correctly.", "Writes the equivalent factored form."),
        _task("A table has points (−2,−3), (0,1), and (2,5). Find its linear rule.",
              "f(x)=2x+1; the rate is 2.", "Checks equal rates across intervals.", "Gives a rule containing all three points.",
              [_graph(_line(2, 1), _points([[-2, -3], [0, 1], [2, 5]]), label="table")]),
    ]


def _compare(rng: Random) -> list[tuple]:
    mg = rng.choice([1, 2, 3])
    mt = rng.choice([1, 2, 3])
    bg = rng.choice([-2, 0, 2])
    bt = rng.choice([-2, 0, 2])
    table = [[x, mt*x+bt] for x in [-2, 0, 2]]
    return [
        _task("How do you read a slope and initial value from a graph and a table?",
              "Slope=Δoutput/Δinput; initial value is output at input 0.",
              "Rate per input.", "Finds value at 0."),
        _task(f"Graph A has slope {mg} and intercept {bg}; table B uses points {table}. Compare rates.",
              f"A rate {mg}; B rate {mt}; {'A is greater' if mg > mt else 'B is greater' if mt > mg else 'rates are equal'}.",
              "Reads each slope in output units per input unit.", "Compares the rates, not the intercepts.",
              [_graph(_line(mg, bg), label="A"), _graph(_points(table), label="B")]),
        _task("A table gives rides per dollar. State the units of its slope and what its intercept means.",
              "Rides per dollar; rides at $0.",
              "Correct unit order.", "Interprets intercept."),
    ]


def _perpendicular(rng: Random) -> list[tuple]:
    m = rng.choice([-3, -2, -1, 1, 2, 3])
    x0, y0 = rng.choice([-2, -1, 1]), rng.choice([-2, 0, 2])
    graph_m = rng.choice([-1, 1])
    perp = -1 / m
    return [
        _task("Why is the slope of a vertical line undefined?",
              "Vertical: Δx=0, so slope divides by zero.",
              "States Δx=0.", "Names undefined quotient."),
        _task(f"Find the perpendicular slope to a line with slope {m}.",
              f"−1/{m} (about {perp:g}).", "Takes the reciprocal magnitude.", "Changes the sign to make the product −1."),
        _task(f"Through ({x0},{y0}), write a perpendicular to y={graph_m}x+1 and graph both.",
              f"y−({y0})={-graph_m}(x−({x0})); product −1.",
              "Negative reciprocal.", "Slope product is −1.",
              [_graph(label="given"), _graph(label="perpendicular")]),
    ]


def _transform(rng: Random) -> list[tuple]:
    factor = rng.choice([-2, -1, 2, 3])
    x0 = rng.choice([-2, -1, 1, 2])
    transform = (f"Vertical stretch ×{abs(factor)} and x-axis reflection"
                 if factor < 0 else f"Vertical stretch ×{factor}")
    return [
        _task(f"For f(x)=x, define g(x)={factor}f(x). What changes in the graph?",
              f"{transform}; g(x)={_term(factor)}.", "Identifies output factor.", "Notes reflection if negative."),
        _task(f"If f({x0})={x0}, find g({x0}) for g(x)={factor}f(x).",
              f"g({x0})={factor*x0}.", "Uses the same input in both functions.", "Multiplies the output by the factor."),
        _task(f"Graph f(x)=x and g(x)={_term(factor)}; give one shared point.",
              f"Both pass through (0,0); slopes are 1 and {factor}.", "Graphs each line with its correct slope.", "Identifies the shared origin.",
              [_graph(label="f"), _graph(label="g")]),
    ]


def _translations(rng: Random) -> list[tuple]:
    h = rng.choice([-2, -1, 1, 2])
    k = rng.choice([-2, -1, 1, 2])
    horizontal = f"right {h}" if h > 0 else f"left {-h}"
    vertical = f"up {k}" if k > 0 else f"down {-k}"
    return [
        _task(f"Describe the shift from f(x)=x to g(x)=f(x−({h}))+({k}).",
              f"{horizontal}; {vertical}.", "Interprets the input shift with opposite sign.", "Interprets the outside constant as vertical shift."),
        _task(f"Write g(x)=f(x−({h}))+({k}) for f(x)=x and give its intercepts.",
              f"g(x)=x{(-h+k):+d}; y-intercept {k-h}; zero x={h-k}.",
              "Substitutes the parent function correctly.", "Finds both intercepts from the transformed rule."),
        _task("Walk 2 km west to the origin at 1 km/h, then stop there. Give position and domain during the walk.",
              "p(t)=2−t; 0≤t≤2 in context.",
              "Start and rate correct.", "Gives realistic domain.",
              []),
    ]


_BUILDERS = {
    ("linear", "arithmetic"): _arithmetic,
    ("linear", "correlation"): _correlation,
    ("linear", "graphlines"): _graphlines,
    ("linear", "pointslope"): _pointslope,
    ("linear", "regression"): _regression,
    ("linear", "represent"): _represent,
    ("linechanges", "compare"): _compare,
    ("linechanges", "perpendicular"): _perpendicular,
    ("linechanges", "transform"): _transform,
    ("linechanges", "translations"): _translations,
}


def generate(course: str, room: str, seed: int) -> list[tuple]:
    """Return exactly three (prompt, answer, graphs) tasks for a known room."""
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an integer")
    try:
        builder = _BUILDERS[(course, room)]
    except KeyError as exc:
        raise ValueError("course/room must identify a linear or linechanges worksheet") from exc
    return builder(Random(seed))


def check(seeds: int = 1000) -> bool:
    """Check deterministic output, compact keys, and graph schema for many seeds."""
    if not isinstance(seeds, int) or seeds < 1:
        raise ValueError("seeds must be a positive integer")
    for (course, room), _builder in _BUILDERS.items():
        for seed in range(seeds):
            tasks = generate(course, room, seed)
            assert tasks == generate(course, room, seed)
            assert type(tasks) is list and len(tasks) == 3
            draw_task_indices = {
                ("linear", "arithmetic"): [2],
                ("linear", "correlation"): [0],
                ("linear", "graphlines"): [1],
                ("linear", "pointslope"): [2],
                ("linear", "regression"): [0],
                ("linechanges", "perpendicular"): [2],
                ("linechanges", "transform"): [2],
            }.get((course, room), [])
            for index in draw_task_indices:
                assert all(not graph["plots"] for graph in tasks[index][2])
            for prompt, answer, graphs in tasks:
                assert isinstance(prompt, str) and len(prompt) < 115, (course, room, seed, prompt)
                assert isinstance(answer, str) and answer.count(" | ") == 2
                assert len(answer) < 140, (course, room, seed, answer)
                assert isinstance(graphs, list) and 0 <= len(graphs) <= 2
                for graph in graphs:
                    assert set(graph) <= {"bounds", "plots", "label"}
                    assert graph["bounds"] == [-5, 5, -10, 10]
                    assert "plots" in graph and len(graph["plots"]) <= 2
                    for plot in graph["plots"]:
                        if plot["kind"] == "line":
                            assert type(plot["m"]) is int and type(plot["b"]) is int
                        else:
                            assert plot["kind"] == "points"
                            assert all(type(v) is int for point in plot["points"] for v in point)
                            assert all(len(point) == 2 for point in plot["points"])
                            assert all(-5 <= x <= 5 and -10 <= y <= 10 for x, y in plot["points"])
    return True


__all__ = ["generate", "check", "SOURCES"]
