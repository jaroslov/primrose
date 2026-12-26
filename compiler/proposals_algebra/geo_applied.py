"""Seeded Geometry proposals for modules 4–5 applied lessons."""

from __future__ import annotations

import math
import random
from fractions import Fraction
from xml.etree.ElementTree import Element

import tranches
from compiler.cartesian import write_plane


_PLAN=tranches.plan(tranches.ASSETS)
_ROWS={}
for _topic in ("m4t1","m4t2","m5t1","m5t2"):
    for _row in _PLAN["Geometry-"+_topic]:
        _ROWS[(_topic,str(_row["lesson"]))]=_row


def _f(x):
    x=Fraction(x)
    return str(x.numerator) if x.denominator==1 else f"{x.numerator}/{x.denominator}"


def _plane(*plots,bounds=(-10,10,-10,10),label=None):
    g={"bounds":list(bounds),"plots":list(plots)}
    if label: g["label"]=label
    return g


def _circle(h=0,k=0,r=3): return {"kind":"ellipse","cx":h,"cy":k,"rx":r,"ry":r}
def _points(data): return {"kind":"points","points":[[int(x),int(y)] for x,y in data]}


def _task(prompt,key,c1,c2,graphs=()):
    answer=f"{key} | {c1} | {c2}"
    if len(prompt)>=120: raise ValueError(f"long prompt: {prompt}")
    if len(answer)>=200: raise ValueError(f"long key: {answer}")
    return prompt,answer,list(graphs)


def _build(topic,lesson,r):
    out=[]
    if topic=="m4t1":
        if lesson==1:
            # Chord, tangent-secant, and secant-secant products.
            a,b=r.randint(2,12),r.randint(2,12); c=r.randint(2,12); x=Fraction(a*b,c)
            out.append(_task(f"Intersecting chords have segments {a},{b} and {c},x. Find x.",_f(x),"multiply segments on each chord","set the products equal"))
            ext,inside=r.randint(2,10),r.randint(2,10); tangent2=ext*(ext+inside); t=math.isqrt(tangent2)
            while t*t!=tangent2:
                ext=r.randint(2,10); inside=r.randint(2,10); tangent2=ext*(ext+inside); t=math.isqrt(tangent2)
            out.append(_task(f"From P draw a tangent and a secant with outside {ext} and inside {inside}. Find tangent length.",str(t),"use t²=external×whole secant","whole secant is outside plus inside"))
            e1,i1=r.randint(2,8),r.randint(2,8)
            product=e1*(e1+i1); e2=r.randint(1,max(1,min(5,math.isqrt(product)-1)))
            total2=Fraction(product,e2); inside2=total2-e2
            out.append(_task(f"From P two secants have (external, internal) lengths ({e1},{i1}) and ({e2},x). Find x.",_f(inside2),"external×whole products match","subtract external segment from whole"))
        elif lesson==2:
            for _ in range(3):
                radius=r.randint(2,12); angle=r.choice([30,45,60,72,90,120,135,150,180]); arc=Fraction(angle,360)*2*radius
                out.append(_task(f"A circle has radius {radius} cm and central angle {angle}°. Find arc length in terms of π.",f"{_f(arc)}π cm","use angle/360 of circumference","retain exact π"))
        elif lesson==3:
            radius=r.randint(2,12); angle=r.choice([60,90,120,150,180]); sector=Fraction(angle,360)*radius*radius
            out.append(_task(f"Find sector area for radius {radius} and central angle {angle}°.",f"{_f(sector)}π square units","use angle/360 of circle area","square the radius"))
            radius2=r.randint(3,10); out.append(_task(f"At 3:00, clock hands form 90°. Find sector area for radius {radius2}.",f"{_f(Fraction(radius2*radius2,4))}π square units","90° is one-fourth turn","use πr² fraction"))
            radius3=r.randint(2,9); angle3=60; sector3=Fraction(angle3,360)*radius3*radius3
            out.append(_task(f"For radius {radius3} and angle 60°, give segment area in terms of π and √3.",f"({_f(sector3)}π − ({radius3*radius3}√3)/4)","segment = sector − triangle","equilateral triangle area is r²√3/4"))
        elif lesson==4:
            for _ in range(3):
                h,k,rad=r.randint(-8,8),r.randint(-8,8),r.randint(2,9)
                out.append(_task(f"Write the standard equation of a circle centered ({h},{k}) with radius {rad}.",f"(x−({h}))²+(y−({k}))²={rad*rad}","use center-radius form","square radius",[_plane(_circle(h,k,rad),bounds=(-20,20,-20,20))]))
        else:
            for _ in range(3):
                rad,x,y=r.choice([(5,3,4),(10,6,8),(13,5,12)])
                h,k=r.randint(-3,3),r.randint(-3,3); eq=f"(x−({h}))²+(y−({k}))²={rad*rad}"
                out.append(_task(f"Does ({h+x},{k+y}) lie on the circle {eq}? Give three symmetric points.",f"Yes. ({h-x},{k+y}), ({h+x},{k-y}), ({h-x},{k-y})","substitute into circle equation","reflect across center axes",[_plane(_circle(h,k,rad),_points([(h+x,k+y)]),bounds=(-20,20,-20,20))]))
    elif topic=="m4t2":
        if lesson==1:
            a,b=r.randint(2,12),r.randint(3,15)
            out.append(_task(f"Rotate a {a}×{b} rectangle around a vertical axis along its {a}-cm side. Name solid, r, h.",f"cylinder; r={b} cm, h={a} cm","side on axis is height","other side is radius"))
            a,b=r.randint(2,12),r.randint(3,15)
            out.append(_task(f"Rotate a {a}×{b} rectangle around an axis along the {b}-cm side. Name dimensions.",f"cylinder; r={a} cm, h={b} cm","axis side becomes height","perpendicular side becomes radius"))
            out.append(_task("Translate a rectangle perpendicular to its plane and connect corresponding vertices. Name the solid.","rectangular prism","parallel congruent faces form bases","translation preserves shape"))
        elif lesson==2:
            rad,height=r.randint(2,10),r.randint(3,15)
            out.append(_task(f"A plane through the center of a sphere of radius {rad} makes what cross-section?",f"circle of radius {rad}","plane passes through center","section matches great circle"))
            out.append(_task(f"A cylinder has radius {rad}, height {height}. Give the shape and dimensions of an axial section.",f"rectangle {2*rad} by {height}","parallel cut spans diameter","height matches cylinder"))
            out.append(_task(f"A cone has radius {rad}, height {height}. A plane through vertex and axis makes what section?",f"triangle; base {2*rad}, height {height}","plane includes cone axis","base is a diameter"))
        elif lesson==3:
            for _ in range(3):
                typ=r.choice(["pyramid","cone","sphere"]); rad=r.randint(2,10); h=r.randint(3,15)
                if typ=="pyramid": val=Fraction(rad*rad*h,3); prompt=f"Square pyramid side {rad}, height {h}. Find volume."
                elif typ=="cone": val=Fraction(rad*rad*h,3); prompt=f"Cone radius {rad}, height {h}. Find volume."
                else: val=Fraction(4*rad**3,3); prompt=f"Sphere radius {rad}. Find volume."
                value=f"{_f(val)} cubic units" if typ=="pyramid" else f"{_f(val)}π cubic units"
                out.append(_task(prompt,value,"use correct solid volume formula","include cubic units"))
        else:
            for _ in range(3):
                typ=r.choice(["square pyramid","cone","sphere"]); rad=r.randint(2,10); slant=r.randint(rad+1,16)
                if typ=="square pyramid": lat=2*rad*slant; total=lat+rad*rad; prompt=f"Square pyramid side {rad}, slant height {slant}. Find lateral and total area."
                elif typ=="cone": lat=rad*slant; total=lat+rad*rad; prompt=f"Cone radius {rad}, slant height {slant}. Find lateral and total area."
                else: lat=4*rad*rad; total=lat; prompt=f"Sphere radius {rad}. Find total surface area."
                if typ=="sphere":
                    out.append(_task(prompt,f"total {total}π square units","use 4πr²","sphere has no separate base area"))
                elif typ=="square pyramid":
                    out.append(_task(prompt,f"lateral {lat}; total {total} square units","use half perimeter times slant height","add square base area"))
                else:
                    out.append(_task(prompt,f"lateral {lat}π; total {total}π square units","use lateral plus base(s)","add the circular base area"))
    elif topic=="m5t1":
        if lesson==1:
            for _ in range(3):
                a,b=r.randint(2,8),r.randint(2,9)
                out.append(_task(f"A meal has {a} mains and {b} drinks. How many outcomes?",str(a*b),"one choice from each set","multiply stage counts"))
        elif lesson==2:
            for _ in range(3):
                p,q=r.randint(2,9),r.randint(2,9); num=r.randint(1,p); den=r.randint(1,q)
                prob=Fraction(num,p)*Fraction(den,q)
                out.append(_task(f"Independent events have P(A)={num}/{p}, P(B)={den}/{q}. Find P(A and B).",_f(prob),"multiply independent probabilities","reduce the fraction"))
        elif lesson==3:
            for _ in range(3):
                sides=r.choice([6,8,10,12]); a=r.randint(1,sides-1); b=r.randint(1,sides-1)
                both=Fraction(a*b,sides*sides); prob=Fraction(a,sides)+Fraction(b,sides)-both
                out.append(_task(f"Two independent picks have P(A)={a}/{sides}, P(B)={b}/{sides}. Find P(A or B).",_f(prob),"add individual probabilities","subtract overlap once"))
        else:
            for _ in range(3):
                a,b=r.randint(1,8),r.randint(1,8); total=a+b
                prob=Fraction(a,total)*Fraction(b,total-1)
                out.append(_task(f"A bag has {a} red,{b} blue tiles. Find P(red then blue), no replacement.",_f(prob),"second denominator decreases","multiply dependent probabilities"))
    else:
        if lesson==1:
            for _ in range(3):
                a,b,c,d=r.randint(2,8),r.randint(2,8),r.randint(2,8),r.randint(2,8)
                total=a+b+c+d; row=a+b; col=a+c
                out.append(_task(f"Table counts: A&B {a}, A&notB {b}, notA&B {c}, neither {d}. Find P(A and B).",_f(Fraction(a,total)),"joint count over grand total","identify requested table cell"))
        elif lesson==2:
            for _ in range(3):
                yes1,no1,yes2,no2=r.randint(2,9),r.randint(2,9),r.randint(2,9),r.randint(2,9)
                out.append(_task(f"Given A, {yes1} outcomes are B and {no1} are not B. Find P(B|A).",_f(Fraction(yes1,yes1+no1)),"restrict denominator to A row","conditional count over row total"))
        elif lesson==3:
            for _ in range(3):
                n=r.randint(6,14); k=r.randint(2,min(5,n)); perm=math.factorial(n)//math.factorial(n-k); comb=math.comb(n,k)
                if len(out)==1:
                    out.append(_task(f"How many committees of {k} can be formed from {n} students?",str(comb),"order does not matter","use the combination formula"))
                    continue
                out.append(_task(f"Choose {k} officers in order from {n} students. Find number of outcomes.",str(perm),"order matters: permutation","n!/(n−k)!"))
        elif lesson==4:
            for _ in range(3):
                n=r.randint(3,8); k=r.randint(1,n-1); p=r.choice([Fraction(1,2),Fraction(1,3),Fraction(2,3)])
                prob=Fraction(math.comb(n,k))*p**k*(1-p)**(n-k)
                out.append(_task(f"For n={n} independent trials with success chance {_f(p)}, find P(exactly {k} successes).",_f(prob),"choose success positions","multiply p^k(1−p)^(n−k)"))
        else:
            for _ in range(3):
                vals=[r.randint(-5,10) for _ in range(3)]; probs=[Fraction(1,4),Fraction(1,2),Fraction(1,4)]
                ev=sum(Fraction(v)*p for v,p in zip(vals,probs))
                out.append(_task(f"Payoffs {vals} have probabilities 1/4,1/2,1/4. Find expected value.",_f(ev),"multiply each value by probability","add weighted values"))
    return out


def generate(topic: str, room: str, seed: int):
    key=(topic,str(room))
    if key not in _ROWS: raise ValueError(f"unknown Geometry lesson {topic}/{room}")
    if not isinstance(seed,int) or isinstance(seed,bool): raise TypeError("seed must be an integer")
    salt=sum(map(ord,topic+str(room)))
    for attempt in range(100):
        r=random.Random((seed ^ 0x6E0)*7919+salt+attempt*104729)
        tasks=_build(topic,int(room),r)
        if len(tasks)==3 and len({(p,repr(g)) for p,a,g in tasks})==3: return tasks
    raise RuntimeError(f"unable to make distinct tasks for {topic}/{room}")


def check(seeds=500):
    assert len(_ROWS)==18
    for (topic,room) in _ROWS:
        seen=set()
        for seed in range(seeds):
            tasks=generate(topic,room,seed)
            assert len(tasks)==3 and tasks==generate(topic,room,seed)
            assert len({(p,repr(g)) for p,a,g in tasks})==3
            seen.add(repr(tuple((p,g) for p,a,g in tasks)))
            for prompt,answer,graphs in tasks:
                assert len(prompt)<120 and answer.count(" | ")==2
                assert isinstance(graphs,list) and len(graphs)<=2
                for idx,graph in enumerate(graphs): write_plane(Element("root"),idx,graph)
        assert len(seen)>=12,(topic,room,len(seen))
    return True


__all__=["generate","check"]
