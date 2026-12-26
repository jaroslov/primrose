"""Seeded Geometry coordinate, transformation, similarity and trig lessons."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from random import Random
from fractions import Fraction

from compiler.cartesian import write_plane


ROOMS={"m1t1":3,"m1t2":5,"m1t3":5,"m3t1":6,"m3t2":4}


def _plane(*plots,label=None,bounds=None):
    g={"bounds":[-10,10,-10,10] if bounds is None else bounds,"plots":list(plots)}
    if label:g["label"]=label
    return g


def _task(prompt,key,c1,c2,graphs=()):
    return (prompt,f"{key} | {c1} | {c2}",list(graphs))


def _poly(points):return {"kind":"polygon","points":points}
def _pts(points):return {"kind":"points","points":points}
def _line(m,b=0):return {"kind":"line","m":m,"b":b}
def _seg(x1,y1,x2,y2):return {"kind":"segment","x1":x1,"y1":y1,"x2":x2,"y2":y2}


def _m1t1(r,room):
    n=r.choice([2,3,4,5,6,7,8,9,10,11,12,13])
    if room=="1":
        return [
            _task(f"How many lines pass through two distinct points?", "Exactly one.","Uses two-point postulate.","Distinguishes a line from a segment."),
            _task("How many endpoints do a line, ray and segment have, respectively?","0, 1, 2.","Identifies the line and ray.","Identifies segment endpoints."),
            _task(f"M is between A and B. AM = {n}, AB = {3*n+1}. Find MB.",f"{2*n+1}.","Uses segment addition.","Subtracts lengths."),
        ]
    if room=="2":
        a=r.choice([25,30,35,40,45,50,55,60,65,70,75,80])
        return [
            _task(f"If A=B and B=C, what conclusion follows?","A=C; transitive property.","Links equal quantities.","Names valid deduction."),
            _task(f"One angle at an intersection measures {a}°. What is the vertically opposite angle?",f"{a}°.","Uses vertical angle theorem.","Keeps equal measure."),
            _task(f"Is the converse of ‘if a figure is a square, it is a rectangle’ true?","No; a non-square rectangle is a counterexample.","Reverses hypothesis/conclusion.","Checks a rectangle that is not square."),
        ]
    return [
        _task(f"A pattern holds for the first {n} examples. Does that prove it for all integers?","No; examples suggest a conjecture, not proof.","Distinguishes induction pattern.","Requires deductive proof."),
        _task(f"Give a counterexample to ‘every integer square is even.’","1²=1 is odd.","Provides a valid case.","Disproves universal claim."),
        _task(f"A conjecture says all triangles with sides {n},{n},1 are equilateral. Is it true?","No unless n=1; equal sides alone do not make all three equal.","Tests all side lengths.","Uses a counterexample when n≠1."),
    ]


def _coordinate(r,room):
    x=r.choice([-8,-7,-6,-5,-4,-3,-2,-1,1,2,3,4]); y=r.choice([-8,-7,-6,-5,-4,-3,-2,-1,1,2,3,4])
    if room=="1":
        return [
            _task(f"Point P=({x},{y}) is in which quadrant?",f"Quadrant {'II' if x<0<y else 'III' if x<0 else 'IV' if y<0 else 'I'}.","Uses signs of x,y.","Applies quadrant order.",[_plane(_pts([[x,y]]),label="point P")]),
            _task(f"What are the coordinates of a point {abs(x)} left and {abs(y)} up from origin?",f"({-abs(x)},{abs(y)}).","Uses signed coordinates.","Labels x before y."),
            _task(f"For Q=({x},{y}), give its horizontal and vertical distances from axes.",f"{abs(x)} and {abs(y)} units.","Uses absolute values.","Matches each axis."),
        ]
    if room=="2":
        m=r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
        return [
            _task(f"Find slope through (0,0) and ({x},{y}).",f"{Fraction(y,x)}.","Uses Δy/Δx.","Keeps signs.",[_plane(_pts([[0,0],[x,y]]),label="points")]),
            _task(f"A line has slope {m}. Give slope of a perpendicular line.",f"{Fraction(-1,m)}.","Uses negative reciprocal.","Product is −1."),
            _task(f"Are y={m}x+2 and y={m}x−3 parallel?","Yes; equal slopes, different intercepts.","Compares slopes.","Distinguishes lines."),
        ]
    if room=="3":
        w=r.choice([2,3,4,5,6,7,8,9]); h=r.choice([2,3,4,5,6,7,8,9])
        rect=[[0,0],[w,0],[w,h],[0,h]]
        return [
            _task(f"Classify vertices (0,0),({w},0),({w},{h}),(0,{h}).", "Square; opposite sides equal and adjacent sides perpendicular." if w==h else "Rectangle; opposite sides equal and adjacent sides perpendicular.","Checks slopes/lengths.","Uses quadrilateral properties.",[_plane(_poly(rect),label="vertices")]),
            _task(f"For this rectangle, give side lengths.",f"{w},{h},{w},{h}.","Uses coordinate differences.","Pairs opposite sides."),
            _task(f"A rectangle has width {w} and height {h}. Are all sides congruent?", "Only if width equals height; then it is a square.","Compares dimensions.","Distinguishes square."),
        ]
    if room=="4":
        a,b=r.choice([(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9),(9,5),(2,7),(3,8),(4,9),(6,3)])
        tri=[[0,0],[a,0],[0,b]]
        return [
            _task(f"Classify triangle (0,0),({a},0),(0,{b}) by angle.","Right triangle.","Finds perpendicular horizontal/vertical legs.","Recognizes 90° angle.",[_plane(_poly(tri),label="triangle")]),
            _task(f"For legs {a},{b}, find hypotenuse exactly.",f"√({a*a+b*b}).","Uses Pythagorean theorem.","Takes positive root."),
            _task(f"A triangle has side lengths {a},{b}, and √({a*a+b*b}). Classify by side lengths.","Scalene unless the two legs are equal.","Compares all three lengths.","Uses side classification."),
        ]
    w,h=r.choice([(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9),(9,10),(3,7),(4,8),(5,9),(6,10)])
    return [
        _task(f"A rectangle has vertices (0,0),({w},0),({w},{h}),(0,{h}). Find perimeter.",f"2({w}+{h})={2*(w+h)}.","Adds side lengths.","Uses linear units.",[_plane(_poly([[0,0],[w,0],[w,h],[0,h]]),label="rectangle")]),
        _task(f"For the same {w} by {h} rectangle, find area.",f"{w*h} square units.","Uses length×width.","Uses square units."),
        _task(f"A square has side {w}. Find area and perimeter.",f"Area {w*w}; perimeter {4*w}.","Uses square formula.","Labels both measures."),
    ]


def _transform(r,room):
    x,y=r.choice([-4,-3,-2,-1,1,2,3,4]),r.choice([-4,-3,-2,-1,1,2,3,4])
    dx,dy=r.choice([-4,-3,-2,-1,1,2,3,4]),r.choice([-4,-3,-2,-1,1,2,3,4])
    tri=[[x,y],[x+1,y],[x,y+1]]
    if room=="1":
        return [
            _task(f"Translate P=({x},{y}) by vector ({dx},{dy}).",f"P′=({x+dx},{y+dy}).","Adds Δx.","Adds Δy.",[_plane(_pts([[x,y]]),label="P"),_plane(label="image grid")]),
            _task(f"Translate triangle {tri} by ({dx},{dy}); list image vertices.",str([[u+dx,v+dy] for u,v in tri]),"Uses same vector.","Moves every vertex equally.",[_plane(_poly(tri),label="preimage"),_plane(label="image grid")]),
            _task(f"Translate point ({x},{y}) left {abs(dx)} and up {abs(dy)}. Give image.",f"({x-abs(dx)},{y+abs(dy)}).","Interprets directions.","Adds signed shifts."),
        ]
    if room=="2":
        dx2,dy2=r.choice([-3,-2,-1,1,2,3]),r.choice([-3,-2,-1,1,2,3])
        return [
            _task(f"Apply translation ({dx},{dy}) then ({dx2},{dy2}) to P=({x},{y}).",f"({x+dx+dx2},{y+dy+dy2}).","Adds both vectors.","Keeps order-independent sum."),
            _task(f"What single vector equals translations ({dx},{dy}) then ({dx2},{dy2})?",f"({dx+dx2},{dy+dy2}).","Adds horizontal components.","Adds vertical components."),
            _task(f"A point moves from ({x},{y}) to ({x+dx},{y+dy}), then shifts by ({dx2},{dy2}). Final point?",f"({x+dx+dx2},{y+dy+dy2}).","Tracks first image.","Applies second shift."),
        ]
    if room=="3":
        axis=r.choice(["x-axis","y-axis"])
        trans=[([u,-v] if axis=="x-axis" else [-u,v]) for u,v in tri]
        return [
            _task(f"Reflect P=({x},{y}) across the {axis}.",f"({x if axis=='x-axis' else -x},{-y if axis=='x-axis' else y}).","Negates perpendicular coordinate.","Keeps parallel coordinate." ,[_plane(_pts([[x,y]]),label="P"),_plane(label="image grid")]),
            _task(f"Reflect triangle {tri} across {axis}; list image vertices.",str(trans),"Applies rule to all vertices.","Uses one axis consistently.",[_plane(_poly(tri),label="preimage"),_plane(label="image grid")]),
            _task(f"A reflection across y-axis maps ({x},{y}) to what point?",f"({-x},{y}).","Changes x sign.","Preserves y."),
        ]
    if room=="4":
        deg=r.choice([90,180,270])
        f={90:lambda u,v:(-v,u),180:lambda u,v:(-u,-v),270:lambda u,v:(v,-u)}[deg]
        image=f(x,y)
        tri2=[[x,y],[x+1,y],[x,y+1]]
        return [
            _task(f"Rotate P=({x},{y}) {deg}° counterclockwise about origin.",f"{image}.","Uses correct rotation rule.","Keeps center at origin.",[_plane(_pts([[x,y]]),label="P"),_plane(label="image grid")]),
            _task(f"Rotate {tri2} {deg}° counterclockwise about origin; list image vertices.",str([f(u,v) for u,v in tri2]),"Rotates every vertex.","Uses same angle and center.",[_plane(_poly(tri2),label="preimage"),_plane(label="image grid")]),
            _task(f"A 180° rotation sends ({x},{y}) to what point?",f"({-x},{-y}).","Negates both coordinates.","Keeps distance from center."),
        ]
    a,b=r.choice([-6,-5,-4,-3,-2,-1,1,2,3,4,5,6]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
    return [
        _task(f"If f(x)=x+{a} and g(x)=2x, find (g∘f)(x).",f"2x+{2*a}.","Applies f first.","Substitutes into g."),
        _task(f"For f(x)=x+{a}, g(x)=x², find (f∘g)(x).",f"x²+{a}.","Applies g first.","Adds shift afterward."),
        _task(f"Is (f∘g)(x) always equal to (g∘f)(x) for f(x)=x+{a}, g(x)=2x?","No; compositions give 2x+2a and 2x+a.","Computes both orders.","Notes order matters."),
    ]


def _similar(r,room):
    k=r.choice([2,3,4,5,6,7,8,9,10,11,12,13])
    a,b=r.choice([(2,3),(3,4),(4,5),(5,6),(6,7),(2,5),(3,7),(4,6),(5,7),(2,7),(3,6),(4,7)])
    if room=="1":
        tri=[[0,0],[a,0],[0,b]]
        lim=k*max(a,b)+1
        return [
            _task(f"Dilate triangle {tri} from origin by factor {k}. Give image vertices.",str([[k*u,k*v] for u,v in tri]),"Scales coordinates from center.","Keeps rays from origin.",[_plane(_poly(tri),label="preimage"),_plane(label="image grid",bounds=[0,lim,0,lim])]),
            _task(f"A side of length {a} dilates to {a*k}. Find scale factor.",f"{k}.","Divides image by preimage.","Uses corresponding sides."),
            _task(f"A dilation has factor {k}. What happens to angle measures?","They stay equal.","Uses similarity property.","Does not scale angles."),
        ]
    if room=="2":
        c=r.choice([30,35,40,45,50,55,60,65,70,75,80,85,90])
        d=r.choice([q for q in [30,35,40,45,50,55,60,65,70,75,80,85,90] if c+q<180])
        return [
            _task(f"Triangles have angles {c}°, {d}° and {c}°, {d}°. Are they similar?", "Yes by AA.","Matches two angle pairs.","Uses AA criterion."),
            _task(f"Sides are 3,4,5 and 6,8,10. Which criterion proves similarity?","SSS; all corresponding sides have ratio 2.","Checks all side ratios.","Names SSS."),
            _task(f"Corresponding sides are ({a},{b}) and ({a*k},{b*k}); included angles match. Similar?","Yes by SAS.","Checks two side ratios.","Uses included angle."),
        ]
    if room=="3":
        return [
            _task(f"A line parallel to one side cuts triangle sides in lengths {a},{b} and {a*k},{b*k}. State ratio relation.",f"{a}/{a*k}={b}/{b*k}=1/{k}.","Pairs corresponding segments.","Uses parallel-line proportionality."),
            _task(f"In a triangle, a parallel segment divides one side into {a} and {b}. The corresponding side is {a*k} and x. Find x.",f"x={b*k}.","Sets segment ratios equal.","Solves proportion."),
            _task(f"If two sides are divided proportionally by a segment, what is its relation to the third side?","It is parallel to the third side (converse proportionality theorem).","Recognizes converse.","States parallel conclusion."),
        ]
    if room=="4":
        return [
            _task(f"Triangles have two equal corresponding angles, {a*5}° and {b*5}°. What criterion proves similarity?","AA.","Matches two angles.","Names AA."),
            _task(f"Corresponding sides are {a},{b} and {a*k},{b*k}. Find common ratio.",f"{k}.","Divides corresponding sides.","Confirms equal ratios."),
            _task(f"If two similar triangles have scale {k}, how do their perimeters compare?",f"Image perimeter is {k} times preimage perimeter.","Uses linear scale.","Applies to perimeter."),
        ]
    if room=="5":
        return [
            _task(f"A {a} m pole casts a {b} m shadow. A tree casts {b*k} m. Find tree height.",f"{a*k} m.","Uses similar triangles.","Matches height/shadow ratio."),
            _task(f"A 1.5 m person casts a {b} m shadow. A building shadow is {b*k} m. Find building height.",f"{1.5*k:g} m.","Uses same sun angle.","Scales corresponding sides."),
            _task(f"Eyes 1.5 m high see a wall top in a ground mirror {a} m away. Mirror to wall: {b*k} m. Find height.",f"{Fraction(3*b*k,2*a)} m.","Sets similar-triangle ratio.","Solves for height."),
        ]
    x1,y1=r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
    x2,y2=r.choice([-5,-4,-3,-2,-1,1,2,3,4,5]),r.choice([-5,-4,-3,-2,-1,1,2,3,4,5])
    if (x1,y1)==(x2,y2): x2=-x1
    return [
        _task(f"Point P divides A=({x1},{y1}) to B=({x2},{y2}) in ratio 1:{k}. Find P.",f"(({k*x1+x2})/{k+1},({k*y1+y2})/{k+1}).","Weights endpoints oppositely.","Uses internal section formula."),
        _task(f"A segment of length {a+b} is divided in ratio {a}:{b}. Find the two parts.",f"{a} and {b} units.","Uses ratio parts.","Checks sum."),
        _task(f"Divide the segment from 0 to {a*(k+1)} internally in ratio 1:{k}. Find point coordinate.",f"{a}.","Uses section ratio.","Checks relative distances."),
    ]


def _trig(r,room):
    a,b=r.choice([(3,4),(5,12),(8,15),(7,24),(9,12),(12,16),(20,21),(12,35),(15,20),(10,24),(6,8),(9,40)])
    hyp=(a*a+b*b)**0.5
    if room=="1":
        return [
            _task(f"A right triangle has opposite={a}, adjacent={b}, hypotenuse={hyp:g}. Find sin θ.",f"{a}/{hyp:g}.","Uses opposite/hypotenuse.","Labels ratio correctly."),
            _task(f"For opposite {a}, adjacent {b}, write tan θ.",f"{a}/{b}.","Uses opposite/adjacent.","Keeps reference angle."),
            _task(f"For adjacent {b} and hypotenuse {hyp:g}, write cos θ.",f"{b}/{hyp:g}.","Uses adjacent/hypotenuse.","Names cosine."),
        ]
    if room=="2":
        opp,adj = a,b
        return [
            _task(f"If opposite={opp} and adjacent={adj}, give tan θ and θ to nearest degree.",f"tanθ={opp}/{adj}; θ≈{__import__('math').degrees(__import__('math').atan(opp/adj)):.0f}°.","Uses opposite/adjacent.","Uses inverse tangent."),
            _task(f"A right triangle has tan θ={a}/{b}. What ratio is this?","Opposite/adjacent.","Identifies tangent.","Names sides relative to θ."),
            _task(f"If tan θ=1, find acute θ.","45°.","Uses inverse tangent.","Chooses acute angle."),
        ]
    if room=="3":
        return [
            _task(f"For opposite {a}, adjacent {b}, hypotenuse {hyp:g}, find sin θ and cos θ.",f"sinθ={a}/{hyp:g}; cosθ={b}/{hyp:g}.","Uses opposite/hypotenuse.","Uses adjacent/hypotenuse."),
            _task(f"A right triangle has hypotenuse {hyp:g} and sin θ={a}/{hyp:g}. Find the opposite side.",f"{a}.","Uses opposite/hypotenuse.","Solves for opposite side."),
            _task(f"In a right triangle, sin θ is {a}/{hyp:g}. Give cos of complementary angle.",f"{a}/{hyp:g}.","Uses cofunction relationship.","Keeps ratio equal."),
        ]
    angle=r.choice([15,20,25,30,35,40,45,50,55,60,65,70])
    return [
        _task(f"If acute angles A and B are complementary and A={angle}°, find B.",f"{90-angle}°.","Uses A+B=90°.","Subtracts from 90."),
        _task(f"For complementary θ and {90-angle}°, what is sin θ equal to?",f"cos({90-angle}°).","Uses cofunction identity.","Matches complementary angle."),
        _task(f"If cos θ=sin({angle}°) for acute θ, find θ.",f"{90-angle}°.","Uses cofunction identity.","Chooses acute complement."),
    ]


def generate(topic:str,room:str,seed:int)->list[tuple]:
    if not isinstance(seed,int) or isinstance(seed,bool):raise TypeError("seed must be integer")
    if topic not in ROOMS or room not in {str(i) for i in range(1,ROOMS.get(topic,0)+1)}:raise ValueError("unknown Geometry room")
    r=Random(seed)
    if topic=="m1t1":return _m1t1(r,room)
    if topic=="m1t2":return _coordinate(r,room)
    if topic=="m1t3":return _transform(r,room)
    if topic=="m3t1":return _similar(r,room)
    return _trig(r,room)


def check(seeds:int=1000)->bool:
    assert sum(ROOMS.values())==23
    for topic,count in ROOMS.items():
        for room_i in range(1,count+1):
            room=str(room_i); signatures=set()
            for seed in range(seeds):
                tasks=generate(topic,room,seed)
                assert tasks==generate(topic,room,seed) and len(tasks)==3
                signatures.add(tuple((p,repr(g)) for p,_a,g in tasks))
                for prompt,answer,graphs in tasks:
                    assert len(prompt)<140,(topic,room,seed,prompt)
                    assert answer.count(" | ")==2 and len(answer)<220
                    assert len(graphs)<=2
                    for i,g in enumerate(graphs):write_plane(ET.Element("root"),i,g)
            assert len(signatures)>=12,(topic,room,len(signatures))
    return True


__all__=["generate","check","ROOMS"]
