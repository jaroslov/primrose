"""Typed Cartesian worksheet vocabulary. No expressions are evaluated."""
from compiler.geometry import validate_figures
import math
import xml.etree.ElementTree as ET

G = '{urn:primrose:graph:1}'
W = '{urn:primrose:worksheet:1}'
ET.register_namespace('g', G[1:-1])
FIELDS = dict(triangle='vertices points ticks arcs right', line='m b', quadratic='a h k', ellipse='cx cy rx ry',
              radical='a h k', sideways='h k', cubic='a b c d',
              exponential='a base k', segment='x1 y1 x2 y2', ray='x1 y1 x2 y2',
              point='x y', points='points', polygon='points', polyline='points')


def number(value):
    n = float(value)
    if not math.isfinite(n) or abs(n)>1e6:
        raise ValueError('Nonfinite or oversized Cartesian coordinate')
    return int(n) if n.is_integer() else n


def read_plane(el):
    if el.tag!=G+'plane' or set(el.attrib)-{'id','bounds','label','xLabel','yLabel'}:
        raise ValueError('Unexpected graph element or attribute')
    bounds = [number(x) for x in el.get('bounds','').split()]
    x0,x1,y0,y1 = bounds
    if not (x0<=0<=x1 and y0<=0<=y1 and 1<=x1-x0<=100 and 1<=y1-y0<=100):
        raise ValueError('Invalid Cartesian bounds')
    out = dict(bounds=bounds, plots=[])
    for field in ('label','xLabel','yLabel'):
        if el.get(field):
            out[field]=el.get(field)
    for node in el:
        kind = node.tag.removeprefix(G)
        if node.tag!=G+kind or kind not in FIELDS or len(node):
            raise ValueError('Unknown Cartesian plot')
        fields = set(FIELDS[kind].split())
        if set(node.attrib)-{'id'} != fields:
            raise ValueError(f'Wrong fields for {kind}')
        plot = dict(kind=kind)
        for key in sorted(fields):
            if key=='points':
                pts = [[number(x) for x in pair.split(',')] for pair in node.get(key).split()]
                if len(pts)<dict(points=1,polygon=3,polyline=2,triangle=3)[kind] or any(len(q)!=2 for q in pts):
                    raise ValueError('Malformed point list')
                plot[key]=pts
            elif key in ("vertices","ticks","arcs","right"):
                plot[key]=node.get(key)
            else:
                plot[key]=number(node.get(key))
        if kind=='ellipse' and min(plot['rx'],plot['ry'])<=0:
            raise ValueError('Invalid ellipse radii')
        if kind=='exponential' and (plot['base']<=0 or plot['base']==1):
            raise ValueError('Invalid exponential base')
        if kind in ('quadratic','radical','cubic','exponential') and not plot['a']:
            raise ValueError('Degenerate curve')
        if kind in ('segment','ray') and plot['x1']==plot['x2'] and plot['y1']==plot['y2']:
            raise ValueError('Coincident endpoints')
        out['plots'].append(plot)
    validate_figures([out])
    return out


def write_plane(parent, idx, graph):
    attrs = {k:v for k,v in graph.items() if k not in ('bounds','plots')}
    el = ET.SubElement(parent,G+'plane',id=str(idx),bounds=' '.join(map(str,graph['bounds'])),**attrs)
    for i,plot in enumerate(graph['plots']):
        attrs = {k:str(v) for k,v in plot.items() if k not in ('kind','points')}
        if 'points' in plot:
            attrs['points']=' '.join(f'{x},{y}' for x,y in plot['points'])
        ET.SubElement(el,G+plot['kind'],id=str(i),**attrs)
    read_plane(el)


def read_sets(node):
    sets = []
    for seed, variant in enumerate(node):
        if variant.tag!=W+'variant' or variant.get('seed')!=str(seed) or len(variant)!=3:
            raise ValueError('Expected sequential variants with three items')
        tasks = []
        for i, item in enumerate(variant,1):
            if item.tag!=W+'item' or item.get('id')!=str(i) or not len(item) or item[0].tag!=W+'prompt':
                raise ValueError('Expected numbered prompt')
            prompt, answer = item[0].text, item.get('answer')
            if not (prompt or '').strip() or not (answer or '').strip() or len(item[0]):
                raise ValueError('Missing prompt or answer')
            planes = [read_plane(g) for g in item[1:]]
            validate_figures(planes)
            tasks.append([prompt, answer, planes])
        sets.append(tasks)
    if len(sets)<2:
        raise ValueError('Expected multiple variants')
    return sets
