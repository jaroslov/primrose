"""Synthetic geometry practice, including corresponding parts and proof."""
from random import Random


def task(prompt, key, reason, diagrams=None):
    return prompt, f"{key} | {reason} | Check the conclusion against the givens.", diagrams or []


# Side and angle indices refer to corresponding vertices in each figure.
FACTS = {
    'SSS': (('01','12','20'), '', ''),
    'SAS': (('01','02'), '0', ''),
    'ASA': (('01',), '01', ''),
    'AAS': (('12',), '01', ''),
    'HL': (('12','01'), '', '0'),
    'AAA': ((), '012', ''),
    'SSA': (('01','02'), '1', ''),
}


def pair(r, rule):
    sides, angles, right = FACTS[rule]
    # Reflect a scalene triangle, then independently permute its labels.
    shape = [[-7,-6],[7,-6],[-7 if right else -3,7]]
    names = [''.join(r.sample(pool,3)) for pool in ('ABC','DEF')]
    diagrams=[]
    for side,labels in enumerate(names):
        def named(indices):
            return ''.join(labels[int(i)] for i in indices)
        scale = 0.77 if side and rule=='AAA' else 1
        points = [[(-x if side else x)*scale,y*scale] for x,y in shape]
        plot = dict(kind='triangle',vertices=labels,points=points,
                    ticks=' '.join(map(named,sides)),arcs=named(angles),right=named(right))
        diagrams.append(dict(bounds=[-10,10,-10,10],plots=[plot]))
    return names[0],names[1],diagrams


def congruence(r, lesson):
    if lesson==1:
        n=r.randint(3,20)
        m=r.choice([3,4,5,6,8,9,10,12,15,18,20,24])
        return [
            task(f'How many reflection axes does a regular {n}-gon have? Describe one.',n,'A symmetry axis goes through the center and a vertex.'),
            task(f'Find the least positive rotation preserving a regular {m}-gon.',f'{360//m}°','Divide 360° by the number of vertices.'),
            task(f'A regular polygon has least rotational angle {360//m}°. How many sides and reflection axes?',f'{m} of each','One reflection axis per side in the count.')]
    if lesson==2:
        result=[]
        prompts = [
            'Are these triangles congruent by the markings? Justify your answer.',
            'Do the givens prove congruence? Cite a criterion or explain the gap.',
            'Can you prove congruence from the marks alone? Explain.',
        ]
        rules = [r.choice(['SSS','HL']),r.choice(['ASA','AAS','SAS']),r.choice(['AAA','SSA'])]
        r.shuffle(rules)
        for rule,prompt in zip(rules,prompts):
            a,b,figs=pair(r,rule)
            enough=rule not in ('AAA','SSA')
            key=f'{rule}. △{a} ≅ △{b}.' if enough else f'No. {rule} does not guarantee congruence.'
            reason={'AAA':'The scale can differ.','SSA':'The given angle is not included. Two triangles can be possible.'}.get(rule,'Match each marked part and justify the criterion.')
            result.append(task(prompt,key,reason,figs))
        r.shuffle(result)
        return result
    a,b,figs=pair(r,r.choice(['ASA','AAS','SAS']))
    x=r.randint(2,15)
    length=r.randint(12,65)
    angle=r.randint(32,85)
    return [
        task(f'Use the marks to prove congruence. Which side matches {a[1:]}?',b[1:],f'△{a} ≅ △{b}. Use corresponding parts.',figs),
        task(f'△{a} ≅ △{b}. {a[:2]} = 3x+2 and {b[:2]} = {3*x+2}. Find x.',x,'Equate the corresponding sides.'),
        task(f'△{a} ≅ △{b}. ∠{a[0]} = {angle}° and {a[1:]} = {length}. Find ∠{b[0]} and {b[1:]}.',f'{angle}°, {length}','Use the order in the congruence statement.')]


def conjectures(r,n):
    a=r.randint(25,80)
    b=r.randint(30,65)
    x=r.randint(2,25)
    if n==1:
        return [
            task(f'In circle O, OA and OB are radii and ∠AOB = {2*a}°. Find ∠OAB.',f'{90-a}°','The two base angles are equal.'),
            task(f'A chord is {2*x} cm long. A diameter crosses it at right angles. Find both pieces.',f'{x} cm each','A perpendicular diameter bisects the chord.'),
            task(f'From P, tangents PA and PB have lengths x+{x} and {3*x}. Solve for x.',2*x,'Tangent lengths from the same point agree.')]
    if n==2:
        return [
            task(f'ABCD is a parallelogram. ∠A = {a}°. Find ∠B and ∠C.',f'{180-a}°, {a}°','Consecutive angles supplement and opposite angles agree.'),
            task(f'ABCD is a rectangle and AC = {x}. Find BD and justify.',x,'Diagonals of a rectangle are congruent.'),
            task(f'A rhombus has diagonals {6*x} and {8*x}. Find one side.',5*x,'Use perpendicular half-diagonals as legs.')]
    if n==3:
        m=r.choice([3,4,5,6,8,9,10,12,15,18,20,24])
        return [
            task(f'To inscribe a regular {m}-gon, what central angle separates adjacent vertices?',f'{360//m}°','Divide a full turn equally.'),
            task(f'Construct a regular hexagon in a circle of radius {x} cm. Explain the compass setting.',f'{x} cm','Step the radius around the circle six times, forming equilateral triangles.'),
            task(f'Inscribe a square in a circle of diameter {2*x}. Describe the construction and find the side.',f'{x}√2','Join endpoints of perpendicular diameters. Use the diagonal.')]
    if n==4:
        return [
            task(f'In △ABC, ∠A = {a}° and ∠B = {b}°. Find the exterior angle at C.',f'{a+b}°','Add remote interior angles.'),
            task(f'Can {x}, {x+1}, {2*x+1} be triangle side lengths? Explain.','No','The two shorter sides must sum to more than the third.'),
            task(f'An isosceles triangle has vertex angle {2*b}°. State and justify both base angles.',f'{90-b}° each','Equal sides face equal angles.')]
    return [
        task(f'A median has length {3*x}. How far is the centroid from the vertex?',2*x,'Use the 2:1 division of the median.'),
        task(f'Perpendicular bisectors meet at P in △ABC. PA = {a}. Name P and find PC.',f'Circumcenter, PC = {a}','P is equidistant from all vertices.'),
        task(f'Angle bisectors meet at I, {x} cm from line AB. Name I and find its distance to line BC.',f'Incenter, {x} cm','I is equidistant from the sides.')]


def proofs(r,n):
    x=r.randint(2,26)
    a=r.randint(34,86)
    b=r.randint(26,74)
    if n==1:
        return [
            task(f'M bisects AB. AM = {x}. Give a two-column proof of the length of AB.',2*x,'Use AM = MB by bisection, then segment addition.'),
            task(f'∠1 and ∠2 form a linear pair. ∠1 = {a}°. Give a paragraph proof for ∠2.',f'{180-a}°','Use the linear pair postulate, then subtraction.'),
            task(f'AB = CD, CD = EF and EF = {b}. Draw a flow proof for AB.',b,'Use transitivity and substitution.')]
    if n==2:
        return [
            task(f'A transversal crosses parallel lines. One angle is {a}°. Prove its corresponding angle measure.',f'{a}°','Use vertical angles and alternate interior angles.'),
            task(f'Same-side interior angles are {b}° and {180-b}°. Are the lines parallel? Why?','Yes','Converse of the same-side interior angle theorem.'),
            task(f'Alternate interior angles on parallel lines are 2x+5 and {2*x+5} degrees. Find x.',x,'Equate alternate interior angles.')]
    if n==3:
        m=r.choice([3,4,5,6,8,9,10,12,15,18,20,24])
        return [
            task(f'Justify the interior angle sum of a convex {x+3}-gon.',f'{180*(x+1)}°',f'Triangulate from one vertex into {x+1} triangles.'),
            task(f'Find each exterior angle of a regular {m}-gon.',f'{360//m}°','Use the 360° exterior sum.'),
            task(f'A regular polygon has interior angles of {180-360//m}°. How many sides?',m,'Divide 360° by the exterior angle.')]
    if n==4:
        return [
            task(f'PA = PB = {x}. Where must P lie relative to segment AB? Justify.','On the perpendicular bisector','Use the converse of the perpendicular bisector theorem.'),
            task(f'AB = AC in △ABC and ∠B = {a}°. Find and justify ∠A.',f'{180-2*a}°','The base angles at B and C agree.'),
            task(f'P lies on the perpendicular bisector of AB. PA = {4*x}, PB = 3x+{x}. Solve for x.',x,'Equidistance gives PA = PB.')]
    if n==5:
        return [
            task(f'Write the contrapositive: If an integer is divisible by {2*x}, it is even.',f'An odd integer is not divisible by {2*x}.','Reverse and negate both clauses.'),
            task(f'Give the inverse of “a square of side {x} has area {x*x}” for squares. Is it true?',f'If its side differs from {x}, its area differs from {x*x}. True.','Side lengths are positive.'),
            task(f'Prove by contradiction that a triangle cannot have two angles of {90+x}° each.',f'They sum to {180+2*x}°, above 180°.','Assume both exist and apply the triangle sum.')]
    return [
        task(f'An inscribed angle intercepts an arc of {2*a}°. Find and justify its measure.',f'{a}°','Take half the intercepted arc.'),
        task(f'Chords intersect inside a circle. An angle and its vertical angle intercept arcs {a}° and {b}°. Find it.',f'{(a+b)/2:g}°','Half the sum of the arcs.'),
        task(f'Two secants meet outside a circle, intercepting far and near arcs {180+a}° and {b}°. Find the angle.',f'{(180+a-b)/2:g}°','Half the difference of intercepted arcs.')]


def triangle_proofs(r,n):
    x=r.randint(2,20)
    a=r.randint(20,75)
    if n==1:
        u,v,figs=pair(r,'HL')
        return [
            task(f'Use HL to prove congruence. Which leg matches {u[0]+u[2]}?',v[0]+v[2],f'△{u} ≅ △{v}. Use corresponding parts.',figs),
            task(f'AB = AC and M is midpoint of BC. Prove AM ⟂ BC. If BC = {2*x}, find BM.',x,'SSS gives congruent adjacent angles on a line.'),
            task(f'△ABC ≅ △DEF. AC = {a} and DF = 2x+{a-2*x}. Solve x.'.replace('+-','−'),x,'Use corresponding parts.')]
    if n==2:
        return [
            task(f'In circle O, equal chords AB and CD have AB = {a}. Prove △AOB ≅ △COD.', 'SSS','Two radius pairs agree and the chords are equal.'),
            task(f'PA and PB are tangents to circle O. PA = {x}. Prove PB has the same length.',x,'Right triangles OAP and OBP share OP and have equal radii. Use HL.'),
            task(f'A chord of length {6*x} lies {4*x} from the center. Find the radius.',5*x,'Bisect the chord with a perpendicular and use Pythagoras.')]
    return [
        task(f'Diagonal AC splits parallelogram ABCD. Prove △ABC ≅ △CDA. If AB = {a}, find CD.',a,'Parallel sides give equal alternate interior angles and AC is shared. Use ASA.'),
        task(f'The diagonals of a rectangle meet at M. If AM = {x}, find BD and justify.',2*x,'The diagonals are congruent and bisect each other.'),
        task(f'In rhombus ABCD, ∠A = {2*a}°. Find ∠BAC and justify.',f'{a}°','SSS across AC shows that AC bisects the angle.')]


def generate(topic,room,seed):
    builder={'m1t4':congruence,'m2t1':conjectures,'m2t2':proofs,'m2t3':triangle_proofs}[topic]
    return builder(Random(f'{topic}/{room}/{seed}'),int(room))
