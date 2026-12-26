"""Seeded Algebra II proposals for the remaining Module 4 and 5 lessons."""

from __future__ import annotations

import random
from fractions import Fraction

import tranches
from compiler.cartesian import write_plane
from xml.etree.ElementTree import Element


_PLAN=tranches.plan(tranches.ASSETS)
_ROWS={}
for _topic in ("m4t1","m4t2","m4t3","m5t1","m5t2"):
    for _row in _PLAN["AlgII-"+_topic]:
        _ROWS[(_topic,str(_row["lesson"]))]=_row


def _f(x):
    x=Fraction(x)
    return str(x.numerator) if x.denominator==1 else f"{x.numerator}/{x.denominator}"


def _plane(*plots,bounds=(-10,10,-10,10),label=None):
    graph={"bounds":list(bounds),"plots":list(plots)}
    if label: graph["label"]=label
    return [graph]


def _line(m,b=0): return {"kind":"line","m":int(m),"b":int(b)}
def _points(data): return {"kind":"points","points":[[int(x),int(y)] for x,y in data]}
def _exp(a,base,k=0): return {"kind":"exponential","a":int(a),"base":int(base),"k":int(k)}


def _task(prompt,key,c1,c2,graphs=()):
    prompt=prompt.replace("+-","−")
    key=key.replace("+-","−")
    ans=f"{key} | {c1} | {c2}"
    if len(prompt)>=120: raise ValueError(f"long prompt {len(prompt)}: {prompt}")
    if len(ans)>=200: raise ValueError(f"long key: {ans}")
    return prompt,ans,list(graphs)


def _build(topic,lesson,r):
    out=[]
    if topic=="m4t1":
        if lesson==1:
            for _ in range(3):
                a,b,c=r.randint(2,12),r.randint(1,9),r.randint(1,9)
                out.append(_task(f"For f(x)=({a}x+{c})/(x−{b}), state the domain restriction.",f"x≠{b}","denominator cannot be zero","exclude only the forbidden input"))
        elif lesson==2:
            a,h,k=r.randint(1,5),r.randint(-5,5),r.randint(-5,5)
            for _ in range(3):
                x=h+r.choice([1,2,3,4]); y=Fraction(a,x-h)+k
                out.append(_task(f"For f(x)={a}/(x−({h}))+({k}), find f({x}).",_f(y),"substitute the input","respect the translated reciprocal"))
        elif lesson==3:
            for _ in range(3):
                h,k=r.randint(-8,8),r.randint(-8,8)
                out.append(_task(f"For f(x)=1/(x−({h}))+({k}), state both asymptotes.",f"x={h}, y={k}","vertical asymptote makes denominator zero","horizontal asymptote is vertical shift",_plane(bounds=(-10,10,-10,10),label="blank grid")))
        elif lesson==4:
            for _ in range(3):
                a,b=r.sample(range(2,10),2)
                out.append(_task(f"Simplify and give exclusions: (x²−{a*a})/(x−{a}) · (x−{a})/(x+{b}).",f"(x−{a})(x+{a})/(x+{b})",f"x≠{a}, −{b} from original denominators","factor before canceling"))
        elif lesson==5:
            for _ in range(3):
                a,b,c=r.randint(1,8),r.randint(1,8),r.choice([2,3,4,5])
                x=Fraction(c*b+a,c-1)
                out.append(_task(f"Solve (x+{a})/(x−{b})={c}.",f"x={_f(x)}",f"x≠{b}","cross-multiply and check restriction"))
        else:
            a,b=r.randint(2,8),r.randint(3,12)
            t=Fraction(a*b,a+b)
            out.append(_task(f"Two workers take {a} and {b} hours alone. How long together?",f"{_f(t)} hours","add work rates 1/a+1/b","invert combined rate"))
            low,high=r.randint(5,15),r.randint(35,50)
            liters=r.randrange(4,26,2)
            out.append(_task(f"Mix {low}% and {high}% juice to make {liters} L at {(low+high)/2:g}%. How much of each?",
                             f"{liters//2} L each","balance the juice content","check the combined volume"))
            speed=r.randint(30,60)
            distance=r.randint(2,6)*speed
            out.append(_task(f"Drive {distance} miles each way at {speed} mph out and {speed+10} mph back. Find average speed.",
                             f"{_f(Fraction(2*speed*(speed+10),2*speed+10))} mph","add both travel times","divide total distance by total time"))
    elif topic=="m4t2":
        if lesson==1:
            for _ in range(3):
                a=r.randint(2,8); n=r.choice([2,3,4]); dom="x≥0" if n%2==0 else "all real x"
                out.append(_task(f"Find inverse of f(x)=x^{n}/{a}; use domain {dom}.",f"f⁻¹(x)=({a}x)^(1/{n})","swap input and output","state restricted branch for even power"))
        elif lesson==2:
            for _ in range(3):
                a,b=r.randint(1,8),r.randint(0,12); target=r.randint(1,8)
                out.append(_task(f"For g(x)=√({a}x+{b}), find g({target}).",f"√({a*target+b})","substitute x","use principal nonnegative root"))
        elif lesson==3:
            for _ in range(3):
                h,k=r.randint(-5,5),r.randint(-5,5); a=r.choice([-3,-2,-1,1,2,3])
                out.append(_task(f"For y={a}√(x−({h}))+{k}, give endpoint and domain.",f"({h},{k}); x≥{h}","radicand starts at zero","apply horizontal and vertical shifts",_plane(dict(kind="radical",a=a,h=h,k=k))))
        else:
            for _ in range(3):
                a,b,c,d=r.randint(1,6),r.randint(-5,5),r.randint(1,5),r.randint(-5,5)
                x=r.randint(-4,4)
                out.append(_task(f"If f(x)={a}x+{b}, g(x)={c}x+{d}, simplify f(g(x)).",f"{a*c}x+{a*d+b}","substitute g into f","distribute and combine constants"))
    elif topic=="m4t3":
        if lesson==1:
            for _ in range(3):
                n=r.choice([2,3,4,5]); power=r.randint(1,n-1)
                index={2:"square",3:"cube",4:"fourth",5:"fifth"}[n]
                out.append(_task(f"Rewrite the {index} root of x^{power} as a rational exponent (x≥0).",f"x^({power}/{n})","root index is denominator","radicand power is numerator"))
        elif lesson==2:
            for _ in range(3):
                root=r.randint(2,9); shift=r.randint(-8,8); x=root*root+shift
                out.append(_task(f"Solve √(x−({shift}))={root}.",str(x),"square both sides","check the original radical equation"))
        else:
            for _ in range(3):
                x=r.randint(1,10); k=r.randint(1,8); y=Fraction(x*x,k)
                out.append(_task(f"Model y²={k}x for x≥0,y≥0. Find y when x={x}.",f"y=√({k*x})","take principal square root","use nonnegative branch"))
    elif topic=="m5t1":
        if lesson==1:
            for _ in range(3):
                m=r.randint(1,5); a=r.randint(2,8); base=r.choice([2,3,4]); x=r.randint(3,7)
                lin=m*x; expo=a*base**x
                out.append(_task(f"At x={x}, compare linear y={m}x and exponential y={a}·{base}^x.",f"linear {lin}; exponential {expo}","substitute x in both models","compare the resulting outputs"))
        elif lesson==2:
            for _ in range(3):
                a=r.randint(1,8); base=r.choice([2,3,4]); k=r.randint(-5,5)
                out.append(_task(f"For f(x)={a}·{base}^x+{k}, state horizontal asymptote and y-intercept.",f"y={k}; (0,{a+k})","vertical shift sets asymptote","evaluate at x=0",_plane(_exp(a,base,k),bounds=(-5,5,-8,16))))
        elif lesson==3:
            for _ in range(3):
                h,k=r.randint(1,8),r.randint(-5,5); base=r.choice([2,3,4]); a=r.choice([-2,-1,1,2])
                out.append(_task(f"For y={a}·{base}^(x−{h})+{k}, give horizontal shift and asymptote.",f"right {h}; y={k}","read x−h shift","read the horizontal asymptote"))
        elif lesson==4:
            for _ in range(3):
                a=r.randint(2,9); rate=r.choice([10,20,25,50]); t=r.randint(1,5); mult=Fraction(100+rate,100)
                out.append(_task(f"Start at {a}; grow {rate}% each period. Write model and value at t={t}.",f"y={a}({mult})^t; y={_f(a*mult**t)}","uses multiplier 1+r","substitutes period"))
        elif lesson==5:
            for _ in range(3):
                base=r.choice([2,3,4,5]); power=r.randint(1,6); val=base**power
                out.append(_task(f"Evaluate log_{base}({val}).",str(power),f"{base}^{power}={val}","log is the exponent"))
        else:
            for _ in range(3):
                h,k=r.randint(1,6),r.randint(-5,5); base=r.choice([2,3,4])
                out.append(_task(f"For y=log_{base}(x−{h})+{k}, state domain and vertical asymptote.",f"x>{h}; x={h}","log input must be positive","shift sets vertical asymptote"))
    else: # m5t2
        if lesson==1:
            for _ in range(3):
                a,b=r.choice([2,3,4,5]),r.randint(2,12); val=a*b
                out.append(_task(f"Expand log_{a}({val}·{b}) using a product rule.",f"log_{a}({val})+log_{a}({b})","product becomes sum","keep the same base"))
        elif lesson==2:
            for _ in range(3):
                base=r.choice([2,3,4,5]); power=r.randint(2,7); coeff=r.randint(1,8); value=coeff*base**power
                out.append(_task(f"Solve {coeff}·{base}^x={value}.",f"x={power}",f"divide by {coeff}; get {base}^x={base**power}","match powers with same base"))
        elif lesson==3:
            for _ in range(3):
                base=r.choice([2,3,4,5]); power=r.randint(1,6); val=base**power
                out.append(_task(f"Solve log_{base}(x)={power}.",f"x={val}",f"rewrite as x={base}^{power}","check x is positive"))
        elif lesson==4:
            for _ in range(3):
                p=r.choice([2,3,4,5]); n=r.randint(2,6); value=p**n
                out.append(_task(f"A quantity starts at 1 and multiplies by {p} each period. When does it reach {value}?",f"{n} periods",f"{p}^{n}={value}","solve by matching exponential growth"))
        else:
            for _ in range(3):
                kind=r.choice(["linear","quadratic","exponential"])
                if kind=="linear":
                    a,b=r.randint(1,5),r.randint(1,8); vals=[b+a*i for i in range(4)]; model=f"y={a}x+{b}"
                elif kind=="quadratic":
                    a,b=r.randint(1,3),r.randint(0,5); vals=[a*i*i+b for i in range(4)]; model=f"y={a}x²+{b}"
                else:
                    a,base=r.randint(1,3),r.choice([2,3]); vals=[a*base**i for i in range(4)]; model=f"y={a}·{base}^x"
                out.append(_task(f"Data at x=0,1,2,3 are {vals}. Choose linear, quadratic, or exponential.",f"{kind}; {model}","compare first or second differences/ratios","select matching model family",_plane(_points([[i,vals[i]] for i in range(4)]),bounds=(0,4,0,max(vals)+2))))
    return out


def generate(topic: str, room: str, seed: int):
    """Return three deterministic Algebra II tasks for topic/lesson."""
    key=(topic,str(room))
    if key not in _ROWS: raise ValueError(f"unknown Algebra II lesson {topic}/{room}")
    if not isinstance(seed,int) or isinstance(seed,bool): raise TypeError("seed must be integer")
    salt=sum(map(ord,topic+str(room)))
    for attempt in range(100):
        r=random.Random((seed ^ 0xA11E)*7919+salt+attempt*104729)
        tasks=_build(topic,int(room),r)
        if len(tasks)==3 and len({(p,repr(g)) for p,a,g in tasks})==3: return tasks
    raise RuntimeError(f"unable to create distinct tasks for {topic}/{room}")


def check(seeds=500):
    """Check all 24 lessons for variation, valid graph specs, and core algebra."""
    assert len(_ROWS)==24
    for (topic,room) in _ROWS:
        variants=set()
        for seed in range(seeds):
            tasks=generate(topic,room,seed)
            assert tasks==generate(topic,room,seed) and len(tasks)==3
            assert len({(p,repr(g)) for p,a,g in tasks})==3
            variants.add(repr(tuple((p,g) for p,a,g in tasks)))
            for prompt,answer,graphs in tasks:
                assert len(prompt)<120 and answer.count(" | ")==2
                assert isinstance(graphs,list) and len(graphs)<=2
                for i,g in enumerate(graphs): write_plane(Element("root"),i,g)
        assert len(variants)>=12,(topic,room,len(variants))
    # Independently verify rational-equation keys and log/exponential inverses.
    for seed in range(seeds):
        for prompt,answer,_ in generate("m4t1","5",seed):
            import re
            m=re.fullmatch(r"Solve \(x\+(\d+)\)/\(x−(\d+)\)=(\d+)\.",prompt)
            assert m
            a,b,c=map(int,m.groups()); x=Fraction(c*b+a,c-1)
            assert f"x={_f(x)}" in answer and x!=b
        for topic,room in (("m5t1","5"),("m5t2","3")):
            for prompt,answer,_ in generate(topic,room,seed):
                import re
                if topic=="m5t1":
                    match=re.fullmatch(r"Evaluate log_(\d+)\((\d+)\)\.",prompt)
                    assert match
                    base,value=map(int,match.groups()); power=int(answer.split(" | ")[0])
                    assert base**power==value
                else:
                    match=re.fullmatch(r"Solve log_(\d+)\(x\)=(\d+)\.",prompt)
                    assert match
                    base,power=map(int,match.groups())
                    assert answer.startswith(f"x={base**power} |")
    return True


__all__=["generate","check"]
