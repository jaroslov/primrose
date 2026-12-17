"""Validate reviewed XML assets and package the existing browser workbooks."""
import argparse
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
W = '{urn:primrose:worksheet:1}'
C = '{urn:primrose:curriculum:1}'
S = '{urn:primrose:source:1}'
SECONDARY = Path('curricula/bluebonnet-secondary')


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


def read_course(base, name):
    course = ET.parse(base/'curricula'/f'{name}.xml').getroot()
    require(course.tag == C+'curriculum' and course.get('id') == name and course.get('version') == '1',
            f'Invalid curriculum {name}')
    folder = base/'worksheets'/name
    nodes = {}
    for path in sorted(folder.glob('*.xml')):
        node = ET.parse(path).getroot()
        require(node.tag == W+'worksheet' and node.get('id') == path.stem and
                re.fullmatch('[a-z]+', path.stem), f'Invalid worksheet ID or namespace: {path}')
        nodes[path.stem] = node

    checks = course.findall(C+'room')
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
        record = dict(title=text(one(node,W+'title')), example=text(one(node,W+'example')))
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
        work = one(node,W+'work')
        require(work.get('kind') == name, f'{name}/{key}: unsupported work kind')
        record['parent'] = text(one(node,W+'parent'))
        surface = work.attrib['surface']
        require(surface == 'blank' or (name != 'addition' and surface in ('grid','table')),
                f'{name}/{key}: unsupported answer surface')
        record['surface'] = surface
        if surface != 'blank':
            for field in ('columns','rows'):
                record[field] = int(work.attrib[field])
                require(1 <= record[field] <= 24, f'{key}: invalid {field}')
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
    return course, nodes, rooms


def equations(base):
    course, nodes, rooms = read_course(base,'equations')
    require(course.get('entry') == next(iter(rooms)), 'Equation entry must be first')
    for key, room in rooms.items():
        node = nodes[key]
        room['direction'] = text(one(node,W+'direction'))
        room['rubric'] = text(one(node,W+'rubric'))
        require(room['rubric'].count('{answer}') == 1, f'{key}: expected one answer placeholder')
        room['prerequisites'] = references_in(one(node,W+'links'),'prerequisites',rooms)
        require(key not in room['prerequisites'], f'{key}: self prerequisite')
        source = one(node,S+'student').attrib
        for attr in ('grade','page','reflection'):
            room[attr] = int(source[attr])
        for attr in ('lesson','url','sha256','license'):
            room[attr] = source[attr]
        require(room['url'].startswith('https://') and room['license'].startswith('https://'),
                f'{key}: invalid source URL')
        room['requires'] = room.pop('repair')
        variants = series(one(node,W+'work'), W+'variant','seed',0,12)
        room['sheets'] = [[[text(item),item.attrib['answer']]
                           for item in series(variant,W+'item','id',1,3)] for variant in variants]
    required = references_in(one(course,C+'mastery'),'required',rooms)
    require(required, 'Missing mastery requirements')
    return dict(entry=course.attrib['entry'],guidance=guidance(course),required=required,
                version=int(course.attrib['version']),credit=text(one(course,S+'credit')),rooms=rooms)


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


def ratios(base):
    course,nodes,rooms = read_course(base,'ratios')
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


def addition(base):
    course,nodes,rooms = read_course(base,'addition')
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


def artifacts(base):
    source, ratio_book = ratios(base)
    outputs = {
        'addition-rooms.js':script('additionBook',addition(base))+'const rooms = additionBook.rooms;\n',
        SECONDARY/'ratios-source.js':script('source',source)+script('ratioBook',ratio_book),
        SECONDARY/'equations-data.js':script('compiled',equations(base)),
    }

    path = base/'catalogs/math.xml'
    if path.exists():
        import catalog
        outputs['math-catalog.js'] = script('mathCatalog',catalog.read(path))
    return outputs


def publish(base, web, check):
    outputs = artifacts(base)
    for relative, content in outputs.items():
        path = web/relative
        if check:
            require(path.exists() and path.read_text() == content, f'Stale asset: {path}')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    try:
        publish(ROOT/'assets', ROOT/'web', args.check)
    except (ValueError, KeyError, ET.ParseError, OSError) as error:
        raise SystemExit(f'Publication failed: {error}')
