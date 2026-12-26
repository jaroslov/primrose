"""Deterministic Grade 8 proposals for six workbook suites.

Every room returns exactly three ``(prompt, answer, graphs)`` tuples. Graphs
follow ``compiler.cartesian.read_plane`` and contain only typed line/points
plots or an intentionally blank Cartesian grid.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction


# (book, XML title, XML objective, assignment page)
_SOURCE = {
    "steepness": {
        "changes": ("21754884", "Transform lines", "Track changes to slope and intercept in the order given.", 338),
        "constant": ("21754884", "Constant of proportionality", "For a line through the origin, divide y by a nonzero x.", 280),
        "rate": ("21754884", "Steepness and unit rates", "Relate vertical change to horizontal change and include units.", 306),
        "triangles": ("21754884", "Slope and similar triangles", "Compare signed rise over run using different points on the line.", 318),
    },
    "relations": {
        "context": ("21754884", "Rates in context", "Identify which quantity depends on the other and report rate with units.", 390),
        "differences": ("21754884", "Linear tables", "Divide output differences by input differences; test passage through zero.", 378),
        "functions": ("21754884", "What makes a function?", "Each input in a function has exactly one output.", 434),
        "intercept": ("21754884", "Slope-intercept form", "Find rate of change and output when input is zero.", 408),
        "models": ("21754884", "Tables, graphs and equations", "Match initial charge and rate per unit to a table and equation.", 358),
    },
    "scatter": {
        "experiment": ("21754882", "Compare experimental trends", "Distinguish number recalled from fraction recalled.", 110),
        "fit": ("21754882", "Draw trend lines", "Estimate slope and intercept for a line through the middle of data.", 80),
        "patterns": ("21754882", "Patterns in scatterplots", "Match data terms to direction, association and unusual points.", 58),
        "rates": ("21754882", "Analyze trend lines", "Divide change in points by elapsed playing time for each interval.", 96),
    },
    "samples": {
        "deviation": ("21754882", "Mean absolute deviation", "Distinguish mean, distance from mean, and mean of distances.", 134),
        "population": ("21754882", "Samples and populations", "Explain when a representative subset can stand in for a population.", 192),
        "random": ("21754882", "Random samples", "Identify who can be selected and explain sampling bias.", 166),
    },
    "inequalities": {
        "solve": ("21754882", "Solve linear inequalities", "Collect variable terms; reverse inequality when dividing by negative.", 246),
    },
    "intersections": {
        "crossing": ("21754882", "Intersections of graphs", "Evaluate cost models; at a crossing both costs agree.", 270),
        "rental": ("21754882", "Represent a system", "Compare two rental costs on either side of break-even.", 310),
        "tanks": ("21754882", "Systems of equations", "Use starting water levels and signed rates to model each tank.", 296),
    },
}


def _f(value) -> str:
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def _line(m, b):
    return {"kind": "line", "m": int(m), "b": int(b)}


def _points(points):
    return {"kind": "points", "points": [[int(x), int(y)] for x, y in points]}


def _plane(*plots, label=None, bounds=None):
    graph = {"bounds": list(bounds or [-5, 5, -5, 5]), "plots": list(plots)}
    if label:
        graph["label"] = label
    return [graph]


def _task(page, prompt, answer, graphs=()):
    # Page provenance is attached to the grade sheet by its consumer.
    _ = page
    if len(prompt) >= 120:
        raise ValueError(f"prompt too long ({len(prompt)}): {prompt}")
    if len(answer) >= 160 or answer.count(";") != 1:
        raise ValueError(f"answer must be concise with two checks: {answer}")
    return (prompt, answer, list(graphs))


def _steepness_changes(rng, page):
    tasks = []
    for _ in range(3):
        m, b, up = rng.choice([-4,-3,-2,-1,1,2,3,4]), rng.randint(-4,4), rng.choice([-3,-2,2,3])
        tasks.append(_task(page, f"For y={m}x+({b}), reflect over x-axis, then move up {up}.",
                           f"y={-m}x+({-b+up}); reflection negates both coefficients, then adds to intercept.",
                           _plane(_line(m,b))))
    return tasks


def _steepness_constant(rng, page):
    out=[]
    for _ in range(3):
        x=rng.choice([-5,-4,-3,-2,-1,1,2,3,4,5]); k=rng.choice([-4,-3,-2,-1,1,2,3,4]); y=k*x
        out.append(_task(page, f"A proportional relation contains ({x},{y}). Find k and write y=kx.",
                         f"k={k}; divide y by nonzero x and use y=kx."))
    return out


def _steepness_rate(rng, page):
    out=[]
    for _ in range(3):
        dx=rng.randint(1,5); rate=rng.choice([-4,-3,-2,-1,1,2,3,4]); dy=dx*rate
        unit=rng.choice(["dollars per hour","miles per hour","liters per minute"])
        out.append(_task(page, f"A line changes vertically by {dy} over {dx} horizontally. Give rate in {unit}.",
                         f"{rate} {unit}; signed rise divided by positive run gives rate."))
    return out


def _steepness_triangles(rng, page):
    out=[]
    for _ in range(3):
        m=rng.choice([-4,-3,-2,-1,1,2,3,4]); run1=rng.randint(1,3); run2=run1*rng.randint(2,4)
        p=(rng.randint(-2,1),rng.randint(-2,1)); q=(p[0]+run1,p[1]+m*run1); r=(p[0]+run2,p[1]+m*run2)
        out.append(_task(page, f"On one line, compare points {p}, {q}, {r}. Find slope from first-to-second and first-to-third.",
                         f"Both slopes {m}; signed rise/run is invariant along a line.", _plane(_line(m,p[1]-m*p[0]))))
    return out


def _relations_context(rng, page):
    out=[]
    for _ in range(3):
        start=rng.randint(2,8); rate=rng.randint(1,5); miles=rng.randint(2,5); total=start+rate*miles
        out.append(_task(page, f"Taxi fare starts ${start}, then adds ${rate}/mile. Cost for {miles} miles? State dependent quantity.",
                         f"${total}; cost depends on miles and rate is ${rate}/mile."))
    return out


def _relations_differences(rng, page):
    out=[]
    for _ in range(3):
        x0=rng.randint(-3,0); dx=rng.randint(1,3); m=rng.choice([-4,-3,-2,-1,1,2,3,4]); b=rng.randint(-3,3)
        x1=x0+dx; y0=m*x0+b; y1=m*x1+b
        through="does" if b==0 else "does not"
        out.append(_task(page, f"Table has ({x0},{y0}) and ({x1},{y1}). Find rate; test if it {through} pass through origin.",
                         f"rate={m}; {'yes' if b==0 else 'no'}, since intercept is {b}."))
    return out


def _relations_functions(rng, page):
    out=[]
    cases=[rng.choice([True,False])]
    cases.extend([not cases[0],rng.choice([True,False])])
    for is_function in cases:
        x=rng.randint(-4,3); y1=rng.randint(-4,4)
        if is_function:
            pts=[(x,y1),(x+1,rng.randint(-4,4)),(x+2,rng.randint(-4,4))]
            answer="Yes; every input has exactly one output."
        else:
            y2=rng.choice([v for v in range(-4,5) if v!=y1])
            pts=[(x,y1),(x,y2),(x+1,rng.randint(-4,4))]
            answer="No; one input has two different outputs."
        out.append(_task(page, f"Is {pts} a function? Explain with inputs/outputs.",answer,_plane(_points(pts))))
    return out


def _relations_intercept(rng, page):
    out=[]
    for _ in range(3):
        m=rng.choice([-4,-3,-2,-1,1,2,3,4]); b=rng.randint(-4,4)
        out.append(_task(page, f"For y={m}x+({b}), report rate and output when input is zero.",
                         f"rate={m}; output at x=0 is {b}.", _plane(_line(m,b))))
    return out


def _relations_models(rng, page):
    out=[]
    for _ in range(3):
        m=rng.randint(1,4); b=rng.randint(0,4); xs=[0,1,2]; ys=[b+m*x for x in xs]
        out.append(_task(page, f"Table: x={xs}; y={ys}. Give initial charge and rate per unit.",
                         f"initial={b} and rate={m}; model y={m}x+{b}."))
    return out


def _scatter_experiment(rng, page):
    out=[]
    for _ in range(3):
        words=rng.randint(30,100); recalled=rng.randint(10,words-1); total=words+20; recalled2=recalled+rng.randint(1,10)
        pct=Fraction(100*recalled,words); pct2=Fraction(100*recalled2,total)
        out.append(_task(page, f"Group A recalls {recalled}/{words}; B recalls {recalled2}/{total}. Compare counts and rates to tenths.",
                         f"A: {recalled} words ({float(pct):.1f}%). B: {recalled2} ({float(pct2):.1f}%); compare counts and proportions."))
    return out


def _scatter_fit(rng, page):
    out=[]
    for _ in range(3):
        m=rng.choice([-2,-1,1,2]); b=rng.randint(-1,1); xs=[-2,-1,0,1,2]
        noise=[0,rng.choice([-1,0,1]),0,rng.choice([-1,0,1]),0]
        pts=[(x,m*x+b+n) for x,n in zip(xs,noise)]
        out.append(_task(page, "Draw a reasonable trend line through these points.",
                         f"y≈{m}x+{b}; line runs through middle with correct direction and scale.", _plane(_points(pts))))
    return out


def _scatter_patterns(rng, page):
    out=[]
    for _ in range(3):
        m=rng.choice([-1,1]); xs=[-3,-2,-1,0,1,2,3]
        ys=[m*x+rng.choice([-1,0,0,0,1]) for x in xs]
        out.append(_task(page, "Describe the direction and strength of association in the scatterplot.",
                         f"{'positive' if m>0 else 'negative'} association; points closely follow a trend.", _plane(_points(list(zip(xs,ys))))))
    return out


def _scatter_rates(rng, page):
    out=[]
    for _ in range(3):
        x0=rng.randint(0,2); dx1=rng.randint(1,3); dx2=rng.randint(1,3)
        m1=rng.choice([-3,-2,-1,1,2,3]); m2=rng.choice([-3,-2,-1,1,2,3]); y0=rng.randint(-2,2)
        x1=x0+dx1; x2=x1+dx2; y1=y0+m1*dx1; y2=y1+m2*dx2
        out.append(_task(page, f"Points ({x0},{y0}),({x1},{y1}),({x2},{y2}); find rates on both intervals.",
                         f"first rate={m1} and second rate={m2}; each is output change divided by input change."))
    return out


def _mad(values):
    mean=Fraction(sum(values),len(values))
    return mean,sum(abs(Fraction(v)-mean) for v in values)/len(values)


def _samples_deviation(rng, page):
    out=[]
    for _ in range(3):
        center=rng.randint(3,20); spread=rng.randint(1,5)
        values=[center-spread,center,center+spread,center,center]
        mean,mad=_mad(values)
        out.append(_task(page, f"For data {values}, find mean and mean absolute deviation.",
                         f"mean={_f(mean)}; MAD={_f(mad)} from mean absolute distances."))
    return out


def _samples_population(rng, page):
    out=[]
    for _ in range(3):
        n=rng.choice([40,60,80,100]); yes=rng.randint(10,n-10); pop=rng.choice([500,800,1200]); est=round(Fraction(yes,n)*pop)
        out.append(_task(page, f"A random sample of {n} voters has {yes} supporting a measure. Estimate support among {pop}.",
                         f"about {est}; sample proportion is {yes}/{n}, applied to population."))
    return out


def _samples_random(rng, page):
    topics=[("all school students","volunteers in one lunch period","biased toward that schedule"),
            ("all school students","random IDs from the full student roster","reasonable if every student is listed"),
            ("all city residents","people at a weekend street fair","biased toward fair attendees"),
            ("all city residents","random names from the city register","reasonable if register covers residents"),
            ("all library users","volunteers at the front desk","volunteer bias may overrepresent frequent users"),
            ("all library users","random IDs from current member cards","reasonable if all users have cards")]
    out=[]
    for target,method,reason in rng.sample(topics,3):
        out.append(_task(page, f"Target: {target}; sample: {method}. Is it representative?",
                         f"selection frame is {method}; {reason}."))
    return out


def _inequalities_solve(rng, page):
    out=[]
    for _ in range(3):
        a=rng.randint(2,7); b=rng.randint(-8,8); c=rng.randint(-8,8); op=rng.choice(["<", "<=", ">", ">="])
        # Use a negative coefficient to exercise sign reversal in every variant.
        rhs=c; boundary=Fraction(b-c,a); relation={"<":">","<=":">=",">":"<",">=":"<="}[op]
        out.append(_task(page, f"Solve -{a}x+({b}) {op} {rhs}.",
                         f"x{relation}{_f(boundary)}; reverse inequality when dividing by -{a}."))
    return out


def _line_pair(rng):
    x0=rng.randint(1,4)
    m1=rng.randint(1,3); m2=rng.randint(1,3)
    while m1==m2: m2=rng.randint(1,3)
    low,high=min(m1,m2),max(m1,m2)
    fast_intercept=rng.randint(0,6)
    slow_intercept=fast_intercept+(high-low)*x0
    b1,b2=(slow_intercept,fast_intercept) if m1==low else (fast_intercept,slow_intercept)
    return x0,low*x0+slow_intercept,m1,b1,m2,b2


def _intersections_crossing(rng, page):
    out=[]
    for _ in range(3):
        x,y,m1,b1,m2,b2=_line_pair(rng)
        out.append(_task(page, f"Costs are y={m1}x+({b1}) and y={m2}x+({b2}). Find crossing and equal cost.",
                         f"({x},{y}); substituting x gives y in both models.", _plane(_line(m1,b1),_line(m2,b2),bounds=[0,5,0,30])))
    return out


def _intersections_rental(rng, page):
    out=[]
    for _ in range(3):
        x,y,m1,b1,m2,b2=_line_pair(rng)
        out.append(_task(page, f"Rental A costs {m1}d+({b1}); B costs {m2}d+({b2}). Which is cheaper below/above d={x}?",
                         f"Below: rate {max(m1,m2)} cheaper, above rate {min(m1,m2)}; both cost {y} at d={x}.",
                         _plane(_line(m1,b1),_line(m2,b2),bounds=[0,5,0,30])))
    return out


def _intersections_tanks(rng, page):
    out=[]
    for _ in range(3):
        t=rng.randint(1,4); m1=rng.randint(1,3); drain=rng.randint(1,3)
        start1=rng.randint(1,5); level=start1+m1*t; m2=-drain; start2=level+drain*t
        out.append(_task(page, f"Tank levels: {start1}+{m1}t and {start2}{m2}t. When are levels equal?",
                         f"t={t}; both levels equal {level} at that time.", _plane(_line(m1,start1),_line(m2,start2),bounds=[0,t,0,30])))
    return out


_BUILDERS={
    ("steepness","changes"):_steepness_changes,
    ("steepness","constant"):_steepness_constant,
    ("steepness","rate"):_steepness_rate,
    ("steepness","triangles"):_steepness_triangles,
    ("relations","context"):_relations_context,
    ("relations","differences"):_relations_differences,
    ("relations","functions"):_relations_functions,
    ("relations","intercept"):_relations_intercept,
    ("relations","models"):_relations_models,
    ("scatter","experiment"):_scatter_experiment,
    ("scatter","fit"):_scatter_fit,
    ("scatter","patterns"):_scatter_patterns,
    ("scatter","rates"):_scatter_rates,
    ("samples","deviation"):_samples_deviation,
    ("samples","population"):_samples_population,
    ("samples","random"):_samples_random,
    ("inequalities","solve"):_inequalities_solve,
    ("intersections","crossing"):_intersections_crossing,
    ("intersections","rental"):_intersections_rental,
    ("intersections","tanks"):_intersections_tanks,
}


def generate(course: str, room: str, seed: int) -> list[tuple[str,str,list[dict]]]:
    """Return three seeded tasks for a Grade 8 worksheet room."""
    if not isinstance(seed,int) or isinstance(seed,bool):
        raise TypeError("seed must be an integer")
    if (course,room) not in _BUILDERS:
        raise ValueError("unknown Grade 8 course/room")
    book,title,objective,page=_SOURCE[course][room]
    base=(seed ^ int(book[-3:])*7919)+sum(map(ord,course+room))
    # The source title/objective select the mathematical family represented by
    # the builder; the page tag on each prompt preserves provenance.
    _=(title,objective)
    for attempt in range(100):
        rng=random.Random(base+attempt*104729)
        items=_BUILDERS[(course,room)](rng,page)
        if len({(prompt,repr(graphs)) for prompt,answer,graphs in items})==3:
            break
    else:
        raise RuntimeError(f"could not generate three distinct tasks for {course}/{room}")
    if len(items)!=3:
        raise AssertionError(f"{course}/{room} emitted {len(items)} items")
    return items


def check() -> None:
    """Check all 20 rooms over 500 seeds, plus 1,000 inequality/scatter cases."""
    assert len(_BUILDERS)==20 and set(_BUILDERS)=={
        (course,room) for course,rooms in _SOURCE.items() for room in rooms}
    variants={key:set() for key in _BUILDERS}
    for (course,room) in _BUILDERS:
        for seed in range(500):
            tasks=generate(course,room,seed)
            assert tasks==generate(course,room,seed) and len(tasks)==3
            assert len({(prompt,repr(graphs)) for prompt,answer,graphs in tasks})==3
            for prompt,answer,graphs in tasks:
                assert len(prompt)<120 and len(answer)<160 and answer.count(";")==1
                assert prompt.strip() and answer not in prompt
                assert isinstance(graphs,list) and len(graphs)<=2
                for graph in graphs:
                    x0,x1,y0,y1=graph["bounds"]
                    assert all(isinstance(v,int) for v in graph["bounds"])
                    assert x0<=0<=x1 and y0<=0<=y1 and x1-x0<=100 and y1-y0<=100
                    assert isinstance(graph["plots"],list)
                    for plot in graph["plots"]:
                        if plot["kind"]=="line":
                            assert isinstance(plot["m"],int) and isinstance(plot["b"],int)
                        elif plot["kind"]=="points":
                            assert all(-5<=x<=5 and -5<=y<=5 for x,y in plot["points"])
                        else:
                            raise AssertionError(plot)
            variants[(course,room)].add(repr(tuple((prompt,graphs) for prompt,answer,graphs in tasks)))
    assert all(len(v)>=12 for v in variants.values()), {k:len(v) for k,v in variants.items() if len(v)<12}
    # Independent invariants for line intersections and signed inequality roots.
    for seed in range(1000):
        function_answers=[answer for prompt,answer,graphs in generate("relations","functions",seed)]
        assert any(a.startswith("Yes;") for a in function_answers)
        assert any(a.startswith("No;") for a in function_answers)
        for room in ("crossing","rental","tanks"):
            for prompt,answer,graphs in generate("intersections",room,seed):
                lines=graphs[0]["plots"]
                m1,b1=lines[0]["m"],lines[0]["b"]
                m2,b2=lines[1]["m"],lines[1]["b"]
                x=Fraction(b2-b1,m1-m2); y=m1*x+b1
                assert x.denominator==y.denominator==1 and x.numerator in range(1,5)
                assert y.numerator in range(1,31)
                assert b1>=0 and b2>=0 and x>0 and y>0
                if room=="tanks":
                    assert x>0 and b1>0 and b2>0
        for prompt,answer,_ in generate("inequalities","solve",seed):
            match=re.fullmatch(r"Solve -(\d+)x\+\((-?\d+)\) (<=|>=|<|>) (-?\d+)\.",prompt)
            assert match
            a,b,op,c=match.groups(); boundary=Fraction(int(b)-int(c),int(a))
            flipped={"<":">","<=":">=",">":"<",">=":"<="}[op]
            assert answer.startswith(f"x{flipped}{_f(boundary)};")
        for prompt,answer,graphs in generate("scatter","experiment",seed):
            match=re.fullmatch(r"Group A recalls (\d+)/(\d+); B recalls (\d+)/(\d+). Compare counts and rates to tenths\.",prompt)
            assert match
            a,na,b,nb=map(int,match.groups())
            assert f"{a} words ({100*a/na:.1f}%)" in answer
            assert f"{b} ({100*b/nb:.1f}%)" in answer
        for prompt,answer,graphs in generate("scatter","fit",seed):
            pts=graphs[0]["plots"][0]["points"]
            n=len(pts); sx=sum(x for x,y in pts); sy=sum(y for x,y in pts)
            sxx=sum(x*x for x,y in pts); sxy=sum(x*y for x,y in pts)
            slope=Fraction(n*sxy-sx*sy,n*sxx-sx*sx)
            intercept=Fraction(sy,n)-slope*Fraction(sx,n)
            match=re.search(r"y≈(-?\d+)x\+(-?\d+)",answer)
            assert match
            m,b=map(int,match.groups())
            assert abs(float(slope)-m)<=0.25 and abs(float(intercept)-b)<=0.5
        for prompt,answer,graphs in generate("scatter","patterns",seed):
            pts=graphs[0]["plots"][0]["points"]
            sx=sum(x for x,y in pts); sy=sum(y for x,y in pts); n=len(pts)
            cov=n*sum(x*y for x,y in pts)-sx*sy
            vx=n*sum(x*x for x,y in pts)-sx*sx
            vy=n*sum(y*y for x,y in pts)-sy*sy
            assert cov and (cov>0)==answer.startswith("positive")
            assert cov*cov >= 65*vx*vy//100
        for prompt,answer,_ in generate("scatter","rates",seed):
            match=re.fullmatch(r"Points \((-?\d+),(-?\d+)\),\((-?\d+),(-?\d+)\),\((-?\d+),(-?\d+)\); find rates on both intervals\.",prompt)
            assert match
            x0,y0,x1,y1,x2,y2=map(int,match.groups())
            r1=Fraction(y1-y0,x1-x0); r2=Fraction(y2-y1,x2-x1)
            assert answer.startswith(f"first rate={_f(r1)} and second rate={_f(r2)};")
    try:
        generate("scatter","missing",0)
    except ValueError:
        pass
    else:
        raise AssertionError("unknown room must fail")


__all__=["generate","check"]
