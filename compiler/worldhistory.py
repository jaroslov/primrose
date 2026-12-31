"""Compile a reviewed selection of Core Knowledge World History guided readings."""
from collections import defaultdict
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from .proposals import C, S, W, xml

COURSE = 'worldhistory'
SOURCE = Path('sources') / COURSE
LICENSE = 'https://creativecommons.org/licenses/by-nc-sa/4.0/'
CREDIT = ('This work is based on an original work of the Core Knowledge® Foundation '
          '(www.coreknowledge.org) made available through licensing under a Creative Commons '
          'Attribution-NonCommercial-ShareAlike 4.0 International License. This does not in any '
          'way imply that the Core Knowledge Foundation endorses this work. '
          '© 2022 Core Knowledge Foundation. Primrose condensed and translated selected '
          'readings and questions and adapted scoring notes. CC BY-NC-SA 4.0.')
VOLUMES = ('ancient', 'modern')
CHAPTERS = [(v, n) for v, count in enumerate((13, 11), 1) for n in range(1, count+1)]


def require(condition, message):
    if not condition:
        raise ValueError('World History: '+message)


def clean(text):
    return ' '.join(text.split())


def extract(data, pages):
    """Index PDF page numbers. Reader printed page 1 is PDF page 5."""
    for role, doc in data['documents'].items():
        require(len(pages[role]) == doc['pages'] and 'by-nc-sa/4.0' in pages[role][3], role+' edition')
    guide = pages['guide']
    headings = []
    for page, text in enumerate(guide, 1):
        match = re.search(r'CHAPTER ([\d ]+) ([A-Z].*?) The Big Question', clean(text))
        if match:
            headings.append((page, int(match[1].replace(' ', '')), match[2]))
    require(len(headings) == len(CHAPTERS), 'guide chapter count')
    index = []
    for volume, role in enumerate(VOLUMES, 1):
        toc = re.sub(r'(?:\.\s*){3,}', '|', clean(pages[role][4]))
        chapters = re.findall(r'Chapter (\d+): (.*?)\|(\d+)', toc)
        end = int(re.search(r'Glossary\s*\|(\d+)', toc)[1]) + 4
        for i, (number, title, start) in enumerate(chapters):
            position = len(index)
            page, guide_number, heading = headings[position]
            title = title.strip()
            require(guide_number == int(number) and title == heading, 'guide and reader disagree on '+title)
            room = data['rooms'][position]
            last = int(chapters[i+1][2])+3 if i+1 < len(chapters) else end-1
            # Both volumes end with a separate Teacher Resources section.
            stop = next(n for n in range(page+1, len(guide)+1)
                        if 'TEACHER RESOURCES VOLUME' in clean(guide[n-1]) or
                        (position+1 < len(headings) and n == headings[position+1][0]))
            entry = dict(volume=volume, chapter=int(number), title=title,
                         reader=[int(start)+4, last], guide=[page, stop-1], questions=[])
            for item in room['items']:
                evidence = [clean(pages[role][p-1]) for p in item['pages']]
                require(all(evidence) and item['anchor'].casefold() in ' '.join(evidence).casefold(),
                        'reader evidence '+item['prompt'])
                text = clean(guide[item['guide']-1])
                pair = item['question']+' » '+item['key']
                require(text.count(pair) == 1, 'unpaired guide question '+item['prompt'])
                entry['questions'].append({k:item[k] for k in ('pages','anchor','guide','question','key')})
            index.append(entry)
    return index


def audit(data, index):
    docs = data['documents']
    require({k:v['pages'] for k,v in docs.items()} == dict(ancient=273, modern=252, guide=301), 'editions')
    require([(e['volume'],e['chapter']) for e in index] == CHAPTERS and
            len(data['rooms']) == len({r['id'] for r in data['rooms']}) == len(index), 'chapter coverage')
    used = defaultdict(list)
    scope = {}
    for room, entry in zip(data['rooms'], index):
        key = room['id']
        role = VOLUMES[entry['volume']-1]
        require(all(room[k] == entry[k] for k in ('volume','chapter')), 'chapter mismatch '+key)
        for book, field in [(role,'reader'), ('guide','guide')]:
            first, last = entry[field]
            require(1 <= first <= last <= docs[book]['pages'], 'chapter range')
            for p in range(first,last+1):
                require((book,p) not in scope, 'overlapping chapters')
                scope[book,p] = key
        require(len(entry['questions']) == len(room['items']) == len({i['question'] for i in room['items']}) == 3,
                'three distinct questions in '+key)
        for j, (item, ref) in enumerate(zip(room['items'],entry['questions']), 1):
            require(ref == {k:item[k] for k in ('pages','anchor','guide','question','key')}
                    and all(ref.values()) and item['prompt'] and item['criteria'], 'source drift '+key)
            for book, p in [(role,p) for p in ref['pages']] + [('guide',ref['guide'])]:
                require(scope.get((book,p)) == key, 'outside chapter '+key)
                used[book,p].append(f'{key} Q{j}')
    for book, doc in docs.items():
        require(doc['url'].startswith('https://www.coreknowledge.org/wp-content/uploads/') and
                re.fullmatch('[a-f0-9]{64}', doc['sha256']), 'unverified edition')
        for p in range(1, doc['pages']+1):
            reason = 'outside chapters: introductory material, resources or end matter'
            if (book,p) in scope:
                reason = 'unselected in '+scope[book,p]
            yield book, p, ', '.join(used[book,p]) or reason


def generate(data, index):
    list(audit(data, index))
    course = ET.Element(C+'curriculum', id=COURSE, version='1', kind='equations',
                        level='Grade 8 · World History', subject='Social Studies',
                        title='World History', textbook='Core Knowledge World History')
    ET.SubElement(course,S+'credit').text = CREDIT
    guidance = ET.SubElement(course,C+'guidance')
    for tag, text in dict(completion='You explained historical changes using evidence.',
                          teacher='Score historical accuracy and supporting evidence separately.',
                          parent='Reading history', goal='Connect an event to its setting.',
                          activity='What changed for the people involved?',
                          hint='Look for a place, a person and an action.').items():
        ET.SubElement(guidance,C+tag).text = text
    files, rooms = {}, {}
    for pos, (room, entry) in enumerate(zip(data['rooms'], index)):
        key = room['id']
        node = ET.Element(W+'worksheet', id=key)
        for tag, value in dict(title=room['title'], example=room['context'],
                               direction='Read the adapted passage. Support each answer with a detail from it.',
                               parent='Which detail supports your answer?',
                               rubric='Score historical accuracy and supporting evidence separately. {answer}').items():
            ET.SubElement(node,W+tag).text = value
        role = VOLUMES[room['volume']-1]
        lesson = f"Volume {room['volume']} · Chapter {room['chapter']}"
        reading = ET.SubElement(node,S+'reading',lesson=lesson,license=LICENSE)
        pages = defaultdict(list)
        for j, item in enumerate(room['items'],1):
            for p in item['pages']:
                pages[role,p].append(f'Q{j}')
            pages['guide',item['guide']].append(f'Q{j}')
        sources = []
        for j, ((book,p), labels) in enumerate(pages.items(),1):
            name = 'Guide and key' if book == 'guide' else entry['title']
            url = data['documents'][book]['url']+f'#page={p}'
            sources.append(dict(label=f"{name} · {', '.join(labels)} · p. {p}",url=url))
            ET.SubElement(reading,S+'reference',id=str(j),**sources[-1])
        reading.set('url',sources[0]['url'])
        gate = {'after':data['rooms'][pos-1]['id']} if pos else {'entry':'yes'}
        ET.SubElement(node,W+'gate',competency=COURSE,level=key,**gate)
        work = ET.SubElement(node,W+'work',kind='equations',surface='blank')
        variant = ET.SubElement(work,W+'variant',seed='0')
        for j,item in enumerate(room['items'],1):
            ET.SubElement(variant,W+'item',id=str(j),answer=item['criteria']).text = item['prompt']
            ET.SubElement(reading,S+'assessment',id=str(j),page=str(item['pages'][0]),key=str(item['guide']))
        files[f'worksheets/{COURSE}/{key}.xml'] = xml(node)
        rooms[key] = dict(sources=sources)
        if pos >= 4:
            pool = data['rooms'][pos-4:pos]
            cards = []
            for prior in pool:
                cue = prior['cue']
                require(cue and sum(cue in r['context'] for r in pool)==1 and cue in prior['context'],
                        'ambiguous practice cue '+cue)
                choices = [prior['title']]+[r['title'] for r in pool if r != prior]
                cards.append(dict(prompt=f'Which earlier reading contains “{cue}”?',answers=choices,
                                  hint='Think back to the places and people in the passage.',work=prior['title']))
            rooms[key]['practice'] = [cards[i:]+cards[:i] for i in range(3)]
    ET.SubElement(course,C+'mastery',required=' '.join(rooms))
    files[f'curricula/{COURSE}.xml'] = xml(course)
    return files, rooms


def check(base):
    root = base/SOURCE
    files, rooms = generate(json.loads((root/'review.json').read_text()),json.loads((root/'index.json').read_text()))
    for path,content in files.items():
        require((base/path).read_text()==content,'stale '+path)
    return rooms, dict(shortContext=True,index='https://www.coreknowledge.org/free-resource/world-history/',
                       license=LICENSE,attribution='World History · © 2022 Core Knowledge Foundation · Adapted · CC BY-NC-SA 4.0')
