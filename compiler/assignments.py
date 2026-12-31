"""Find assignment headers within catalog lesson boundaries, using verified PDFs."""
from contextlib import closing
import hashlib
import re

import catalog
import tranches

HEADER = re.compile(r'MODULE\s+(\d+)\s*•\s*TOPIC\s+(\d+)\s*•\s*LESSON\s+(\d+)\s+ASSIGNMENT\b')


def assignment(text, topic, lesson):
    # Some student PDFs duplicate the individual heading labels in the text layer.
    line = re.sub(r'\b((?:MODULE|TOPIC|LESSON) \d+) \1\b', r'\1', ' '.join(text.split()))
    match = HEADER.search(line)
    return bool(match and match.groups() == (*re.findall(r'\d+', topic), lesson))


# Geometry volume 1 prints the Module 1 Topic 1 Lesson 1 running head on
# two unrelated assignment continuations. Limit corrections to the verified edition.
CORRECTIONS = {
    'a24067e7c849177deca8739d2043a10c2c39605e1d855fac81c6eed07954d9c4': {
        80: ('m1t1','2'), 561: ('m2t2','1'),
    }
}


def inventory(base, course, cache, tranche=None, include_native=False):
    import pypdfium2 as pdf
    data = catalog.read(base/'catalogs/math.xml')
    books = {b['id']:b for c in data['courses'] if c['id']==course for b in c['books']}
    if not books:
        raise ValueError(f'Unknown course {course}')
    rows = [r for group in tranches.plan(base).values() for r in group
            if (not tranche or r['tranche']==tranche) and r['book_id'] in books and (r['status']=='embedded' or (include_native and r['status']=='native'))]
    for bid, book in books.items():
        selected = [r for r in rows if r['book_id']==bid]
        if not selected:
            continue
        path = cache/(bid+'.pdf')
        if hashlib.sha256(path.read_bytes()).hexdigest() != book['sha256']:
            raise ValueError(f'Wrong source edition: {path}')
        openings = sorted(int(l['page']) for l in book['lessons'])
        with pdf.PdfDocument(path) as doc:
            for row in selected:
                end = next((n for n in openings if n>row['opening']), len(doc)+1)
                pages = []
                for n in range(row['opening'], end):
                    with closing(doc[n-1]) as page, closing(page.get_textpage()) as text:
                        correction = CORRECTIONS.get(book['sha256'], {}).get(n)
                        if correction == (row['topic'],row['lesson']) or assignment(
                                text.get_text_range(), row['topic'], row['lesson']):
                            pages.append(n)
                embedded = int(row['exercise_pages']) if row['exercise_pages'] else None
                yield dict(room=row['rooms'], tranche=row['tranche'],
                           book=bid,
                           sha256=book['sha256'], opening=row['opening'], embedded=embedded,
                           other_assignment_pages=' '.join(str(n) for n in pages if n!=embedded),
                           check='matched' if pages and (embedded is None or embedded in pages) else 'review',
                           title=row['title'])


def compare(rows, scans):
    """Separate direct learner use from contextual links, missing pages and exclusions."""
    index = {(r['book'], r['page']):r for r in rows}
    checks = []
    for scan in scans:
        room, bid = scan['room'], scan['book']
        pages = [int(n) for n in scan['other_assignment_pages'].split()]
        if scan['check']=='matched' and scan['embedded'] is not None:
            pages.append(scan['embedded'])
        result = dict(room=room, book=bid, embedded=scan['embedded'],
                      header=scan['check'], learner=[], linked=[], excluded=[], missing=[])
        for page in sorted(pages):
            row = index.get((bid, page), {})
            refs = [r for r in row.get('uses', []) if r['target']==room]
            if any(r['audience']=='learner' and r['kind'] in ('native','assignment','embedded') for r in refs):
                bucket = 'learner'
            elif row.get('status')=='excluded':
                bucket = 'excluded'
            elif any(r['kind']=='referenced' for r in refs):
                bucket = 'linked'
            else:
                bucket = 'missing'
            result[bucket].append(page)
        checks.append(result)
    return checks
