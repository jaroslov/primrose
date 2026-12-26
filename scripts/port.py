#!/usr/bin/env python3
# /// script
# dependencies = ["pypdfium2==5.15.2"]
# ///
"""Prepare a porting list and identify assignment pages outside each embedded sheet."""
import argparse
import csv
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from compiler.assignments import assignment, inventory
from compiler.embedded import CACHE

PILOT = {
    'functions/quantities': 'narratives',
    'functions/features': 'narratives',
    'functions/sorting': 'graphs',
    'functions/families': 'graphs',
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--course', default='AlgI')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    try:
        rows = list(inventory(ROOT/'assets', args.course, CACHE))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for row in rows:
        row['worker'] = PILOT.get(row['room'], 'backlog')
    dest = args.output or ROOT/'.runtime'/'ports'/(args.course+'.csv')
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=('room','tranche','book','sha256','opening','embedded',
                                                  'other_assignment_pages','check','title','worker'))
        writer.writeheader()
        writer.writerows(rows)
    print(f'{len(rows)} rooms · {sum(r["check"]=="review" for r in rows)} unmatched headers · {dest}')
    for row in rows:
        if row['worker']!='backlog' or row['check']=='review':
            print(row['worker'], row['room'], row['check'], row['other_assignment_pages'])


if __name__ == '__main__':
    main()
