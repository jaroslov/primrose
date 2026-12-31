#!/usr/bin/env python3
"""Compile selected historical editions into ordered reading inventories and practice assets."""
import argparse
import hashlib
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from compiler.proposals import C, S, W, xml
from compiler import century, integration, precalculus, writing, thompson_index, thompson_reader

BOOKS = {
    'thompson': ('Calculus Made Easy', 'Silvanus P. Thompson', 'thompson/33283-t.tex'),
    'graded': ('Graded Lessons in English', 'Alonzo Reed and Brainerd Kellogg', 'reed/pg7010.txt'),
    'higher': ('Higher Lessons in English', 'Alonzo Reed and Brainerd Kellogg', 'reed/pg7188.txt'),
    'century': ('The Century Handbook of Writing', 'Garland Greever and Easley S. Jones', century.PATH),
    **precalculus.BOOKS,
    **writing.BOOKS,
}
GUIDES = {
    **precalculus.GUIDES,
    **writing.GUIDES,
    'diagrams': (
        'Sentence diagrams', 'Read and build sentences from relationships between words.',
        'Which words could you leave out without losing the central statement?',
        'Read the baseline first. Follow each sloping line back to its parent.',
        'Check the attachments. Accept grammatical alternatives that preserve the diagram.'),
    'punctuation': (
        'Sentence boundaries', 'Decide how two thoughts belong together.',
        'The winters were long and cold, nothing could live without shelter. Can each side stand alone?',
        'Try a period for separate statements or add “so” to signal a result.',
        'Accept defensible edits. Ask the writer to revisit one boundary in their own draft.'),
    'calculus': (
        'Differentiation', 'Explain how a change in one quantity affects another.',
        'A square has side x. What new pieces appear if each side grows by h?',
        'Two strips of area xh and one corner of area h². Divide the change by h to get 2x + h.',
        'Ask what changes, what stays fixed and which units describe the rate.'),
    'integration': (
        'Integration', 'Recover a family of functions from a rate of change.',
        'What two different functions have derivative 2x?',
        'Try x² and x² + 7. A constant disappears when you differentiate.',
        'Check the result by differentiating. Look for the constant of integration in indefinite integrals.'),
    'strategy': ('Choose a strategy', 'Recognize a promising integration method before doing algebra.',
                 'What would lead you to use parts on x cos x?', 'Differentiating x simplifies the product.',
                 'Accept any viable method backed by a specific feature. No setup or evaluation needed.'),
    'setup': ('Set up the integral', 'Turn a named method into an equivalent integral.',
              'How does u = x² change 2x dx?', 'The whole product becomes du.',
              'Check differentials, factors and signs. Stop before grading execution.'),
    'execute': ('Finish a supplied setup', 'Carry out a transformation someone else has supplied.',
                'How can you check an antiderivative?', 'Differentiate it and compare with the integrand.',
                'Assess the supplied calculation and return to x. Method selection is already given.'),
    'grammar': (
        'Grammar and sentence analysis', 'Explain how words work together to express a thought.',
        'Say “Birds fly.” Change just one word. What changed in the picture you imagined?',
        'Try “Birds sing” and “Bees fly.” Listen for who or what the sentence describes and what it says.',
        'Accept other sensible examples. Separate the grammatical skill from spelling and handwriting.'),
}


def workbook(name, rows, book):
    title, goal, activity, hint, teacher = GUIDES[name]
    grammar = name in ('grammar', 'punctuation', 'diagrams')
    bridge = name in precalculus.BOOKS
    level = 'Precalculus' if bridge else 'Grammar' if grammar else 'Calculus'
    if name in writing.BOOKS:
        level = {'composition':'Composition', 'argument':'Rhetoric and argumentation'}[name]
    keys = [r['key'] for r in rows]
    if not keys or len(set(keys)) != len(keys) or not all(re.fullmatch('[a-z]+', k) for k in keys):
        raise ValueError(f'Invalid keys in {name}: {keys}')
    course = ET.Element(C+'curriculum', id=name, version='1', kind='equations', title=title,
                        level=level, textbook=book['title'], subject='Language Arts' if grammar or name in writing.BOOKS else 'Math')
    if grammar or name in writing.BOOKS:
        course.attrib.update(targetLanguage='en', instructionLanguage='en',
                             stage='foundations' if grammar else 'advanced')
        if grammar:
            course.set('entryPathway','native')
    credit = ' · Selected topics. Lessons and practice by Primrose.' if bridge else ' · Project Gutenberg. Practice by Primrose.'
    ET.SubElement(course,S+'credit').text = book['author'] + credit
    guidance = ET.SubElement(course,C+'guidance')
    for field, value in dict(completion=f'You completed {title.lower()}.', teacher=teacher,
                             parent=title, goal=goal, activity=activity, hint=hint).items():
        ET.SubElement(guidance,C+field).text = value
    ET.SubElement(course,C+'mastery',required=' '.join(keys))
    yield f'curricula/{name}.xml', xml(course)
    previous = ''
    for row in rows:
        key = row['key']
        node = ET.Element(W+'worksheet', id=key)
        ET.SubElement(node,W+'title').text = row['title']
        ET.SubElement(node,W+'example').text = row['example']
        if 'diagram' in row:
            ET.SubElement(node,W+'diagram',**row['diagram'])
        ET.SubElement(node,W+'direction').text = row.get('direction',
            'Write or diagram each answer as requested.' if grammar else 'Show your reasoning. Give exact answers.')
        ET.SubElement(node,W+'parent').text = row.get('parent', 'Try the example together. '+row['example'])
        ET.SubElement(node,W+'rubric').text = '{answer}'
        unit = book['unit']
        number = row[unit]
        label = f'{unit.title()} {number}'
        reading = ET.SubElement(node,S+'reading', lesson=label, url=row['source'])
        if 'writing' in row:
            writing_node = ET.SubElement(node,W+'writing')
            for label,description in row['writing'].items():
                ET.SubElement(writing_node,W+'level',id=label).text = description
            ET.SubElement(node,W+'remediation',id='splice',course='punctuation').text = (
                'Repeated accidental comma splices. Check for deliberate rhythm first.')
        if bridge or 'writing' in row:
            reading.set('guide',f'{name}-{number}')
        if 'model' in row:
            reading.set('model',row['model'])
        if 'segments' in row:
            reading.set('segments',' '.join(row['segments']))
            reading.set('focus',thompson_reader.focus(row))
        ET.SubElement(node,W+'gate', competency=name, level=key, after=previous,
                      **({} if previous else {'entry':'yes'}))
        previous = key
        work = ET.SubElement(node,W+'work',kind='equations',surface='blank')
        variants = set()
        for seed, tasks in enumerate(row['sheets']):
            if len(tasks)!=3:
                raise ValueError(f'{name}/{key}: expected three questions')
            variants.add(tuple(sorted(task[0] for task in tasks)))
            variant = ET.SubElement(work,W+'variant',seed=str(seed))
            for i,(prompt,answer,first,second) in enumerate(tasks,1):
                if not all(s.strip() for s in (prompt,answer,first,second)):
                    raise ValueError(f'{name}/{key}: incomplete question')
                rubric = f'{answer} · 1) {first} 2) {second}'
                item = ET.SubElement(variant,W+'item',id=str(i),answer=rubric)
                visual = row.get('visuals',{}).get((seed,i))
                if visual:
                    ET.SubElement(item,W+'prompt').text = prompt
                    ET.SubElement(item,W+'diagram',**visual)
                else:
                    item.text = prompt
        if len(variants)!=12 or len(row['sheets'])!=12:
            raise ValueError(f'{name}/{key}: expected 12 distinct sets, got {len(variants)}')
        yield f'worksheets/{name}/{key}.xml', xml(node)


def compile_books():
    from compiler import reed, thompson
    inventory = {'thompson': thompson.inventory(), **reed.inventory(), 'century': century.inventory()}
    inventory.update({name:precalculus.inventory(name) for name in precalculus.BOOKS})
    inventory.update({name:writing.inventory(name) for name in writing.BOOKS})
    catalog, files = {}, {}
    for key, (title,author,path) in BOOKS.items():
        unit = {'thompson':'chapter', 'century':'section'}.get(key, 'lesson')
        digest = hashlib.sha256((ROOT/'assets/sources'/path).read_bytes()).hexdigest()
        entries = inventory[key]
        numbers = [entry[unit] for entry in entries]
        if not numbers or numbers != sorted(set(numbers)):
            raise ValueError(f'{title}: check {unit} order')
        catalog[key] = dict(title=title,author=author,path=path,sha256=digest,unit=unit,entries=entries)
    models = {(r['book'],r['lesson']): r for r in reed.diagram_records() if 'diagram' in r}
    math = thompson.rooms()
    sections = thompson_index.outline()
    targets = {key:[] for key in sections}
    for name, rows, key in [('calculus',[r for r in math if r['chapter']<17],'thompson'),
                            ('integration',[r for r in math if r['chapter']>=17],'thompson'),
                            *((name,list(precalculus.rooms(name,inventory[name])),name) for name in precalculus.BOOKS),
                            *((name,list(writing.rooms(name,inventory[name])),name) for name in writing.BOOKS),
                            ('grammar',reed.rooms(),'graded'),
                            ('diagrams',list(reed.diagram_rooms()),'graded'),
                            ('punctuation',century.rooms(),'century'),
                            *((stage,list(integration.rooms(inventory['thompson'],stage)),'thompson')
                              for stage in integration.STAGES)]:
        book = catalog[key]
        unit = book['unit']
        entries = {e[unit]:e for e in book['entries']}
        if [r[unit] for r in rows] != sorted(r[unit] for r in rows):
            raise ValueError(f'{name}: worksheets must follow the book')
        for row in rows:
            entry = entries[row[unit]]
            if (key,row[unit]) in models:
                row['model'] = f'{key}-{row[unit]}'
            if entry['source'] != row['source']:
                raise ValueError(f'{name}: check reading link for {row["key"]}')
            target = name+'/'+row['key']
            entry.setdefault('rooms',[]).append(target)
            if key=='thompson':
                row['segments'] = thompson_index.references(row,sections)
                for ref in row['segments']:
                    targets[ref].append(target)
        files.update(workbook(name,rows,book))
    root = ET.Element(S+'catalog')
    for key,book in catalog.items():
        volume = ET.SubElement(root,S+'book',id=key,**{k:v for k,v in book.items() if k!='entries'})
        for entry in book['entries']:
            attrs = {k:str(v) for k,v in entry.items() if k not in ('rooms',book['unit'])}
            reading = ET.SubElement(volume,S+'reading',id=str(entry[book['unit']]),
                          rooms=' '.join(entry.get('rooms',[])),**attrs)
            model = models.get((key, entry[book['unit']]))
            if model:
                ET.SubElement(reading,W+'diagram',**model['diagram'])
            if key=='thompson':
                for ref,section in sections.items():
                    if int(section['chapter'])==entry['chapter']:
                        ET.SubElement(reading,S+'segment',rooms=' '.join(targets[ref]),**section)
    files['catalogs/classics.xml'] = xml(root)
    return catalog,files


def sections_for_report(files):
    catalog = ET.fromstring(files['catalogs/classics.xml'])
    sections = {s.get('id'):dict(s.attrib,targets=s.get('rooms').split())
                for s in catalog.iter(S+'segment')}
    return thompson_index.describe(sections)


def check_destinations(dest):
    # A name collision would replace another course and mix its worksheet gates.
    for name in GUIDES:
        path = dest/'curricula'/f'{name}.xml'
        if path.exists() and not ET.parse(path).getroot().get('textbook'):
            raise ValueError(f'{name} already belongs to a non-textbook course')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--write',action='store_true',help='replace generated textbook assets')
    mode.add_argument('--check',action='store_true',help='check compiled assets for drift')
    parser.add_argument('--output',type=Path,default=ROOT/'.runtime/classics')
    mode.add_argument('--diagram-report',action='store_true',help='report extracted and unsupported Reed diagram blocks')
    args = parser.parse_args()
    if args.diagram_report:
        from compiler import reed, sentence
        records = list(reed.diagram_records())
        for record in records:
            message = ('REVIEW '+record['review'] if 'review' in record
                       else 'OK '+sentence.describe(record['diagram']))
            print(f"{record['book']} lesson {record['lesson']} L{record['start']}-{record['end']}  {message}")
        good = sum('diagram' in r for r in records)
        print(f'{good} rendered, {len(records)-good} need review')
        return
    catalog, files = compile_books()
    dest = ROOT/'assets' if args.write or args.check else args.output
    if args.check:
        stale = [name for name,data in files.items() if not (dest/name).exists() or (dest/name).read_text()!=data]
        stale += [str(p.relative_to(dest)) for name in GUIDES for p in (dest/'worksheets'/name).glob('*.xml')
                  if str(p.relative_to(dest)) not in files]
        if stale:
            raise SystemExit('Unexpected or stale assets: '+', '.join(stale))
    else:
        check_destinations(dest)
        for name,data in files.items():
            (dest/name).parent.mkdir(parents=True,exist_ok=True)
            (dest/name).write_text(data)
    for section in sections_for_report(files):
        print(section)
    for key, book in catalog.items():
        entries = book['entries']
        covered = sum(bool(e.get('rooms')) for e in entries)
        if key in precalculus.BOOKS or key in writing.BOOKS:
            print(f"{book['title']} · {covered}/{len(entries)} selected topics with native practice")
        elif key == 'century':
            print(f"{book['title']} · excerpt only · §18 with native practice")
        else:
            print(f"{book['title']} · {covered}/{len(entries)} {book['unit']}s with native practice")


if __name__=='__main__':
    main()
