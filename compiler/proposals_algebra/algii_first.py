"""Seeded Algebra II practice for Modules 1–3, without workbook publication."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from random import Random

from compiler.cartesian import write_plane


ROOMS = {
    "m1t1": 3, "m1t2": 4, "m2t1": 4, "m2t2": 4,
    "m3t1": 4, "m3t2": 3, "m3t3": 4,
}


def _plane(*plots, label=None, bounds=None):
    g = {"bounds": [-10,10,-10,10] if bounds is None else bounds, "plots": list(plots)}
    if label:
        g["label"] = label
    return g


def _task(prompt, key, c1, c2, graphs=()):
    def signs(text):
        return text.replace("+-","−").replace("−-","+")
    return (signs(prompt), f"{signs(key)} | {c1} | {c2}", list(graphs))


def _polyline(points):
    return {"kind":"polyline", "points":points}


def _line(m,b=0):
    return {"kind":"line", "m":m, "b":b}


def _quadratic(a,h,k):
    return {"kind":"quadratic", "a":a, "h":h, "k":k}


def _cubic(a,b,c,d):
    return {"kind":"cubic", "a":a, "b":b, "c":c, "d":d}


def _abs_rooms(r, room):
    a = r.choice([1,2,3,4,5,6,7,8,9,10,11,12])
    h = r.choice([-6,-5,-4,-3,-2,-1,1,2,3,4,5,6])
    k = r.choice([-6,-5,-4,-3,-2,-1,1,2,3,4,5,6])
    if room == "1":
        u,v = r.randint(-4,4), r.randint(-4,4)
        slope = r.choice([-2,-1,1,2])
        direction = "up" if slope>0 else "down"
        graph = _plane(_polyline([[u-3,v+3*slope],[u,v],[u+3,v+3*slope]]),bounds=[-8,8,-10,10])
        return [
            _task(f"For f(x)={a}|x−({h})|+({k}), give vertex and range.", f"Vertex ({h},{k}); y≥{k}.", "Locates vertex.", "Uses opening direction."),
            _task(f"For g(x)={a}|x+({h})|−({k}), where is its minimum?", f"Minimum {-k} at x={-h}.", "Reads vertical shift.", "Uses absolute-value vertex."),
            _task(f"Read the vertex and opening direction from this graph.", f"Vertex ({u},{v}); opens {direction}.", "Identifies vertex.", "Identifies opening.", [graph]),
        ]
    if room == "2":
        factor = r.choice([-3,-2,-1,2,3,4,5,6,7,8,9,10])
        x0 = r.choice([-3,-2,-1,1,2,3])
        return [
            _task(f"If f(x)=|x|, write g(x)={factor}f(x−({h}))+({k}).", f"g(x)={factor}|x−({h})|+({k}).", "Input shift sign is correct.", "Applies output factor and shift."),
            _task(f"For g(x)={factor}|x−({h})|+({k}), give vertex.", f"({h},{k}).", "Reads horizontal shift.", "Reads vertical shift."),
            _task(f"For g(x)={factor}|x−({h})|+({k}), find g({x0}).", f"{factor*abs(x0-h)+k}.", "Substitutes input.", "Uses absolute value."),
        ]
    radius = r.choice([1,2,3,4,5,6,7,8,9,10,11,12])
    return [
        _task(f"Solve |x−({h})|={radius}.", f"x={h-radius} or {h+radius}.", "Sets both signed cases.", "Gives both solutions."),
        _task(f"Solve |x−({h})|<{radius}.", f"{h-radius}<x<{h+radius}.", "Uses distance from h.", "Uses strict interval."),
        _task(f"Solve |x−({h})|≥{radius}.", f"x≤{h-radius} or x≥{h+radius}.", "Uses outside regions.", "Includes boundary values."),
    ]


def _systems(r, room):
    x0,y0 = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
    a,b = r.choice([1,2,3,4,5,6,7,8,9,10,11,12]), r.choice([1,2,3,4,5,6,7,8,9,10,11,12])
    if room == "1":
        c1,d1 = a,b
        c2,d2 = a+1,b-1
        e1=c1*x0+d1*y0; e2=c2*x0+d2*y0
        return [
            _task(f"Solve {c1}x+{d1}y={e1} and {c2}x+{d2}y={e2}.", f"(x,y)=({x0},{y0}).", "Satisfies both equations.", "Finds their intersection."),
            _task(f"A system has lines y={a}x+{b} and y={a}x−{b}. How many solutions?", "No solution; distinct parallel lines.", "Compares slopes.", "Compares intercepts."),
            _task(f"Solve y={a}x+{b} and y=−{a}x+{b} by substitution.", f"(0,{b}).", "Sets expressions equal.", "Checks both equations."),
        ]
    if room == "2":
        limit = r.choice([8,9,10,11,12,13,14,15,16,17,18,19])
        cap_x, cap_y = r.choice([3,4,5,6,7,8,9,10,11,12]), r.choice([3,4,5,6,7,8,9,10,11,12])
        total = cap_x+cap_y-2
        best = (cap_x,cap_y-2)
        return [
            _task(f"Maximize 3x+2y for x,y≥0, x≤{cap_x}, y≤{cap_y}, x+y≤{total}.", f"At ({best[0]},{best[1]}), max={3*best[0]+2*best[1]}.", "Checks feasible corners.", "Compares objective values."),
            _task(f"A plan earns ${a} per item A and ${b} per item B; total items ≤{limit}. What objective is maximized?", f"Maximize P={a}x+{b}y.", "Defines quantities.", "Uses contribution rates."),
            _task(f"Feasible vertices are (0,0), ({a},0), (0,{b}). Maximize P=2x+3y.",
                  f"Maximum {max(2*a,3*b)} " + (f"at ({a},0)." if 2*a>3*b else f"at (0,{b})." if 3*b>2*a else "along the entire edge joining the two nonzero vertices."), "Evaluates each vertex.", "Chooses largest value."),
        ]
    if room == "3":
        det = a-2*b
        if det == 0: b = b+1; det=a-2*b
        rhs1=a*x0+b*y0; rhs2=2*x0+y0
        return [
            _task(f"Solve by matrices: {a}x+{b}y={rhs1}; 2x+y={rhs2}.", f"(x,y)=({x0},{y0}).", "Forms coefficient matrix.", "Solves both variables."),
            _task(f"Find determinant of [[{a},{b}],[2,1]].", f"{a-b*2}.", "Uses ad−bc.", "Keeps sign."),
            _task(f"For [[1,0],[0,{a}]] [x,y]ᵀ=[{x0},{a*y0}]ᵀ, find x,y.", f"x={x0}, y={y0}.", "Matches rows.", "Solves both coordinates."),
        ]
    m,b0 = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
    return [
        _task(f"Find the inverse of f(x)={m}x+({b0}).", f"f⁻¹(x)=(x−({b0}))/{m}.", "Swaps x and y.", "Solves for y."),
        _task(f"If f(x)={m}x+({b0}), evaluate f⁻¹({m*x0+b0}).", f"{x0}.", "Uses inverse relationship.", "Returns original input."),
        _task(f"What is the slope of the inverse of a line with slope {m}?", f"1/{m}.", "Swaps input/output.", "Uses reciprocal slope."),
    ]


def _quadratics(r, room):
    a = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5,6,7])
    h = r.choice([-4,-3,-2,-1,1,2,3,4])
    k = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
    if room == "1":
        return [
            _task(f"For y={a}(x−({h}))²+({k}), give vertex and opening.", f"({h},{k}); {'up' if a>0 else 'down'}.", "Reads vertex form.", "Uses sign of a."),
            _task(f"Rewrite y={a}(x−({h}))²+({k}) in standard form.", f"y={a}x²+{-2*a*h}x+{a*h*h+k}.", "Expands square.", "Combines coefficients."),
            _task(f"For y={a}x²+{2*a*h}x+{a*h*h}, give axis of symmetry.", f"x={-h}.", "Uses −b/2a.", "Finds vertical axis."),
        ]
    if room == "2":
        r1,r2 = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]), r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
        scale = r.choice([-3,-2,-1,1,2,3,4,5,6,7,8,9])
        return [
            _task(f"Write a monic quadratic with zeros {r1} and {r2}.", f"f(x)=(x−({r1}))(x−({r2})).", "Uses both roots.", "Creates quadratic factors."),
            _task(f"A quadratic has zeros {r1},{r2} and leading coefficient {scale}. Write factored form.", f"f(x)={scale}(x−({r1}))(x−({r2})).", "Uses both zeros.", "Uses leading coefficient."),
            _task(f"A parabola has vertex ({h},{k}) and vertical scale {a}. Write vertex form.", f"y={a}(x−({h}))²+({k}).", "Uses h,k correctly.", "Uses vertical factor."),
        ]
    if room == "3":
        x1,x2 = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
        square = r.choice([1,2,3,4,5,6,7,8,9,10,11,12])
        return [
            _task(f"Solve (x−({x1}))(x−({x2}))=0.", f"x={x1} or {x2}.", "Uses zero-product property.", "Finds both roots."),
            _task(f"Solve x²+{2*h}x+{h*h-square*square}=0 by completing square.", f"x={-h}±{square}.", "Completes the square.", "Gives both roots."),
            _task(f"How many real roots does x²+1=0 have?", "Zero real roots; roots are ±i.", "Recognizes negative square.", "Distinguishes complex roots."),
        ]
    re1,im1 = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([1,2,3,4,5,6,7,8,9,10,11,12])
    re2,im2 = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([1,2,3,4,5,6,7,8,9,10,11,12])
    return [
        _task(f"Simplify ({re1}+{im1}i)+({re2}+{im2}i).", f"{re1+re2}+{im1+im2}i.", "Combines real parts.", "Combines imaginary parts."),
        _task(f"Multiply ({re1}+{im1}i)({re1}−{im1}i).", f"{re1*re1+im1*im1}.", "Uses conjugates.", "Applies i²=−1."),
        _task(f"Simplify i^{2*(im1%6)+2}.", f"{(-1)**(im1%6+1)}.", "Uses four-cycle powers.", "Reduces exponent mod 4."),
    ]


def _quad_inequalities(r, room):
    left,right = sorted(r.sample([-6,-5,-4,-3,-2,-1,1,2,3,4,5,6],2))
    a = r.choice([-3,-2,-1,1,2,3])
    if room == "1":
        sign = ">" if a>0 else "<"
        return [
            _task(f"Solve {a}(x−({left}))(x−({right}))≤0.", f"{'['+str(left)+','+str(right)+']' if a>0 else 'x≤'+str(left)+' or x≥'+str(right)}.", "Finds zeros.", "Tests interval signs."),
            _task(f"For f(x)=(x−({left}))(x−({right})), where is f(x)>0?", f"x<{left} or x>{right}.", "Uses roots as boundaries.", "Selects outside intervals."),
            _task(f"Where is f(x)=(x−({left}))(x−({right}))≤0?", f"[{left},{right}].", "Uses roots.", "Includes endpoints."),
        ]
    if room == "2":
        root = r.randint(1,4)
        c = root**2
        intercept = -left*right
        slope = left+right
        return [
            _task(f"Solve y=x² and y={c}. Give intersection x-values.", f"x=±{root}.", "Sets equations equal.", "Solves both roots.", [_plane(_quadratic(1,0,0), _line(0,c), bounds=[-5,5,-2,18])]),
            _task(f"Where do y=x² and y={slope}x+{intercept} intersect?", f"({left},{left**2}) and ({right},{right**2}).", "Finds both roots.", "Reports coordinate pairs."),
            _task(f"How many times does y=x² intersect y={a}?", "Two." if a>0 else "None.", "Compares with minimum.", "Counts real solutions."),
        ]
    if room == "3":
        t1 = r.choice([1,2,3,4,5,6,7,8,9,10,11,12])
        gap = r.choice([2,3,4,5,6,7,8,9,10,11,12,13])
        t2 = t1+gap
        t = t1+1
        return [
            _task(f"A ball follows h(t)=−(t−{t1})(t−{t2}). Find height at t={t}.", f"{gap-1} units.", "Substitutes positive time.", "Evaluates height."),
            _task(f"For h(t)=−(t−{t1})(t−{t2}), when is the ball at ground level?", f"t={t1} and {t2}.", "Sets height to zero.", "Keeps nonnegative times."),
            _task(f"For h(t)=−(t−{t1})(t−{t2}), at what time is maximum height reached?", f"t={t1+gap/2:g}.", "Finds midpoint of roots.", "Uses vertex time."),
        ]
    p,h0,k0 = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
    p1,h1,k1 = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
    p2,h2,k2 = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
    return [
        _task(f"A parabola has focus ({h0},{k0+p}) and directrix y={k0-p}. Give vertex and equation.",
              f"Vertex ({h0},{k0}); (x−({h0}))²={4*p}(y−({k0})).", "Finds midpoint focus/directrix.", "Uses 4p form."),
        _task(f"For (x−({h1}))²={4*p1}(y−({k1})), state focus.", f"({h1},{k1+p1}).", "Reads vertex and p.", "Moves p along axis."),
        _task(f"For (x−({h2}))²={4*p2}(y−({k2})), state directrix.", f"y={k2-p2}.", "Reads vertical axis.", "Moves p opposite focus."),
    ]


def _functions_cubic(r, topic, room):
    a = r.choice([-3,-2,-1,1,2,3,4,5,6,7,8,9])
    h = r.choice([-4,-3,-2,-1,1,2,3,4])
    k = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
    if topic == "m3t1" and room == "1":
        return [
            _task(f"A function maps x to 2x+{a}. Find f({h}).", f"{2*h+a}.", "Substitutes input.", "Evaluates output."),
            _task(f"If f(x)=x² and g(x)=x+{h}, find (f∘g)(x).", f"(x+({h}))².", "Applies g first.", "Substitutes into f."),
            _task(f"A quantity doubles each step from {a}. Give an exponential rule after n steps.", f"f(n)={a}·2ⁿ.", "Uses initial value.", "Uses multiplier 2."),
        ]
    if topic == "m3t1" and room == "2":
        factor = r.choice([-3,-2,-1,1,2,3,4,5,6,7,8,9])
        return [
            _task(f"If f(x)=x³, write g(x)=f(x−({h}))+({k}).", f"g(x)=(x−({h}))³+({k}).", "Input shift sign is correct.", "Adds output shift."),
            _task(f"For g(x)={factor}f(x), f(x)=x², describe the change.", f"Vertical scale {abs(factor)}" + (" and reflection across the x-axis." if factor<0 else "."), "Uses output factor.", "Notes reflection when needed."),
            _task(f"If f(x)=√x, write h(x)=f(x)+{k}.", f"h(x)=√x+{k}.", "Keeps parent input.", "Applies vertical shift."),
        ]
    if topic == "m3t1" and room == "3":
        p,q,s = r.choice([-4,-3,-2,-1,1,2,3,4]),r.choice([-4,-3,-2,-1,1,2,3,4]),r.choice([-4,-3,-2,-1,1,2,3,4])
        return [
            _task(f"For f(x)=(x−({p}))(x−({q}))(x−({s})), list zeros.", f"{p},{q},{s}.", "Sets each factor to zero.", "Lists all roots."),
            _task(f"For y=x³−{a}x, what is the end behavior as x→∞?", "y→∞.", "Reads leading term.", "Uses positive cubic coefficient."),
            _task(f"Does y=−x³+{a}x² have left end up or down?", "Up.", "Checks leading coefficient.", "Uses odd degree."),
        ]
    if topic == "m3t1" and room == "4":
        r1,r2,r3 = r.choice([-3,-2,-1,1,2,3]),r.choice([-3,-2,-1,1,2,3]),r.choice([-3,-2,-1,1,2,3])
        s1,s2,s3 = r.choice([-3,-2,-1,1,2,3]),r.choice([-3,-2,-1,1,2,3]),r.choice([-3,-2,-1,1,2,3])
        sum1=r1+r2+r3; pair1=r1*r2+r1*r3+r2*r3; prod1=r1*r2*r3
        return [
            _task(f"Write monic cubic with roots {r1},{r2},{r3}.", f"x³−{sum1}x²+{pair1}x−{prod1}.", "Uses all roots.", "Computes symmetric coefficients."),
            _task(f"Factor x³−{s1+s2+s3}x²+{s1*s2+s1*s3+s2*s3}x−{s1*s2*s3}.", f"(x−({s1}))(x−({s2}))(x−({s3})).", "Recognizes root factors.", "Checks coefficients."),
            _task(f"A cubic is a product of three linear factors. How many zeros counting multiplicity?", "Three.", "Counts factors.", "Includes multiplicity."),
        ]
    if topic == "m3t2" and room == "1":
        return [
            _task(f"Is f(x)=x⁴+{a}x²+1 even, odd, or neither?", "Even.", "Checks f(−x).", "Uses even powers."),
            _task(f"Is f(x)=x³+{a}x odd, even, or neither?", "Odd.", "Checks f(−x)=−f(x).", "Uses odd powers."),
            _task(f"What symmetry does an odd function have?", "Origin symmetry.", "States 180° rotational symmetry.", "Relates f(−x) to −f(x)."),
        ]
    if topic == "m3t2" and room == "2":
        return [
            _task(f"If f(x)=x³, write g(x)=f(x−({h}))+({k}).", f"(x−({h}))³+({k}).", "Shifts input horizontally.", "Shifts output vertically."),
            _task(f"For y=−2(x−({h}))³, name reflection and scale.", "Reflect across x-axis; vertical scale 2.", "Reads negative sign.", "Reads magnitude 2."),
            _task(f"For g(x)=(x−({h}))³+({k}), give inflection point.", f"({h},{k}).", "Tracks translated origin.", "Identifies cubic center."),
        ]
    if topic == "m3t2" and room == "3":
        return [
            _task(f"For f(x)=2(x−({h}))³+({k}), give inflection point.", f"({h},{k}).", "Reads shifts.", "Finds cubic center.", [_plane(_cubic(2,-6*h,6*h*h,k-2*h**3))]),
            _task(f"For f(x)=−3x³+{a}, state end behavior as x→∞.", "f(x)→−∞.", "Uses leading sign.", "Uses odd degree."),
            _task(f"For f(x)=x³−{a}x, find y-intercept.", "(0,0).", "Sets x=0.", "Reads intercept."),
        ]
    if topic == "m3t3" and room == "1":
        return [
            _task(f"Add (x²+{a}x+1)+(2x²−{a}x+3).", "3x²+4.", "Combines like terms.", "Adds coefficients."),
            _task(f"Multiply (x+{a})(x+{h}).", f"x²+{a+h}x+{a*h}.", "Uses distributive property.", "Combines terms."),
            _task(f"Subtract (2x²+x)−(x²−{a}).", f"x²+x+{a}.", "Distributes subtraction.", "Combines like powers."),
        ]
    if topic == "m3t3" and room == "2":
        p,q = r.choice([-4,-3,-2,-1,1,2,3,4]),r.choice([-4,-3,-2,-1,1,2,3,4])
        third = r.choice([-5,-4,-3,-1,1,2,3,4,5])
        return [
            _task(f"Factor x²−{p+q}x+{p*q} and list zeros.", f"(x−{p})(x−{q}); zeros {p},{q}.", "Factors polynomial.", "Identifies zeros."),
            _task(f"A polynomial has factors (x−({p}))(x+{q}). Give zeros.", f"{p},{-q}.", "Sets factors to zero.", "Tracks signs."),
            _task(f"If f(x)=(x−2)²(x+{third}), list zeros with multiplicity.", f"2 (twice), {-third}.", "Reads each factor.", "Counts repeated root."),
        ]
    if topic == "m3t3" and room == "3":
        divisor = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
        quotient = r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
        rem = r.choice([-4,-3,-2,-1,1,2,3,4])
        return [
            _task(f"Divide (x²+{(quotient+divisor)}x+{quotient*divisor+rem}) by (x+{divisor}).", f"Quotient x+{quotient}, remainder {rem}.", "Multiplies back.", "Reports remainder."),
            _task(f"What is the remainder when f(x) is divided by x−{a} if f({a})={k}?", f"{k}.", "Uses remainder theorem.", "Evaluates at a."),
            _task(f"Divide x²−{a*a} by x−{a}.", f"x+{a}; remainder 0.", "Factors difference of squares.", "Checks exact division."),
        ]
    roots = r.choice([-6,-5,-4,-3,-2,-1,1,2,3,4,5,6])
    return [
        _task(f"For monic x³+{a}x²+{h}x+{k}, list possible integer rational roots.", f"± factors of {abs(k)}.", "Uses constant-term factors.", "Uses monic leading coefficient."),
        _task(f"Is {roots} a rational-root candidate for x³+{a}x²+{h}x+{k}?", "Yes; every integer divisor of the constant is a candidate." if k%roots==0 else "No; it does not divide the constant term.", "Checks factor of constant.", "Applies rational-root theorem."),
        _task(f"For 2x³+{a}x²+{h}x+{k}, what denominators can rational roots have?", "Factors of 2: 1 or 2.", "Uses leading coefficient.", "Lists possible denominators."),
    ]


def generate(topic: str, room: str, seed: int) -> list[tuple]:
    if not isinstance(seed,int) or isinstance(seed,bool):
        raise TypeError("seed must be an integer")
    if topic not in ROOMS or room not in {str(i) for i in range(1,ROOMS.get(topic,0)+1)}:
        raise ValueError(f"unknown Algebra II lesson {topic}/{room}")
    r=Random(seed)
    if topic=="m1t1": return _abs_rooms(r,room)
    if topic=="m1t2": return _systems(r,room)
    if topic=="m2t1": return _quadratics(r,room)
    if topic=="m2t2": return _quad_inequalities(r,room)
    return _functions_cubic(r,topic,room)


def check(seeds: int=1000) -> bool:
    assert sum(ROOMS.values())==26
    for topic,count in ROOMS.items():
        for room_i in range(1,count+1):
            room=str(room_i); sigs=set()
            for seed in range(seeds):
                tasks=generate(topic,room,seed)
                assert tasks==generate(topic,room,seed) and len(tasks)==3
                sigs.add(tuple((p,repr(g)) for p,_a,g in tasks))
                for prompt,answer,graphs in tasks:
                    assert len(prompt)<140, (topic,room,seed,prompt)
                    assert answer.count(" | ")==2 and len(answer)<220
                    assert len(graphs)<=2
                    for i,g in enumerate(graphs):
                        write_plane(ET.Element("root"),i,g)
            assert len(sigs)>=12,(topic,room,len(sigs))
    return True


__all__=["generate","check","ROOMS"]
