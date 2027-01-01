"""Generate the Primrose room map and workbooks from reviewed XML assets."""
import argparse
from html import escape
import json
from pathlib import Path
import re
import warnings
import subprocess

from compiler import earth, worldhistory, civics, chemistry, sentence, precalculus, writing, unt, bayou, history, earnest, matter, motion, language_arts
from graph import compile_graph, read_nodes
from compiler.embedded import source_page
from compiler.translations import compile_translations
from compiler.math_languages import localize
from string import Template
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
W = '{urn:primrose:worksheet:1}'
C = '{urn:primrose:curriculum:1}'
S = '{urn:primrose:source:1}'
SECONDARY = Path('curricula/bluebonnet-secondary')
# Complete topics in teaching order. Individual pilot rooms remain selectable below.
TRANCHES = (
    '6-m1t1', '6-m1t2', '6-m1t3', '6-m2t1', '6-m2t2', '6-m2t3', '6-m3t1',
    '6-m3t2', '6-m4t1', '6-m4t2', '6-m4t3', '6-m4t4', '6-m5t1', '6-m5t2',
    '7-m1t1', '7-m1t2', '7-m1t3', '7-m2t1', '7-m2t2', '7-m3t1', '7-m3t2',
    '7-m3t3', '7-m4t1', '7-m4t2', '7-m4t3', '7-m5t1', '7-m5t2',
    '8-m1t1', '8-m1t2', '8-m1t3', '8-m2t1', '8-m2t2', '8-m3t1', '8-m3t2',
    '8-m4t1', '8-m4t2', '8-m5t1', '8-m5t2', '8-m5t3', '8-m5t4',
    'AlgI-m1t1', 'AlgI-m1t2', 'AlgI-m2t1', 'AlgI-m2t2', 'AlgI-m3t1', 'AlgI-m3t2',
    'AlgI-m4t1', 'AlgI-m4t2', 'AlgI-m5t1', 'AlgI-m5t2', 'AlgI-m5t3',
    'Geometry-m1t1', 'Geometry-m1t2', 'Geometry-m1t3', 'Geometry-m1t4',
    'Geometry-m2t1', 'Geometry-m2t2', 'Geometry-m2t3', 'Geometry-m3t1', 'Geometry-m3t2',
    'Geometry-m4t1', 'Geometry-m4t2', 'Geometry-m5t1', 'Geometry-m5t2',
    'AlgII-m1t1', 'AlgII-m1t2', 'AlgII-m2t1', 'AlgII-m2t2', 'AlgII-m3t1', 'AlgII-m3t2',
    'AlgII-m3t3', 'AlgII-m4t1', 'AlgII-m4t2', 'AlgII-m4t3', 'AlgII-m5t1', 'AlgII-m5t2',
)
ROOM_ALLOWLIST = {
    **dict.fromkeys(precalculus.BOOKS),
    **dict.fromkeys(writing.BOOKS),
    'calculus': None, 'integration': None, 'grammar': None, 'diagrams': None, 'punctuation': None,
    'strategy': None, 'setup': None, 'execute': None,
    **dict.fromkeys(history.COURSES),
    unt.COURSE: None, bayou.COURSE: None, earnest.COURSE: None, matter.COURSE: None, chemistry.COURSE: None, civics.COURSE: None, worldhistory.COURSE: None, earth.COURSE: None, motion.COURSE: None,
    'addition': {'small', 'ten', 'bridge'},
    'ratios': {'start', 'scale', 'table', 'lines', 'graph', 'transfer', 'compare'},
    'equations': {'add', 'multiply', 'twostep', 'balance', 'classify'},
}
COURSE_PAGES = {
    'addition': ('Foundations', 'Addition', 'index.html'),
    'ratios': ('Grade 6', 'Equivalent ratios', 'ratios.html'),
    'equations': ('Grades 6–8', 'Equations', 'equations.html'),
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def one(node, tag):
    matches = node.findall(tag)
    require(len(matches) == 1, f'{node.get("id",node.tag)}: expected exactly one {tag}')
    return matches[0]


def text(node):
    require(not len(node) and (node.text or '').strip(), f'Expected plain text in {node.tag}')
    return node.text


def ids(node, field):
    values = node.attrib[field].split()
    require(len(values) == len(set(values)), f'Duplicate {field} reference: {values}')
    return values


def series(parent, tag, key, start, count):
    rows = parent.findall(tag)
    indexed = {r.attrib[key]: r for r in rows}
    expected = [str(i) for i in range(start,start+count)]
    require(len(rows) == count and set(indexed) == set(expected),
            f'{tag}: missing or duplicate {key}, expected {expected}')
    return [indexed[k] for k in expected]


def guidance(course):
    fields = ['completion']
    if course.get('id') == 'addition':
        fields.append('grading')
    else:
        fields.extend(['teacher','parent','goal','activity','hint'])
        if course.get('id') == 'ratios':
            fields.extend(['scope','transfer','foundation'])
    group = one(course,C+'guidance')
    return {key:text(one(group,C+key)) for key in fields}


def references_in(node, field, rooms):
    keys = ids(node,field)
    require(set(keys) <= set(rooms), f'Unknown room in {field}: {keys}')
    return keys


def legacy_routes(course, name, nodes, allowed):
    # Older editions stored the same edges in both worksheets and the course.
    checks = course.findall(C+'room')
    if allowed is not None:
        checks = [room for room in checks if room.attrib['id'] in allowed]
        require(set(nodes) == allowed, f'{name}: missing allowed worksheets {sorted(allowed - set(nodes))}')
    order = [check.attrib['id'] for check in checks]
    require(len(order) == len(nodes) and set(order) == set(nodes) and order,
            f'{name}: duplicate, missing or unlisted room')
    entry = course.attrib['entry']
    require(entry in nodes, f'{name}: unknown entry {entry}')
    incoming = {key:set() for key in order}
    rooms = {}
    for key, check in zip(order,checks):
        node = nodes[key]
        links = one(node,W+'links')
        record = {}
        for gate in ('pass','repair'):
            targets = ids(links,gate)
            require(targets == ids(check,gate), f'{name}/{key}: {gate} differs from curriculum')
            if gate == 'pass':
                require(targets and ('finish' not in targets or targets == ['finish']),
                        f'{name}/{key}: invalid pass exits')
            for target in targets:
                if gate == 'pass' and target == 'finish':
                    continue
                require(target in nodes and target != key, f'{name}/{key}: invalid target {target}')
                incoming[target].add(key)
            record[gate] = targets
        if name == 'equations':
            record['prerequisites'] = references_in(links, 'prerequisites', nodes)
        rooms[key] = record
    reachable = set()
    queue = [entry]
    while queue:
        key = queue.pop()
        if key not in reachable and key != 'finish':
            reachable.add(key)
            queue.extend(rooms[key]['pass']+rooms[key]['repair'])
    require(reachable == set(nodes), f'{name}: unreachable rooms {set(nodes)-reachable}')
    for key,node in nodes.items():
        require(incoming[key] == set(ids(one(node,W+'links'),'inputs')),
                f'{name}/{key}: input declarations do not match incoming links')
    return rooms


def read_course(base, name, allowed=None):
    course = ET.parse(base/'curricula'/f'{name}.xml').getroot()
    require(course.tag == C+'curriculum' and course.get('id') == name and course.get('version') == '1',
            f'Invalid curriculum {name}')
    nodes = read_nodes(base, name, allowed)
    if any(node.find(W+'gate') is not None for node in nodes.values()):
        require(not course.findall(C+'room') and 'entry' not in course.attrib,
                f'{name}: worksheet gates conflict with legacy course routes')
        graph = compile_graph(name, nodes, base)
        for message in graph['warnings']:
            warnings.warn(message, stacklevel=2)
        course.set('entry', graph['entry'])
        routes = graph['rooms']
    else:
        routes = legacy_routes(course, name, nodes, allowed)

    rooms = {}
    for key, route in routes.items():
        node = nodes[key]
        record = dict(title=text(one(node,W+'title')), example=text(one(node,W+'example')))
        record['pass'] = route['pass']
        record['repair'] = route['repair']
        if route.get('remediation'):
            record['remediation'] = route['remediation']
        work = one(node,W+'work')
        require(work.get('kind') == course.get('kind', name), f'{name}/{key}: unsupported work kind')
        record['parent'] = text(one(node,W+'parent'))
        surface = work.attrib['surface']
        require(surface == 'blank' or (name != 'addition' and surface in ('grid','table')),
                f'{name}/{key}: unsupported answer surface')
        record['surface'] = surface
        if 'paper' in work.attrib:
            require(work.get('paper') in ('dotted','graph','ruled'), f'{name}/{key}: invalid paper')
            record['paperStyle'] = work.get('paper')
        if surface != 'blank':
            for field in ('columns','rows'):
                record[field] = int(work.attrib[field])
                require(1 <= record[field] <= 24, f'{key}: invalid {field}')
        rooms[key] = record

    return course, nodes, rooms, routes


def sentence_image(node):
    return dict(svg=sentence.svg(node.attrib), label=sentence.describe(node.attrib))


def practice_item(item):
    if not len(item):
        return [text(item),item.attrib['answer']]
    require(len(item)==2 and not (item.text or '').strip(),
            'Expected prompt with a single sentence diagram')
    return [text(one(item,W+'prompt')),item.attrib['answer'],None,sentence_image(one(item,W+'diagram'))]


def equations(base, allowed=None, name='equations'):
    course, nodes, rooms, routes = read_course(base,name,allowed)
    require(course.get('entry') == next(iter(rooms)), 'Equation entry must be first')
    metadata = None
    if name == motion.COURSE:
        supplemental, metadata = motion.check(base)
    elif name == earth.COURSE:
        supplemental, metadata = earth.check(base)
    elif name == worldhistory.COURSE:
        supplemental, metadata = worldhistory.check(base)
    elif name == civics.COURSE:
        supplemental, metadata = civics.check(base)
    elif name == chemistry.COURSE:
        supplemental, metadata = chemistry.check(base)
    elif name == matter.COURSE:
        supplemental, metadata = matter.check(base)
    elif name == earnest.COURSE:
        supplemental, metadata = earnest.check(base)
    elif name == unt.COURSE:
        packet, refs = unt.check(base)
        decks = unt.drills(packet['events'])
        manifest = json.loads((base/'sources/unt/archive.json').read_text())
        captures = {doc['url'].split('/')[-1]:doc['capture'] for doc in manifest['documents']}
    elif name == bayou.COURSE:
        supplemental, metadata = bayou.check(base)
    elif name in history.COURSES:
        supplemental, metadata = history.check(base,name)
    for key, room in rooms.items():
        node = nodes[key]
        room['direction'] = text(one(node,W+'direction'))
        room['rubric'] = text(one(node,W+'rubric'))
        require(room['rubric'].count('{answer}') == 1, f'{key}: expected one answer placeholder')
        room['prerequisites'] = routes[key]['prerequisites']
        require(key not in room['prerequisites'], f'{key}: self prerequisite')
        source = one(node,S+('reading' if course.get('textbook') else 'student')).attrib
        if course.get('textbook'):
            diagram = node.find(W+'diagram')
            if diagram is not None:
                room['diagram'] = sentence_image(diagram)
            room.update(generated=True, lesson=source['lesson'], url=source['url'])
            workshop = node.find(W+'writing')
            if workshop is not None:
                levels = {e.attrib['id']:text(e) for e in workshop.findall(W+'level')}
                require(len(levels)==len(workshop) and levels, 'Invalid writing levels')
                room['writing'] = levels
            if 'guide' in source:
                require(source['guide']==f"{name}-{source['lesson'].split()[-1]}", 'Invalid lesson anchor')
                room['reading'] = dict(title=source['lesson'],url='readings.html#'+source['guide'])
            if 'model' in source:
                room['reading'] = dict(title=source['lesson']+' diagram',url='readings.html#'+source['model'])
            if 'segments' in source:
                room['segments'] = ids(one(node,S+'reading'),'segments')
                room['focus'] = source['focus']
            if name == unt.COURSE:
                events = [int(e.attrib['id']) for e in node.findall(S+'reading/'+S+'event')]
                page = refs[events[0]]['reading']
                room['sources'] = [
                    dict(label=f'{role.title()} p. {p}', url=unt.page_url(role,p))
                    for role in ('worksheet','key') for p in sorted({refs[i][role] for i in events})]
                for role in ('reading','worksheet'):
                    capture = captures[unt.FILES[role][0]]
                    for p in sorted({refs[i][role] for i in events}):
                        room['sources'].append(dict(label=f'Archived {role} p. {p}',url=f'{capture}#page={p}'))
                room['practice'] = [decks[f'{field}{page-1}'] for field in ('date','clue','meaning')]
            elif metadata is not None:
                room.update(supplemental[key])
            else:
                require(room['url'].startswith('https://www.gutenberg.org/') or precalculus.source_link(room['url']), f'{key}: invalid reading link')
        else:
            for attr in ('grade','page','reflection'):
                if name == 'equations' or attr == 'page' or attr in source:
                    room[attr] = int(source[attr])
            for attr in ('lesson','url','sha256','license'):
                room[attr] = source[attr]
            require(room['url'].startswith('https://') and room['license'].startswith('https://'),
                    f'{key}: invalid source URL')
        room['requires'] = room.pop('repair')
        count = metadata.get('variants',1) if metadata else (1 if name == unt.COURSE else 12)
        variants = series(one(node,W+'work'), W+'variant','seed',0,count)
        room['sheets'] = [[practice_item(item)
                           for item in series(variant,W+'item','id',1,3)] for variant in variants]
    required = references_in(one(course,C+'mastery'),'required',rooms)
    require(required, 'Missing mastery requirements')
    book = dict(entry=course.attrib['entry'],guidance=guidance(course),required=required,
                version=int(course.attrib['version']),credit=text(one(course,S+'credit')),rooms=rooms)

    if course.get('textbook'):
        book.update(textbook=course.attrib['textbook'], subject=course.attrib['subject'])
        if book['subject']=='Language Arts':
            book.update(language_arts.metadata(course))
    if name == unt.COURSE:
        book['packet'] = dict(index=packet['index'], license=packet['license'],
                              attribution='Adapted from UNT Libraries · '+packet['series']+' · CC BY-NC 4.0')
    elif metadata is not None:
        book['packet'] = metadata
    if name != 'equations':
        book.update(id=name, level=course.attrib['level'], title=course.attrib['title'])
    return book


def practice_page(name, book, base):
    translated = book.get('subject','Math') == 'Math' or (base/'translations'/f'{name}.json').is_file()
    if book.get('textbook'):
        footer = f'  <a id="original">{escape(book["textbook"])}</a> · {escape(book["credit"])}\n'
        if book.get('packet'):
            footer += f'  <a href="{escape(book["packet"]["license"])}">License</a> · <a href="{escape(book["packet"]["index"])}">Original lesson</a>\n'
    else:
        footer = (ROOT/'templates/bluebonnet-credit.html').read_text()
    return Template((ROOT/'templates/practice.html').read_text()).substitute(
        languages='<script src="translations.js"></script>\n<script src="locales.js"></script>\n' if translated else '',
        course=name, title=escape(book['title']), level=escape(book['level']), footer=footer)


def practice_courses(base):
    courses = []
    seen = set()
    for path in sorted((base/'curricula').glob('*.xml')):
        if path.stem in COURSE_PAGES:
            continue
        course = ET.parse(path).getroot()
        require(re.fullmatch('[a-z]+', path.stem) and course.get('kind') in ('equations', 'placeholder'),
                f'Unsupported workbook: {path}')
        tranche = course.get('tranche')
        if tranche:
            require(re.fullmatch(r'[a-zA-Z0-9]+-m[0-9]+t[A-Z0-9]+', tranche), f'Invalid tranche {tranche}')
            require(tranche not in seen, f'Duplicate tranche {tranche}')
            seen.add(tranche)
        courses.append((path.stem, course.get('kind'), tranche))
    def order(row):
        if row[2] in TRANCHES:
            return TRANCHES.index(row[2])
        return len(TRANCHES) + (list(ROOM_ALLOWLIST).index(row[0]) if row[0] in ROOM_ALLOWLIST else len(ROOM_ALLOWLIST))
    return sorted(courses,key=order)


def remedy_page(path):
    node = ET.parse(path).getroot()
    require(node.tag == W+'worksheet' and node.get('id') == path.stem and
            re.fullmatch('[a-z]+', path.stem), f'Invalid supporting worksheet {path}')
    items = series(node, W+'item', 'id', 1, 3)
    template = Template((ROOT/'templates/remedy.html').read_text())
    return template.substitute(title=escape(text(one(node,W+'title'))),
                               example=escape(text(one(node,W+'example'))),
                               tasks=''.join(f'<li>{escape(text(item))}</li>' for item in items),
                               answers=' · '.join(escape(item.attrib['answer']) for item in items))


def placeholder(base, name, allowed=None):
    import catalog
    course = ET.parse(base/'curricula'/f'{name}.xml').getroot()
    require(course.tag == C+'curriculum' and course.get('id') == name and
            course.get('version') == '1', f'Invalid placeholder course {name}')
    nodes = read_nodes(base, name, allowed)
    graph = compile_graph(name, nodes, base)
    data = catalog.read(base/'catalogs/math.xml')
    lessons = {}
    for group in data['courses']:
        for book in group['books']:
            for lesson in book['lessons']:
                anchor = (book['id'], lesson['page'])
                require(anchor not in lessons, f'Ambiguous lesson {anchor}')
                lessons[anchor] = (book, lesson, group['id']+'-'+lesson['topic'])

    entry = graph['entry']
    require(next(iter(graph['rooms'])) == entry, f'{name}: entry must be first')
    tranche = course.get('tranche')
    anchors = set()
    rooms = {}
    for key, route in graph['rooms'].items():
        node = nodes[key]
        ref = one(node, S+'student')
        work = one(node, W+'work')
        native = work.get('kind') == 'native'
        require(work.get('kind') == 'placeholder' or (native and node.find(W+'variants') is not None),
                f'{name}/{key}: expected source worksheet or native sets')
        anchor = (ref.attrib['book'], ref.attrib['page'])
        require(anchor in lessons and anchor not in anchors, f'{name}/{key}: missing or repeated lesson')
        anchors.add(anchor)
        book, lesson, source_topic = lessons[anchor]
        title = text(one(node, W+'title'))
        if not native and not ref.get('exercise'):
            require(len(nodes) == 1 and not tranche, f'{name}/{key}: missing assignment page')
            return authoring_request(course, key, title, work, book, lesson)
        require(not tranche or tranche == source_topic, f'{name}/{key}: outside {tranche}')
        room = dict(title=title, page=int(lesson['page']), opening=int(lesson['page']),
                    url=book['url'], lesson=lesson['title'],
                    license='https://creativecommons.org/licenses/by-nc/4.0/',
                    example=text(one(work,W+'objective')), parent=text(one(work,W+'probe')),
                    prerequisites=route['prerequisites'], requires=route['repair'], surface='blank',
                    remediation=route['remediation'])
        if not native:
            source, page_number = source_page(base, ref)
            items = series(work, W+'item', 'id', 1, 3)
            room.update(page=page_number, sourcePDF=source['url']+'#page='+str(page_number),
                        sha256=source['sha256'], pageCount=int(source['pages']),
                        sheets=[[[text(item), item.attrib['answer']] for item in items]])
        room['pass'] = route['pass']
        variants = node.find(W+'variants')
        if variants is not None:
            from compiler.cartesian import read_sets
            if not native:
                room['legacy'] = dict(sourcePDF=room.pop('sourcePDF'), sheets=room['sheets'])
            room.update(generated=True, sheets=read_sets(variants), direction=variants.attrib['direction'],
                        rubric='Check the reasoning and result. {answer}')
        rooms[key] = room
    if tranche:
        expected = {anchor for anchor, (_, _, topic) in lessons.items() if topic == tranche}
        # A topic may already have native rooms in a cross-grade workbook.
        for workbook, keys in ROOM_ALLOWLIST.items():
            for room_id in keys or ():
                ref = ET.parse(base/'worksheets'/workbook/(room_id+'.xml')).find(S+'student')
                if ref is None:
                    continue
                for anchor in expected:
                    if lessons[anchor][0]['url'] == ref.get('url') and anchor[1] == ref.get('page'):
                        require(anchor not in anchors, f'Duplicate lesson {anchor}')
                        anchors.add(anchor)
        require(anchors == expected, f'{tranche}: missing lesson openings {sorted(expected-anchors)}')
    page = practice_page(name, course.attrib, base)
    if len(rooms) == 1 and course.find(C+'guidance') is None:
        notes = dict(completion='Source worksheet complete.', teacher=room['example'],
                     parent=title, goal=room['example'], activity=room['parent'],
                     hint=text(one(work,W+'diagnostic')))
    else:
        notes = guidance(course)
    credit = text(one(course, S+'credit'))
    return dict(id=name, title=course.attrib['title'], level=course.attrib['level'], entry=entry,
                rooms=rooms, version=1, required=list(rooms), guidance=notes, credit=credit), page


def authoring_request(course, key, title, work, book, lesson):
    name = course.attrib['id']
    fields = {field: text(one(work, W+field)) for field in
              ('question', 'example', 'prompt', 'probe', 'objective', 'diagnostic', 'constraints')}
    fields.update(id=f'{name}/{key}', name=name, title=title, level=course.attrib['level'],
                  course=course.attrib['title'], sourceTitle=lesson['title'], book=book['name'],
                  topic=lesson['topic'], number=lesson['number'], page=lesson['page'],
                  url=book['url'], digest=book['sha256'])
    template = Template((ROOT/'templates/placeholder.html').read_text())
    page = template.substitute({k: escape(v) for k,v in fields.items()})
    room = dict(title=title, page=int(lesson['page']), url=book['url'], placeholder=True)
    return dict(title=course.attrib['title'], level=course.attrib['level'], entry=key,
                rooms={key:room}, placeholder=True), page


def references(base, ref):
    require(ref == 'ratios','Unsupported source reference')
    node = ET.parse(base/'sources'/f'{ref}.xml').getroot()
    require(node.tag == S+'references' and node.get('id') == ref, 'Invalid ratio references')
    data = dict(base=node.attrib['base'],license=node.attrib['license'],credit=text(one(node,S+'credit')))
    require(data['base'].startswith('https://') and data['license'].startswith('https://'),
            'Invalid ratio reference URL')
    data['lessons'] = [dict(title=text(row),student=int(row.attrib['student']),
                            teacher=int(row.attrib['teacher']))
                       for row in series(node,S+'lesson','id',1,6)]
    for role in ('student','teacher','family'):
        data[role] = int(one(node,S+role).attrib['page'])
    return data


def ratios(base, allowed=None):
    course,nodes,rooms,_ = read_course(base,'ratios',allowed)
    source = references(base,one(course,S+'references').attrib['ref'])
    pairs = [[int(p.attrib['a']),int(p.attrib['b'])] for p in course.findall(C+'pair')]
    require(len(pairs) >= 2 and all(a>0 and b>0 and a!=b for a,b in pairs), 'Invalid ratio pairs')
    for key,room in rooms.items():
        node = nodes[key]
        room['objective'] = text(one(node,W+'objective'))
        room['drawing'] = node.findtext(W+'drawing','')
        work = one(node,W+'work')
        room['teacher'] = text(one(node,W+'teacher'))
        room['preview'] = references_in(work,'preview',rooms)
        room['illustration'] = work.get('illustration','')
        require(room['illustration'] in ('','ratioPlot'), f'{key}: unknown illustration')
        room['model'] = {'yes':True,'no':False}[work.attrib['model']]
        room['factor'] = int(work.attrib['factor'])
        room['items'] = [[text(item),item.attrib['rubric']] for item in series(work,W+'item','id',1,3)]
        for prompt,_ in room['items']:
            plain = re.sub(r'\{[ab](?:PlusOne|PlusThree|Double|Triple|Quad|Five)?\}', '', prompt)
            require('{' not in plain and '}' not in plain, f'{key}: invalid ratio placeholder')
    checkpoint = one(course,C+'mastery').attrib['checkpoint']
    require(checkpoint in rooms and not rooms[checkpoint]['model'], 'Invalid transfer checkpoint')
    require(course.get('entry') == next(iter(rooms)), 'Ratio entry must be first')
    return source, dict(guidance=guidance(course),checkpoint=checkpoint,entry=course.attrib['entry'],pairs=pairs,rooms=rooms)


def addition(base, allowed=None):
    course,nodes,rooms,_ = read_course(base,'addition',allowed)
    for key,room in rooms.items():
        work = one(nodes[key],W+'work')
        low,high = int(work.attrib['minimum']),int(work.attrib['maximum'])
        require(sum(low<=a+b<=high for a in range(1,10) for b in range(1,10)) >= 6,
                f'{key}: insufficient distinct sums')
        room.update(minimum=low,maximum=high)
        forward,back = room.pop('pass'),room.pop('repair')
        require(len(forward)==1 and len(back)<=1,'Addition supports a single next and review room')
        if forward != ['finish']:
            room['next'] = forward[0]
        if back:
            room['back'] = back[0]
    return dict(guidance=guidance(course),entry=course.attrib['entry'],rooms=rooms)


def script(name, value):
    payload = json.dumps(value,indent=2,ensure_ascii=False)
    return f'// Published from assets/ by publish.py\nconst {name} = {payload};\n'


def language_tree(books, branches):
    """Render populated paths only. A shared advanced course appears just once."""
    def group(title, attr, courses, children=None):
        count = sum(len(books[name]['rooms']) for name in courses)
        if not count:
            return ''
        if children is None:
            content = '\n'.join(html for name in courses for _,html in branches[name])
            body = f'<div class="topics">{content}</div>'
        else:
            body = ''.join(children)
        label = escape(title)
        detail = f'{count} room' + ('s' if count!=1 else '')
        return (f'<details {"open " if children is not None else ""}class="level" {attr} data-level="{label}">'
                f'<summary>{label} <span>{detail}</span></summary>{body}</details>')

    for target,language in language_arts.compile_paths(books).items():
        paths = language['foundations']
        foundation = [name for path in paths.values() for name in path['courses']]
        advanced = language['advanced']['courses']
        entries = [group(path['title'],f'data-pathway="{key}"',path['courses'])
                   for key,path in paths.items()]
        stages = [group('Foundations','data-stage="foundations"',foundation,entries),
                  group('Advanced','data-stage="advanced"',advanced)]
        if foundation or advanced:
            yield group(language['title'],f'data-target="{target}"',foundation+advanced,stages)


def room_map(books):
    template = Template((ROOT/'templates/map.html').read_text())
    levels = {name: {} for name in ('Foundations', 'Grade 6', 'Grade 7', 'Grade 8',
                                    'Algebra 1', 'Geometry', 'Algebra 2', 'Precalculus')}
    counts = {}
    subjects = {}
    language_courses = {}
    for name, book in books.items():
        if name in COURSE_PAGES:
            level, title, url = COURSE_PAGES[name]
        else:
            level, title, url = book['level'], book['title'], name+'.html'
        database = ''
        if name != 'addition' and not book.get('placeholder'):
            database = f' data-db="primer.{name}.v{book.get("version", 1)}"'
        groups = {}
        for key, room in book['rooms'].items():
            grade = 'Grade '+str(room['grade']) if room.get('grade') else level
            groups.setdefault(grade, []).append((key, room))
        for grade, rooms in groups.items():
            subject = book.get('subject', 'Math')
            if subject != 'Language Arts':
                require(subject in ('Math', 'Social Studies', 'Science') and subjects.setdefault(grade,subject)==subject,
                        f'Invalid or inconsistent subject for {grade}')
                counts[grade] = counts.get(grade, 0) + len(rooms)
            module = ''
            heading = level
            if book.get('tranche'):
                module, topic = book['tranche'].split('-m')[1].split('t')
                heading = f'Topic {topic}'
            elif name == 'equations' or grade in ('Grade 8', 'Algebra 1'):
                lesson = re.fullmatch(r'g\d+m(\d+)t(\d+)l\d+', rooms[0][1].get('lesson',''))
                if lesson:
                    module, topic = lesson.groups()
                    heading = f'Topic {topic}'
            if subject == 'Language Arts':
                branches = language_courses.setdefault(name, [])
            else:
                branches = levels.setdefault(grade, {}).setdefault(module, [])
            ident = name if grade == next(reversed(groups)) else name+'-'+grade.replace(' ', '').lower()
            children = '\n'.join(
                f'''      <details class="room" data-key="{key}" data-level="{escape(grade)}">
        <summary>{escape(room['title'])}<span class="status"></span></summary>
        <div class="content"></div>
      </details>''' for key, room in rooms)
            index = ''
            if book.get('packet'):
                index = f'<a href="{escape(book["packet"]["index"])}">Original lesson</a>'
            elif book.get('textbook'):
                anchor = {'grammar':'graded', 'diagrams':'graded', 'punctuation':'century'}.get(name, name if name in precalculus.BOOKS or name in writing.BOOKS else 'thompson')
                index = f'<a href="readings.html#{anchor}">Reading index</a>'
            branches.append((title, f'''    <details class="branch" id="{ident}" data-course="{name}"{database}>
      <summary><small>{escape(heading)}</small><b>{escape(title)}</b><div class="progress">{len(rooms)} room{"s" if len(rooms)!=1 else ""}</div></summary>
      <div class="line"><a class="resume" href="{url}">Start course</a><a class="reports" href="{url}"></a>{index}</div>
{children}
    </details>'''))
    math, social, science = [], [], []
    language = language_tree(books, language_courses)
    for level, modules in levels.items():
        branches = {'Social Studies': social, 'Science': science}.get(subjects.get(level), math)
        attrs = f'class="level" data-level="{escape(level)}"'
        if not modules:
            branches.append(f'<div {attrs}>{escape(level)} <span>Planned</span></div>')
            continue
        sections = []
        for number, topics in sorted(modules.items(), key=lambda item: int(item[0] or 0)):
            labels = ', '.join(escape(title) for title, _ in topics)
            row = '<div class="topics">' + '\n'.join(html for _, html in topics) + '</div>'
            if number:
                row = (f'<details class="module" data-module="{number}">'
                       f'<summary>Module {number} <span>{labels}</span></summary>{row}</details>')
            sections.append(row)
        count = counts[level]
        detail = f'{len(modules)} modules · ' if all(modules) else ''
        detail += f'{count} room' + ('s' if count != 1 else '')
        branches.append(f'<details {attrs}><summary>{escape(level)} <span>{detail}</span></summary>'
                        + '\n'.join(sections) + '</details>')
    total = sum(len(book['rooms']) for book in books.values())
    return template.substitute(count=f'{total} rooms',
                               branches='\n'.join(math), language='\n'.join(language), social='\n'.join(social),
                               science='\n'.join(science))


def edition(base, allowlist=None):
    # Merge review validates the entire edition, including unpublished rooms.
    allowed = allowlist if allowlist is not None else {}
    source, ratio_book = ratios(base, allowed.get('ratios'))
    books = {
        'addition': addition(base, allowed.get('addition')),
        'ratios': ratio_book,
        'equations': equations(base, allowed.get('equations')),
    }
    practice = {}
    pages = {f'remedy-{path.stem}.html': remedy_page(path)
             for path in sorted((base/'remediation').glob('*.xml'))}
    for name, kind, tranche in practice_courses(base):
        if allowlist is not None and name not in allowed and tranche not in TRANCHES:
            continue
        selected = None if tranche in TRANCHES else allowed.get(name)
        if kind == 'placeholder':
            book, pages[name+'.html'] = placeholder(base, name, selected)
            if tranche:
                book['tranche'] = tranche
            books[name] = practice[name] = book
            continue
        book = equations(base, selected, name)
        if tranche:
            book['tranche'] = tranche
        books[name] = practice[name] = book
        pages[name+'.html'] = practice_page(name, book, base)
    from compiler.source_index import assignment_runs
    for target,source_book,opening,numbers,exclusions in assignment_runs(base):
        course, key = target.split('/')
        room = books.get(course,{}).get('rooms',{}).get(key)
        require(room and room.get('url')==source_book['url'] and
                room.get('opening',room['page'])==opening, f'Assignment source mismatch: {target}')
        require(not ('legacy' in room or 'sourcePDF' in room) or room['page'] in numbers, f'Assignment omits selected page: {target}')
        room.update(sha256=source_book['sha256'], pageCount=int(source_book['pages']))
        room['assignment'] = [dict(page=n, url=f"{source_book['url']}#page={n}") for n in numbers]
        if exclusions:
            room['excludedPages'] = [dict(page=n,reason=reason) for n,reason in exclusions.items()]
    return source, books, practice, pages


def readings(base, practice):
    from compiler.thompson_index import check
    check(base,practice)
    catalog = ET.parse(base/'catalogs/classics.xml').getroot()
    links, books, seen = [], [], set()
    expected = {name+'/'+key for name,book in practice.items() if book.get('textbook') and not book.get('packet')
                for key in book['rooms']}
    for volume in catalog.findall(S+'book'):
        book = volume.attrib
        key = book['id']
        require(re.fullmatch('[a-z]+',key), 'Invalid reading index ID')
        title = escape(book['title'])
        links.append(f'<a href="#{key}">{title}</a>')
        rows = []
        for entry in volume.findall(S+'reading'):
            item = entry.attrib
            unit = book['unit']
            number = item['id']
            label = f'{unit.title()} {number}'
            url = item['source']
            require(url.startswith('https://www.gutenberg.org/') or precalculus.source_link(url), f'Invalid reading link for {label}')
            if key in precalculus.BOOKS:
                require(item['rooms']==key+'/'+item['skill'] and url==f"https://books.google.com/books?id={precalculus.EDITIONS[key][2]}&pg=PA{item['page']}",
                        f'Invalid precalculus reference {key}/{number}')
            actions = []
            for target in item['rooms'].split():
                require(target in expected and target not in seen, f'Unexpected practice link {target}')
                name,room = target.split('/')
                node = practice[name]['rooms'][room]
                require(practice[name]['textbook']==book['title'] and node['url']==url and node['lesson']==label,
                        f'Reading mismatch for {target}')
                if key in precalculus.BOOKS:
                    require(node.get('reading',{}).get('url')==f'readings.html#{key}-{number}' and
                            node['example']==item['example'],f'Lesson mismatch for {target}')
                if key in writing.BOOKS:
                    require(name==key and room==item['skill'] and node.get('writing') and
                            node.get('reading',{}).get('url')==f'readings.html#{key}-{number}' and
                            node['parent']==item['note'] and url==writing.SOURCES[key],
                            f'Writing workshop mismatch for {target}')
                model = entry.find(W+'diagram')
                if model is not None:
                    require(node.get('diagram')==sentence_image(model) and
                            node.get('reading',{}).get('url')==f'readings.html#{key}-{number}',
                            f'Diagram mismatch for {target}')
                seen.add(target)
                actions.append(f'<a href="map.html#learner/{target}">Practice · {escape(node["title"])}</a>')
            if key=='thompson':
                url = 'thompson/pg33283-images.html#'+url.split('#')[-1]
            reading = f'<a href="{escape(url)}">{label} · {escape(item["title"])}</a>'
            if key=='thompson':
                reading += f' · <a href="thompson.html#chapter-{number}">Outline</a>'
            if key in precalculus.BOOKS:
                figure = precalculus.illustration(item['skill'])
                reading = (f'<b>{label} · {escape(item["title"])}</b>'
                           f'<div class="guide">{figure}<p>{escape(item["note"])}</p>'
                           f'<p><strong>Example</strong> · {escape(item["example"])}</p>'
                           f'<a href="{escape(url)}">Source · p. {int(item["page"])} ↗</a></div>')
            if key in writing.BOOKS:
                reading = (f'<b>{label} · {escape(item["title"])}</b>'
                           f'<div class="guide"><p>{escape(item["note"])}</p>'
                           f'<details><summary>Read the original passage</summary>'
                           f'<blockquote>{escape(item["passage"])}</blockquote>'
                           f'<a href="{escape(url)}">Full book ↗</a></details></div>')
            diagram = entry.find(W+'diagram')
            if diagram is not None:
                reading += ('<div class="model">'+sentence.svg(diagram.attrib)
                            + '<p>'+escape(sentence.describe(diagram.attrib))+'</p></div>')
            rows.append(f'<li id="{key}-{int(number)}">{reading}<span>{" · ".join(actions) or "Reading only"}</span></li>')
        books.append(f'<article id="{key}"><h2>{title}</h2><p>{escape(book["author"])}</p><ul>'
                     + '\n'.join(rows) + '</ul></article>')
    require(expected==seen, f'Unindexed practice rooms {sorted(expected-seen)}')
    return Template((ROOT/'templates/readings.html').read_text()).substitute(
        books='\n'.join(books),links='\n'.join(links))


def attach_drills(base, books):
    """Resolve optional AutoTutor links without changing mastery prerequisites."""
    from compiler.integration import STAGES, mixed_method
    path = base/'catalogs/drills.json'
    if not path.exists():
        return
    routes = json.loads(path.read_text())
    for course, book in books.items():
        # Strategy, setup and execution share one problem order and skill map.
        targets = routes.get('setup' if course in STAGES else course, {})
        for key, room in book['rooms'].items():
            if course in STAGES and key == 'mixed' and targets:
                room['drillSets'] = [[targets[mixed_method(seed, i)] for i in range(3)]
                                     for seed in range(len(room['sheets']))]
                continue
            route = targets if isinstance(targets, str) else targets.get(key, targets.get('default'))
            if not route or room.get('sourcePDF'):
                continue
            choices = route if isinstance(route, list) else [route]
            require(isinstance(route, str) or len(choices) == 3, f'{course}/{key}: invalid drill count')
            for target in choices:
                require(re.fullmatch(r'(algebra|numeracy|trig|calculus)/[a-z_]+',target),
                        f'{course}/{key}: invalid AutoTutor route')
            room['drill'] = route


def artifacts(base, allowlist=None):
    source, books, practice, pages = edition(base, allowlist)
    attach_drills(base, books)
    from compiler.algebra_drills import compile_links
    drills, _, _ = compile_links(base, books)
    path = base/'catalogs/math.xml'
    if path.exists():
        import catalog
        from compiler.source_index import resources
        data = catalog.read(path)
        _, links = resources(base, data['courses'], practice)
        for name, entries in links.items():
            practice[name]['resources'] = [e for e in entries if e['audience'] != 'excluded']
    if any('segments' in r for b in practice.values() for r in b['rooms'].values()):
        from compiler.thompson_reader import render as reader
        pages.update(reader(base,practice))
    translations = compile_translations(base, practice)
    interface = json.loads((base/'translations/interface.json').read_text())
    math_catalog = json.loads((base/'translations/math.json').read_text())
    decks = {}
    for locale, courses in translations.items():
        localized, decks[locale] = localize(books, COURSE_PAGES, drills, math_catalog, locale)
        courses.update(localized)
        missing = [name for name,book in books.items()
                   if book.get('subject') != 'Language Arts' and name not in courses]
        require(not missing, f'Missing {locale} courses: {missing}')
    outputs = {
        'translations.js': script('interfaceTranslations',interface)+'const worksheetTranslations = '+json.dumps(translations, ensure_ascii=False, separators=(',',':'))+';\n',
        'translated-drills.js': 'export default '+json.dumps(decks, ensure_ascii=False, separators=(',',':'))+';\n',
        **pages,
        'map.html': room_map(books),
        'addition-rooms.js':script('additionBook',books['addition'])+'const rooms = additionBook.rooms;\n',
        SECONDARY/'ratios-source.js':script('source',source)+script('ratioBook',books['ratios']),
        SECONDARY/'equations-data.js':script('equationBook',books['equations'])
            + script('practiceBooks', practice)
            + "const compiled = typeof document === 'undefined' ? equationBook : "
              "practiceBooks[document.currentScript?.dataset.course] || equationBook;\n",
    }

    if drills:
        outputs['algebra-drills.js'] = 'export default ' + json.dumps(drills,ensure_ascii=False,indent=2) + ';\n'
    if any(book.get('textbook') for book in practice.values()):
        from compiler.thompson_index import render
        outputs['readings.html'] = readings(base, practice)
        outputs['thompson.html'] = render(base,practice)
    if path.exists():
        links = {}
        for name, book in {**practice, 'equations': books['equations']}.items():
            if book.get('textbook'):
                continue
            for key, room in book['rooms'].items():
                target = (room['url'], room.get('opening', room['page']))
                if room.get('placeholder'):
                    links[target] = {'placeholder': f'{name}.html'}
                else:
                    links[target] = {'practice': f'{name}.html?preview={key}'}
        for course in data['courses']:
            for source_book in course['books']:
                for lesson in source_book['lessons']:
                    link = links.get((source_book['url'], int(lesson['page'])))
                    if link:
                        lesson.update(link)
        outputs['math-catalog.js'] = script('mathCatalog',data)
    return outputs


def publish(base, web, check):
    outputs = artifacts(base, ROOM_ALLOWLIST)
    static = ROOT/'web'
    if web.resolve() != static.resolve():
        require(static.resolve() not in web.resolve().parents, 'Choose an output directory outside web/')
        generated = {Path(name) for name in outputs} | {Path('math-catalog.js')}
        for path in static.rglob('*'):
            relative = path.relative_to(static)
            if relative.parts[0]=='thompson':
                continue
            if relative == Path('vendor/pdfjs/LICENSE.txt'):
                outputs[relative] = path.read_bytes()
            elif relative not in generated and path.suffix in {'.html', '.css', '.js'}:
                outputs[relative] = path.read_text()
    for relative, content in outputs.items():
        path = web/relative
        data = content if isinstance(content,bytes) else content.encode('utf-8')
        if check:
            require(path.exists() and path.read_bytes()==data, f'Stale asset: {path}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    # In-place builds can contain obsolete renders from an earlier edition.
    # Only remove the publisher's digest-and-page files, never the PDF cache.
    obsolete = web/'source-pages'
    if obsolete.is_dir() and not obsolete.is_symlink():
        for path in obsolete.glob('*.png'):
            if re.fullmatch(r'[0-9a-f]{64}-[1-9][0-9]*[.]png',path.name):
                require(not check, f'Obsolete source render: {path}')
                path.unlink()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT/'web',
                        help='build a complete site in this directory (default: web)')
    args = parser.parse_args()
    try:
        publish(ROOT/'assets', args.output, args.check)
    except (ValueError, KeyError, ET.ParseError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(f'Publication failed: {error}')
