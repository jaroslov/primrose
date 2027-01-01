"""Evidence packets for the Grade 6 CKSci Earth science selection."""
from collections import defaultdict
import json
import re
import xml.etree.ElementTree as ET

from .chemistry import SOURCE, LICENSE, CREDIT
from .proposals import C, S, W, xml

COURSE = 'earth'
PAGES = {'3TG':476,'3SR':90,'3SPG':120,'3SWP':136,'4TG':392,'4SR':54,'4SPG':98,'4SWP':98}
SECTIONS = [(3,n) for n in range(1,8)] + [(4,n) for n in (1,2,3,3,4,13,13)]


def require(ok, reason):
    if not ok:
        raise ValueError('Earth science: '+reason)


def extract(data, pdfs):
    for code,total in PAGES.items():
        require(len(pdfs[code])==total and 'by-nc-sa/4.0' in pdfs[code][3], 'edition '+code)
    index = {}
    for room in data['rooms']:
        for code,n,phrase in room['refs']:
            text = ' '.join(pdfs[code][n-1].split())
            require(phrase in text, f'{code} p.{n} missing {phrase}')
        index[room['id']] = room['refs']
    risk = [' '.join(pdfs['3SR'][n-1].split()) for n in (14,15)]
    ranges = [re.search(r'(\d+–\d+)%',p) for p in risk]
    require(all(ranges),'storm probability ranges')
    index['tables'] = {'risk':['Chance (%)']+[match[1] for match in ranges]}
    # The rate order in the source is erosion first. Tables show uplift first.
    for n,key,period in [(376,'everest','year'),(377,'mitchell','1,000 years')]:
        text = ' '.join(pdfs['4TG'][n-1].split())
        rates = re.findall(r'rates stay at ([0-9.]+) mm/'+period,text)
        require(len(rates)==2, 'rate mismatch '+key)
        index['tables'][key] = ['mm per '+period.replace(',','')]+rates[::-1]
    return index


def audit(data):
    require(set(data['documents'])==set(PAGES),'documents')
    require([(r['unit'],r['section']) for r in data['rooms']]==SECTIONS,'collection coverage')
    uses = defaultdict(list)
    for room in data['rooms']:
        key = room['id']
        unit = str(room['unit'])
        refs = room['refs']
        require(len(refs)>=2 and refs[-1][0]==unit+'TG' and
                all(code==unit+('TG' if room['section']==13 else 'SR') for code,_,_ in refs[:-1]),
                'evidence and guide '+key)
        for code,page,phrase in refs:
            require(phrase and 1<=page<=PAGES[code], 'page reference')
            uses[code,page].append(key)
    for code,total in PAGES.items():
        doc = data['documents'][code]
        require(doc['pages']==total and re.fullmatch('[a-f0-9]{64}',doc['sha256'])
                and doc['url'].startswith('https://www.coreknowledge.org/wp-content/uploads/'), 'edition '+code)
        for n in range(1,total+1):
            yield code,n,', '.join(uses[code,n]) or 'outside selected tasks'


def generate(data,index):
    list(audit(data))
    ids = [r['id'] for r in data['rooms']]
    require(len(set(ids))==len(ids) and {k:v for k,v in index.items() if k!='tables'}=={r['id']:r['refs'] for r in data['rooms']},'source drift')
    require(set(index['tables'])=={r['id'] for r in data['rooms'] if 'table' in r}
            =={'risk','everest','mitchell'}, 'evidence table coverage')
    course = ET.Element(C+'curriculum',id=COURSE,version='1',kind='equations',subject='Science',
                        title=data['title'],level=data['level'],textbook='Core Knowledge Science')
    ET.SubElement(course,S+'credit').text = CREDIT
    guide = ET.SubElement(course,C+'guidance')
    for tag,value in dict(completion='You explained changes on Earth.',teacher='Check the evidence and units.',
                          parent='Using evidence',goal='Explain change using observations.',
                          activity='Which observation supports the claim?',hint='Check the time interval.').items():
        ET.SubElement(guide,C+tag).text=value
    files,rooms = {},{}
    for pos,room in enumerate(data['rooms']):
        key = room['id']
        node = ET.Element(W+'worksheet',id=key)
        for tag,value in dict(title=room['title'],example=room['context'],direction=data['direction'],
                              parent=data['parent'],rubric='Accept equivalent reasoning. {answer}').items():
            ET.SubElement(node,W+tag).text=value
        sources = []
        for j,(code,page,_) in enumerate(room['refs']):
            label = 'Evidence'
            if j==len(room['refs'])-1:
                label = 'Answer key' if room['section']==13 else 'Teacher discussion'
            sources.append(dict(label=f'{label} Q1–Q3 · p. {page}',url=data['documents'][code]['url']+f'#page={page}'))
        section = 'Lesson' if room['section']==13 else 'Reading collection'
        ref = ET.SubElement(node,S+'reading',lesson=f"Unit {room['unit']} · {section} {room['section']}",
                            license=LICENSE,url=sources[0]['url'])
        for j,source in enumerate(sources,1):
            ET.SubElement(ref,S+'reference',id=str(j),**source)
        rooms[key]=dict(sources=sources)
        if 'table' in room:
            table=room['table']
            require(len(table)==3 and all(len(row)==2 and all(row) for row in table),'table '+key)
            require([row[1] for row in table]==index['tables'][key], 'measurement drift '+key)
            evidence=ET.SubElement(node,W+'table')
            for j,row in enumerate(table,1):
                line=ET.SubElement(evidence,W+'row',id=str(j))
                for column,value in enumerate(row,1):
                    ET.SubElement(line,W+'cell',id=str(column)).text=value
            rooms[key]['evidenceTable']=table
        ET.SubElement(node,W+'gate',competency=COURSE,level=key,**({'entry':'yes'} if not pos else {'after':ids[pos-1]}))
        variant=ET.SubElement(ET.SubElement(node,W+'work',kind='equations',surface='blank'),W+'variant',seed='0')
        require(len(room['items'])==3,'task count '+key)
        for j,(prompt,criteria) in enumerate(room['items'],1):
            require(prompt and criteria,'missing task '+key)
            ET.SubElement(ref,S+'assessment',id=str(j),page=str(room['refs'][0][1]),key=str(room['refs'][-1][1]))
            ET.SubElement(variant,W+'item',id=str(j),answer=criteria).text=prompt
        files[f'worksheets/{COURSE}/{key}.xml']=xml(node)
        if pos>=4:
            pool=data['rooms'][pos-4:pos]
            cards=[dict(prompt=r['practice'],answers=[r['title']]+[p['title'] for p in pool if p!=r],
                        hint='Recall the evidence in each reading.',work=r['title']) for r in pool]
            rooms[key]['practice']=[cards[i:]+cards[:i] for i in range(3)]
    ET.SubElement(course,C+"mastery",required=" ".join(ids))
    files[f"curricula/{COURSE}.xml"]=xml(course)
    return files,rooms


def check(base):
    data=json.loads((base/SOURCE/'earth.json').read_text())
    files,rooms=generate(data,json.loads((base/SOURCE/'earth-index.json').read_text()))
    for path,content in files.items():
        require((base/path).read_text()==content,'stale '+path)
    return rooms,dict(index=data['documents']['3SR']['url'],license=LICENSE,shortContext=True,
                      attribution='CKSci 6.3–6.4 · OpenSciEd & Core Knowledge Foundation · Adapted · CC BY-NC-SA 4.0')
