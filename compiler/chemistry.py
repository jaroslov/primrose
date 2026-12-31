"""Compile reviewed paper adaptations of CKSci 7.1 from pinned evidence."""
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

from .proposals import C, S, W, xml

COURSE = 'chemistry'
SOURCE = Path('sources/cksci')
LICENSE = 'https://creativecommons.org/licenses/by-nc-sa/4.0/'
CREDIT = ('CKSci 6–8 was originally developed and authored by OpenSciEd*, '
          'https://www.openscied.org, Copyright 2019. It is licensed under the Creative '
          'Commons Attribution 4.0 International License (CC BY 4.0). The OpenSciEd 6–8 '
          'Science Curriculum is available at https://www.openscied.org/access-the-materials/ '
          'Additions marked “Core Knowledge Science Literacy” © 2022 Core Knowledge® Foundation '
          '(www.coreknowledge.org), CC BY-NC-SA 4.0. Primrose condensed and translated selected '
          'questions, tabulated reported results, and added practice and scoring notes. CC BY-NC-SA 4.0.')
PAGES = {'TG':382, 'SWP':52, 'SPG':68, 'SR':64}
SUBS = str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉')
# Match rows by label, never by the order of text boxes in a PDF.
FIELDS = {
    344: {'water': 'Water{}', 'soda': 'Bakingsoda{}', 'acid': 'Citricacid{}'},
    345: {'sodaDensity': 'Bakingsodasolidwhite{}g/cm3verysolubleslightlysoluble',
          'acidDensity': 'Citricacidsolidwhite{}g/cm3verysolubleverysoluble',
          'unknownDensity': 'Unknownpowderleftoversolidwhite{}g/cm3verysolublenotsoluble'},
    346: {'citrate': 'Sodiumcitrate{}', 'nitrate': 'Sodiumnitrate{}',
          'ammonium': 'Ammoniumnitrate{}'},
    359: {'calciumNitrate': 'calciumnitrate({})', 'calciumSulfate': 'calciumsulfate({})',
          'carbonDioxide': 'carbondioxide({})', 'rainWater': 'water({})'},
}


def require(ok, message):
    if not ok:
        raise ValueError('Chemistry: '+message)


def extract(data, pdfs):
    for code,count in PAGES.items():
        require(len(pdfs[code])==count and 'by-nc-sa/4.0' in pdfs[code][3], 'edition '+code)
    for room in data['rooms']:
        for code,page,phrase in room['refs']:
            text = ''.join(pdfs[code][page-1].split())
            require(''.join(phrase.split()) in text, f'{code} p.{page} missing {phrase}')
    fields = {}
    for page, patterns in FIELDS.items():
        text = ''.join(pdfs['TG'][page-1].split())
        for field, pattern in patterns.items():
            kind = r'(\d+\.\d+)' if field.endswith('Density') else r'((?:[A-Z][a-z]?\d*)+?)(?=[A-Z][a-z]{2}|\)|CKSci)'
            before,after = pattern.split('{}')
            values = re.findall(re.escape(before)+kind+re.escape(after),text)
            require(len(values)==1, f'TG p.{page} review {field}')
            fields[field] = values[0]
    return fields


def audit(data):
    require(set(data['documents'])==set(PAGES),'documents')
    uses = defaultdict(list)
    for room in data['rooms']:
        for code,page,phrase in room['refs']:
            require(phrase and 1<=page<=PAGES[code], 'page reference')
            uses[code,page].append(room['id'])
    for code,count in PAGES.items():
        doc = data['documents'][code]
        require(doc['pages']==count and re.fullmatch('[a-f0-9]{64}',doc['sha256'])
                and doc['url'].startswith('https://www.coreknowledge.org/'), 'source '+code)
        for page in range(1,count+1):
            if (code,page) in uses:
                reason = ', '.join(uses[code,page])
            elif (code,page) in [('SWP',23),('TG',316)]:
                reason = 'deferred: gas densities and air reference use different temperatures'
            elif code=='SR':
                reason = 'supplemental reading, outside this assessment selection'
            elif code=='TG' and 317<=page<=327:
                reason = 'deferred: video assessment and associated teacher pages'
            else:
                reason = 'outside selected paper tasks: '+doc['title']
            yield code,page,reason


def practices(table):
    cards = []
    for _,formula in table[1:]:
        count = re.search(r'O([₀-₉]*)',formula)[1].translate(str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789')) or '1'
        answers = [count]+[str(i) for i in range(1,5) if str(i)!=count][:3]
        cards.append(dict(prompt=f'How many oxygen atoms are in {formula}?',answers=answers,
                          hint='Read the subscript after O. No subscript means one.',work=count))
    return [cards[1:]+cards[:1],cards[::-1],cards]


def generate(data, fields):
    list(audit(data))
    ids = [r['id'] for r in data['rooms']]
    require(len(ids)==len(set(ids)) and ids,'room IDs')
    values = {}
    # The answers were reviewed against these measurements and formulas.
    # Changing the source table requires a new review of the grading notes.
    digest = hashlib.sha256(json.dumps(fields,sort_keys=True).encode()).hexdigest()
    require(digest==data['reviewedFieldsSha256'], 'review source fields against the answer key')
    require(set(fields)=={field for patterns in FIELDS.values() for field in patterns}, 'table coverage')
    for patterns in FIELDS.values():
        for name in patterns:
            value = fields[name]
            require(re.fullmatch(r'\d+\.\d+' if name.endswith('Density') else r'(?:[A-Z][a-z]?\d*)+',value),
                    'review value '+name)
            values[name] = value if name.endswith('Density') else value.translate(SUBS)
    course = ET.Element(C+'curriculum',id=COURSE,version='1',kind='equations',subject='Science',
                        title=data['title'],level=data['level'],textbook='Core Knowledge Science')
    ET.SubElement(course,S+'credit').text = CREDIT
    guide = ET.SubElement(course,C+'guidance')
    for tag,value in dict(completion='You explained changes in matter.',teacher='Check each claim against the supplied evidence.',
                          parent='Evidence for chemical change',goal='Connect observations to a particle model.',
                          activity='Ask what changed and what stayed the same.',hint='Compare the rows of the table.').items():
        ET.SubElement(guide,C+tag).text=value
    ET.SubElement(course,C+'mastery',required=' '.join(ids))
    files = {f'curricula/{COURSE}.xml':xml(course)}
    rooms = {}
    for pos,room in enumerate(data['rooms']):
        key = room['id']
        cited = {p for code,p,_ in room['refs'] if code=='TG'}
        available = {field for p in cited for field in FIELDS.get(p,{})}
        require(all(field in available for row in room['table'] for cell in row
                    for field in re.findall(r'[{](\w+)[}]',cell)), 'uncited data '+key)
        table = [[cell.format(**values) for cell in row] for row in room['table']]
        require(len(table)>1 and len(table[0])>=2 and all(len(row)==len(table[0]) and all(row) for row in table),
                'incomplete table '+key)
        require(len(room['items'])==3 and len(room['refs'])>=2 and room['refs'][-1][0]=='TG','tasks or key '+key)
        node = ET.Element(W+'worksheet',id=key)
        for tag,value in dict(title=room['title'],example=room['context'],direction=data['direction'],
                              parent=data['parent'],rubric='Accept equivalent reasoning. {answer}').items():
            ET.SubElement(node,W+tag).text=value
        sources = []
        key_pages = room['keyPages']
        cited_keys = {p for code,p,_ in room['refs'][1:] if code=='TG'}
        require(len(key_pages)==3 and set(key_pages)<=cited_keys,
                'missing question key '+key)
        for code,page,_ in room['refs']:
            doc = data['documents'][code]
            questions = [f'Q{i}' for i,p in enumerate(key_pages,1) if code=='TG' and p==page]
            label = 'Key '+', '.join(questions) if questions else doc['title']
            sources.append(dict(label=f"{label} p. {page}",url=doc['url']+f'#page={page}'))
        ref = ET.SubElement(node,S+'reading',lesson=f"Lesson {room['lesson']}",license=LICENSE,url=sources[0]['url'])
        for j,source in enumerate(sources,1):
            ET.SubElement(ref,S+'reference',id=str(j),**source)
        evidence = ET.SubElement(node,W+'table')
        for row_id,row in enumerate(table,1):
            line = ET.SubElement(evidence,W+'row',id=str(row_id))
            for column,value in enumerate(row,1):
                ET.SubElement(line,W+'cell',id=str(column)).text=value
        ET.SubElement(node,W+'gate',competency=COURSE,level=key,**({'entry':'yes'} if not pos else {'after':ids[pos-1]}))
        variant = ET.SubElement(ET.SubElement(node,W+'work',kind='equations',surface='blank'),W+'variant',seed='0')
        for j,(prompt,criteria) in enumerate(room['items'],1):
            ET.SubElement(ref,S+'assessment',id=str(j),key=str(key_pages[j-1]))
            ET.SubElement(variant,W+'item',id=str(j),answer=criteria).text=prompt
        files[f'worksheets/{COURSE}/{key}.xml']=xml(node)
        rooms[key]=dict(sources=sources,evidenceTable=table)
        if key in ('water','products','rain'):
            rooms[key]['practice']=practices(table)
    return files,rooms


def check(base):
    data = json.loads((base/SOURCE/'chemistry.json').read_text())
    files,rooms = generate(data,json.loads((base/SOURCE/'chemistry-fields.json').read_text()))
    for path,content in files.items():
        require((base/path).read_text()==content,'stale '+path)
    return rooms,dict(index=data['documents']['TG']['url'],license=LICENSE,
                      attribution='CKSci 7.1 · OpenSciEd & Core Knowledge Foundation · Adapted · CC BY-NC-SA 4.0')
