"""Named triangle facts. Each mark index is local to a worksheet question."""
from math import dist, isclose
import re


def validate_figures(planes):
    measures = {}
    names = set()

    def equal(kind, index, measure):
        other = measures.setdefault((kind,index),measure)
        if not isclose(other, measure, abs_tol=1e-9):
            raise ValueError(f'Inconsistent {kind} mark {index}')

    for plane in planes:
        for plot in plane['plots']:
            if plot['kind'] != 'triangle':
                continue
            labels = plot['vertices']
            pts = plot['points']
            if len(plane['plots'])!=1 or not re.fullmatch('[A-Z]{3}',labels) or len(set(labels))!=3 or len(pts)!=3 or names.intersection(labels):
                raise ValueError('Expected three unique triangle vertices')
            names.update(labels)
            x0,x1,y0,y1 = plane['bounds']
            if not isclose(x1-x0,y1-y0) or any(not (x0<=x<=x1 and y0<=y<=y1) for x,y in pts):
                raise ValueError('Triangle needs equal scales and visible vertices')
            a,b,c = pts
            if abs((b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])) < 1e-9:
                raise ValueError('Degenerate triangle')
            points = dict(zip(labels,pts))
            ticks = plot['ticks'].split()
            if len(ticks)>3 or len(set(map(frozenset,ticks)))!=len(ticks):
                raise ValueError('Duplicate or excess side marks')
            for i,edge in enumerate(ticks,1):
                if len(edge)!=2 or len(set(edge))!=2 or not set(edge)<=set(labels):
                    raise ValueError('Unknown triangle side')
                equal('side',i,dist(points[edge[0]],points[edge[1]]))
            arcs,right = plot['arcs'],plot['right']
            marked = arcs+right
            if len(right)>1 or len(set(marked))!=len(marked) or not set(marked)<=set(labels):
                raise ValueError('Invalid angle marks')
            for i,name in enumerate(marked,1):
                p = points[name]
                u,v = [q for key,q in points.items() if key!=name]
                cosine = sum((x-z)*(y-z) for x,y,z in zip(u,v,p))/(dist(u,p)*dist(v,p))
                if name==right:
                    if abs(cosine)>1e-9:
                        raise ValueError('False right angle')
                else:
                    equal('angle',i,cosine)
