#!/usr/bin/env python3
"""Audit Thompson practice links or look up a room, segment, exercise or printed page."""
import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import publish
from compiler.thompson_index import check, describe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edition',type=Path,default=ROOT/'assets')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--room',help='e.g. setup/fractions')
    group.add_argument('--source',help='e.g. XIX-9 or substitute')
    group.add_argument('--page',type=int)
    group.add_argument('--gaps',action='store_true')
    parser.add_argument('--strict',action='store_true',help='fail for readings without related practice')
    args = parser.parse_args()
    base = args.edition
    practice = {name:publish.equations(base,name=name) for name,keys in publish.ROOM_ALLOWLIST.items() if keys is None}
    publish.readings(base,practice)
    sections,reverse = check(base,practice)
    print(*describe(sections),sep='\n')
    if args.room and args.room not in reverse:
        parser.error('Unknown room')
    if args.source and args.source not in sections:
        parser.error('Unknown source')
    found = gaps = 0
    for key,s in sections.items():
        if key.startswith('ex') and key[2:].isupper() and args.source!=key:
            continue
        gaps += not s['targets']
        if ((args.room and key in reverse[args.room]) or key==args.source or
            (args.gaps and not s['targets']) or
            (args.page is not None and int(s['page'])<=args.page<=int(s['endpage']))):
            print(key,s['title'],f"lines {s['first']}–{s['last']}",f'thompson/{key}.html',
                  ' '.join(s['targets']) or 'Reading only')
            found += 1
    if args.page is not None and not found:
        parser.error('No chapter text for page')
    if args.strict and gaps:
        raise SystemExit(f'{gaps} readings without practice')


if __name__=='__main__':
    main()
