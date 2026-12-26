#!/usr/bin/env python3
"""Generate repeatable native worksheet sets without changing gates or source metadata."""
import argparse
from pathlib import Path
import sys
from importlib import import_module
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler.cartesian import W, write_plane, read_sets
from compiler.proposals import xml

MODULES = {1: ('pilot','functions'), 2: ('linear','linear linechanges'),
           3: ('models','solving systems'), 4: ('models','powers growth'),
           5: ('module5','parabolas polynomials quadratics')}


def build(path, generator, node=None):
    if node is None:
        node = ET.parse(path).getroot()
    old = node.find(W+'variants')
    if old is not None:
        node.remove(old)
    room = path.stem
    direction = 'Show your reasoning. Give exact answers unless asked to estimate.'
    if room=='quantities':
        direction='For 2–3 match each story to A–D across both rows. Name x and y with units. Graphs show trends only.'
    elif room=='features' and path.parent.name=='functions':
        direction='For 1–2 assume nonconstant functions defined on all real numbers.'
    sets = ET.SubElement(node,W+'variants',direction=direction)
    seen = set()
    for seed in range(500):
        tasks = generator(path.parent.name,room,seed)
        signature = repr([(task,plots) for task,_,plots in tasks])
        if signature in seen:
            continue
        seen.add(signature)
        variant = ET.SubElement(sets,W+'variant',seed=str(len(seen)-1),draw=str(seed))
        for i,(prompt,answer,graphs) in enumerate(tasks,1):
            item = ET.SubElement(variant,W+'item',id=str(i),answer=answer)
            ET.SubElement(item,W+'prompt').text = prompt
            for n, graph in enumerate(graphs):
                write_plane(item,n,graph)
        if len(seen)==12:
            break
    if len(read_sets(sets))!=12:
        raise ValueError(f'{path}: only {len(sets)} distinct sets')
    return xml(node)


def run(modules):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--module',type=int,choices=modules,action='append')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--write',action='store_true',help='Update XML in assets')
    mode.add_argument('--check',action='store_true')
    args=parser.parse_args()
    files={}
    for module,courses in (entry for n in args.module or modules for entry in modules[n]):
        gen=import_module('compiler.proposals_algebra.'+module).generate
        for course in courses.split():
            for path in sorted((ROOT/'assets/worksheets'/course).glob('*.xml')):
                files[path]=build(path,gen)
    for path,data in files.items():
        if args.check:
            if data!=path.read_text():
                parser.error(f'Stale variants: {path}')
        else:
            dest=path if args.write else ROOT/'.runtime/proposals'/path.relative_to(ROOT/'assets')
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text(data)
    print(f'{len(files)} worksheets · {"checked" if args.check else "updated" if args.write else "proposed"}')


if __name__=='__main__':
    run({n:[entry] for n,entry in MODULES.items()})
