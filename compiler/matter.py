"""Core Knowledge Science, Grade 5 Unit 1. Page numbers count from the PDF cover."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from .proposals import C, S, W, xml

COURSE = 'matter'
SOURCE = Path('sources/cksci')
LICENSE = 'https://creativecommons.org/licenses/by-nc-sa/4.0/'
CREDIT = ('This work is based on an original work of the Core Knowledge® Foundation '
          '(www.coreknowledge.org) made available through licensing under a Creative Commons '
          'Attribution-NonCommercial-ShareAlike 4.0 International License. This does not in any '
          'way imply that the Core Knowledge Foundation endorses this work. '
          '© 2019 Core Knowledge Foundation. Primrose condensed the assessment, described '
          'figures in words, edited choices and split item 5. CC BY-NC-SA 4.0.')


def require(ok, message):
    if not ok:
        raise ValueError('Matter: '+message)


def inventory(base):
    data = json.loads((base/SOURCE/'matter.json').read_text())
    require(data['license']==LICENSE and data['publisher']=='Core Knowledge Foundation','rights')
    require([p for lo,hi,label in data['ranges'] if label for p in range(lo,hi+1)]
            == list(range(1,174)), 'page coverage')
    return data


def extract(pdf):
    require(len(pdf)==173 and 'by-nc-sa/4.0' in pdf[3], 'edition or rights')
    index = {}
    for field,first,last in [('prompt',150,156),('answer',161,162)]:
        seen = []
        for page in range(first,last+1):
            content = ' '.join(pdf[page-1].split())
            parts = re.split(r'(?<!\S)(\d+)\.\s+',content)
            for number,text in zip(parts[1::2],parts[2::2]):
                seen.append(int(number))
                row = index.setdefault(number,{})
                row[field+'Page'] = page
                if field=='answer':
                    text = text.replace('point s','points').replace('poi nts','points')
                    points = re.findall(r'\((\d+) points?\)',text)
                    require(len(points)==1,'points for '+number)
                    row['points'] = int(points[0])
                    text = re.sub(r'\(\d+ points?\)','',text)
                elif number in ('1','2','7','8','10'):
                    fields = re.split(r'\s+([a-j])\)\s+',text)
                    text = fields[0]
                    row['choices'] = {k:v.strip() for k,v in zip(fields[1::2],fields[2::2])}
                row[field] = ' '.join(text.split())
        require(seen==list(range(1,13)),field+' order')
    return index


def generate(data,index):
    ids = [room['id'] for room in data['rooms']]
    tasks = [item for room in data['rooms'] for item in room['items']]
    require(len(set(ids))==len(ids)==5 and all(len(r['items'])==3 for r in data['rooms']),'rooms')
    require([t[0] for t in tasks]==['1','2','3','4','5a','5bc','5de','5f','6','7','8','9','10','11','12'],
            'assessment coverage')
    require(set(index)==set(map(str,range(1,13))) and sum(r['points'] for r in index.values())==50,'key')
    for number,row in index.items():
        require(sum(t[1] for t in tasks if t[0].rstrip('abcdef')==number)==row['points'],number+' weighting')
        require(150<=row['promptPage']<=156 and row['answerPage']==(161 if int(number)<=6 else 162)
                and row['prompt'] and row['answer'],number+' citation')
    course = ET.Element(C+'curriculum',id=COURSE,version='1',kind='equations',
                        level='Grade 5 · Physical science',subject='Science',
                        title='Investigating Matter',textbook='Core Knowledge Science')
    ET.SubElement(course,S+'credit').text = CREDIT
    guide = ET.SubElement(course,C+'guidance')
    for tag,value in dict(completion='You investigated matter from ice cubes to atoms.',
                          teacher='Report points separately from mastery. The five sheets total 50 points.',
                          parent='Tracking matter through changes',goal='Explain what changes and what stays the same.',
                          activity='Compare two models. What does each show?',hint='Account for every part of the sample.').items():
        ET.SubElement(guide,C+tag).text = value
    ET.SubElement(course,C+'mastery',required=' '.join(ids))
    files = {f'curricula/{COURSE}.xml':xml(course)}
    rooms = {}

    def link(p):
        return data['url']+f'#page={p}'

    for n,room in enumerate(data['rooms']):
        key = room['id']
        node = ET.Element(W+'worksheet',id=key)
        total = sum(i[1] for i in room['items'])
        context = room['context']
        if key=='particles':
            context += '\n'+'\n'.join(f'{k}) {v}' for k,v in index['10']['choices'].items())
        for tag,value in dict(title=room['title'],example=context,
                              direction=f'Write or draw your answers. Show your reasoning. ({total} points)',
                              parent='What evidence supports your answer?',
                              rubric='Report points separately. Use two mastery marks per task. {answer}').items():
            ET.SubElement(node,W+tag).text = value
        ref = ET.SubElement(node,S+'reading',lesson=room['title'],license=LICENSE,
                            url=link(index[room['items'][0][0].rstrip('abcdef')]['promptPage']))
        ET.SubElement(node,W+'gate',competency=COURSE,level=key,
                      **({'entry':'yes'} if not n else {'after':ids[n-1]}))
        work = ET.SubElement(node,W+'work',kind='equations',surface='blank')
        variant = ET.SubElement(work,W+'variant',seed='0')
        sources = {}
        for j,(part,points,prompt,criteria) in enumerate(room['items'],1):
            number = part.rstrip('abcdef')
            row = index[number]
            choices = dict(row.get('choices',{}))
            if number=='2':
                require(choices.pop('e')=='thermal (heat) conductivity','review rock choices')
            answers = row['answer'].split(', ')
            if choices:
                require(all(k in choices for k in answers),'choice key '+number)
                criteria = criteria.replace('{key}',', '.join((f'{k}) ' if number=='10' else '')+choices[k] for k in answers))
            listing = ', '.join(choices.values())+'.'
            text = prompt.format(prompt=row['prompt'],choices=listing)
            ET.SubElement(variant,W+'item',id=str(j),answer=f'{points} pt. '+criteria).text = text
            p,k = row['promptPage'],row['answerPage']
            ET.SubElement(ref,S+'assessment',id=part,page=str(p),key=str(k),points=str(points))
            sources[p] = dict(label=f'Assessment p. {p}',url=link(p))
            sources[k] = dict(label=f'Key p. {k}',url=link(k))
        files[f'worksheets/{COURSE}/{key}.xml'] = xml(node)
        rooms[key] = dict(sources=[sources[p] for p in sorted(sources)])
        if key=='particles':
            item = index['10']
            choices = item['choices'].copy()
            correct = choices.pop(item['answer'])
            rooms[key]['practice'] = [[dict(prompt=item['prompt'],answers=[correct]+list(choices.values()),
                                             hint='Think about the kinds of atoms.',
                                             work='Every atom of an element is of the same kind.')],None,None]
    return files,rooms


def check(base):
    data = inventory(base)
    files,rooms = generate(data,json.loads((base/SOURCE/'assessment.json').read_text()))
    for path,content in files.items():
        require((base/path).read_text()==content,'stale '+path)
    return rooms,dict(shortContext=True,index=data['url']+'#page=150',license=LICENSE,notice=CREDIT+' '+LICENSE,
                      attribution='Investigating Matter · Core Knowledge Foundation · Adapted · CC BY-NC-SA 4.0')
