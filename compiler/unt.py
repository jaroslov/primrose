"""Compile the reviewed UNT grade-level event chart into paired reading sheets."""
import json
import xml.etree.ElementTree as ET

from .proposals import C, S, W, xml

COURSE = 'texasrevolution'
SOURCE = 'sources/unt/revolution.json'
FILES = {'reading': ('readings-grade-level.pdf', 4),
         'worksheet': ('worksheet-grade-level.pdf', 4), 'key': ('answer-key.pdf', 2)}
# Reviewed event counts per page for this edition. A moved page break
# changes citations even when the flattened event sequence still matches.
PAGE_COUNTS = {'reading': [2,2,2,2], 'worksheet': [2,3,3,0], 'key': [4,4]}
BASE = 'https://education.texashistory.unt.edu/downloads/documents/7/units/texas-revolution/lessons/whats-the-story/en/'


def inventory(base):
    packet = json.loads((base / SOURCE).read_text())
    if (packet['base'] != BASE or packet['license'] != 'https://creativecommons.org/licenses/by-nc/4.0/'
            or not all(packet[k] for k in ('publisher','lesson','changes','terms','series'))):
        raise ValueError('UNT: missing or changed attribution. Review rights before publication.')
    ids = list(range(1, 9))
    if [event['id'] for event in packet['events']] != ids or len(packet['pairs']) != 4:
        raise ValueError('UNT: expected eight events in source order and four pairs')
    if set(packet['documents']) != set(FILES):
        raise ValueError('UNT: unexpected document set')
    refs = {i: {} for i in ids}
    for role, (filename, count) in FILES.items():
        doc = packet['documents'][role]
        if doc['file'] != filename or len(doc['pages']) != count:
            raise ValueError(f'UNT: unexpected {role} source or page count')
        if list(map(len, doc['pages'])) != PAGE_COUNTS[role]:
            raise ValueError(f'UNT: review changed {role} page boundaries')
        found = []
        for page, events in enumerate(doc['pages'], 1):
            if not events and not packet['dispositions'].get(f'{role}/{page}'):
                raise ValueError(f'UNT: unaccounted {role} page {page}')
            for i in events:
                if i not in refs:
                    raise ValueError(f'UNT: unexpected event {i} in {role}')
                found.append(i)
                refs[i][role] = page
        if found != ids:
            raise ValueError(f'UNT: missing, duplicate or reordered {role} reference')
    for event in packet['events']:
        if not all(event[k].strip() for k in ('date','name','reading','facts','meaning','clue')):
            raise ValueError(f"UNT: incomplete event {event['id']}")
    if set(packet['conflicts']) != {'5','6','7'} or not all(packet['conflicts'].values()):
        raise ValueError('UNT: retain source discrepancy guidance')
    return packet, refs


def page_url(role, page):
    return BASE + FILES[role][0] + '#page=' + str(page)


def generate(base):
    packet, refs = inventory(base)
    course = ET.Element(C+'curriculum', id=COURSE, version='1', kind='equations',
                        level='Grade 7 · Texas History', subject='Social Studies', title='The Texas Revolution',
                        textbook=packet['series'])
    ET.SubElement(course,S+'credit').text = (f"{packet['publisher']} · {packet['lesson']} · "
        f"CC BY-NC 4.0 · {packet['changes']}")
    guide = ET.SubElement(course,C+'guidance')
    for tag, value in {
        'completion':'You traced eight events of the Texas Revolution.',
        'teacher':'Use the readings as evidence. Accept accurate paraphrases and overlapping dates.',
        'parent':'Events and consequences',
        'goal':'Connect actions to their consequences using the printed accounts.',
        'activity':'Ask which two events overlapped in March 1836.',
        'hint':'The convention began while the siege of the Alamo was still underway.'
    }.items():
        ET.SubElement(guide,C+tag).text = value
    ET.SubElement(course,C+'mastery',required=' '.join(k for k,_ in packet['pairs']))
    files = {f'curricula/{COURSE}.xml':xml(course)}
    previous = None
    for j,(key,title) in enumerate(packet['pairs']):
        events = packet['events'][2*j:2*j+2]
        node = ET.Element(W+'worksheet', id=key)
        for tag,value in {
            'title':title,
            'example':'\n\n'.join(f"{label} · {e['reading']}" for label,e in zip('AB',events)),
            'direction':'Use the two accounts above. Label your answers A and B.',
            'parent':'Which detail best explains why each event mattered?',
            'rubric':'One mark each, A then B. Accept equivalent evidence and paraphrases. {answer}'
        }.items():
            ET.SubElement(node,W+tag).text = value
        source = ET.SubElement(node,S+'reading', lesson=f"Unit 5 · reading {j+1}",
                               url=page_url('reading', j+1), license=packet['license'])
        for event in events:
            i = event['id']
            ET.SubElement(source,S+'event',id=str(i),**{k:str(p) for k,p in refs[i].items()})
        ET.SubElement(node,W+'gate',competency=COURSE, level=key,
                      **({'after':previous} if previous else {'entry':'yes'}))
        previous = key
        work = ET.SubElement(node,W+'work',kind='equations',surface='blank')
        variant = ET.SubElement(work,W+'variant',seed='0')
        for n,(prompt,field) in enumerate([
            ('Name each event and give its date or date range.', 'date'),
            ('In your own words, give two facts about each event.', 'facts'),
            ('Explain why each event mattered. Use a detail from each account.', 'meaning')
        ],1):
            criteria = []
            for label,event in zip('AB',events):
                detail = event[field]
                if field == 'date':
                    detail = event['name'] + ', ' + detail + '.'
                note = packet['conflicts'].get(str(event['id']))
                if note and field == ('facts' if event['id']==6 else 'date'):
                    detail += ' '+note
                criteria.append(f'{label} — {detail}')
            ET.SubElement(variant,W+'item',id=str(n),answer=' '.join(criteria)).text = prompt
        files[f'worksheets/{COURSE}/{key}.xml'] = xml(node)
    return files


def check(base):
    files = generate(base)
    for path, content in files.items():
        if (base/path).read_text() != content:
            raise ValueError(f'Stale UNT artifact {path}. Run python3 scripts/unt.py --write')
    return inventory(base)


def drills(events):
    # All answers are event labels. Only the current pair supplies the keyed
    # prompts, so students never need an account from a later worksheet.
    decks = {}
    for j in range(4):
        for field in ('date','clue','meaning'):
            cards = []
            for i in (2*j,2*j+1):
                event = events[i]
                prompt = ('Which event does the account date to '+event['date']+'?' if field=='date'
                          else 'Which event fits this description? '+event[field])
                names = [events[(i+n)%len(events)]['name'] for n in (0,1,3,5)]
                if len(set(names)) != 4:
                    raise ValueError('UNT: duplicate drill answers')
                cards.append(dict(prompt=prompt,answers=names,hint=event['facts'],work=event['meaning']))
            decks[f'{field}{j}'] = cards
    return decks
