#!/usr/bin/env python3
# /// script
# dependencies = ["pypdfium2==5.15.2"]
# ///
"""Index published source uses by catalog book and physical PDF page."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import catalog
import publish
from compiler.source_index import resources


def report(base, tranche=None, course=None, scan=False):
    courses = catalog.read(base/'catalogs/math.xml')['courses']
    books = {b['id']: b for c in courses for b in c['books']}
    by_url = {b['url']: bid for bid, b in books.items()}
    _, workbooks, practice, _ = publish.edition(base, publish.ROOM_ALLOWLIST)
    scopes, links = resources(base, courses, practice)
    if tranche and tranche not in scopes:
        raise ValueError(f'No reviewed page boundaries for {tranche}')
    selected = tranche.split('-')[0] if tranche else course
    if selected and not any(c['id']==selected for c in courses):
        raise ValueError(f'Unknown course {selected}')
    openings = {}
    for c in courses:
        if selected and c['id']!=selected:
            continue
        for book in c['books']:
            for lesson in book['lessons']:
                topic = c['id']+'-'+lesson['topic']
                if not tranche or tranche==topic:
                    anchor = (book['id'], int(lesson['page']))
                    openings[anchor] = dict(book=anchor[0], page=anchor[1], tranche=topic,
                                            title=lesson['title'], rooms=[])
    uses = defaultdict(list)

    def record(bid, page, kind, target, label, audience):
        if not 1 <= page <= int(books[bid]['pages']):
            raise ValueError(f'Invalid page {bid}/{page} in {target}')
        uses[bid, page].append(dict(kind=kind, target=target, label=label, audience=audience))

    for name, book in workbooks.items():
        if book.get('textbook'):
            continue
        for key, room in book['rooms'].items():
            if 'url' not in room:
                continue
            bid = by_url.get(room['url'])
            target = f'{name}/{key}'
            if not bid or room.get('sha256', books[bid]['sha256']) != books[bid]['sha256']:
                raise ValueError(f'Unknown source edition for {target}')
            kind = 'assignment' if room.get('sourcePDF') else 'referenced' if room.get('placeholder') else 'native'
            anchor = (bid, room.get('opening', room['page']))
            if anchor in openings and kind!='referenced':
                openings[anchor]['rooms'].append(target)
            record(bid, room['page'], kind, target, room['title'], 'learner')
            for item in room.get('assignment', []):
                record(bid, item['page'], 'assignment', target, 'Bluebonnet assignment', 'learner')
            for skip in room.get('excludedPages', []):
                record(bid, skip['page'], 'excluded', target, skip['reason'], 'excluded')
            if room.get('reflection'):
                record(bid, room['reflection'], 'referenced', target, 'Skill reference', 'teacher')
    for name, entries in links.items():
        for item in entries:
            kind = 'excluded' if item['audience']=='excluded' else 'referenced'
            target = name + ('/'+item['room'] if item['room'] else '')
            for page in range(item['first'], item['last']+1):
                record(item['book'], page, kind, target, item['label'], item['audience'])

    rows = []
    reverse = defaultdict(list)
    selected_books = {b['id'] for c in courses if not selected or c['id']==selected for b in c['books']}
    for bid, book in books.items():
        if bid not in selected_books:
            continue
        for page in range(1, int(book['pages'])+1):
            if tranche and (bid, page) not in scopes[tranche]:
                continue
            refs = uses.get((bid, page), [])
            for ref in refs:
                reverse[ref['target']].append(dict(book=bid, page=page, **ref))
            kinds = {ref['kind'] for ref in refs}
            if 'excluded' in kinds and len(kinds)>1:
                raise ValueError(f'Excluded page also used: {bid}/{page}')
            status = next((k for k in ('native','assignment','referenced','excluded') if k in kinds),
                          'unaccounted')
            rows.append(dict(book=bid, page=page, status=status, uses=refs))
    ids = {row['book'] for row in rows}
    sources = {bid: {k:b[k] for k in ('name','url','sha256','pages')}
               for bid,b in books.items() if bid in ids}
    result = dict(tranche=tranche, course=selected, books=sources,
                  counts=Counter(r['status'] for r in rows), pages=rows,
                  targets=reverse, lessons=list(openings.values()))
    if scan:
        from compiler.assignments import inventory, compare
        from compiler.embedded import CACHE
        if not selected:
            raise ValueError('Choose --course or --tranche for the assignment scan')
        published = {room for lesson in openings.values() for room in lesson['rooms']}
        scans = [s for s in inventory(base, selected, CACHE, tranche, include_native=True) if s['room'] in published]
        expected = {f'{name}/{key}' for name, book in workbooks.items()
                    for key,room in book['rooms'].items() if f'{name}/{key}' in published
                    and ('assignment' in room or 'sourcePDF' in room or 'legacy' in room)}
        if expected != {s['room'] for s in scans}:
            raise ValueError('Published assignments and scanned worksheet inventory disagree')
        if not scans:
            raise ValueError('No published assignments to scan')
        result['assignments'] = compare(rows, scans)
    return result


def assignment_gaps(result, learner=True):
    return any(a['header']!='matched' or a['missing'] or (learner and a['linked'])
               for a in result.get('assignments', []))


def gaps(result, learner=False):
    if result['counts'].get('unaccounted') or any(not l['rooms'] for l in result['lessons']):
        return True
    return assignment_gaps(result, learner)


def lookup(result, room=None, page=None):
    """Readable evidence in either direction, retaining overlapping uses."""
    if page:
        for entry in result['pages']:
            if page == f"{entry['book']}/{entry['page']}":
                yield f"{page} · {entry['status']}"
                for ref in entry['uses']:
                    yield f"  {ref['target']} · {ref['kind']} · {ref['audience']} · {ref['label']}"
                return
        raise ValueError(f'Page outside report: {page}')
    if room:
        if room not in result['targets']:
            raise ValueError(f'No catalog references for {room} in report')
        groups = defaultdict(list)
        for target in (room.split('/')[0], room) if '/' in room else (room,):
            for ref in result['targets'].get(target, []):
                if target != room and ref['kind']=='excluded':
                    continue
                key = (ref['book'], ref['kind'], ref['audience'], ref['label'])
                groups[key].append(ref['page'])
        for (bid, kind, audience, label), numbers in groups.items():
            spans = []
            for n in sorted(set(numbers)):
                if spans and n == spans[-1][1]+1:
                    spans[-1][1] = n
                else:
                    spans.append([n,n])
            pages = ', '.join(str(a) if a==b else f'{a}–{b}' for a,b in spans)
            yield f'{bid}/{pages} · {kind} · {audience} · {label}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--tranche')
    group.add_argument('--course')
    query = parser.add_mutually_exclusive_group()
    query.add_argument('--room', metavar='WORKBOOK/ROOM')
    query.add_argument('--page', metavar='BOOK/PAGE')
    parser.add_argument('--scan', action='store_true', help='Check cached assignment PDFs')
    parser.add_argument('--require-learner', action='store_true',
                        help='Scan and fail if assignment pages are only linked')
    parser.add_argument('--check-assignments', action='store_true',
                        help='Require learner coverage of assignments independently of other source pages')
    parser.add_argument('--strict', action='store_true', help='Fail on unaccounted pages')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    args.scan = args.scan or args.check_assignments
    if args.scan or args.require_learner:
        from importlib.util import find_spec
        if find_spec('pypdfium2') is None:
            import subprocess
            return subprocess.call(['uv', 'run', '--script', __file__, *sys.argv[1:]])
    try:
        result = report(ROOT/'assets', args.tranche, args.course, args.scan or args.require_learner)
        evidence = list(lookup(result, args.room, args.page))
    except (ValueError, OSError, ImportError) as error:
        parser.error(str(error))
    suffix = '.scan.json' if 'assignments' in result else '.json'
    dest = args.output or ROOT/'.runtime'/'coverage'/((args.tranche or args.course or 'all')+suffix)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    print(f"{len(result['books'])} books · {len(result['pages'])} PDF pages")
    print(' · '.join(f'{n} {k}' for k,n in result['counts'].items()))
    lessons = result['lessons']
    print(f"{sum(bool(l['rooms']) for l in lessons)}/{len(lessons)} lesson openings have published practice")
    if 'assignments' in result:
        checks = result['assignments']
        for field in ('learner','linked','excluded','missing'):
            print(f"{field}: {sum(len(a[field]) for a in checks)} assignment pages")
        for a in checks:
            if a['header']!='matched' or a['missing'] or (args.tranche and a['linked']):
                print(a['room'], a['header'], 'linked', a['linked'], 'missing', a['missing'])
    if args.tranche:
        for bid, book in result['books'].items():
            print(book['name'])
            for row in result['pages']:
                if row['book']==bid and row['status']=='unaccounted':
                    print(f"  Missing PDF page {row['page']}")
    for line in evidence:
        print(line)
    print(dest)
    if args.check_assignments and assignment_gaps(result):
        return 1
    return int((args.strict or args.require_learner) and gaps(result, args.require_learner))


if __name__ == '__main__':
    sys.exit(main())
