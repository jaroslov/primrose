"""Read and publish imported source catalogs independently of the compiler."""
import re
import xml.etree.ElementTree as ET

N = '{urn:primrose:catalog:1}'


def read(path):
    root = ET.parse(path).getroot()
    if root.tag != N+'catalog' or root.get('version') != '1':
        raise ValueError('Unsupported catalog namespace or version')
    courses, ids = [], set()
    for node in root.findall(N+'course'):
        course = dict(node.attrib, books=[])
        if course['id'] in ids:
            raise ValueError('Duplicate catalog course')
        ids.add(course['id'])
        seen = set()
        for entry in node.findall(N+'book'):
            book = dict(entry.attrib, lessons=[])
            if book['id'] in seen or not re.fullmatch('[a-f0-9]{64}',book['sha256']):
                raise ValueError('Invalid or duplicate catalog book')
            seen.add(book['id'])
            if not book['url'].startswith('https://'):
                raise ValueError('Invalid catalog source URL')
            pages = set()
            for item in entry.findall(N+'lesson'):
                lesson = dict(item.attrib, title=item.text or '')
                page = int(lesson['page'])
                if not 1 <= page <= int(book['pages']) or page in pages or not lesson['title']:
                    raise ValueError('Invalid catalog lesson page or title')
                pages.add(page)
                book['lessons'].append(lesson)
            course['books'].append(book)
        courses.append(course)
    return dict(courses=courses,findings=[dict(n.attrib) for n in root.findall(N+'finding')])
