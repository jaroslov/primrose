"""Index printable chapter assessments, retaining source and key page numbers."""
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from . import bayou
from .proposals import C, S, W, xml


def require(condition,message):
    if not condition:
        raise ValueError('History: '+message)


def clean(s):
    return ' '.join(s.replace('\u00ad','').split())


def selection(item):
    options = item['choices']
    letters = 'abcdef'[:len(options)]
    keys = item['key'].split(',')
    count = re.search(r'Select the (two|three) correct answers\.$', item['prompt'])
    expected = {'two':2, 'three':3}[count[1]] if count else 1
    require(4 <= len(options) <= 6 and len(set(options)) == len(options) and all(options)
            and len(keys) == len(set(keys)) == expected
            and all(k in list(letters) for k in keys), 'invalid choices or selection count')
    return [options[letters.index(k)] for k in keys]


def reviewed(row, prompt, labels, options):
    require(labels == list('abcdef'[:len(options)]) and
            not any(re.search(r'LABB|\ufffd|\bUse the\b|\bquestions? \d', x) for x in options),
            'review choice extraction')
    if prompt.startswith('Use '):
        # Only reviewed, self-contained text sources. Preserve the attribution
        # whether it appears in the instruction or follows the quotation.
        match = re.fullmatch(
            r'Use (?:this|the) (?:excerpt|quote|quotation)(?: from (.+?))? '
            r'to answer the (?:following )?question\. (.+?) ((?:Which|What|In this|To what|Jefferson’s|Based on).+\?)',
            prompt)
        require(match, 'review missing passage')
        row['evidence'] = (match[1] + ' — ' if match[1] else '') + match[2]
        prompt = match[3]
    row['review'] = row.pop('defer')
    row.update(prompt=prompt, choices=options)
    selection(row)


def us_chapters(teacher,reader,review=()):
    text = '\f'.join(teacher)
    headings = list(re.finditer(r'(?m)(?:^|\f)Chapter Assessments[ \t]*$',text))
    require(headings, 'no assessment key')
    key = headings[-1]
    # Ignore embedded "Part B." labels in multi-part Part A questions.
    keys = list(re.finditer(r'Chapter\s+(\d)\s+A\.\s*(.*?)\s*(?<!Part )B\.',text[key.end():],re.S))
    starts = [i for i,p in enumerate(teacher) if 'Assessment: Chapter' in p]
    readings = [i for i,p in enumerate(reader) if re.search(r'(?m)^\s*Chapter [123]\s*$',p)]
    require(len(starts)==len(keys)==len(readings) and starts, f'chapter keys {len(starts)} vs {len(keys)}')
    for n,(start,k) in enumerate(zip(starts,keys),1):
        require(int(k[1])==n, 'key order')
        matches = list(re.finditer(r'(\d+)(?:\.\s*([1-4]?[a-f](?:,\s*[1-4]?[a-f])*)'
                                   r'|\s+(Part A\.\s*[a-f]\s+Part B\.\s*[a-f]))',k[2]))
        answers=[(m[1],m[2] or m[3]) for m in matches]
        title = clean(teacher[start].split('Assessment: Chapter')[1].split('A.')[0]).lstrip('123 —–-')
        stop = starts[n] if n<len(starts) else next(i for i in range(start+1,len(teacher)) if 'Performance Task' in teacher[i])
        paragraphs=[p+1 for p in range(start,stop)
                    if re.search(r'(?m)^(?:B|\d+)\.\s+On your own paper', teacher[p])]
        require(len(paragraphs)==1, 'missing or duplicate written response')
        items = []
        for page in range(start,stop):
            body = teacher[page].split('LABB_')[0]
            if 'Assessment: Chapter' in body:
                body = body.split('Assessment: Chapter')[1]
            body = re.split(r'(?m)^(?:B|\d+)\.\s+On your own paper',body)[0]
            parts = re.split(r'(?m)^[ \t]*(\d+)\.[ \t]*(?![a-z] *[,.)])(?=[A-Z“\n])',body)
            for num,block in zip(parts[1::2],parts[2::2]):
                i = len(items)+1
                require(int(num)==i and i<=len(answers) and int(answers[i-1][0])==i, f'{n} p{page+1} item {num} expected {i} of {len(answers)}')
                answer=clean(answers[i-1][1]).replace(', ', ',')
                row=dict(number=i,page=page+1,key=answer,
                         keyPage=text[:key.end()+k.start(2)+matches[i-1].start()].count('\f')+1)
                fields=re.split(r'(?m)^[ \t]*([a-f])\)\s*',block)
                prompt = clean(re.split(r'\(\s*[3678]\s*\.',fields[0])[0])
                choices = list(map(clean,fields[2::2]))
                if answer.startswith('Part '):
                    row['defer']='multipart'
                elif not re.fullmatch('[a-d]',answer):
                    row['defer']='multiple selections'
                elif fields[1::2]!=list('abcd') or not all(choices):
                    row['defer']='layout'
                elif not re.match(r'^(Who|What|How|Where|When|Why|Which|In |During |According to the [A-Z])',prompt) or not prompt.endswith('?') or re.search(
                        r'\b(this|maps|longitude|column|arrow|author|poem|Equiano|map|image|picture|graph|illustration|table|cartoon|poster|passage|photo|photograph|excerpt|quotation|quote|diagram|list|chart|timeline|these|shown|above|below|source|drawing|painting|document|speech|visual|selection|text|sources|detail belongs|blank|evidence provided)\b',prompt,re.I):
                    row['defer']='source or context review'
                elif len(prompt)>162 or sum(map(len,choices))>490 or any(re.search(r'LABB|\ufffd|\bUse the\b|\(\d\.\d|\bquestions? \d',x) for x in choices):
                    row['defer']='print review'
                else:
                    row.update(prompt=prompt.replace('Lewis Hines','Lewis Hine'),choices=choices)
                if f'{n}.{i}' in review:
                    require('defer' in row, 'review no longer needed')
                    reviewed(row,prompt,fields[1::2],choices)
                items.append(row)
        require(len(items)==len(answers), f'{n} item count {len(items)} vs {len(answers)}')
        yield dict(title=title,reader=readings[n-1]+1,paragraph=paragraphs[0],
                   paragraphKey=text[:key.end()+k.end()].count('\f')+1,
                   start=start+1,end=stop,key=text[:key.end()+k.start()].count('\f')+1,items=items)


SOURCE = Path('sources/history')
COURSES = {'ushistoryprimary':3,'ushistorycolonies':6,'ushistoryrepublic':7,'ushistorymodern':8,'texaseras':None}
TITLES = {3:'American history',6:'Exploration through the Constitution',7:'The republic through Reconstruction',
          8:'The United States since Reconstruction',None:'Texas eras'}
TEXAS_LICENSE = 'https://creativecommons.org/licenses/by-nc/4.0/'


def source_link(label,url):
    return dict(label=label,url=url)


def validate(unit):
    for role in ('teacher','reader'):
        doc=unit[role]
        require(doc['url'].startswith('https://doe.louisiana.gov/') and
                re.fullmatch('[0-9a-f]{64}',doc['sha256']), 'missing source metadata')
    total=unit['teacher']['pages']
    for chapter in unit['chapters']:
        require(0<chapter['reader']<=unit['reader']['pages'], 'reader page')
        require(0<chapter['start']<=chapter['paragraph']<=chapter['end']<chapter['paragraphKey']<=total,
                'assessment page range')
        for n,item in enumerate(chapter['items'],1):
            require(n==item['number'] and chapter['start']<=item['page']<=chapter['end']
                    and chapter['end']<item['keyPage']<=total, 'question or key reference')
            if 'prompt' in item:
                selection(item)
            require(sum(field in item for field in ('pilot','defer','prompt'))==1, 'item disposition')


def groups(data):
    # Use the existing three-item paper. Fill a partial final sheet with
    # review from the same unit and preserve the original assessment order.
    for unit in data:
        pool = []
        for n,ch in enumerate(unit['chapters'],1):
            for item in ch['items']:
                if 'prompt' in item and 'review' not in item:
                    pool.append((n,ch,item))
        require(len(pool)>=3, f"too few independent items for {unit['title']}")
        for start in range(0,len(pool),3):
            yield unit,start//3,pool[min(start,len(pool)-3):][:3]

        # Append extra sheets without renumbering or reshuffling any old sheet.
        extra = [(n,ch,item) for n,ch in enumerate(unit['chapters'],1)
                 for item in ch['items'] if 'review' in item]
        documents = [entry for entry in extra if 'evidence' in entry[2]]
        independent = [entry for entry in extra if 'evidence' not in entry[2]]
        part = (len(pool)+2)//3
        while documents or independent:
            paper = [documents.pop(0)] if documents else []
            while independent and len(paper)<3:
                paper.append(independent.pop(0))
            yield unit,part,paper+pool[:3-len(paper)]
            part += 1


def generate(base,name):
    grade = COURSES[name]
    catalog = json.loads((base/SOURCE/'catalog.json').read_text())
    us = grade is not None
    if us:
        units = [u for u in catalog['us'] if u['grade']==grade]
        require([u['unit'] for u in units]==list(range(1,8 if grade in (3,8) else 7)), 'missing unit')
        reviews=json.loads((base/SOURCE/'review.json').read_text())
        for u in units:
            validate(u)
            selected=reviews.get(f"{grade}-{u['unit']}",{})
            actual={f"{n}.{item['number']}":'passage' if item.get('evidence') else 'independent'
                    for n,ch in enumerate(u['chapters'],1) for item in ch['items'] if 'review' in item}
            require(actual==selected, 'review manifest or passage mismatch')
        series = 'Bayou Bridges'
        credit = bayou.CREDIT+' Primrose selected and reformatted assessment items and added reasoning marks and practice. CC BY-NC-SA 4.0.'
        packet = dict(index=catalog['louisiana'],license=bayou.LICENSE,notice=credit+' '+bayou.LICENSE,
                      attribution='Bayou Bridges · Core Knowledge Foundation & Louisiana Dept. of Education · Adapted · CC BY-NC-SA 4.0',
                      assessment=True)
    else:
        units = catalog['tx']
        notes = json.loads((base/SOURCE/'texas.json').read_text())
        require([u['slug'] for u in units if u['overview']]==list(notes), 'Texas overview coverage')
        series = 'Texas History for Teachers'
        credit = 'UNT Libraries · Texas History for Teachers. Primrose condensed the era overviews and added questions and scoring guidance. CC BY-NC 4.0.'
        packet = dict(index=catalog['unt'],license=TEXAS_LICENSE,attribution='Adapted from UNT Libraries · Texas History for Teachers · CC BY-NC 4.0')
    level = f'Grade {grade} · U.S. History' if us else 'Grade 7 · Texas History'
    course = ET.Element(C+'curriculum', id=name, version='1', kind='equations',level=level,
                        subject='Social Studies',title=TITLES[grade], textbook=series)
    ET.SubElement(course,S+'credit').text=credit
    guide=ET.SubElement(course,C+'guidance')
    for tag,value in dict(completion='You completed the history review.',teacher='Check the reasoning as well as the answer.',
                          parent='History review',goal='Explain a historical conclusion using facts.',
                          activity='Ask which fact best supports an answer.',hint='Look for a cause or consequence.').items():
        ET.SubElement(guide,C+tag).text=value
    files,rooms={},{}
    previous=None
    def sheet(key,title,example,direction,lesson,url,sources,questions,drills=None):
        nonlocal previous
        require(key not in rooms and len(questions)==3,'invalid history room')
        node=ET.Element(W+'worksheet',id=key)
        for tag,value in dict(title=title,example=example,direction=direction,parent='Which detail supports your answer?',
                              rubric='Accept equivalent reasoning. {answer}').items():
            ET.SubElement(node,W+tag).text=value
        ref=ET.SubElement(node,S+'reading',lesson=lesson,url=url,license=packet['license'])
        for i,r in enumerate(sources,1):
            ET.SubElement(ref,S+'reference',id=str(i),**r)
        ET.SubElement(node,W+'gate',competency=name,level=key,**({'after':previous} if previous else {'entry':'yes'}))
        previous=key
        variant=ET.SubElement(ET.SubElement(node,W+'work',kind='equations',surface='blank'),W+'variant',seed='0')
        for j,(prompt,criteria) in enumerate(questions,1):
            ET.SubElement(variant,W+'item',id=str(j),answer=criteria).text=prompt
        files[f'worksheets/{name}/{key}.xml']=xml(node)
        rooms[key]=dict(sources=sources)
        if drills:
            rooms[key]['practice']=drills
    if us:
        unit_cards={}
        for u,part,items in groups(units):
            teacher=u['teacher']['url']
            reader=u['reader']['url']
            number=u['unit']
            questions,refs,cards=[],[],[]
            require(u['license']==bayou.LICENSE,'review unit license')
            for j,(n,ch,item) in enumerate(items,1):
                opts=item['choices']
                answers=selection(item)
                choices='\n'.join(f'{letter}.  {text}' for letter,text in zip('ABCDEF',opts))
                keyed=' / '.join(f'{k.upper()}. {value}' for k,value in zip(item['key'].split(','),answers))
                rule = ('One mark for exactly these choices in any order, without extras' if len(answers)>1
                        else 'One mark for the answer')
                questions.append((item['prompt']+'\n'+choices,
                                  f"{keyed} — {rule} and one for accurate reasoning."))
                if 'review' not in item:
                    cards.append(dict(prompt=item['prompt'],answers=answers+[o for o in opts if o not in answers],
                                      hint=f"Review chapter {n} of {u['title']}.",work=answers[0]))
                refs.append(source_link(f"Q{j} · Ch. {n} A{item['number']} · p. {item['page']}",teacher+f"#page={item['page']}"))
                for label,url in [('Key',teacher+f"#page={item['keyPage']}"),(f'Reader ch. {n}',reader+f"#page={ch['reader']}")]:
                    link=source_link(label,url)
                    if link not in refs: refs.append(link)
            key='unit'+chr(96+number)+chr(97+part)
            example=f'Unit {number} · Review {part+1}'
            direction='Write the letter of each answer and explain your choice. Use paper for more space.'
            if len(cards)==3:
                unit_cards.setdefault(number,{}).update((c['prompt'],c) for c in cards)
                decks=[[card for k,card in enumerate(cards) if k!=i] for i in range(3)]
            else:
                evidence=items[0][2].get('evidence')
                if evidence:
                    example=evidence
                direction=('Use the passage for Q1. ' if evidence else '')+'Write all correct letters for each question. Explain your choices.'
                decks=[[card for prompt,card in unit_cards[number].items() if prompt!=item['prompt']][:2]
                       for _,_,item in items]
            sheet(key,u['title']+f' · {part+1}',example,direction,
                  f'Unit {number} · Student Reader',reader+f"#page={items[0][1]['reader']}",refs,questions,decks)
            if len(cards)!=3:
                rooms[key]['extendedReview']=True
    else:
        plans=json.loads((base/SOURCE/'texas-resources.json').read_text())
        packets=json.loads((base/SOURCE/'texas-packets.json').read_text())
        for i,u in enumerate(units,1):
            if not u['overview']: continue
            title,reading,*tasks=notes[u['slug']]
            refs=[source_link('Archived overview',u['capture'])]
            for plan in plans:
                if plan['unit']==u['slug'] and plan['category']=='plan' and plan.get('pages'):
                    refs.append(source_link('Archived unit plan',plan['capture']))
            # Supplementary files are not the answer key for the adapted overview.
            for doc in packets:
                if not doc.get('pages') or '/units/'+u['slug']+'/lessons/whats-the-story/' not in doc['url']:
                    continue
                role=doc['url'].split('/')[-1].replace('-grade-level','').replace('.pdf','').replace('-',' ')
                refs.append(source_link('What’s the Story? · '+role,doc['capture']))
            sheet(u['slug'].replace('-',''),title,reading,'Use the account above. Support each answer with a detail.',
                  f'Unit {i} · Era Overview',u['url'],refs,
                  [(q,'One mark for the answer and one for supporting evidence. '+a) for q,a in tasks])
    ET.SubElement(course,C+'mastery',required=' '.join(rooms))
    files[f'curricula/{name}.xml']=xml(course)
    return files,rooms,packet


def check(base,name):
    files,rooms,packet=generate(base,name)
    for path,content in files.items():
        require((base/path).read_text()==content, f'stale {path}, run scripts/history.py build')
    return rooms,packet
