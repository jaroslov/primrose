"""Compile CKLA Grade 8 Unit 7 selections. PDF pages and text lines start at 1."""
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from .archive import cached_pdf, pages
from .proposals import C, S, W, xml

SOURCE = Path('sources/ckla')
COURSE = 'earnest'
LICENSE = 'https://creativecommons.org/licenses/by-nc-sa/4.0/'
CREDIT = ('This work is based on an original work of the Core Knowledge® Foundation '
          '(www.coreknowledge.org) made available through licensing under a Creative Commons '
          'Attribution-NonCommercial-ShareAlike 4.0 International License. This does not in any '
          'way imply that the Core Knowledge Foundation endorses this work. '
          '© 2023 Core Knowledge Foundation. Grade 8 Unit 7 activities condensed and rescored '
          'by Primrose under CC BY-NC-SA 4.0. Dialogue by Oscar Wilde.')


def require(ok, message):
    if not ok:
        raise ValueError('Earnest: '+message)


def inventory(base):
    data = json.loads((base/SOURCE/'earnest.json').read_text())
    for role, doc in data['documents'].items():
        require(doc['rights'] and doc['url'].startswith('https://') and
                re.fullmatch('[a-f0-9]{64}',doc['sha256']), role+' provenance')
        if role != 'play':
            covered = [p for a,b,label in doc['ranges'] if label for p in range(a,b+1)]
            require(covered == list(range(1,doc['pages']+1)),role+' page gap or overlap')
    return data


def signature(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()


def extract(data, cache, fetch=False):
    pdf = {}
    for role, doc in data['documents'].items():
        path = cached_pdf(cache,doc,fetch)
        if role == 'play':
            lines = ['']+path.read_text(encoding='utf-8-sig').splitlines()
        else:
            pdf[role] = ['']+[' '.join(p.split()).lower() for p in pages(path)]
            require(len(pdf[role])==doc['pages']+1,role+' edition')
            if role != 'reader':
                require('by-nc-sa/4.0' in pdf[role][4],role+' rights')
    readings = {}
    for room in data['rooms']:
        for item in room['items']:
            for role in ('activity','teacher'):
                require(item['anchor'] in pdf[role][item[role]],f"{role} {item[role]} {item['anchor']}")
        pieces = []
        for start,end,*stop in room['lines']:
            require(0 < start <= end < len(lines), 'play lines')
            passage = ' '.join(' '.join(lines[start:end+1]).split())
            if stop:
                passage = passage[:passage.index(stop[0])+len(stop[0])]
            if not pieces and 'start' in room:
                passage = room['prefix']+passage[passage.index(room['start']):]
            passage = re.sub(r'\b([A-Z][A-Z ]+)\. ',lambda m:'\n'+m[1].title()+'. ',passage)
            pieces.append(passage.strip().replace(' \n','\n'))
        if room.get('omission'):
            pieces[0] += ' […]'
        for page,anchor in room['reader'].items():
            require(anchor in pdf['reader'][int(page)] and anchor in ' '.join(pieces).lower(),
                    f'reader {page}')
        readings[room['id']] = pieces
    return dict(signature=signature(data),readings=readings)


def generate(data,index):
    require(index['signature']==signature(data),'source inventory changed, run --extract --write')
    ids = [r['id'] for r in data['rooms']]
    require(len(set(ids))==len(ids)==4 and set(ids)==set(index['readings']), 'room coverage')
    course = ET.Element(C+'curriculum',id=COURSE,version='1',kind='equations',
                        level='Grade 8 · Literature',subject='Language Arts',
                        targetLanguage='en',instructionLanguage='en',stage='advanced',
                        title='The Importance of Being Earnest',textbook='Core Knowledge Language Arts')
    ET.SubElement(course,S+'credit').text = CREDIT
    guide = ET.SubElement(course,C+'guidance')
    for tag,value in dict(completion='You read three scenes and wrote a comedy.',
                          teacher='Accept other interpretations grounded in the printed lines.',
                          parent='Finding humor in dialogue',goal='Explain how a comic scene works.',
                          activity='Try the same line with a different stage direction.',
                          hint='Compare what a character says with what the character does.').items():
        ET.SubElement(guide,C+tag).text = value
    ET.SubElement(course,C+'mastery',required=' '.join(ids))
    files = {f'curricula/{COURSE}.xml':xml(course)}
    rooms = {}
    for n,room in enumerate(data['rooms']):
        key = room['id']
        pieces = index['readings'][key]
        require(len(pieces)==len(room['lines']) and all(pieces) and len(room['items'])==3,key)
        node = ET.Element(W+'worksheet',id=key)
        for tag,value in dict(title=room['title'],example='\n'.join([room['context']]+pieces),
                              direction='Use the lines above to support your answers.' if pieces else 'Write an original scene. Add ruled paper as needed.',
                              parent='Where does the humor come from?',
                              rubric='Accept supported alternatives. Two marks per task. {answer}').items():
            ET.SubElement(node,W+tag).text = value

        def link(role,p):
            return data['documents'][role]['url']+f'#page={p}'

        ref = ET.SubElement(node,S+'reading',lesson=room['title'],license=LICENSE,
                            url=link('activity',room['items'][0]['activity']))
        sources = []
        for role in ('reader','activity','teacher'):
            refs = map(int,room['reader']) if role=='reader' else sorted({i[role] for i in room['items']})
            for p in refs:
                require(1<=p<=data['documents'][role]['pages'],role+' page')
                url = link(role,p)
                sources.append(dict(label=f'{role.title()} p. {p}',url=url))
                ET.SubElement(ref,S+'reference',id=f'{role}{p}',role=role,url=url)
        for start,end,*_ in room['lines']:
            ET.SubElement(ref,S+'excerpt',id=f'line{start}',url=data['documents']['play']['url'],lines=f'{start}-{end}')
        ET.SubElement(node,W+'gate',competency=COURSE,level=key,
                      **({'entry':'yes'} if not n else {'after':ids[n-1]}))
        work = ET.SubElement(node,W+'work',kind='equations',surface='blank')
        variant = ET.SubElement(work,W+'variant',seed='0')
        for j,item in enumerate(room['items'],1):
            ET.SubElement(ref,S+'assessment',id=str(j),page=str(item['activity']),key=str(item['teacher']))
            ET.SubElement(variant,W+'item',id=str(j),answer=item['marks']).text = item['prompt']
        files[f'worksheets/{COURSE}/{key}.xml'] = xml(node)
        rooms[key] = dict(sources=sources)
    return files,rooms


def check(base):
    data = inventory(base)
    files,rooms = generate(data,json.loads((base/SOURCE/'passages.json').read_text()))
    for path,content in files.items():
        require((base/path).read_text()==content,'stale '+path)
    return rooms,dict(index=data['index'],license=LICENSE,notice=CREDIT+' '+LICENSE,
                      attribution='Oscar Wilde · CKLA Grade 8 Unit 7 · Core Knowledge Foundation · Adapted · CC BY-NC-SA 4.0')
