"""Plan Bluebonnet publication by course, module and topic without publishing."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import catalog

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT/'assets'


def worksheet_links(base, courses):
    books = {b['url']: b for c in courses for b in c['books']}
    links = defaultdict(list)
    for path in sorted((base/'worksheets').glob('*/*.xml')):
        node = ET.parse(path)
        source = node.find('{urn:primrose:source:1}student')
        if source is None:
            continue
        book_id = source.get('book')
        if not book_id:
            book = books.get(source.get('url'))
            if not book or source.get('sha256') != book['sha256']:
                raise ValueError(f'Check source edition for {path}')
            book_id = book['id']
        key = (book_id, int(source.attrib['page']))
        kind = node.find('{*}work').attrib['kind']
        if node.find('{*}variants') is not None:
            kind = 'native'
        elif kind == 'placeholder' and source.get('exercise'):
            kind = 'embedded'
        elif kind != 'placeholder':
            kind = 'native'
        links[key].append((kind, f'{path.parent.name}/{path.stem}', source.get('exercise', '')))
    return links


def plan(base):
    data = catalog.read(base/'catalogs/math.xml')
    links = worksheet_links(base, data['courses'])
    groups = defaultdict(list)
    seen = set()
    for course in data['courses']:
        for book in course['books']:
            for lesson in sorted(book['lessons'], key=lambda row: int(row['page'])):
                key = (book['id'], int(lesson['page']))
                if key in seen:
                    raise ValueError(f'Duplicate lesson anchor {key}')
                seen.add(key)
                topic = lesson['topic']
                if not re.fullmatch(r'm[0-9]+t(?:[A-Z]|[0-9]+)', topic):
                    raise ValueError(f'Check topic for {key}: {topic}')
                group = course['id']+'-'+topic
                linked = links.get(key, [])
                status = 'match student page' if '-Teacher-' in book['name'] else 'review exercise'
                if linked:
                    status = '+'.join(sorted({kind for kind, _, _ in linked}))
                elif (course['id'], topic, lesson['number']) == ('6', 'm2t1', '6'):
                    # NOTICE.md identifies this adaptation from another PDF edition.
                    status = 'review ratios overlap'
                groups[group].append(dict(
                    tranche=group, course=course['title'], topic=topic,
                    lesson=lesson['number'], title=lesson['title'], status=status,
                    rooms=' '.join(room for _, room, _ in linked),
                    exercise_pages=' '.join(page for _, _, page in linked if page),
                    book=book['name'], book_id=book['id'], opening=key[1],
                    source=book['url']+'#page='+str(key[1])))
    if links.keys() - seen:
        raise ValueError(f'Unmatched worksheet references: {sorted(links.keys() - seen)}')
    return groups


def summary(groups):
    for key, rows in groups.items():
        counts = Counter(row['status'] for row in rows)
        yield dict(tranche=key, course=rows[0]['course'], topic=rows[0]['topic'],
                   lessons=len(rows), first_lesson=rows[0]['title'],
                   work=' | '.join(f'{count} {status}' for status, count in sorted(counts.items())))


def write_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tranche', help='inspect one topic, e.g. AlgI-m4t1')
    parser.add_argument('--output', type=Path, default=ROOT/'.runtime/tranches')
    args = parser.parse_args()
    groups = plan(ASSETS)
    if args.tranche:
        if args.tranche not in groups:
            parser.error(f'Unknown tranche {args.tranche}')
        for row in groups[args.tranche]:
            print(f"{row['lesson']}. {row['title']} · PDF {row['opening']} · {row['status']}")
        return
    topics = list(summary(groups))
    lessons = [row for rows in groups.values() for row in rows]
    args.output.mkdir(parents=True, exist_ok=True)
    write_csv(args.output/'topics.csv', topics)
    write_csv(args.output/'lessons.csv', lessons)
    for name, count in Counter(row['course'] for row in topics).items():
        size = sum(row['lessons'] for row in topics if row['course'] == name)
        print(f'{name}: {count} tranches, {size} lessons')
    print(f'{len(topics)} tranches, {len(lessons)} lessons in {args.output}')
    print(Counter(row['status'] for row in lessons))


if __name__ == '__main__':
    main()
