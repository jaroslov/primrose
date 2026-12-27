#!/usr/bin/env python3
"""Audit the published Algebra I edition, optionally listing each family's uses."""
import argparse
import json
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from compiler.algebra_drills import compile_links
from publish import edition, ROOM_ALLOWLIST

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--links', action='store_true')
    args = parser.parse_args()
    base = ROOT/'assets'
    _, books, _, _ = edition(base, ROOM_ALLOWLIST)
    drills, reverse, slots = compile_links(base, books)
    rooms = {slot.rsplit('/', 1)[0] for slot in slots}
    print(f'{len(rooms)} rooms, {len(slots)} question positions, {dict(Counter(slots.values()))}')
    print(f'{len(drills)} families, {sum(map(len, drills.values()))} cards')
    if args.links:
        for name, uses in sorted(reverse.items()):
            print(name, *sorted(f'{slot} ({slots[slot]})' for slot in uses))
    catalog = json.loads((base/'catalogs/algebra-drills.json').read_text())
    catalog_rooms = {course+'/'+key for course, group in catalog.items() for key in group}
    if stale := catalog_rooms - rooms:
        sys.exit('Stale room links: ' + ', '.join(sorted(stale)))
    if unused := reverse.keys() - drills.keys():
        sys.exit('Unlinked families: ' + ', '.join(sorted(unused)))
