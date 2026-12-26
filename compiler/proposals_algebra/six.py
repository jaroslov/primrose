"""Seeded Grade 6 lesson models, routed from ``tranches.plan``."""

from __future__ import annotations

import random
from fractions import Fraction
from xml.etree.ElementTree import Element

import tranches
from compiler.cartesian import write_plane


_PLAN = tranches.plan(tranches.ASSETS)
_COURSES = ("m1t1","m1t2","m1t3","m2t1","m2t2","m2t3","m3t1","m3t2","m4t1","m4t2","m4t3","m4t4")
_LESSONS = {}
for _course in _COURSES:
    for _row in _PLAN["6-"+_course]:
        # Native add/multiply rooms are integrated elsewhere and stay excluded.
        if _row["rooms"].startswith("equations/"):
            continue
        _LESSONS[(_course,str(_row["lesson"]))] = _row


def _f(x):
    x=Fraction(x)
    return str(x.numerator) if x.denominator==1 else f"{x.numerator}/{x.denominator}"


def _line(m,b,bounds=(-5,5,-5,5)):
    return {"bounds":list(bounds),"plots":[{"kind":"line","m":int(m),"b":int(b)}]}


def _points(points,bounds=(-5,5,-5,5)):
    return {"bounds":list(bounds),"plots":[{"kind":"points","points":[[int(x),int(y)] for x,y in points]}]}


def _blank():
    return {"bounds":[0,5,0,25],"plots":[]}


def _task(prompt,check1,check2,graph=None):
    if len(prompt)>=120:
        raise ValueError(f"prompt too long ({len(prompt)}): {prompt}")
    answer=f"{check1} | {check2}"
    if len(answer)>=180:
        raise ValueError(f"answer too long: {answer}")
    return (prompt,answer,[] if graph is None else [graph])


def _lesson(course,n,r):
    tasks=[]
    if course=="m1t1":
        if n==1: # distributive property
            for _ in range(3):
                a=r.randint(2,9); b=r.randint(2,12); c=r.randint(1,8)
                tasks.append(_task(f"Expand {a}({b}+x)+{c}.",f"{a}x+{a*b+c}","distribute to both terms, then combine constants"))
        elif n==2:
            for _ in range(3):
                a,b=r.randint(12,72),r.randint(15,84); g=math_gcd(a,b)
                tasks.append(_task(f"Find the GCF and LCM of {a} and {b}.",f"GCF {g}",f"LCM {a*b//g}"))
        elif n==3:
            for _ in range(3):
                whole=r.randint(2,12); parts=r.randint(2,8)
                tasks.append(_task(f"Share {whole} whole units equally among {parts} people. Amount each?",_f(Fraction(whole,parts)),"whole divided into equal parts"))
        elif n==4:
            for _ in range(3):
                d=r.randint(3,12); num=r.randint(1,d-1); f=Fraction(num,d)
                rel="<" if f<Fraction(1,2) else ">" if f>Fraction(1,2) else "="
                tasks.append(_task(f"Compare {num}/{d} with 1/2 using <, >, or =.",f"{num}/{d} {rel} 1/2","compare both fractions with the same denominator"))
        elif n==5:
            for _ in range(3):
                a,b,c,d=r.randint(1,8),r.randint(2,9),r.randint(1,8),r.randint(2,9)
                tasks.append(_task(f"Multiply {a}/{b} × {c}/{d}; simplify.",_f(Fraction(a*c,b*d)),"multiply numerators and denominators, then reduce"))
        else:
            for _ in range(3):
                a,b,c,d=r.randint(1,8),r.randint(2,9),r.randint(1,8),r.randint(2,9)
                tasks.append(_task(f"Divide {a}/{b} ÷ {c}/{d}; simplify.",_f(Fraction(a*d,b*c)),"multiply by the reciprocal and reduce"))
    elif course=="m1t2":
        if n==1:
            for _ in range(3):
                a,b=r.randint(3,10),r.randint(4,12); c=r.randint(2,a+b+2)
                ok=max(a,b,c)<(a+b+c-max(a,b,c))
                tasks.append(_task(f"Can side lengths {a}, {b}, {c} form a triangle?", "yes" if ok else "no", "two shorter sides must total more than the longest"))
        elif n==2:
            for _ in range(3):
                a=r.randint(25,120); b=r.randint(25,179-a); x=180-a-b
                tasks.append(_task(f"A triangle has angles {a}° and {b}°. Find the third angle.",f"{x}°","interior angles total 180°"))
        elif n==3:
            for _ in range(3):
                base,height=r.randint(3,18),r.randint(2,14); shape=r.choice(["triangle","rectangle","parallelogram","trapezoid"])
                if shape=="triangle": area=Fraction(base*height,2); prompt=f"Find the area of a triangle with base {base} cm and height {height} cm."; rule="half base times height"
                elif shape=="rectangle": area=base*height; prompt=f"Find area of a rectangle {base} cm by {height} cm."; rule="length times width"
                elif shape=="parallelogram": area=base*height; prompt=f"Find area of a parallelogram with base {base} cm and height {height} cm."; rule="base times perpendicular height"
                else:
                    other=r.randint(3,18); area=Fraction((base+other)*height,2); prompt=f"Trapezoid bases {base},{other} cm, height {height} cm. Find area."; rule="half the sum of parallel bases times height"
                tasks.append(_task(prompt,f"{area} cm²",rule))
        else:
            for _ in range(3):
                a,b,c=r.randint(2,12),r.randint(2,12),r.randint(2,12)
                tasks.append(_task(f"Find volume of a prism {a} cm by {b} cm by {c} cm.",f"{a*b*c} cm³","multiply length, width, and height"))
    elif course=="m1t3":
        if n==1:
            for _ in range(3):
                vals=[x/2 for x in r.sample(range(-20,21),4)]; ordered=sorted(vals)
                tasks.append(_task(f"Order {vals} from least to greatest.",str(ordered),"negative values lie left of zero"))
        elif n==2:
            for _ in range(3):
                a=r.randint(12,98)/10; b=r.randint(12,98)/10; tasks.append(_task(f"Multiply {a:.1f} × {b:.1f}.",f"{a*b:.2f}".rstrip("0").rstrip("."),"count decimal places in both factors"))
        else:
            for _ in range(3):
                q=r.randint(2,12); d=r.randint(2,9); num=q*d
                tasks.append(_task(f"Divide {num/10:.1f} ÷ {d/10:.1f}.",str(q),"multiply both numbers by 10 to divide whole numbers"))
    elif course=="m2t1":
        if n==1:
            for _ in range(3):
                a,b=r.randint(2,12),r.randint(2,12)
                tasks.append(_task(f"A mix has {a} cups juice and {b} cups water. Give juice:water.",f"{a}:{b}","order follows juice then water"))
        elif n==2:
            for _ in range(3):
                a,b,c,d=r.randint(2,9),r.randint(2,9),r.randint(2,9),r.randint(2,9)
                left,right=Fraction(a,b),Fraction(c,d)
                tasks.append(_task(f"Compare rates {a}/{b} and {c}/{d} units per minute.","first is greater" if left>right else "second is greater" if left<right else "equal rates","compare using equivalent denominators"))
        elif n==3:
            for _ in range(3):
                a,b,k=r.randint(2,9),r.randint(2,9),r.randint(2,6)
                tasks.append(_task(f"Complete an equivalent ratio: {a}:{b} = {a*k}:?.",str(b*k),"multiply both ratio parts by the same factor"))
        elif n==4:
            for _ in range(3):
                unit=r.randint(2,8); k=r.randint(2,6); vals=[unit*i for i in (1,k, k+1)]
                tasks.append(_task(f"Table: {k} items cost ${vals[1]}. Cost per item?",f"${unit}","divide total cost by number of items"))
        elif n==5:
            for _ in range(3):
                k=r.randint(1,6); x=r.randint(2,5)
                tasks.append(_task(f"Read the unit rate from the graph through (0,0) and ({x},{x*k}).",str(k),"unit rate is y/x; graph passes through origin",_line(k,0,bounds=(0,5,0,30))))
        else:
            for _ in range(3):
                a,b=r.randint(2,8),r.randint(2,8)
                tasks.append(_task(f"A table has {a} miles in {b} hours. Find miles per hour.",_f(Fraction(a,b)),"divide distance by time"))
    elif course=="m2t2":
        if n==1:
            for _ in range(3):
                p=r.choice([5,10,12,20,25,40,60,75]); f=Fraction(p,100)
                tasks.append(_task(f"Write {p}% as a fraction and decimal.",f"{_f(f)} and {p/100:g}","percent means out of 100"))
        elif n==2:
            for _ in range(3):
                base=r.choice([40,60,80,100,200]); p=r.choice([10,25,50,75]); val=base*p/100
                tasks.append(_task(f"Estimate {p}% of {base} using a benchmark percent.",f"{val:g}",f"{p}% is a familiar fraction of {base}"))
        else:
            p=r.choice([15,20,25,30,40,60]); whole=r.choice([40,60,80,120,200]); part=whole*p/100
            tasks.append(_task(f"Find {p}% of {whole}.",f"{part:g}","multiply whole by percent as a decimal"))
            p2=r.choice([20,25,40,50]); whole2=r.choice([40,80,120,200]); part2=whole2*p2/100
            tasks.append(_task(f"{part2:g} is {p2}% of what number?",f"{whole2}","part divided by percent-as-decimal gives whole"))
            whole3=r.choice([40,80,100,200]); part3=r.choice([10,20,25,30,40]); percent=100*part3/whole3
            tasks.append(_task(f"{part3} is what percent of {whole3}?",f"{percent:g}%","divide part by whole and multiply by 100"))
    elif course=="m2t3":
        if n==1:
            factors=[("feet", "inches",12),("hours","minutes",60),("meters","centimeters",100)]
            a,b,k=r.choice(factors); q=r.randint(2,12)
            tasks.append(_task(f"Convert {q} {a} to {b}.",f"{q*k} {b}",f"{k} {b} per unit"))
            for _ in range(2):
                a,b,k=r.choice(factors); q=r.randint(2,12); tasks.append(_task(f"Convert {q} {a} to {b}.",f"{q*k} {b}",f"{k} {b} per unit"))
        elif n==2:
            for _ in range(3):
                cost=r.randint(6,48); count=r.randint(2,12)
                tasks.append(_task(f"{count} notebooks cost ${cost}. Find dollars per notebook.",f"${_f(Fraction(cost,count))}","divide cost by number of notebooks"))
        else:
            for _ in range(3):
                x=r.randint(2,9); y=r.randint(2,12); k=Fraction(y,x)
                tasks.append(_task(f"A rate table includes ({x},{y}). Give unit rate and graph point for x=1.",f"{_f(k)} and (1,{_f(k)})",f"scale both coordinates by 1/{x}",_points([(0,0),(x,y)],bounds=(0,10,0,15))))
    elif course=="m3t1":
        if n==1:
            for _ in range(3):
                a,b=r.sample(range(-12,13),2); tasks.append(_task(f"Which is greater: {a} or {b}?",str(max(a,b)),"farther right on number line is greater"))
        elif n==2:
            for _ in range(3):
                a,b=r.randint(-20,20),r.randint(-20,20)
                farther="first" if abs(a)>abs(b) else "second" if abs(a)<abs(b) else "equal"
                tasks.append(_task(f"Compare distances from zero for {a} and {b}.",f"|{a}|={abs(a)}, |{b}|={abs(b)}","equal distances" if farther=="equal" else f"{farther} is farther from zero"))
        elif n==3:
            for _ in range(3):
                a,b=r.randint(2,12),r.randint(2,12)
                tasks.append(_task(f"Is {a}/{b} rational? Give a different equivalent fraction.","yes",f"{2*a}/{2*b} is an equivalent ratio of integers"))
        else:
            for _ in range(3):
                x,y=r.choice([-4,-3,-2,2,3,4]),r.choice([-4,-3,-2,2,3,4]); quad=("I" if x>0 and y>0 else "II" if x<0<y else "III" if x<0 and y<0 else "IV")
                tasks.append(_task(f"Name the quadrant containing ({x},{y}).",quad,"use signs of x and y",_points([(x,y)])))
    elif course=="m3t2":
        if n in (1,2,3,4):
            for _ in range(3):
                a,b=r.randint(-20,20),r.randint(-20,20)
                if n==1: expr=f"{a}+({b})"; ans=a+b; rubric="represent signed chips, then cancel zero pairs"
                elif n==2: expr=f"({a})+({b})"; ans=a+b; rubric="combine signed integers"
                elif n==3:
                    c=r.randint(-20,20); expr=f"({a})+({b})+({c})"; ans=a+b+c; rubric="same signs add magnitudes; unlike signs cancel"
                else: expr=f"({a})-({b})"; ans=a-b; rubric="subtracting a number is adding its opposite"
                tasks.append(_task(f"Evaluate {expr}.",str(ans),rubric))
        else:
            for i in range(3):
                a,b=r.randint(-12,12),r.choice([i for i in range(-12,13) if i])
                if i==1:
                    tasks.append(_task(f"Evaluate ({a*b})÷({b}).",str(a),"divide magnitudes and check the signs"))
                else:
                    tasks.append(_task(page_prompt_mul(a,b),str(a*b),"multiply signs, then magnitudes"))
    elif course=="m4t1":
        if n==1:
            for _ in range(3):
                a,b,c=r.randint(2,9),r.randint(2,9),r.randint(2,9)
                tasks.append(_task(f"Evaluate {a}+{b}×{c}.",str(a+b*c),"multiply before adding"))
        elif n==2:
            for _ in range(3):
                a,b,c=r.randint(2,9),r.randint(2,9),r.randint(1,8)
                tasks.append(_task(f"Evaluate 3x+{a} when x={b}.",str(3*b+a),"replace x with its value"))
        elif n==3:
            for _ in range(3):
                a,b,c=r.randint(2,8),r.randint(2,8),r.randint(1,8)
                tasks.append(_task(f"Simplify {a}x+{b}x+{c}.",f"{a+b}x+{c}","combine like x-terms only"))
        else:
            for _ in range(3):
                x=r.randint(1,8); a,b=r.randint(1,6),r.randint(1,6)
                left=a*(x+2); right=a*x+2*a+(b%2)
                tasks.append(_task(f"At x={x}, compare {a}(x+2) and {a}x+{2*a+b%2}.","equal" if left==right else "second is greater",f"values are {left} and {right}"))
    elif course=="m4t2":
        if n==1:
            for _ in range(3):
                a,b=r.randint(2,9),r.randint(2,9)
                tasks.append(_task(f"Complete an equal-expression statement: {a}(x+{b}) = ?",f"{a}x+{a*b}","distribute to both terms"))
        elif n==4:
            for _ in range(3):
                start,add=r.randint(2,40),r.randint(2,30); total=start+add
                tasks.append(_task(f"A box had {start} cards and now has {total}. How many were added?",str(add),"unknown + starting amount = final amount"))
        else:
            for _ in range(3):
                x0=r.randint(2,20); add=r.randint(1,12)
                tasks.append(_task(f"Solve x+{add}<{x0+add+1}.",f"x<{x0+1}","subtract same amount from both sides"))
    elif course=="m4t3":
        if n==1:
            for _ in range(3):
                rate=r.randint(2,8); q=r.randint(2,12)
                tasks.append(_task(f"Total pay is ${rate} per hour times h hours. Which variable depends on the other?","pay depends on hours",f"pay={rate}h"))
        elif n==2:
            for _ in range(3):
                m,b,x=r.randint(1,4),r.randint(0,4),r.randint(1,5); y=m*x+b
                tasks.append(_task(f"For graph y={m}x+{b}, find y when x={x}.",str(y),"locate x then read corresponding y",_line(m,b,bounds=(0,5,0,25))))
        elif n==3:
            for _ in range(3):
                m,b=r.randint(1,4),r.randint(0,4); x=r.randint(1,5)
                tasks.append(_task(f"Equation y={m}x+{b}; find y for x={x} and give the point.",f"y={m*x+b}; ({x},{m*x+b})", "substitute x into equation",_blank()))
        elif n==4:
            for _ in range(3):
                d,t=r.randint(60,300),r.randint(2,6)
                tasks.append(_task(f"Travel {d} miles in {t} hours at constant speed. Find speed.",f"{_f(Fraction(d,t))} mph","speed = distance divided by time"))
        else:
            for _ in range(3):
                x,y=r.randint(-4,4),r.randint(-4,4)
                tasks.append(_task(f"Start at ({x},{y}); move 2 right and 3 down. Give endpoint.",f"({x+2},{y-3})","add horizontal and vertical changes",_points([(x,y)],bounds=(-5,7,-7,5))))
    else: # m4t4 financial literacy with arithmetic
        if n==1:
            for _ in range(3):
                bal,deposit,spend=r.randint(100,900),r.randint(20,200),r.randint(15,120)
                tasks.append(_task(f"Account has ${bal}; deposit ${deposit}, then spend ${spend}. New balance?",f"${bal+deposit-spend}","add deposits and subtract spending"))
        elif n==2:
            for _ in range(3):
                price=r.randint(20,300); fee=r.randint(1,20)
                tasks.append(_task(f"Spend ${price} by debit from ${price+fee}. What remains? How would credit differ?",f"${fee} remains; debit uses account funds","credit is borrowed money to repay"))
        elif n==3:
            for _ in range(3):
                score=r.randint(500,760); change=r.randint(-30,40)
                tasks.append(_task(f"A score of {score} changes by {change}. Find it. Name one item on a credit report.",str(score+change),"examples include payment history or account balances"))
        elif n==4:
            for _ in range(3):
                hourly=r.randint(12,30); hours=r.randint(20,40)
                tasks.append(_task(f"Earn ${hourly}/hour for {hours} hours. Find gross pay.",f"${hourly*hours}","multiply hourly wage by hours"))
        else:
            for _ in range(3):
                cost=r.randint(4000,18000); saved=r.randint(500,3500)
                tasks.append(_task(f"College costs ${cost}; savings cover ${saved}. Amount still needed?",f"${cost-saved}","subtract savings from total cost"))
    return tasks


def math_gcd(a,b):
    while b: a,b=b,a%b
    return a


def page_prompt_mul(a,b):
    return f"Evaluate ({a})×({b})."


def generate(course: str, room: str, seed: int):
    """Return three seeded (prompt, two-check answer, graph-specs) tasks."""
    key=(course,str(room))
    if key not in _LESSONS:
        raise ValueError("unknown Grade 6 tranche/lesson or lesson is already native")
    if not isinstance(seed,int) or isinstance(seed,bool):
        raise TypeError("seed must be an integer")
    rng=random.Random((seed ^ sum(map(ord,course))*7919)+sum(map(ord,str(room))))
    result=_lesson(course,int(room),rng)
    for attempt in range(50):
        if len({p for p,_,_ in result})==3:
            break
        result=_lesson(course,int(room),rng)
    else:
        raise ValueError(f"Repeated prompts in {course}/{room}")
    if len(result)!=3:
        raise AssertionError(f"{course}/{room} did not emit three tasks")
    return result


def check():
    """Audit every requested tranche lesson for 12 variants and valid plots."""
    from xml.etree.ElementTree import Element
    for (course,room),row in _LESSONS.items():
        seen=set()
        for seed in range(500):
            items=generate(course,room,seed)
            assert items==generate(course,room,seed) and len(items)==3
            assert all(len(p)<120 and a.count(" | ")==1 for p,a,g in items)
            seen.add(repr(items))
            root=Element("root")
            for idx,(prompt,answer,graphs) in enumerate(items):
                assert isinstance(graphs,list) and len(graphs)<=2
                for graph in graphs: write_plane(root,idx,graph)
        assert len(seen)>=12,(course,room,len(seen))
    assert ("m4t2","2") not in _LESSONS and ("m4t2","3") not in _LESSONS
    return True


__all__=["generate","check"]
