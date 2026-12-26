"""Fit the four generator proposals to Primrose's three grading groups."""
from .graphs import generate as graphs
from .narratives import quantities, features


def chart(label, plot, bounds=(-6,6,-6,6)):
    return dict(label=label,bounds=list(bounds),plots=[plot])


def relation(graph):
    p = graph['parameters']
    kind = graph['kind']
    if kind=='vertical_parabola':
        return dict(kind='quadratic',a=-1,h=p['vertex_x'],k=p['vertex_y'])
    if kind=='ellipse':
        return dict(kind='ellipse',cx=p['center_x'],cy=p['center_y'],rx=p['radius_x'],ry=p['radius_y'])
    if kind=='right_open_v':
        return dict(kind='sideways',h=p['vertex_x'],k=p['vertex_y'])
    if kind=='rightward_sqrt_ray':
        return dict(kind='radical',a=p['scale'],h=p['x_start'],k=p['y_start'])
    return dict(kind='cubic',a=1,b=0,c=-1,d=0)


def generate(course,room,seed):
    if room=='sorting':
        data = graphs(room, seed)
        a,b,c,d = [item['answer'] for item in data['items']]
        charts = [chart(g['id'], relation(g), (-2,2,-2,2) if g['kind']=='cubic' else (-7,7,-7,7))
                  for g in sorted(data['graphs'], key=lambda g:g['id'])]
        return [
            ('Use graphs A–E below. List the vertical and horizontal symmetry lines by graph letter.',
             f'Vertical: {a}. Horizontal: {b}.',charts[:3]),
            ('Which of A–E enter exactly one quadrant? Explain. Ignore points on axes.',
             f'{c}. Check both coordinate signs for each entire graph.',charts[3:]),
            ('Which of A–E enter all four quadrants? Explain using the signs of the coordinates.',
             f'{d}. Verify points in each of the four sign combinations.',[])]
    if room=='families':
        return [(i['prompt'].split(', identify')[0]+', classify the family. Give direction and absolute extrema.',
                 i['answer'],[]) for i in graphs(room,seed)['items'][:3]]
    if room=='features':
        items = features.generate(room,seed)['items']
        i,j = items[seed%5],items[1+(seed+2)%4]
        if i==j:
            j=items[0]
        def question(item):
            return (item['prompt'].replace('Assume a nonconstant function defined on all real numbers. ', ''),
                    ', '.join(item['answer'])+'. '+item['explanation'],[])
        context = items[5+seed%4]
        return [question(i),question(j),(context['prompt'].splitlines()[-1]+' Give the family, input type (discrete or continuous) and trend.',
                                         ', '.join(context['answer'].values())+'. Explain using the situation.',[])]
    if room=='quantities':
        data = quantities.generate(room,seed)['items']
        kinds = dict(commission=dict(kind='line',m=.8,b=2),arcade=dict(kind='line',m=-1,b=9),
                     species=dict(kind='exponential',a=.5,base=1.35,k=0),
                     tea=dict(kind='exponential',a=7,base=.64,k=2))
        answer = data[2]['answer']
        letters = 'ABCD'
        charts = [chart(c,kinds[answer[c]],(0,10,0,10)) for c in letters]
        stories = data[2]['prompt'].split('Scenarios: ')[1]
        import re
        parts = re.split(r'(species|arcade|commission|tea)—',stories)
        lookup = dict(zip(parts[1::2],parts[2::2]))
        def pair(ids,offset):
            return (' '.join(lookup[q].strip() for q in ids),
                    ' '.join(f"{next(c for c in letters if answer[c]==q)}: x = {answer['axes'][q]['x']}, y = {answer['axes'][q]['y']}." for q in ids),
                    charts[offset:offset+2])
        return [(data[0]['prompt'],data[0]['answer'],[]),
                pair(['species','arcade'],0),pair(['commission','tea'],2)]
    raise ValueError(room)
