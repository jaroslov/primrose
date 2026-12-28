#!/usr/bin/env python3
"""Regenerate the UNT pilot or check and print the source-page inventory."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler import unt

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Regenerate curriculum and worksheet XML')
    args = parser.parse_args()
    base = ROOT/'assets'
    if args.write:
        for path, data in unt.generate(base).items():
            target = base/path
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(data)
    packet, refs = unt.check(base)
    for role,doc in packet['documents'].items():
        for page, ids in enumerate(doc['pages'],1):
            rooms = dict.fromkeys(packet['pairs'][(i-1)//2][0] for i in ids)
            print(f'{role} p.{page}', ids, *rooms, packet['dispositions'].get(f'{role}/{page}',''))
    for event in packet['events']:
        i = event['id']
        print(i,event['name'],refs[i],packet['conflicts'].get(str(i),''))
