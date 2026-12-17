"""Serialize Bluebonnet import suggestions. This module never publishes a workbook."""
from pathlib import Path
import xml.etree.ElementTree as ET

PROPOSALS = Path(__file__).resolve().parents[1] / '.runtime' / 'proposals'
W = '{urn:primrose:worksheet:1}'
C = '{urn:primrose:curriculum:1}'
S = '{urn:primrose:source:1}'
for prefix, ns in [('w', W), ('c', C), ('s', S)]:
    ET.register_namespace(prefix, ns[1:-1])


def xml(root):
    ET.indent(root)
    return ET.tostring(root, encoding='unicode') + '\n'


def propose(files, check=False):
    for name, content in files.items():
        path = PROPOSALS / name
        if check:
            if not path.exists() or path.read_text() != content:
                raise ValueError(f'Proposal differs or missing: {path}. Run build first.')
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)


def equations(rooms, credit):
    files = {}
    course = ET.Element(C+'curriculum', id='equations', entry='add', version='1')
    ET.SubElement(course, S+'credit').text = credit
    for key, room in rooms.items():
        targets = [name for name, other in rooms.items() if key in other['requires']]
        outgoing = {'pass': ' '.join(targets) or 'finish', 'repair': ' '.join(room['requires'])}
        ET.SubElement(course, C+'room', id=key, **outgoing)
        node = ET.Element(W+'worksheet', id=key)
        ET.SubElement(node, W+'title').text = room['title']
        ET.SubElement(node, W+'example').text = room['example']
        ET.SubElement(node, S+'student', **{k:str(room[k]) for k in
                       ('grade','lesson','page','reflection','url','sha256','license')})
        ET.SubElement(node, W+'links', inputs=' '.join(room['requires']+targets), **outgoing)
        work = ET.SubElement(node, W+'work', kind='equations')
        for seed, tasks in enumerate(room['sheets']):
            variant = ET.SubElement(work, W+'variant', seed=str(seed))
            for i, (prompt, answer) in enumerate(tasks, 1):
                ET.SubElement(variant, W+'item', id=str(i), answer=answer).text = prompt
        files[f'worksheets/equations/{key}.xml'] = xml(node)
    files['curricula/equations.xml'] = xml(course)
    return files


def ratios(data):
    root = ET.Element(S+'references', id='ratios', base=data['base'], license=data['license'])
    ET.SubElement(root, S+'credit').text = data['credit']
    for role in ('student', 'teacher', 'family'):
        ET.SubElement(root, S+role, page=str(data[role]))
    for i,lesson in enumerate(data['lessons'],1):
        ET.SubElement(root, S+'lesson', id=str(i), student=str(lesson['student']),
                      teacher=str(lesson['teacher'])).text = lesson['title']
    return {'sources/ratios.xml':xml(root)}
