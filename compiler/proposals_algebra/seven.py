"""Seeded Grade 7 lesson proposals for the unfilled Bluebonnet rooms."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from random import Random
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP

from compiler.cartesian import write_plane


LESSONS = {
    "m1t1": 3, "m1t2": 3, "m1t3": 4, "m2t1": 5, "m2t2": 3,
    "m3t1": 6, "m3t2": 5, "m3t3": 3, "m4t1": 4, "m4t2": 4,
    "m4t3": 5, "m5t1": 3, "m5t2": 4,
}
NATIVE = {("m3t2", "4")}


def _plane(*plots, label=None, bounds=None):
    g = {"bounds": [-10, 10, -10, 10] if bounds is None else bounds, "plots": list(plots)}
    if label:
        g["label"] = label
    return g


def _task(prompt, key, c1, c2, graphs=()):
    def signs(text):
        return text.replace("+-","−").replace("−-","+")
    return (signs(prompt), f"{signs(key)} | {c1} | {c2}", list(graphs))


def _line(m, b=0):
    return {"kind": "line", "m": m, "b": b}


def _points(data):
    return {"kind": "points", "points": data}


def _polygon(data):
    return {"kind": "polygon", "points": data}


def _circle_plot(radius):
    return {"kind": "ellipse", "cx": 0, "cy": 0, "rx": radius, "ry": radius}


def _choose(r, values):
    return r.choice(values)


def _circle(r, room):
    d = _choose(r, list(range(4, 16)))
    rad = _choose(r, list(range(2, 14)))
    if room == "1":
        return [
            _task(f"A circle has circumference {d}π units and diameter {d}. Find C/d.", "π.", "Uses C=πd.", "Ratio is π."),
            _task(f"A circle has diameter {d}. Write circumference in terms of π.", f"{d}π units.", "Uses diameter.", "Includes length units."),
            _task(f"Circle A has C/d=π. Is circumference proportional to diameter?", "Yes; the ratio is constant.", "States proportionality.", "Uses constant ratio."),
        ]
    if room == "2":
        return [
            _task(f"Find the area of a circle with radius {rad} units.", f"{rad*rad}π square units.", "Uses A=πr².", "Squares radius.", [_plane(_circle_plot(rad), label="circle", bounds=[-15,15,-15,15])]),
            _task(f"A circle has diameter {2*rad}. Find its area.", f"{rad*rad}π square units.", "Halves diameter first.", "Uses square units.", [_plane(_circle_plot(rad), label="circle", bounds=[-15,15,-15,15])]),
            _task(f"If a circle's radius changes from {rad} to {rad+1}, give both areas.", f"{rad*rad}π and {(rad+1)**2}π.", "Uses both radii.", "Compares squared radii."),
        ]
    return [
        _task(f"A round table has radius {rad} ft. Find its circumference exactly.", f"{2*rad}π ft.", "Uses C=2πr.", "Keeps exact π form."),
        _task(f"A circular garden has radius {rad} m. Find its area.", f"{rad*rad}π m².", "Uses A=πr².", "Uses square units."),
        _task(f"A circular rug has diameter {d} ft. Find its area exactly.", f"{d*d}/4 π ft².", "Uses radius d/2.", "Squares the radius."),
    ]


def _ratios(r, room):
    a,b = _choose(r, [(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9),(9,10),(3,7),(5,8),(4,9),(2,5)])
    if room == "1":
        n,t = _choose(r, [(2,5),(3,8),(4,9),(5,12),(6,15),(7,18),(8,20),(9,25),(10,30),(11,33),(12,36),(13,39)])
        return [
            _task(f"A car travels {n} miles in {t} minutes. Find miles per minute.", f"{n}/{t} mi/min.", "Divides distance by time.", "States rate units."),
            _task(f"Represent the rate {n}/{t} miles per minute as a unit rate.", f"{Fraction(n,t)} mi/min.", "Divides by time.", "Keeps units."),
            _task(f"At {n}/{t} mile per minute, how far in {2*t} minutes?", f"{2*n} miles.", "Uses constant unit rate.", "Multiplies by time."),
        ]
    if room == "2":
        p,q = _choose(r, [(1,2),(1,3),(2,3),(3,4),(2,5),(3,5),(4,5),(1,4),(2,7),(3,8),(5,8),(5,9)])
        return [
            _task(f"A recipe uses {p}/{q} cup per batch. How much for {a} batches?", f"{p*a}/{q} cups.", "Multiplies fractions.", "Includes units."),
            _task(f"Find {p}/{q} ÷ {a}/{b}.", f"{p*b}/{q*a}.", "Multiplies by reciprocal.", "Simplifies accurately."),
            _task(f"A tank is {p}/{q} full; {a}/{b} of its water is used. What fraction of capacity remains?", f"{p}/{q}×(1−{a}/{b})={p*(b-a)}/{q*b}.", "Finds remaining fraction.", "Multiplies rational numbers."),
        ]
    x = _choose(r, [4,5,6,7,8,9,10,11,12,13,14,15])
    return [
        _task(f"Solve {a}/{b}=x/(x+{b}).", f"x={a*b}/{b-a}.", "Cross multiplies.", "Solves for x."),
        _task(f"Solve {a}/{b}={x}/y.", f"y={x*b}/{a}.", "Uses means-extremes product.", "Isolates y."),
        _task(f"Are 3, {a*3}, 5, and {a*5} proportional means/extremes?", f"Yes; 3×{a*5} equals {a*3}×5.", "Multiplies extremes.", "Compares means product."),
    ]


def _proportional(r, room):
    k = _choose(r, [2,3,4,5,6,7,8,9,10,11,12,13])
    x = _choose(r, [1,2,3,4,5,6,7,8,9,10,11,12])
    b = _choose(r, [-3,-2,-1,1,2,3])
    if room == "1":
        return [
            _task(f"Does the table x={x},{2*x},{3*x}; y={k*x},{2*k*x},{3*k*x} show a proportional relation?", "Yes; y/x is constant.", "Checks equal ratios.", "Uses zero-origin scaling."),
            _task(f"Is y={k}x proportional?", f"Yes; y/x={k} for x≠0 and the graph passes through (0,0).", "Constant ratio.", "Zero intercept."),
            _task(f"Is y={k}x+{b} proportional?", "No; a nonzero intercept breaks y=kx.", "Checks form y=kx.", "Notes intercept."),
        ]
    if room == "2":
        return [
            _task(f"For y={k}x, state the constant of proportionality.", f"k={k}.", "Identifies coefficient.", "Relates y to x."),
            _task(f"A recipe uses {k} cups for each serving. Write y=kx and name k.", f"y={k}x; k={k} cups/serving.", "Writes proportional rule.", "Includes rate units."),
            _task(f"If y={k}x and x={x}, find y and the unit rate.", f"y={k*x}; k={k}.", "Evaluates rule.", "States constant rate."),
        ]
    if room == "3":
        k = _choose(r, [2,3,4,5])
        x = _choose(r, [1,2,3,4,5])
        xg = _choose(r, [1,2,3,4,5])
        pts = [[0,0],[1,k],[2,2*k],[3,3*k]]
        return [
            _task(f"A graph contains (0,0) and ({xg},{xg*k}). Find its constant of proportionality.", f"k={k}.", "Uses y/x.", "Checks nonzero point.", [_plane(_points([[0,0],[xg,xg*k]]), label="proportional graph", bounds=[-5,5,-30,30])]),
            _task(f"On y={k}x, find y when x={x}.", f"{x*k}.", "Uses graph's rate.", "Multiplies k by x.", [_plane(_line(k), label="y=kx",bounds=[0,5,0,25])]),
            _task(f"Which point fits y={k}x: ({x},{x*k}) or ({x},{x*k+1})?", f"({x},{x*k}).", "Checks y=kx.", "Rejects nonmatching point.", [_plane(_line(k), label="y=kx", bounds=[-5,5,-30,30])]),
        ]
    return [
        _task(f"A table has x={x},{2*x} and y={k*x},{2*k*x}. Give its rule.", f"y={k}x.", "Finds constant ratio.", "Writes y=kx."),
        _task(f"A graph has slope {k} through the origin. Give the proportional rule.", f"y={k}x.", "Reads slope as k.", "Uses origin intercept."),
        _task(f"A store sells {k} items per box. Write a rule for boxes x and items y.", f"y={k}x.", "Names variables.", "Uses items per box."),
    ]


def _percent(r, room):
    base = _choose(r, [20,25,30,40,50,60,75,80,90,100,120,150,200])
    rate = _choose(r, [5,8,10,12,15,18,20,25,30,35,40,50])
    if room == "1":
        return [
            _task(f"Find {rate}% of {base}.", f"{base*rate/100:g}.", "Writes percent as a rate.", "Multiplies by base."),
            _task(f"{base} is {rate}% of what number?", f"{Fraction(100*base,rate)}.", "Sets part=percent×whole.", "Divides by decimal rate."),
            _task(f"What percent of {base} is {base*rate/100:g}?", f"{rate}%.", "Divides part by whole.", "Converts ratio to percent."),
        ]
    if room == "2":
        return [
            _task(f"A meal costs ${base}; tip rate is {rate}%. Find tip.", f"${base*rate/100:g}.", "Uses tip rate.", "Multiplies cost by rate."),
            _task(f"A salesperson earns {rate}% commission on ${base*10}. Find commission.", f"${base*10*rate/100:g}.", "Uses commission rate.", "Multiplies sales by rate."),
            _task(f"Find simple interest on ${base} at {rate}% for 2 years.", f"${base*rate*2/100:g}.", "Uses I=Prt.", "Uses 2 years."),
        ]
    if room == "3":
        return [
            _task(f"A ${base} item has {rate}% sales tax. Find tax and total.", f"Tax ${base*rate/100:g}; total ${base*(1+rate/100):g}.", "Finds tax only.", "Adds tax to price."),
            _task(f"A paycheck is ${base*10}; income tax is {rate}%. Find take-home pay.", f"${base*10*(1-rate/100):g}.", "Finds tax share.", "Subtracts from gross."),
            _task(f"A ${base} purchase has a ${rate} fee. What percent is the fee?", f"{Fraction(rate*100,base)}%.", "Divides fee by cost.", "Converts to percent."),
        ]
    if room == "4":
        return [
            _task(f"Increase {base} by {rate}%.", f"{base*(1+rate/100):g}.", "Finds increase factor.", "Adds increase."),
            _task(f"Decrease {base} by {rate}%.", f"{base*(1-rate/100):g}.", "Finds remaining factor.", "Subtracts decrease."),
            _task(f"A value changes from {base} to {base+rate}. Find percent increase.", f"{Fraction(rate*100,base)}%.", "Finds change over original.", "Converts to percent."),
        ]
    scale = _choose(r, [2,3,4,5,6,8,10,12,15,20,25,30])
    length = _choose(r, [2,3,4,5,6,7,8,9,10,12,14,16])
    return [
        _task(f"A map scale is 1 cm:{scale} km. What distance is {length} cm?", f"{length*scale} km.", "Uses scale ratio.", "Multiplies map length."),
        _task(f"A drawing uses scale factor 1:{scale}. An object is {length} cm. Find drawing length.", f"{Fraction(length,scale)} cm.", "Divides by scale factor.", "Uses matching units."),
        _task(f"A {length} cm model represents {length*scale} cm. State the scale factor.", f"1:{scale}.", "Simplifies ratio.", "Keeps model:actual order."),
    ]


def _money(r, room):
    p = _choose(r, [100,200,300,400,500,600,700,800,900,1000,1200,1500])
    rate = _choose(r, [2,3,4,5,6,8,10,12,15,20,25,30])
    years = _choose(r, [2,3,4,5,6,7,8,9,10,11,12])
    if room == "1":
        simple = p*(1+rate*years/100)
        compound = ((1+Decimal(rate)/100)**years*p).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        return [
            _task(f"${p} earns {rate}% simple interest for {years} years. Find interest and total.", f"Interest ${p*rate*years/100:g}; total ${simple:g}.", "Uses I=Prt.", "Adds interest to principal."),
            _task(f"${p} compounds annually at {rate}% for {years} years. Find the balance to the nearest cent.", f"${compound:.2f}.", "Uses P(1+r)^t.", "Compounds each year."),
            _task(f"At {rate}%, which grows faster over {years} years: simple or compound interest?", "Compound, after the first year.", "Distinguishes interest types.", "Explains interest on interest."),
        ]
    if room == "2":
        debt = _choose(r, [100,200,300,400,500,600,700,800,900,1000,1200,1500])
        assets2,debt2 = r.choice([100,200,300,400,500,600,700,800,900,1000,1200,1500]), r.choice([100,200,300,400,500,600,700,800,900,1000,1200,1500])
        assets3,debt3 = r.choice([100,200,300,400,500,600,700,800,900,1000,1200,1500]), r.choice([100,200,300,400,500,600,700,800,900,1000,1200,1500])
        return [
            _task(f"Assets are ${p} and debts are ${debt}. Find net worth.", f"${p-debt}.", "Uses assets minus debts.", "Keeps sign."),
            _task(f"A statement lists ${assets2} assets and ${debt2} liabilities. Which is larger and by how much?", f"{'Assets' if assets2>debt2 else 'Liabilities' if assets2<debt2 else 'Equal'} by ${abs(assets2-debt2)}.", "Compares categories.", "Finds difference."),
            _task(f"Another statement has ${assets3} assets and ${debt3} liabilities. Find net worth.", f"${assets3-debt3}.", "Subtracts liabilities.", "Keeps sign."),
        ]
    income = _choose(r, [800,900,1000,1100,1200,1300,1400,1500,1600,1800,2000,2200])
    spend = r.randrange(100, income*9//10, 50)
    return [
        _task(f"Monthly income is ${income}; expenses are ${spend}. Find monthly savings.", f"${income-spend}.", "Subtracts expenses.", "Keeps dollars."),
        _task(f"Budget ${income}: save 10%, spend ${spend}. How much remains?", f"${income-income/10-spend:g}.", "Finds savings first.", "Subtracts both uses."),
        _task(f"A budget saves ${spend} from ${income} income. What percent is saved?", f"{Fraction(spend*100,income)}%.", "Uses savings/income.", "Converts to percent."),
    ]


def _integer_algebra(r, room):
    a = _choose(r, list(range(-12,13)))
    b = _choose(r, list(range(-12,13)))
    c = _choose(r, list(range(-12,13)))
    if room == "1":
        d = r.choice([2, 3, 4, 5, 6, 8])
        return [
            _task(f"Compute ({a}/{d})+({b}/{d}).", f"{Fraction(a+b,d)}.", "Combines signed values.", "Keeps sign correct."),
            _task(f"Compute ({a}/2)−({b}/3).", f"{Fraction(a,2)-Fraction(b,3)}.", "Subtracts signed number.", "Uses opposite correctly."),
            _task(f"Compute ({a})+({b})−({c}).", f"{a+b-c}.", "Groups signed terms.", "Evaluates in order."),
        ]
    if room == "2":
        a = _choose(r, [-72,-60,-48,-36,-24,24,36,48,60,72,84,96])
        b = _choose(r, [-12,-10,-9,-8,-6,-4,4,6,8,9,10,12])
        steps = _choose(r, [2,3,4,5,6,7,8,9,10,11,12,13])
        return [
            _task(f"Compute {a}÷({b}).", f"{Fraction(a,b)}.", "Divides magnitudes.", "Uses sign rule."),
            _task(f"Compute ({-a})/({b}) as a signed quotient.", f"{Fraction(-a,b)}.", "Determines quotient sign.", "Simplifies magnitude."),
            _task(f"A temperature changes {a}° over {steps} equal steps. Find change per step.", f"{Fraction(a,steps)}° per step.", "Divides total change.", "Includes sign and units."),
        ]
    if room == "3":
        a,b = r.randint(1,12),r.randint(1,12)
        return [
            _task(f"Simplify 3({a}+{b})−{c}.", f"{3*(a+b)-c}.", "Distributes 3.", "Combines signed terms."),
            _task(f"Simplify ({a}+{b})+({c}−{a}).", f"{b+c}.", "Groups like terms.", "Cancels opposites."),
            _task(f"A fee is ${a} plus ${b} per item. Write cost for n items.", f"{a}+{b}n.", "Identifies fixed amount.", "Uses per-item rate."),
        ]
    if room == "4":
        positive = abs(a)
        return [
            _task(f"Simplify −2({a}−{b}). Which property changes both signs?", f"{-2*(a-b)}; distributive property.", "Names distributive property.", "Distributes to both terms."),
            _task(f"Rewrite 4x−3(x+{positive}) without parentheses.", f"x−{3*positive}.", "Distributes −3.", "Combines x terms."),
            _task(f"Is −(a+b)=−a−b? State the property used.", "Yes; distributive property of −1.", "Applies −1 to both terms.", "Names distribution."),
        ]
    if room == "5":
        value = _choose(r, [-5,-4,-3,-2,-1,1,2,3,4,5,6,7])
        return [
            _task(f"Evaluate 3x−{b} for x={value}.", f"{3*value-b}.", "Substitutes x.", "Follows order of operations."),
            _task(f"Evaluate x²+2y for x={value}, y={a}.", f"{value*value+2*a}.", "Substitutes both values.", "Squares before adding."),
            _task(f"Evaluate 2(a−b)+c for a={a}, b={b}, c={c}.", f"{2*(a-b)+c}.", "Substitutes values.", "Distributes and simplifies."),
        ]
    a = r.choice([n for n in range(-12,13) if abs(n)>1])
    b = b or 3
    factor = r.randint(2,10)
    offset = r.randint(1,10)
    return [
        _task(f"Expand {a}(x+{b}).", f"{a}x+{a*b}.", "Multiplies each term.", "Keeps signed product."),
        _task(f"Factor {factor}x+{factor*offset}.", f"{factor}(x+{offset}).", "Finds common factor.", "Checks by distribution."),
        _task(f"Rewrite 5(x−({b}))+2x by combining like terms.", f"7x{-5*b:+d}.", "Distributes 5.", "Combines x terms."),
    ]


def _equations(r, room):
    a = _choose(r, [2,3,4,5,6,7,8,9,10,11,12,13])
    x = _choose(r, [-6,-5,-4,-3,-2,-1,1,2,3,4,5,6])
    b = _choose(r, [-9,-8,-7,-6,-5,-4,-3,-2,-1,1,2,3])
    if room == "1":
        x2 = _choose(r, [-6,-5,-4,-3,-2,-1,1,2,3,4,5,6])
        return [
            _task(f"If x={x}, what is the common value of 3x and x+x+x?", f"{3*x}.", "Substitutes x.", "Checks equal expressions."),
            _task(f"Solve 2(x+{b})=2x+{2*b} for x. What does the identity show?", "All real x; both sides simplify identically.", "Simplifies both sides.", "Recognizes identity."),
            _task(f"Write an equation for ‘{a} more than n equals {a+x2}.’", f"n+{a}={a+x2}; n={x2}.", "Translates words.", "Finds solution."),
        ]
    if room == "2":
        x2 = _choose(r, [-6,-5,-4,-3,-2,-1,1,2,3,4,5,6])
        b2 = _choose(r, [-9,-8,-7,-6,-5,-4,-3,-2,-1,1,2,3])
        x3 = _choose(r, [-6,-5,-4,-3,-2,-1,1,2,3,4,5,6])
        return [
            _task(f"Use tiles to solve 3x+{b}={3*x+b}.", f"x={x}.", "Undoes addition.", "Divides by 3."),
            _task(f"Solve 2(x−{b2})={2*(x2-b2)}.", f"x={x2}.", "Uses inverse operations.", "Checks both sides."),
            _task(f"A tile model has 4x tiles equal to {4*x3} units. Find x.", f"x={x3}.", "Represents equality.", "Divides equally."),
        ]
    if room == "3":
        p,q = _choose(r, [(1,2),(2,3),(3,4),(4,5),(5,6),(2,5),(3,7),(5,8),(3,10),(7,9),(4,7),(5,9)])
        scale = _choose(r, [2,3,4,5])
        return [
            _task(f"Solve 5x={5*x} using a double number line scale factor.", f"x={x}.", "Uses equal scaling.", "Divides by 5."),
            _task(f"If 3 units correspond to {3*a}, what number corresponds to 1 unit?", f"{a}.", "Uses unit rate.", "Divides both values by 3."),
            _task(f"Solve {p}/{q}=x/{q*scale}.", f"x={p*scale}.", "Matches equivalent ratios.", "Uses scale factor."),
        ]
    passes = _choose(r, [1,2,3,4,5,6,7,8,9,10,11,12])
    return [
        _task(f"Solve 3x+{b} < {3*x+b+3}.", f"x<{x+1}.", "Uses inverse operations.", "Preserves inequality direction."),
        _task(f"A ride costs ${a} plus ${b+10} per pass. Cost is at most ${a+(b+10)*passes}. Write a condition.", f"{a}+{b+10}p≤{a+(b+10)*passes}.", "Defines pass count.", "Uses at-most inequality."),
        _task(f"Is x={x} a solution to x−{b}< {x-b+1}?", "Yes; substitution makes a true statement.", "Substitutes the value.", "Checks truth."),
    ]


def _linear_representations(r, room):
    k = _choose(r, [2,3,4,5,6,7,8,9,10,11,12,13])
    b = _choose(r, [-4,-3,-2,-1,1,2,3,4])
    x = _choose(r, [1,2,3,4,5,6,7,8,9,10,11,12])
    if room in ("1", "3"):
        k = _choose(r, [2,3,4,5])
        x = _choose(r, [1,2,3,4,5])
    pts = [[0,0],[1,k],[2,2*k],[3,3*k]]
    if room == "1":
        return [
            _task(f"A table follows y={k}x. Give y when x={x}.", f"{k*x}.", "Uses table rate.", "Multiplies by input."),
            _task(f"For y={k}x, graph points at x=0,1,2.", f"(0,0),(1,{k}),(2,{2*k}).", "Uses rule for each input.", "Plots ordered pairs.", [_plane(label="blank grid",bounds=[0,5,0,25])]),
            _task(f"A line passes through (0,0) and (2,{2*k}). Find its rule.", f"y={k}x.", "Finds slope.", "Uses origin intercept.", [_plane(_points([[0,0],[2,2*k]]), label="given points")]),
        ]
    if room == "2":
        return [
            _task(f"A taxi charges ${b+5} plus ${k} per mile. Write cost C for m miles.", f"C={k}m+{b+5}.", "Finds fixed fee.", "Finds per-mile rate."),
            _task(f"A table has (0,{b}),(1,{b+k}),(2,{b+2*k}). Give the linear rule.", f"y={k}x+{b}.", "Reads constant difference.", "Uses initial value."),
            _task(f"For y={k}x+{b}, find y when x={x}.", f"{k*x+b}.", "Substitutes input.", "Evaluates correctly."),
        ]
    return [
        _task(f"A graph passes through (0,0) and (2,{2*k}). Find k in y=kx.", f"k={k}.", "Uses y/x.", "Identifies unit rate.", [_plane(_points([[0,0],[2,2*k]]), label="points")]),
        _task(f"A table gives x=0,1,2 and y=0,{k},{2*k}. State constant of proportionality.", f"{k}.", "Finds y/x.", "Checks repeated ratio."),
        _task(f"Graph y={k}x through x={x} and give the point.", f"({x},{x*k}).", "Uses slope k.", "Finds matching output.", [_plane(label="blank grid",bounds=[0,5,0,25])]),
    ]


def _probability(r, room):
    red = _choose(r, [1,2,3,4,5,6,7,8,9,10,11,12])
    blue = _choose(r, [1,2,3,4,5,6,7,8,9,10,11,12])
    if room == "1":
        return [
            _task(f"A fair spinner has {red} equal red sectors and {blue} blue. Find P(red).", f"{red}/{red+blue}.", "Counts favorable outcomes.", "Divides by total outcomes."),
            _task(f"Give probability bounds for impossible, certain and likely but uncertain events.", "Impossible 0, certain 1, likely above 1/2 and below 1.", "Names endpoint meanings.", "Uses 0≤P≤1."),
            _task(f"A bag has {red} red and {blue} blue tiles. Are red and blue outcomes equally likely?", f"{'Yes' if red==blue else 'No'}. P(red)={red}/{red+blue}.", "Counts outcomes.", "Compares category sizes."),
        ]
    if room == "2":
        return [
            _task(f"A model has {red} favorable of {red+blue} equally likely outcomes. Find probability.", f"{red}/{red+blue}.", "Counts favorable outcomes.", "Uses total outcomes."),
            _task(f"A die is rolled. Find P(rolling greater than {red%5+1}).", f"{6-(red%5+1)}/6.", "Lists favorable faces.", "Divides by six."),
            _task(f"A bag has {red} red, {blue} blue. Find P(not red).", f"{blue}/{red+blue}.", "Uses complement outcomes.", "Uses total count."),
        ]
    if room == "3":
        trials = _choose(r, [20,25,30,40,50,60,80,100,120,150,200,250])
        wins = _choose(r, [2,4,5,6,8,10,12])
        return [
            _task(f"In {trials} trials an event occurs {wins} times. Find experimental probability.", f"{wins}/{trials}.", "Uses observed successes.", "Divides by trials."),
            _task(f"An event happened {wins} times in {trials} trials. Estimate its next-trial chance.", f"About {wins/trials:g}.", "Uses relative frequency.", "Treats as estimate."),
            _task(f"Why repeat a simple probability experiment many times?", "To make relative frequency stabilize near the theoretical probability.", "Mentions repeated trials.", "Connects frequency and model."),
        ]
    return [
        _task(f"Simulate {red} trials with event chance 1/2. Give one possible event count.", f"Any integer 0–{red} is possible; expected near {red/2:g}.", "Count is within bounds.", "Uses expected frequency."),
        _task(f"A fair coin is tossed {red} times. What is expected heads count?", f"{red/2:g}.", "Uses P(heads)=1/2.", "Multiplies by trials."),
        _task(f"In {red+blue} trials, {blue} successes occurred. Give simulated probability.", f"{blue}/{red+blue}.", "Uses successes/trials.", "Reports relative frequency."),
    ]


def _compound_probability(r, room):
    a = _choose(r, [2,3,4,5,6,7,8,9,10,11,12,13])
    b = _choose(r, [2,3,4,5,6,7,8,9,10,11,12,13])
    if room == "1":
        return [
            _task(f"Shirts in {a} colors and {b} pants colors make how many outfits?", f"{a*b}.", "Counts first choices.", "Multiplies independent choices."),
            _task(f"A menu has {a} mains and {b} drinks. How many pairs?", f"{a*b}.", "Uses one choice from each set.", "Multiplies counts."),
            _task(f"List a way to organize {a}×{b} outcomes in an array.", f"{a} rows of {b} (or vice versa), {a*b} total.", "Rows/columns match choices.", "Counts all combinations."),
        ]
    if room == "2":
        return [
            _task(f"Build the branches for {a} first choices then {b} second choices. How many leaves?", f"{a*b} leaves.", "Branches each stage.", "Counts terminal outcomes."),
            _task(f"A tree has {a} first branches and {b} leaves under each. Count outcomes.", f"{a*b}.", "Reads branch counts.", "Multiplies paths."),
            _task(f"If each of {a} first choices leads to {b} outcomes, total?", f"{a*b}.", "Uses product rule.", "Counts complete paths."),
        ]
    if room == "3":
        return [
            _task(f"A fair coin and a die are used. Find P(heads and rolling {a%6+1}).", "1/12.", "Multiplies independent probabilities.", "Uses 1/2 and 1/6."),
            _task(f"A bag has {a} red, {b} blue. With replacement, find P(red then blue).", f"{a*b}/{(a+b)**2}.", "Uses replacement probabilities.", "Multiplies stages."),
            _task(f"A fair coin is tossed twice. Find P(two tails).", "1/4.", "Two independent 1/2 events.", "Multiplies probabilities."),
        ]
    trials = _choose(r, [20,30,40,50,60,80,100,120,150,200,250,300])
    successes = _choose(r, [1,2,3,4,5,6,8,10,12])
    return [
        _task(f"Simulate {trials} two-coin trials; {successes} had two heads. Estimate P(two heads).", f"{successes}/{trials}.", "Uses successes/trials.", "Reports experimental probability."),
        _task(f"If theoretical P=1/4, about how many successes in {trials} trials?", f"{trials/4:g}.", "Uses theoretical probability.", "Multiplies by trials."),
        _task(f"Why can a simulation estimate compound-event probability?", "It repeats the full outcome process and records relative frequency.", "Models all stages.", "Uses relative frequency."),
    ]


def _statistics(r, room):
    n = _choose(r, [20,25,30,40,50,60,80,100,120,150,200,250])
    value = _choose(r, [12,15,18,20,22,24,25,28,30,32,35,40])
    if room == "1":
        successes = _choose(r, [1,2,3,4,5,6,8,10,12,15,18,20])
        return [
            _task(f"Select {n} students from a school of {n*10}. Name a fair sampling method.", "Randomly choose students from the full roster.", "Uses full population frame.", "Avoids convenience bias."),
            _task(f"A random sample of {n} has {successes} successes. Give sample proportion.", f"{successes}/{n}.", "Uses sample count.", "Divides by sample size."),
            _task(f"Why should a random sample represent the population?", "Random selection reduces systematic selection bias.", "Mentions random selection.", "Connects to representativeness."),
        ]
    if room == "2":
        successes = _choose(r, [v for v in [2,3,4,5,6,8,10,12,15,18,20,25] if v <= n])
        return [
            _task(f"A random sample of {n} has mean {value}. Predict the population mean cautiously.", f"About {value}; sampling variation remains.", "Uses sample estimate.", "Notes uncertainty."),
            _task(f"Two random samples estimate {value} and {value+4}. Are population means certainly different?", "No; sample variation may explain the gap.", "Avoids certainty.", "Mentions sampling variability."),
            _task(f"A sample of {n} contains {successes} successes. Estimate population proportion.", f"{successes/n:g}.", "Uses sample proportion.", "Treats as estimate."),
        ]
    if room == "3":
        value = _choose(r, list(range(1,13)))
        counts = [value, value+2, value+4]
        bars = [_polygon([[i,0],[i,counts[i-1]],[i+1,counts[i-1]],[i+1,0]]) for i in (1,2,3)]
        return [
            _task(f"A bar chart has counts {counts}. Which category is most frequent?", "Third category.", "Reads bar heights.", "Chooses greatest count.", [_plane(*bars, label="bar chart", bounds=[0,4,0,max(counts)+2])]),
            _task(f"A bar chart shows {counts}. Find total observations.", f"{sum(counts)}.", "Reads all bars.", "Adds counts."),
            _task(f"A bar chart has counts {counts}. Find total for bars 1 and 3.", f"{counts[0]+counts[2]}.", "Reads selected bars.", "Adds their counts."),
        ]
    if room == "4":
        n2 = _choose(r, [20,25,30,40,50,60,80,100,120,150,200,250])
        v2 = _choose(r, [12,15,18,20,22,24,25,28,30,32,35,40])
        return [
            _task(f"Population A mean is {value}; B mean is {v2}. Which is greater and by how much?", f"{'A' if value>v2 else 'B' if v2>value else 'Equal'}; difference {abs(value-v2)}.", "Compares centers.", "Finds difference."),
            _task(f"Sample sizes are {n} and {n2}. Which estimate is usually more stable?", "Same size." if n==n2 else f"The sample of {max(n,n2)}.", "Compares sample sizes.", "Larger random sample is steadier."),
            _task(f"A has spread {value}; B has spread {v2}. Which varies more?", f"{'A' if value>v2 else 'B' if v2>value else 'Equal'}.", "Compares spread.", "Does not confuse spread with center."),
        ]
    return [
        _task(f"Random samples estimate population A mean {value} and B mean {value+5}. State a cautious conclusion.", "B's sample mean is higher; more evidence is needed for a population claim.", "Compares sample estimates.", "Avoids overclaiming."),
        _task(f"Two samples each have size {n}; their means differ by {value}. What should be considered?", "Sample variability and whether the difference is meaningful.", "Considers spread.", "Mentions uncertainty."),
        _task(f"Why use random samples from both populations before comparing?", "To reduce selection bias and compare like evidence.", "Samples both groups.", "Uses random selection."),
    ]


def _geometry_angles(r, room):
    a = _choose(r, [30,35,40,45,50,55,60,65,70,75,80,85,90,95,100,105,110,115,120,125])
    b = _choose(r, [v for v in [25,30,35,40,45,50,55,60,65,70,75,80] if a+v < 180])
    if room == "1":
        c = _choose(r, [25,30,35,40,45,50,55,60,65,70,75,80])
        return [
            _task(f"A triangle has angles {a}° and {b}°. Find the third angle.", f"{180-a-b}°.", "Uses triangle sum.", "Subtracts known angles."),
            _task(f"An exterior angle is {a+b}°. One remote angle is {a}°. Find the other.", f"{b}°.", "Uses exterior angle theorem.", "Subtracts remote angle."),
            _task(f"Can angles {a}°, {b}°, {c}° form a triangle?", "Yes." if a+b+c==180 else "No.", "Checks 180° sum.", "Uses all three angles."),
        ]
    if room == "2":
        right_part = _choose(r, [10,15,20,25,30,35,40,45,50,55,60,65])
        return [
            _task(f"Two angles form a straight angle. One is {a}°. Find the other.", f"{180-a}°.", "Uses 180° line.", "Subtracts known angle."),
            _task(f"A right angle is split into {right_part}° and x°. Find x.", f"{90-right_part}°.", "Uses 90° total.", "Finds complement."),
            _task(f"Angles {a}° and {180-a}° form what sum?", "180°; supplementary.", "Adds measures.", "Names supplement."),
        ]
    aa,bb = _choose(r,[10,15,20,25,30,35,40,45,50]), _choose(r,[10,15,20,25,30,35,40,45,50])
    return [
        _task(f"Vertical angles are (2x+{aa})° and (4x−{bb})°. Find x.", f"x={ (aa+bb)/2:g}.", "Sets vertical angles equal.", "Solves linear equation."),
        _task(f"A linear pair measures {a}° and x°. Find x.", f"{180-a}°.", "Uses supplementary pair.", "Sums to 180°."),
        _task(f"If one of two vertical angles is {a}°, give the other angle and explain.", f"{a}°. Vertical angles are congruent.", "Recognizes vertical angles.", "States equal measures."),
    ]


def _solids7(r, room):
    l,w,h = (_choose(r,[2,3,4,5,6,7,8,9,10,11,12,13]),
             _choose(r,[2,3,4,5,6,7,8,9,10,11,12,13]),
             _choose(r,[2,3,4,5,6,7,8,9,10,11,12,13]))
    if room == "1":
        cut_h = r.randint(1,l-1)
        cut_w = r.randint(1,w-1)
        return [
            _task(f"A composite figure is a {l}×{w} rectangle plus a {h}×{w} rectangle. Find total area.", f"{(l+h)*w} square units.", "Adds nonoverlap areas.", "Uses square units."),
            _task(f"A {l}×{w} rectangle has a {cut_h}×{cut_w} corner removed. Find remaining area.", f"{l*w-cut_h*cut_w} square units.", "Subtracts removed area.", "Uses matching dimensions."),
            _task(f"Two rectangles have areas {l*w} and {h*w} with no overlap. Find combined area.", f"{(l+h)*w}.", "Adds areas.", "Avoids double-counting."),
        ]
    if room == "2":
        h = max(h,l//2+1)
        return [
            _task(f"A rectangular prism has dimensions {l},{w},{h}. Find total surface area.", f"2({l*w}+{l*h}+{w*h})={2*(l*w+l*h+w*h)} square units.", "Uses all three face pairs.", "Adds square units."),
            _task(f"A square pyramid has base side {l} and slant height {h}. Find lateral area.", f"2×{l}×{h}={2*l*h} square units.", "Uses half perimeter times slant height.", "Excludes base area."),
            _task(f"A prism has base area {l*w} and height {h}. Find volume.", f"{l*w*h} cubic units.", "Uses base area×height.", "Uses cubic units."),
        ]
    if room == "3":
        return [
            _task(f"A prism has base area {l*w} and height {h}. Find volume.", f"{l*w*h} cubic units.", "Uses V=Bh.", "Multiplies base by height."),
            _task(f"A pyramid has base area {l*w} and height {h}. Find volume.", f"{l*w*h}/3 cubic units.", "Uses V=Bh/3.", "Applies one-third."),
            _task(f"A prism with volume {l*w*h} has base area {l*w}. Find height.", f"{h} units.", "Divides volume by base area.", "Includes length units."),
        ]
    return [
        _task(f"A box has dimensions {l},{w},{h}. Find volume and surface area.", f"V={l*w*h}; SA={2*(l*w+l*h+w*h)}.", "Uses correct formulas.", "Labels units by measure."),
        _task(f"A prism has base area {l*w} and volume {l*w*h}. Find height.", f"{h}.", "Uses V=Bh.", "Divides by base area."),
        _task(f"A pyramid has base area {l*w} and height {h}. Give volume.", f"{l*w*h}/3.", "Uses one-third prism volume.", "Uses cubic units."),
    ]


def generate(course: str, room: str, seed: int) -> list[tuple]:
    """Return three compact native tasks for one new Grade 7 lesson."""
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an integer")
    if course not in LESSONS or room not in {str(n) for n in range(1, LESSONS.get(course, 0)+1)}:
        raise ValueError(f"unknown Grade 7 lesson {course}/{room}")
    if (course, room) in NATIVE:
        raise ValueError("room already has a native lesson")
    r = Random(seed)
    if course == "m1t1": return _circle(r, room)
    if course == "m1t2": return _ratios(r, room)
    if course == "m1t3": return _proportional(r, room)
    if course == "m2t1": return _percent(r, room)
    if course == "m2t2": return _money(r, room)
    if course == "m3t1": return _integer_algebra(r, room)
    if course == "m3t2": return _equations(r, room)
    if course == "m3t3": return _linear_representations(r, room)
    if course == "m4t1": return _probability(r, room)
    if course == "m4t2": return _compound_probability(r, room)
    if course == "m4t3": return _statistics(r, room)
    if course == "m5t1": return _geometry_angles(r, room)
    if course == "m5t2": return _solids7(r, room)
    raise ValueError(f"unknown Grade 7 lesson {course}/{room}")


def check(seeds: int = 1000) -> bool:
    """Check all new lessons, parameter breadth, answer shape, and Cartesian plots."""
    assert set(LESSONS) == {"m1t1","m1t2","m1t3","m2t1","m2t2","m3t1","m3t2","m3t3","m4t1","m4t2","m4t3","m5t1","m5t2"}
    rooms = [(course, str(n)) for course, count in LESSONS.items() for n in range(1,count+1) if (course,str(n)) not in NATIVE]
    assert len(rooms) == 51
    for course, room in rooms:
        sigs = set()
        for seed in range(seeds):
            tasks = generate(course, room, seed)
            assert tasks == generate(course, room, seed)
            assert len(tasks) == 3
            sigs.add(tuple((prompt, repr(graphs)) for prompt, _, graphs in tasks))
            for prompt, answer, graphs in tasks:
                assert isinstance(prompt,str) and len(prompt) < 120, (course,room,seed,prompt)
                assert isinstance(answer,str) and answer.count(" | ")==2 and len(answer)<200
                assert isinstance(graphs,list) and len(graphs)<=2
                for i, graph in enumerate(graphs):
                    write_plane(ET.Element("root"), i, graph)
        assert len(sigs)>=12, (course,room,len(sigs))
    return True


__all__ = ["generate", "check", "LESSONS", "NATIVE"]
