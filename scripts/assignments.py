#!/usr/bin/env python3
# /// script
# dependencies = ["pypdfium2==5.15.2"]
# ///
"""Index complete student assignment runs by worksheet and source edition."""
from pathlib import Path
import argparse
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from compiler.assignments import inventory
from compiler.embedded import CACHE
from compiler.proposals import S, xml


# Verified blank interiors in the catalog editions. Keep headings out of practice.
BLANK_STARTS = {'21754729': {369,387}}
BLANK_ENDS = {
    '21970038': {81,151,199,335,377,403,419,473,525,563,591,609,635,659,721,743,775},
    '21979368': {67,199,219,247,269,297,341,359,419,467,553,567,617,683},
    '23176983': {140,162,266,282,314,342,362,470,592,640,668},
    '21968586': {155,259,313,401,443,463,545,579},
    '21754627': {73,181,195,225,243,389,427,457,475,515,535,551,599,675},
    '21754626': {129,165,181,217,241,293,331,349,409,425,497},
    '21754730': {75,103,209,261,275,305,391,405,445,497,547,619},
    '21754729': {63,119,181,259,287,333,357,373,393},
    '21754941': {63,115,161,181,207,243,281,361,431,455,477,493,511,529,541},
    '21754939': {165,251,345,429,441},
    '21754884': {111,287,309,361,393,413},
    '21754882': {65,195,237,385,459,515,533,589},
}


def build():
    root = ET.Element(S+'assignments')
    for course in ('AlgI','8','6','7','Geometry','AlgII'):
        for row in inventory(ROOT/'assets', course, CACHE, include_native=True):
            if row['check']!='matched':
                raise ValueError(f"Review missing assignment heading for {row['room']}")
            pages = [int(n) for n in row['other_assignment_pages'].split()]
            if row['embedded'] is not None:
                pages.append(row['embedded'])
            if sorted(pages)!=list(range(min(pages),max(pages)+1)):
                raise ValueError(f"Review nonconsecutive pages for {row['room']}: {pages}")
            entry = ET.SubElement(root,S+'assignment',id=row['room'],book=row['book'],
                          sha256=row['sha256'],opening=str(row['opening']),
                          first=str(min(pages)),last=str(max(pages)))
            if min(pages) in BLANK_STARTS.get(row['book'], set()):
                entry.set('excludeFirst','Assignment heading and page number only')
            if max(pages) in BLANK_ENDS.get(row['book'], set()):
                entry.set('excludeLast', 'Marked blank' if (row['book'],max(pages))==('23176983',592) else 'Assignment heading and page number only')
    return xml(root)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    dest=ROOT/'assets/sources/assignments.xml'
    result=build()
    if args.check:
        if dest.read_text()!=result:
            parser.error('Stale assignment index')
    else:
        dest.write_text(result)
    print(dest)
