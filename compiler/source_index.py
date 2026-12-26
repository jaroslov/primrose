"""Reviewed source ranges shared by the map publisher and coverage checker."""
import xml.etree.ElementTree as ET

S = '{urn:primrose:source:1}'


def bounds(node, minimum, maximum):
    first, last = int(node.attrib['first']), int(node.attrib['last'])
    if not minimum <= first <= last <= maximum:
        raise ValueError(f'Invalid source pages {first}–{last} within {minimum}–{maximum}')
    return first, last


def resources(base, courses, workbooks):
    books = {b['id']: (c['id'], b) for c in courses for b in c['books']}
    scopes, links = {}, {}
    for path in sorted((base/'sources').glob('*.xml')):
        root = ET.parse(path).getroot()
        if root.tag != S+'coverage':
            continue
        name = path.stem
        tranche = root.attrib['tranche']
        if name not in workbooks or workbooks[name].get('tranche') != tranche:
            raise ValueError(f'{path}: missing published workbook for {tranche}')
        pages = scopes.setdefault(tranche, set())
        links[name] = []
        for scope in root.findall(S+'scope'):
            bid = scope.attrib['book']
            if bid not in books or not tranche.startswith(books[bid][0]+'-'):
                raise ValueError(f'{path}: invalid book {bid}')
            book = books[bid][1]
            lo, hi = bounds(scope, 1, int(book['pages']))
            pages.update((bid, n) for n in range(lo, hi+1))
            for entry in scope:
                first, last = bounds(entry, lo, hi)
                label = (entry.text or '').strip()
                room = entry.get('room')
                audience = entry.get('audience')
                if entry.tag == S+'exclude':
                    audience = 'excluded'
                elif entry.tag != S+'range' or audience not in ('teacher','parent','both'):
                    raise ValueError(f'{path}: invalid audience or element')
                if not label or room is not None and room not in workbooks[name]['rooms']:
                    raise ValueError(f'{path}: missing description or invalid room {room}')
                links[name].append(dict(book=bid, url=book['url'], first=first, last=last,
                                        label=label, room=room, audience=audience))
    return scopes, links


def assignment_runs(base):
    """Resolve student-only page runs against their exact edition and lesson."""
    path = base/'sources/assignments.xml'
    if not path.exists():
        return
    import catalog
    courses = catalog.read(base/'catalogs/math.xml')['courses']
    books = {b['id']: b for c in courses for b in c['books']}
    root = ET.parse(path).getroot()
    if root.tag != S+'assignments':
        raise ValueError('Invalid assignment index')
    seen = set()
    for row in root:
        target = row.attrib['id']
        book = books.get(row.get('book'))
        if row.tag!=S+'assignment' or target in seen or target.count('/')!=1:
            raise ValueError(f'Invalid or repeated assignment {target}')
        seen.add(target)
        if not book or '-Student-' not in book['name'] or book['sha256']!=row.get('sha256'):
            raise ValueError(f'Check student edition for {target}')
        opening = int(row.attrib['opening'])
        starts = [int(l['page']) for l in book['lessons']]
        if opening not in starts:
            raise ValueError(f'Unknown lesson for {target}')
        end = min((n for n in starts if n>opening), default=int(book['pages'])+1)
        first,last = bounds(row,opening,end-1)
        exclusions = {}
        for attr, page in [('excludeFirst', first), ('excludeLast', last)]:
            if attr in row.attrib:
                reason = row.get(attr).strip()
                if not reason:
                    raise ValueError(f'Missing exclusion reason for {target}')
                exclusions[page] = reason
        pages = range(first + (first in exclusions), last + 1 - (last in exclusions))
        if not pages:
            raise ValueError(f'Empty assignment for {target}')
        yield target,book,opening,pages,exclusions
