"""Bayou Bridges Grade 8 Unit 2. Page numbers are one-based PDF indices."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from .proposals import C, S, W, xml
from .archive import cached_pdf, pages

COURSE = 'changingnation'
SOURCE = Path('sources/bayou')
LICENSE = 'https://creativecommons.org/licenses/by-nc-sa/4.0/'
CREDIT = ('This work is based on an original work of the Core Knowledge® Foundation '
          '(www.coreknowledge.org) and the additions from the Louisiana Department of Education, '
          'made available through licensing under a Creative Commons Attribution-NonCommercial-'
          'ShareAlike 4.0 International License. This does not in any way imply that the Core '
          'Knowledge Foundation or the Louisiana Department of Education endorses this work.')


def require(ok, message):
    if not ok:
        raise ValueError('Bayou Bridges: '+message)


def inventory(base):
    data = json.loads((base/SOURCE/'nation.json').read_text())
    require(data['license'] == LICENSE and data['publisher'] and data['changes'], 'review attribution')
    require(len(data['chapters']) == 3, 'expected three chapters')
    for doc in data['documents'].values():
        covered = [p for a,b,label in doc['ranges'] if label for p in range(a,b+1)]
        require(covered == list(range(1,doc['pages']+1)), 'gap or overlap in source pages')
    return data


def archive(cache, doc, fetch):
    path = cached_pdf(cache,doc,fetch)
    result = pages(path)
    require(len(result)==doc['pages'] and 'ShareAlike' in result[3], f'check {path.name} edition')
    return ['']+result


def extract(teacher, reader, data):
    require('The Changing Nation' in reader[1] and 'The Changing Nation' in teacher[1], 'wrong unit')
    key = teacher[98].split('Assessments')[-1].split('Activity Pages')[0]
    chapters = re.split(r'Chapter\s+\d',key)[1:]
    require(len(chapters)==3, 'missing assessment keys')
    records = []
    for n,(start,end,count) in enumerate([(63,68,14),(69,73,11),(74,79,15)],1):
        chapter = data['chapters'][n-1]
        answers, rubric = chapters[n-1].split('B.',1)
        require('evidence' in rubric and 'refutes' in rubric, f'chapter {n} paragraph key')
        keys = re.findall(r'(\d+)\.\s*([a-e](?:,\s*[a-e])*)', answers)
        require([int(i) for i,_ in keys]==list(range(1,count+1)), f'chapter {n} keys')
        items = []
        for p in range(start,end+1):
            body = teacher[p].split('LABB_')[0].split('B. On your own paper')[0]
            parts = re.split(r'(?m)^\s*(\d+)\.\s+', body)
            for number, piece in zip(parts[1::2],parts[2::2]):
                i = int(number)
                require(i == len(items)+1 and i<=count, f'chapter {n} item order at {p}')
                row = dict(id=i,page=p,key=keys[i-1][1].replace(' ',''))
                if i in chapter['items']:
                    fields = re.split(r'(?m)^\s*[a-d]\)\s+',piece)
                    require(len(fields)==5 and row['key'] in list('abcd'), f'check {n} A{i}')
                    row['prompt'] = ' '.join(fields[0].split('(8.')[0].split()).replace('Lewis Hines','Lewis Hine')
                    row['choices'] = [' '.join(v.split()) for v in fields[1:]]
                items.append(row)
        require(len(items)==count, f'chapter {n} assessment count')
        claim = re.search(r'following prompt:\s*(.*?)\s*Use evidence from the chapter',teacher[end],re.S)
        require(claim, f'chapter {n} claim')
        records.append(dict(items=items, claim=' '.join(claim[1].split()), page=end, key=98))
    return dict(checksums={k:v['sha256'] for k,v in data['documents'].items()},chapters=records)


def link(data, role, page):
    return data['documents'][role]['url']+'#page='+str(page)


def generate(data, index):
    require(index['checksums']=={k:v['sha256'] for k,v in data['documents'].items()}, 'edition mismatch')
    require(len(index['chapters'])==3,'missing assessments')
    course = ET.Element(C+'curriculum', id=COURSE, version='1', kind='equations',
                        level='Grade 8 · U.S. History', subject='Social Studies',
                        title=data['title'], textbook=data['series'])
    ET.SubElement(course,S+'credit').text = CREDIT+' '+data['changes']+' CC BY-NC-SA 4.0.'
    guide = ET.SubElement(course,C+'guidance')
    for tag, value in {
        'completion':'You evaluated three claims about a changing nation.',
        'teacher':'Accept either position when supported by the printed evidence.',
        'parent':'Using evidence to weigh a claim',
        'goal':'Explain how a historical detail supports a conclusion.',
        'activity':'Ask what evidence might change your mind.',
        'hint':'A detail can support a claim or show where it falls short.'
    }.items():
        ET.SubElement(guide,C+tag).text = value
    ids = [c['id'] for c in data['chapters']]
    require(len(set(ids))==3, 'duplicate room')
    ET.SubElement(course,C+'mastery',required=' '.join(ids))
    files = {f'curricula/{COURSE}.xml':xml(course)}
    rooms = {}
    for n,(ch,source) in enumerate(zip(data['chapters'],index['chapters']),1):
        key = ch['id']
        first,last,count = [(63,68,14),(69,73,11),(74,79,15)][n-1]
        lo,hi,_ = data['documents']['reader']['ranges'][n]
        require(ch['reader'] and all(lo<=p<=hi for p in ch['reader']), 'reader outside chapter')
        require(source['page']==last and source['key']==98 and source['claim'], 'paragraph citation')
        require([item['id'] for item in source['items']]==list(range(1,count+1)) and
                all(first<=item['page']<=last and item['key'] for item in source['items']), 'item coverage')
        require(len(set(ch['items']))==len(ch['items'])==len(ch['reasons'])==2, 'select two items')
        node = ET.Element(W+'worksheet', id=key)
        for tag,value in {
            'title':ch['title'], 'example':ch['reading'],
            'direction':'Use the account above. Explain each answer in your own words.',
            'parent':'Which fact best supports your position?',
            'rubric':'Accept accurate paraphrases. {answer}'
        }.items():
            ET.SubElement(node,W+tag).text = value
        ref = ET.SubElement(node,S+'reading',lesson=f'Chapter {n}',url=link(data,'reader',ch['reader'][0]),
                            license=LICENSE,pages=' '.join(map(str,ch['reader'])),key='98')
        ET.SubElement(node,W+'gate',competency=COURSE,level=key,
                      **({'entry':'yes'} if n==1 else {'after':ids[n-2]}))
        work = ET.SubElement(node,W+'work',kind='equations',surface='blank')
        variant = ET.SubElement(work,W+'variant',seed='0')
        sources = [dict(label=f'Reader p. {p}',url=link(data,'reader',p)) for p in ch['reader']]
        practice = []
        for j,(i,reason) in enumerate(zip(ch['items'],ch['reasons']),1):
            item = source['items'][i-1]
            require(item['id']==i and item['key'] in list('abcd') and
                    len(set(item['choices']))==len(item['choices'])==4 and all(item['choices']), 'bad drill')
            choices = item['choices'].copy()
            answer = choices.pop('abcd'.index(item['key']))
            practice.append([dict(prompt=item['prompt'],answers=[answer]+choices,
                                  hint='Use the printed account.',work=reason)])
            ET.SubElement(variant,W+'item',id=str(j),answer='1 for the idea, 1 for a supporting detail. '+reason).text = item['prompt']
            ET.SubElement(ref,S+'assessment',id=f'A{i}',page=str(item['page']))
            sources.append(dict(label=f"A{i} p. {item['page']}",url=link(data,'teacher',item['page'])))
        ET.SubElement(ref,S+'assessment',id='B',page=str(last))
        ET.SubElement(variant,W+'item',id='3',answer='1 for a clear position, 1 for explaining evidence. Either side is valid. '+ch['evidence']).text = (
            'In a paragraph, support or challenge this claim with evidence. “'+source['claim']+'”')
        sources.extend([dict(label=f'B p. {last}',url=link(data,'teacher',last)),
                        dict(label='Key p. 98',url=link(data,'teacher',98))])
        rooms[key] = dict(practice=practice,sources=sources)
        files[f'worksheets/{COURSE}/{key}.xml'] = xml(node)
    return files,rooms


def check(base):
    data = inventory(base)
    index = json.loads((base/SOURCE/'assessment.json').read_text())
    files, rooms = generate(data,index)
    for path,content in files.items():
        require((base/path).read_text()==content, f'stale {path}, run scripts/bayou.py --write')
    return rooms, dict(index=link(data,'teacher',62), license=LICENSE,
                       attribution='Bayou Bridges · Core Knowledge Foundation & Louisiana Dept. of Education · Adapted · CC BY-NC-SA 4.0',
                       notice=CREDIT+' '+data['changes']+' '+LICENSE)
