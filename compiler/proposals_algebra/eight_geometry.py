"""Deterministic Grade 8 geometry proposals; graph plots are prompt data only."""

from __future__ import annotations

from random import Random
import re


SOURCES = {
    "motions": {
        "congruent": ("Congruent figures", "Check that corresponding lengths and angles match after a rigid motion.", 48, 56),
        "mirror": ("Reflections", "Negate the coordinate perpendicular to the mirror axis.", 96, 108),
        "rigid": ("Rigid motions", "Label matching vertices and show each point moving the same distance in the same direction.", 58, 78),
        "slide": ("Translations", "Add the same horizontal and vertical changes to every point.", 82, 94),
        "turn": ("Rotations", "Track each vertex around the center through the same directed angle.", 112, 128),
        "verify": ("Verify congruence", "Check a proposed rigid motion against all three image coordinates.", 130, 144),
    },
    "dilations": {
        "coordinates": ("Dilate on a grid", "Scale displacements from the center and check each plotted image.", 176, 186),
        "scale": ("Dilations", "Multiply each distance from the center by the scale factor along its ray.", 158, 172),
        "similar": ("Map similar figures", "Use corresponding sides to find and verify the scale factor.", 190, 200),
    },
    "anglefacts": {
        "similarity": ("Angle-angle similarity", "Compare two pairs of corresponding angles before declaring similarity.", 246, 254),
        "transversal": ("Parallel lines and transversals", "Classify angle pairs by position relative to the transversal and the two lines.", 224, 242),
        "triangles": ("Angle theorems", "Use the triangle angle sum and identify which angles form a straight line.", 210, 220),
    },
    "righttriangles": {
        "converse": ("Test for a right triangle", "Compare the square of the longest side with the sum of the other two squares.", 418, 428),
        "diagonals": ("Lengths and diagonals", "Identify perpendicular legs for each diagonal and check units.", 444, 456),
        "distance": ("Distance on a grid", "Use horizontal and vertical differences as the legs of a right triangle.", 432, 442),
        "missing": ("Find a missing side", "Identify the hypotenuse before using the sum of the squared leg lengths.", 394, 414),
    },
    "solids": {
        "composite": ("Composite solids", "Break the solid into familiar parts and account for removed volume or shared faces.", 590, 604),
        "cones": ("Cones", "Use perpendicular height and one third of the corresponding cylinder volume.", 560, 574),
        "cylinders": ("Cylinders", "Distinguish volume, curved area and area including both bases. Check radius and units.", 544, 556),
        "spheres": ("Spheres", "Find the radius from diameter or circumference before cubing it.", 578, 586),
    },
}


def _plane(*plots: dict, label: str | None = None) -> dict:
    result = {"bounds": [-10, 10, -10, 10], "plots": list(plots)}
    if label:
        result["label"] = label
    return result


def _polygon(points: list[list[int]]) -> dict:
    return {"kind": "polygon", "points": points}


def _point(x: int, y: int) -> dict:
    return {"kind": "points", "points": [[x, y]]}


def _segments(*coords: tuple[int, int, int, int]) -> list[dict]:
    return [{"kind": "segment", "x1": x1, "y1": y1, "x2": x2, "y2": y2}
            for x1, y1, x2, y2 in coords]


def _task(prompt: str, key: str, check1: str, check2: str, graphs: list[dict] | None = None) -> tuple:
    return (prompt, f"{key} | {check1} | {check2}", [] if graphs is None else graphs)


def _motion_congruent(r: Random) -> list[tuple]:
    w, h = r.choice([(2, 3), (3, 4), (4, 2), (5, 3), (2, 5), (3, 2)])
    dx, dy = r.choice([-3, -2, 2, 3]), r.choice([-2, -1, 1, 2])
    tri = [[0, 0], [w, 0], [0, h]]
    image = [[x+dx, y+dy] for x, y in tri]
    return [
        _task(f"A triangle with legs {w},{h} is translated by ({dx},{dy}). Are its image and preimage congruent?",
              "Yes; translations preserve all side lengths and angle measures.", "All lengths unchanged.", "All angles unchanged.",
              [_plane(_polygon(tri), label="preimage"), _plane(_polygon(image), label="image")]),
        _task(f"If a rigid motion sends a 42° angle to an image, what is the image angle?",
              "42°.", "Uses angle preservation.", "Keeps the measure unchanged."),
        _task(f"A side of length {w+2} maps under a rigid motion. Give its image length and name one preserved feature.",
              f"{w+2}; angle measures are also preserved.", f"Length stays {w+2}.", "Names another rigid invariant."),
    ]


def _motion_mirror(r: Random) -> list[tuple]:
    x, y = r.choice([-5, -4, -3, -2, 2, 3, 4, 5]), r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
    axis = r.choice(["x-axis", "y-axis"])
    image = (x, -y) if axis == "x-axis" else (-x, y)
    x2, y2 = r.choice([-4,-3,-2,2,3,4]), r.choice([-3,-2,-1,1,2,3])
    axis2 = r.choice(["x-axis", "y-axis"])
    tri = [[x2, y2], [x2+1, y2], [x2, y2+1]]
    return [
        _task(f"Reflect P=({x},{y}) across the {axis}.", f"P′=({image[0]},{image[1]}).", "Negates perpendicular coordinate.", "Leaves parallel coordinate fixed.", [_plane(_point(x, y), label="P")]),
        _task(f"Reflect triangle vertices {tri} across the {axis2}; list image vertices.",
              str([([a, -b] if axis2 == "x-axis" else [-a, b]) for a, b in tri]), "Transforms every vertex.", "Uses one reflection rule throughout.", [_plane(_polygon(tri), label="preimage"), _plane(label="image grid")]),
        _task(f"A point is 3 units from the {axis}. How far is its reflection from the axis?",
              "3 units.", "Preserves perpendicular distance.", "Reflects to the opposite side."),
    ]


def _motion_rigid(r: Random) -> list[tuple]:
    dx, dy = r.choice([-3, -2, -1, 1, 2, 3]), r.choice([-3, -2, -1, 1, 2, 3])
    dx2, dy2 = r.choice([-3,-2,-1,1,2,3]), r.choice([-3,-2,-1,1,2,3])
    shape = [[-2, -1], [1, -1], [-1, 2]]
    image = [[x+dx, y+dy] for x, y in shape]
    return [
        _task(f"Translate vertices {shape} by ({dx},{dy}); list the image vertices.", str(image), "Same vector for each vertex.", "Coordinates add the signed shifts.", [_plane(_polygon(shape), label="preimage"), _plane(label="image grid")]),
        _task(f"What distance and direction does each point move under vector ({dx2},{dy2})?",
              f"Distance √({dx2*dx2+dy2*dy2}); direction ({dx2},{dy2}).", "Uses the same vector.", "Distance is its vector magnitude."),
        _task("Does a translation preserve side lengths and angle measures? State both results.",
              "Yes; both side lengths and angle measures are preserved.", "Lengths are unchanged.", "Angles are unchanged."),
    ]


def _motion_slide(r: Random) -> list[tuple]:
    dx, dy = r.choice([-4, -3, -2, 2, 3, 4]), r.choice([-3, -2, -1, 1, 2, 3])
    x, y = r.choice([-2, -1, 1, 2]), r.choice([-2, -1, 1, 2])
    dx2, dy2 = r.choice([-4,-3,-2,2,3,4]), r.choice([-3,-2,-1,1,2,3])
    dx3, dy3 = r.choice([-4,-3,-2,2,3,4]), r.choice([-3,-2,-1,1,2,3])
    pts = [[x, y], [x+2, y], [x, y+1]]
    return [
        _task(f"Slide A=({x},{y}) by ({dx},{dy}). Give A′.", f"A′=({x+dx},{y+dy}).", "Adds horizontal shift.", "Adds vertical shift.", [_plane(_point(x, y), label="A")]),
        _task(f"Translate triangle {pts} by ({dx2},{dy2}); list its image vertices.", str([[a+dx2,b+dy2] for a,b in pts]), "Applies shift to all vertices.", "Preserves the shape.", [_plane(_polygon(pts), label="preimage"), _plane(label="image grid")]),
        _task(f"A translation maps (−1,2) to ({dx3-1},{dy3+2}). Give its vector.", f"({dx3},{dy3}).", "Finds Δx.", "Finds Δy."),
    ]


def _motion_turn(r: Random) -> list[tuple]:
    x, y = r.choice([-4, -3, -2, -1, 1, 2, 3, 4]), r.choice([-3, -2, -1, 1, 2, 3])
    angle = r.choice([90, 180, 270])
    image = {90: (-y, x), 180: (-x, -y), 270: (y, -x)}[angle]
    x2, y2 = r.choice([-3,-2,-1,1,2,3]), r.choice([-3,-2,-1,1,2,3])
    angle2 = r.choice([90,180,270])
    tri = [[x2, y2], [x2+1, y2], [x2, y2+1]]
    rotate = {90: lambda a,b: [-b,a], 180: lambda a,b: [-a,-b], 270: lambda a,b: [b,-a]}[angle2]
    x3,y3 = r.choice([-4,-3,-2,-1,1,2,3,4]), r.choice([-3,-2,-1,1,2,3])
    return [
        _task(f"Rotate P=({x},{y}) {angle}° counterclockwise about the origin.", f"P′=({image[0]},{image[1]}).", "Uses the correct rotation rule.", "Keeps the directed angle.", [_plane(_point(x, y), label="P")]),
        _task(f"Rotate triangle {tri} {angle2}° counterclockwise about the origin; list image vertices.", str([rotate(a,b) for a,b in tri]), "Rotates each vertex.", "Uses one center and angle.", [_plane(_polygon(tri), label="preimage"), _plane(label="image grid")]),
        _task(f"How far from the origin is P=({x3},{y3}) after a rotation about the origin?",
              f"√({x3*x3+y3*y3}) units; rotations preserve distance from center.", "Distance is unchanged.", "Uses the origin as center."),
    ]


def _motion_verify(r: Random) -> list[tuple]:
    dx, dy = r.choice([-2, -1, 1, 2, 3]), r.choice([-2, -1, 1, 2])
    base = [[-2, 0], [1, 0], [-1, 2]]
    image = [[x+dx, y+dy] for x,y in base]
    dx2,dy2 = r.choice([-2,-1,1,2,3]),r.choice([-2,-1,1,2])
    base2 = [[-1,-2],[2,-2],[0,1]]
    bad = [[x+dx2,y+dy2] for x,y in base2]
    bad[r.randrange(3)][r.choice([0,1])] += 1
    return [
        _task(f"Does {base} translate by ({dx},{dy}) to {image}?",
              "Yes; all three vertices use the same vector.", "Checks all coordinates.", "Confirms a common shift.", [_plane(_polygon(base), label="preimage"), _plane(_polygon(image), label="proposed image")]),
        _task(f"Does {base2} translate by ({dx2},{dy2}) to {bad}?",
              "No; one vertex fails the common-vector rule.", "Checks all three pairs.", "Finds the inconsistent vertex.", [_plane(_polygon(base2), label="preimage"), _plane(_polygon(bad), label="proposed image")]),
        _task(f"A proposed image preserves two vertices but moves the third differently. Is it this translation?",
              "No; every point must use the same vector.", "Requires all vertices to match.", "Rejects the inconsistent shift."),
    ]


def _dilation_scale(r: Random) -> list[tuple]:
    k = r.choice([2, 3, 4])
    p = [r.choice([-2, -1, 1, 2]), r.choice([-2, -1, 1, 2])]
    tri = [[1, 1], [2, 1], [1, 2]]
    return [
        _task(f"Dilate P=({p[0]},{p[1]}) from the origin by scale factor {k}.", f"P′=({k*p[0]},{k*p[1]}).", "Scales both coordinates.", "Image stays on same ray.", [_plane(_point(*p), label="preimage")]),
        _task(f"A side is {k+1} units before a dilation by {k}. Find its image length.", f"{(k+1)*k} units.", "Multiplies by scale factor.", "Includes length units."),
        _task(f"Dilate triangle {tri} from the origin by factor {k}; list image vertices.", str([[k*x,k*y] for x,y in tri]), "Scales every vertex.", "Uses the center consistently.", [_plane(_polygon(tri), label="preimage"), _plane(label="image grid")]),
    ]


def _dilation_coordinates(r: Random) -> list[tuple]:
    cx, cy = r.choice([-2,-1,1,2]), r.choice([-2,-1,1,2])
    k = r.choice([2,3,4])
    x, y = cx+r.choice([-2,-1,1,2]), cy+r.choice([-2,-1,1,2])
    tri = [[cx,cy], [cx+1,cy], [cx,cy+1]]
    return [
        _task(f"Dilate P=({x},{y}) about center C=({cx},{cy}) by factor {k}.",
              f"P′=({cx+k*(x-cx)},{cy+k*(y-cy)}).", "Scales displacement from C.", "Adds scaled displacement to C.", [_plane(_point(x,y), label="P")]),
        _task(f"For center ({cx},{cy}) and factor {k}, how does distance CP change?",
              f"It becomes {k} times CP.", "Uses center-to-point distance.", "Multiplies by factor."),
        _task(f"Dilate {tri} about ({cx},{cy}) by {k}; give the image of its first vertex.",
              f"({cx},{cy}); the center stays fixed.", "Center maps to itself.", "Uses the stated center."),
    ]


def _dilation_similar(r: Random) -> list[tuple]:
    k = r.choice([2,3,4])
    k2 = r.choice([2,3,4])
    while k2 == k:
        k2 = r.choice([2,3,4])
    a, b, c = r.choice([(3,4,5),(4,5,6),(5,6,7),(6,7,8),(7,8,9),(3,5,7),(5,6,9),(4,6,7),(2,3,4),(6,8,10),(5,7,9),(3,6,8)])
    return [
        _task(f"Corresponding sides are {a} and {k*a}. Find the scale factor from smaller to larger.",
              f"{k}.", "Uses image/preimage order.", "Divides corresponding sides."),
        _task(f"A triangle has sides {a},{b},{c}; a similar image has first side {k2*a}. What length corresponds to {b}?",
              f"{k2*b}.", f"Finds common scale factor {k2}.", "Scales the corresponding side."),
        _task(f"A dilation uses factor {k}. If a preimage angle is {a+40}°, what is its image angle?",
              f"{a+40}°.", "Dilation preserves angle measure.", "Does not scale angles."),
    ]


def _angle_similarity(r: Random) -> list[tuple]:
    a = r.choice([35,40,45,50,55,60,65,70,75,80,85,90])
    b = r.choice([30,35,40,45,50,55,60])
    c = 180-a-b
    return [
        _task(f"Triangle A has angles {a}°, {b}°. Triangle B has {a}°, {b}°. Are they similar by AA?",
              "Yes; two corresponding angle pairs match.", "Checks two angle pairs.", "Uses AA similarity."),
        _task(f"Triangle A has angles {a}° and {b}°. Find its third angle.",
              f"{c}°.", "Uses 180° triangle sum.", "Subtracts both known angles."),
        _task(f"Triangles have angles ({a}°,{b}°) and ({a}°,{b+2}°). Does AA establish similarity?",
              "No; only one pair matches.", "Compares two pairs.", "Does not infer similarity from one angle."),
    ]


def _angle_transversal(r: Random) -> list[tuple]:
    acute = r.choice([29,35,40,45,50,55,60,65,70,75,80,85])
    acute2 = r.choice([a for a in (29,35,40,45,50,55,60,65,70,75,80,85) if a != acute])
    planes = [_plane(*_segments((-5,1,5,1),(-5,-1,5,-1),(-5,-5,5,5)), label="Not to scale")]
    lead = "Parallel lines: top NE,SE,SW,NW are 1–4; bottom same are 5–8."
    return [
        _task(f"{lead} If ∠1={acute}°, find ∠3.", f"{acute}°; vertical angles.", "Identifies vertical pair.", "Keeps equal measure.", planes),
        _task(f"{lead} If ∠1={acute}°, find ∠6.", f"{180-acute}°; supplementary to ∠5=∠1.", "Uses corresponding angles.", "Uses a linear pair.", planes),
        _task(f"{lead} If ∠2={180-acute2}°, find alternate interior ∠8.", f"{180-acute2}°.", "Identifies alternate interior pair.", "Equal angles for parallel lines.", planes),
    ]


def _angle_triangles(r: Random) -> list[tuple]:
    a = r.choice([35,40,45,50,55,60,65,70,75])
    b = r.choice([30,35,40,45,50,55,60])
    c = 180-a-b
    return [
        _task(f"A triangle has angles {a}° and {b}°. Find the third angle.", f"{c}°.", "Uses 180° sum.", "Subtracts known angles."),
        _task(f"A straight-line angle is split into {a}° and x°. Find x.", f"{180-a}°.", "Recognizes a linear pair.", "Sums to 180°."),
        _task(f"A triangle has remote interior angles {a}° and {b}°. Find the exterior angle at the third vertex.",
              f"{a+b}°.", "Uses exterior angle theorem.", "Adds the two remote angles."),
    ]


def _right_missing(r: Random) -> list[tuple]:
    triples = [(3,4,5),(5,12,13),(6,8,10),(8,15,17),(7,24,25),(9,12,15),
               (9,40,41),(12,16,20),(20,21,29),(12,35,37),(15,20,25),(10,24,26)]
    (a,b,c),(d,e,f),(g,h,i) = r.sample(triples, 3)
    return [
        _task(f"A right triangle has legs {a} and {b}. Find the hypotenuse.", f"{c}.", "Identifies c as hypotenuse.", "Uses a²+b²=c²."),
        _task(f"The hypotenuse is {f} and one leg is {d}. Find the other leg.", f"{e}.", "Subtracts known square.", "Takes positive square root."),
        _task(f"A right triangle has hypotenuse {i} and leg {h}. Find the missing leg.", f"{g}.", "Identifies hypotenuse first.", "Uses positive root."),
    ]


def _right_diagonals(r: Random) -> list[tuple]:
    pairs = [(3,4),(4,5),(5,6),(6,8),(8,6),(7,9),(9,7),(2,7),(3,8),(4,9),(5,8),(9,2)]
    (w,h),(w2,h2) = r.sample(pairs,2)
    side = r.choice([2,3,4,5,6,7,8,9])
    rect = [[0,0],[w,0],[w,h],[0,h]]
    return [
        _task(f"A rectangle is {w} by {h} units. Find its diagonal.", f"√({w*w+h*h}) units.", "Uses perpendicular side lengths.", "Includes length units.", [_plane(_polygon(rect), label="rectangle")]),
        _task(f"A rectangular screen is {w2} by {h2}. What equation gives its diagonal d?",
              f"d²={w2*w2}+{h2*h2}; d=√({w2*w2+h2*h2}).", "Uses width and height as legs.", "Uses diagonal as hypotenuse."),
        _task(f"A square has side {side} units. Give its exact diagonal.", f"{side}√2 units.", "Uses equal perpendicular sides.", "Gives exact radical form."),
    ]


def _right_distance(r: Random) -> list[tuple]:
    pairs = [(3,4),(5,2),(6,7),(8,3),(4,9),(9,1),(2,8),(7,5),(5,6),(3,8),(8,8),(9,4)]
    (dx,dy),(dx2,dy2),(dx3,dy3) = r.sample(pairs,3)
    x,y = r.choice([-1,0]), r.choice([-1,0])
    p,q = [x,y],[x+dx,y+dy]
    d2=dx*dx+dy*dy
    d22=dx2*dx2+dy2*dy2
    d23=dx3*dx3+dy3*dy3
    return [
        _task(f"Find the distance between {tuple(p)} and {tuple(q)}.", f"√({dx}²+{dy}²)=√{d2}.", "Finds horizontal/vertical differences.", "Uses the right-triangle theorem.", [_plane(_point(*p), _point(*q), label="points")]),
        _task(f"A grid segment changes x by {dx2} and y by {dy2}. State both leg lengths.",
              f"{dx2} and {dy2} units.", "Uses absolute differences.", "Includes both legs."),
        _task(f"A different grid segment changes x by {dx3} and y by {dy3}. Find its length.", f"√{d23} units.", "Squares both changes.", "Takes the positive root."),
    ]


def _right_converse(r: Random) -> list[tuple]:
    triples = [(3,4,5),(5,12,13),(6,8,10),(8,15,17),(7,24,25),(9,12,15),
               (9,40,41),(12,16,20),(20,21,29),(12,35,37),(15,20,25),(10,24,26),
               (4,5,6),(5,6,8),(6,7,9),(7,8,11),(8,9,12),(9,10,14)]
    chosen = r.sample(triples[:12], 2) + [r.choice(triples[12:])]
    r.shuffle(chosen)
    tasks = []
    for a,b,c in chosen:
        yes = a*a+b*b == c*c
        result = "right" if yes else "not right"
        tasks.append(_task(f"Do lengths {a},{b},{c} form a right triangle? Compare squares.",
                           f"{result}; {a*a}+{b*b} {'=' if yes else '≠'} {c*c}.",
                           "Longest side is c.", "Compares square sums."))
    return tasks


def _solids_cylinders(r: Random) -> list[tuple]:
    rad, h = r.choice([(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9),(9,10),(2,7),(3,8),(4,9),(5,10)])
    return [
        _task(f"A cylinder has radius {rad} and height {h}. Give its volume.", f"{rad*rad*h}π cubic units.", "Uses πr²h.", "Gives cubic units."),
        _task(f"A cylinder has radius {rad} and height {h}. Find curved surface area.", f"{2*rad*h}π square units.", "Uses 2πrh.", "Excludes both bases."),
        _task(f"A cylinder has radius {rad} and height {h}. Find total surface area.", f"{2*rad*(rad+h)}π square units.", "Adds two bases and curved area.", "Uses radius, not diameter."),
    ]


def _solids_cones(r: Random) -> list[tuple]:
    pairs = [(2,3),(3,4),(4,5),(5,6),(6,7),(7,8),(8,9),(9,10),(2,7),(3,8),(4,9),(5,10)]
    (rad,h),(rad2,h2) = r.sample(pairs,2)
    h3 = r.choice([3,4,5,6,7,8,9])
    return [
        _task(f"A cone has radius {rad} and perpendicular height {h}. Find volume.", f"{rad*rad*h}/3 π cubic units.", "Uses V=πr²h/3.", "Uses perpendicular height."),
        _task(f"A cone and cylinder share radius {rad2} and height {h2}. Compare their volumes.",
              f"Cone volume is one-third: cylinder={rad2*rad2*h2}π, cone={rad2*rad2*h2}/3π.", "Uses same radius and height.", "Applies one-third relationship."),
        _task(f"If a cone's radius doubles and height stays {h3}, by what factor does volume change?",
              "By 4.", "Squares radius factor.", "Keeps height fixed."),
    ]


def _solids_spheres(r: Random) -> list[tuple]:
    r0,r1,r2 = r.sample([2,3,4,5,6,7,8,9,10,11,12,13],3)
    d = 2*r0
    return [
        _task(f"A sphere has diameter {d}. Find its radius and volume.", f"r={r0}; V={4*r0**3}/3 π cubic units.", "Halves diameter.", "Uses 4πr³/3."),
        _task(f"A sphere's circumference is {2*r1}π. Find its radius.", f"{r1} units.", "Uses C=2πr.", "Keeps units consistent."),
        _task(f"If a sphere's radius doubles from {r2} to {2*r2}, by what factor does volume change?",
              "By 8.", "Uses cubic scaling.", "Compares r³ values."),
    ]


def _solids_composite(r: Random) -> list[tuple]:
    triples = [(2,3,2),(3,4,3),(4,5,3),(5,6,4),(6,7,4),(7,8,6),
               (8,9,5),(9,10,7),(2,7,6),(3,8,5),(4,9,6),(5,10,8)]
    (rad,h,cone_h),(rad2,h2,cone_h2) = r.sample(triples,2)
    return [
        _task(f"A solid is a cylinder (r={rad}, h={h}) plus a cone (r={rad}, h={cone_h}). Find total volume.",
              f"{rad*rad}π({h}+{cone_h}/3) cubic units.", "Adds component volumes.", "Uses cone one-third factor."),
        _task(f"A cylinder of radius {rad2}, height {h2}, has a cone removed; its radius is {rad2}, height {cone_h2}. Find remaining volume.",
              f"{rad2*rad2}π({h2}−{cone_h2}/3) cubic units.", "Subtracts removed cone.", "Checks cone height fits."),
        _task(f"Two solids share a face. Should the internal shared face count in outside surface area?",
              "No; only exposed faces count.", "Excludes internal face.", "Counts outside surface only."),
    ]


_BUILDERS = {
    ("motions", "congruent"): _motion_congruent,
    ("motions", "mirror"): _motion_mirror,
    ("motions", "rigid"): _motion_rigid,
    ("motions", "slide"): _motion_slide,
    ("motions", "turn"): _motion_turn,
    ("motions", "verify"): _motion_verify,
    ("dilations", "coordinates"): _dilation_coordinates,
    ("dilations", "scale"): _dilation_scale,
    ("dilations", "similar"): _dilation_similar,
    ("anglefacts", "similarity"): _angle_similarity,
    ("anglefacts", "transversal"): _angle_transversal,
    ("anglefacts", "triangles"): _angle_triangles,
    ("righttriangles", "converse"): _right_converse,
    ("righttriangles", "diagonals"): _right_diagonals,
    ("righttriangles", "distance"): _right_distance,
    ("righttriangles", "missing"): _right_missing,
    ("solids", "composite"): _solids_composite,
    ("solids", "cones"): _solids_cones,
    ("solids", "cylinders"): _solids_cylinders,
    ("solids", "spheres"): _solids_spheres,
}


def generate(course: str, room: str, seed: int) -> list[tuple]:
    """Return three prompt/key/graph tuples for one supported Grade 8 room."""
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise TypeError("seed must be an integer")
    try:
        builder = _BUILDERS[(course, room)]
    except KeyError as exc:
        raise ValueError("unknown Grade 8 geometry course or room") from exc
    return builder(Random(seed))


def check(seeds: int = 1000) -> bool:
    """Check shape, compactness, graph schema, determinism, and variant breadth."""
    if not isinstance(seeds, int) or seeds < 1:
        raise ValueError("seeds must be a positive integer")
    graph_kinds = set()
    has_blank_grid = False
    for (course, room), builder in _BUILDERS.items():
        distinct = set()
        first_500 = set()
        for seed in range(seeds):
            items = generate(course, room, seed)
            assert items == generate(course, room, seed)
            assert type(items) is list and len(items) == 3
            signature = tuple((prompt, repr(graphs)) for prompt, _answer, graphs in items)
            distinct.add(signature)
            if seed < 500:
                first_500.add(signature)
            for prompt, answer, graphs in items:
                assert isinstance(prompt, str) and len(prompt) < 120, (course, room, seed, prompt)
                assert isinstance(answer, str) and answer.count(" | ") == 2 and len(answer) < 180
                assert isinstance(graphs, list) and len(graphs) <= 2
                for graph in graphs:
                    assert graph["bounds"] == [-10, 10, -10, 10]
                    assert len(graph.get("label", "")) <= 20
                    assert graph.get("plots") is not None and len(graph["plots"]) <= 3
                    has_blank_grid |= not graph["plots"]
                    for plot in graph["plots"]:
                        kind = plot["kind"]
                        graph_kinds.add(kind)
                        if kind in ("polygon", "polyline", "points"):
                            assert all(type(n) is int for point in plot["points"] for n in point)
                            if kind == "polygon": assert len(plot["points"]) >= 3
                            if kind == "polyline": assert len(plot["points"]) >= 2
                            for x, y in plot["points"]:
                                assert -10 <= x <= 10 and -10 <= y <= 10
                        elif kind == "segment":
                            assert all(type(plot[k]) is int for k in ("x1", "y1", "x2", "y2"))
                            assert all(-10 <= plot[k] <= 10 for k in ("x1", "x2", "y1", "y2"))
                        else:
                            raise AssertionError(f"unsupported graph kind {kind}")
                if "list image vertices" in prompt or "list its image vertices" in prompt:
                    assert graphs and graphs[-1]["plots"] == []
                if prompt.startswith("Graph ") and graphs:
                    assert all(not graph["plots"] for graph in graphs)
        assert len(distinct) >= 12, (course, room, len(distinct))
        assert len(first_500) >= 12, (course, room, len(first_500))
        if course == "righttriangles" and room == "missing":
            prompts = generate(course, room, 0)
            normalized = []
            for prompt, answer, _ in prompts:
                nums = list(map(int, re.findall(r"\d+", prompt)))
                value = int(re.search(r"(?:^| \| )(\d+)(?:\.| \|)", answer).group(1))
                normalized.append(tuple(sorted([*nums, value])))
                if "legs" in prompt:
                    assert nums[0]**2 + nums[1]**2 == value**2
                else:
                    hyp, leg = nums[0], nums[1]
                    assert leg**2 + value**2 == hyp**2
            assert len(set(normalized)) == 3
        if course == "righttriangles" and room == "converse":
            prompt_triples = [tuple(map(int, re.findall(r"\d+", task[0]))) for task in generate(course, room, 0)]
            assert len(set(prompt_triples)) == 3
            for prompt, answer, _ in generate(course, room, 0):
                a,b,c = map(int, re.findall(r"\d+", prompt))
                assert (a*a+b*b == c*c) == answer.startswith("right;")
        if course == "anglefacts" and room == "transversal":
            tasks = generate(course, room, seed)
            angle = int(re.search(r"∠1=(\d+)", tasks[0][0]).group(1))
            angle2 = int(re.search(r"∠2=(\d+)", tasks[2][0]).group(1))
            assert tasks[0][1].startswith(f"{angle}°;")
            assert tasks[1][1].startswith(f"{180-angle}°;")
            assert tasks[2][1].startswith(f"{angle2}°.")
        if course == "righttriangles" and room == "distance":
            p = generate(course, room, seed)[0][2][0]["plots"]
            (x1,y1),(x2,y2) = p[0]["points"][0],p[1]["points"][0]
            assert f"√({abs(x2-x1)}²+{abs(y2-y1)}²)=√{(x2-x1)**2+(y2-y1)**2}." in generate(course, room, seed)[0][1]
        if course == "solids" and room == "composite":
            prompt = generate(course, room, seed)[1][0]
            dims = list(map(int, re.findall(r"\d+", prompt)))
            assert dims[3] <= dims[1]
    assert set(_BUILDERS) == {(course, room) for course, rooms in SOURCES.items() for room in rooms}
    assert {"polygon", "points", "segment"} <= graph_kinds
    assert has_blank_grid
    return True


__all__ = ["generate", "check", "SOURCES"]
