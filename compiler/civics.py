"""Compile reviewed text questions from the Louisiana DBQ workbook pair."""
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from .proposals import C, S, W, xml

COURSE = 'civics'
SOURCE = Path('sources/civics')
LICENSE = 'https://creativecommons.org/licenses/by-nc-sa/4.0/'
CREDIT = ('This work is based on an original work of the Core Knowledge® Foundation '
          '(www.coreknowledge.org) and the additions from the Louisiana Department of Education, '
          'made available through licensing under a Creative Commons '
          'Attribution-NonCommercial-ShareAlike 4.0 International License. This does not in any way '
          'imply that the Core Knowledge Foundation or the Louisiana Department of Education endorses '
          'this work. © 2025 Louisiana Department of Education and Core Knowledge Foundation. '
          'Primrose condensed and translated texts and questions and adapted scoring notes. CC BY-NC-SA 4.0.')


def require(ok, message):
    if not ok:
        raise ValueError('Civics: '+message)


def clean(text):
    return ' '.join(text.split()).replace('U .S .','U.S.').replace('No .','No.').replace('W .','W.')


def contents(pages):
    """Join wrapped titles at the dot leaders and retain publisher page numbers."""
    entries = []
    unit = topic = None
    for page in pages[4:8]:
        title = ''
        for line in page.split('LAFF_')[0].splitlines():
            heading = re.match(r'(Unit|Topic) (\d+):',line)
            if heading:
                if heading[1]=='Unit':
                    unit = int(heading[2])
                    topic = None
                else:
                    topic = int(heading[2])
                continue
            if not topic or not line.startswith(' '):
                continue
            match = re.search(r'(?:\.\s*){3,}(\d+)\s*$',line)
            if not match:
                title += ' '+line
                continue
            entries.append(dict(unit=unit,topic=topic,start=int(match[1]),title=clean(title+' '+line[:match.start()])))
            title = ''
    require(len(entries)==49 and entries[0]['start']==1 and entries[-1]['start']==158,'table of contents')
    for entry,end in zip(entries,[e['start'] for e in entries[1:]]+[161]):
        require(entry['start']<end and entry['title'],'document order')
        entry['end']=end-1
    return entries


def extract(data, volumes):
    indices = {}
    text = {}
    for role,doc in data['documents'].items():
        pages = volumes[role]
        require(len(pages)==doc['pages'] and 'by-nc-sa/4.0' in pages[3],role+' edition or license')
        indices[role]=contents(pages)
        for n in range(1,161):
            page = clean(pages[doc['offset']+n-1].split('LAFF_')[0])
            require(re.match(str(n)+r'(?!\d)',page),f'{role} printed page {n}')
            text[role,n]=page
    require(indices['student']==indices['teacher'],'workbook contents differ')
    entries = indices['student']
    for room in data['rooms']:
        start=room['start']
        entry=next((e for e in entries if e['start']==start),None)
        require(entry is not None, f'unknown document p.{start}')
        entry['room']=room['id']
        entry['passages']=[room['anchor']]
        if 'continued' in room:
            entry['passages'].append(room['continued'])
        for n,phrase in enumerate(entry['passages'],start):
            require(phrase in text['student',n], f'passage p.{n}')
        entry['questions']=[]
        for item in room['items']:
            n=item['page']
            student,teacher=text['student',n],text['teacher',n]
            prefix=item['question']
            require(student.count(prefix)==1,f'question p.{n}: {prefix}')
            question=student[student.index(prefix):].partition('?')
            require(question[1] and question[0]+'?' in teacher,f'unpaired question p.{n}: {prefix}')
            require(item['key'] in teacher.split(question[0]+'?',1)[1] and item['key'] not in student,
                    f'missing teacher response p.{n}: '+item['key'])
            entry['questions'].append(dict(page=n,source=question[0]+'?',key=item['key']))
    return entries


def audit(data,entries):
    require(set(data['documents'])=={'student','teacher'},'missing workbook')
    selected={r['start']:r for r in data['rooms']}
    require(len(entries)==49==len(selected)==len(data['rooms'])==len({r['id'] for r in data['rooms']}),'coverage')
    by_page={}
    for entry in entries:
        start=entry['start']
        for n in range(start,entry['end']+1):
            require(n not in by_page,'overlapping ranges')
            by_page[n]='deferred: unselected task in '+entry['title']
        room=selected.pop(start,None)
        require(room and entry.get('room')==room['id'],'room mismatch')
        if 'cue' in room:
            require(room['cue'] and room['cue'] in room['context'],'missing practice phrase')
        if 'table' in room:
            table=room['table']
            require(len(table)>1 and len(table[0])>=2 and
                    all(len(row)==len(table[0]) and all(row) for row in table),'incomplete table')
        key=room['id']
        require(entry['passages']==[room['anchor']]+([room['continued']] if 'continued' in room else []),'source drift')
        for n in range(start,start+len(entry['passages'])):
            by_page[n]=key+' passage'
        require(len(room['items'])==len(entry['questions'])==3,'task count')
        used=set()
        for j,(item,source) in enumerate(zip(room['items'],entry['questions']),1):
            n=item['page']
            require(start+len(entry['passages'])<=n<=entry['end'] and n==source['page']
                    and source['source'].startswith(item['question']) and source['key']==item['key']
                    and source['source'] not in used and item['prompt'] and item['criteria'],key+' question or key')
            used.add(source['source'])
            by_page[n]=(by_page[n] if by_page[n].startswith(key+' ') else key)+f' Q{j}'
    require(not selected and sorted(by_page)==list(range(1,161)),'missing document or page')
    for role,doc in data['documents'].items():
        require(doc['url'].startswith('https://doe.louisiana.gov/') and re.fullmatch('[a-f0-9]{64}',doc['sha256'])
                and doc['offset']==(10 if role=='student' else 14) and doc['pages']==doc['offset']+164,'edition')
        for page in range(1,doc['pages']+1):
            n=page-doc['offset']
            reason='front matter and guidance' if n<1 else 'credits and covers' if n>160 else by_page[n]
            yield role,page,reason


def generate(data,entries):
    list(audit(data,entries))
    course=ET.Element(C+'curriculum',id=COURSE,version='1',kind='equations',level=data['level'],
                      subject='Social Studies',title=data['title'],textbook='Foundations of Freedom DBQ Workbook')
    ET.SubElement(course,S+'credit').text=CREDIT
    guide=ET.SubElement(course,C+'guidance')
    for tag,value in dict(completion='You compared arguments about government.',teacher='Check the interpretation and the evidence separately.',
                          parent='Reading civic arguments',goal='Explain an argument in its historical setting.',
                          activity='Which detail would convince a reader?',hint='Distinguish what the author says from what you infer.').items():
        ET.SubElement(guide,C+tag).text=value
    files,rooms={},{}
    earlier=[]
    previous=None
    for entry in entries:
        key=entry['room']
        room=next(r for r in data['rooms'] if r['id']==key)
        node=ET.Element(W+'worksheet',id=key)
        for tag,value in dict(title=room['title'],example=room['context'],direction=data['direction'],parent=data['parent'],
                              rubric='Mark interpretation and supporting evidence separately. {answer}').items():
            ET.SubElement(node,W+tag).text=value
        if 'table' in room:
            evidence=ET.SubElement(node,W+'table')
            for row_id,row in enumerate(room['table'],1):
                line=ET.SubElement(evidence,W+'row',id=str(row_id))
                for column,value in enumerate(row,1):
                    ET.SubElement(line,W+'cell',id=str(column)).text=value
        sources=[]
        def link(role,n,label):
            doc=data['documents'][role]
            p=doc['offset']+n
            sources.append(dict(label=f'{label} · p. {p}',url=doc['url']+f'#page={p}'))
            return p
        for n in range(entry['start'],entry['start']+len(entry['passages'])):
            link('student',n,entry['title'])
        ref=ET.SubElement(node,S+'reading',lesson=f"Unit {entry['unit']} · Topic {entry['topic']}",
                          url=sources[0]['url'],license=LICENSE)
        for page in sorted({item['page'] for item in room['items']}):
            labels=', '.join('Q'+str(j) for j,item in enumerate(room['items'],1) if item['page']==page)
            link('student',page,labels)
            link('teacher',page,'Key '+labels)
        for j,source in enumerate(sources,1):
            ET.SubElement(ref,S+'reference',id=str(j),**source)
        ET.SubElement(node,W+'gate',competency=COURSE,level=key,**({'after':previous} if previous else {'entry':'yes'}))
        variant=ET.SubElement(ET.SubElement(node,W+'work',kind='equations',surface='blank'),W+'variant',seed='0')
        for j,item in enumerate(room['items'],1):
            ET.SubElement(variant,W+'item',id=str(j),answer=item['criteria']).text=item['prompt']
            ET.SubElement(ref,S+'assessment',id=str(j),page=str(item['page']+10),key=str(item['page']+14))
        files[f'worksheets/{COURSE}/{key}.xml']=xml(node)
        rooms[key]=dict(sources=sources)
        if 'table' in room:
            rooms[key]['evidenceTable']=room['table']
        # Keep the current document out of its own retrieval practice.
        if len(earlier)>=4:
            pool=earlier[-4:]
            cards=[]
            for prior in pool:
                choices=[prior['title']]+[r['title'] for r in pool if r!=prior]
                require(len(set(choices))==4 and prior.get('hint'),'practice choices')
                cards.append(dict(prompt=f"Which earlier reading contains “{prior.get('cue',prior['anchor'])}”?",
                                  answers=choices,hint=prior['hint'],work=prior['title']))
            rooms[key]['practice']=[cards[i:]+cards[:i] for i in range(3)]
        earlier.append(room)
        previous=key
    ET.SubElement(course,C+'mastery',required=' '.join(rooms))
    files[f'curricula/{COURSE}.xml']=xml(course)
    return files,rooms


def check(base):
    data=json.loads((base/SOURCE/'review.json').read_text())
    files,rooms=generate(data,json.loads((base/SOURCE/'index.json').read_text()))
    for path,content in files.items():
        require((base/path).read_text()==content,'stale '+path)
    return rooms,dict(shortContext=True,index=data['documents']['student']['url'],license=LICENSE,
                      attribution='Foundations of Freedom · Core Knowledge Foundation & Louisiana Dept. of Education · Adapted · CC BY-NC-SA 4.0')
