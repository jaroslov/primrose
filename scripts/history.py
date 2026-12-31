#!/usr/bin/env python3
"""Inventory publisher collections and archive printable history materials."""
import concurrent.futures
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
import time
from html import unescape

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler.archive import pages
from compiler import history, bayou

CACHE = ROOT/'.runtime/history'
OUT = ROOT/'assets/sources/history'
LA = 'https://doe.louisiana.gov/educators/instructional-support/bayou-bridges'
TX = 'https://education.texashistory.unt.edu/units/7/'
WAY = 'https://web.archive.org/web/20261112212848'


def get(pair):
    name,url = pair
    path = CACHE/name
    if CACHE.resolve() not in path.resolve().parents:
        raise ValueError(f'Invalid archive path {path}')
    if path.exists():
        return
    path.parent.mkdir(exist_ok=True,parents=True)
    tmp = path.with_suffix('.part')
    result = subprocess.run(['curl','--proto','=https','-fsSL','--max-time','50','--connect-timeout','10',
                             '-w','%{url_effective}',url,'-o',str(tmp)],capture_output=True,text=True)
    if result.returncode or (path.suffix=='.pdf' and not tmp.read_bytes().startswith(b'%PDF')):
        print(name,result.stderr.strip() or 'not PDF',flush=True)
        return False
    path.with_suffix('.url').write_text(result.stdout)
    tmp.replace(path)


def fetch(jobs):
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(get,jobs.items()))


def units():
    path = CACHE/'texas.html'
    home = path.read_text() if path.exists() else (ROOT/'.runtime/unt/wayback/home.html').read_text()
    return list(dict.fromkeys(re.findall(r'/units/7/([a-z-]+)/?"',home)))


def catalogs():
    get(('texas.html',WAY+'/https://education.texashistory.unt.edu/'))
    fetch({'bayou.html':LA, **{f'tx/{u}.html':WAY+'/'+TX+u+'/' for u in units()}})


def louisiana():
    html = (CACHE/'bayou.html').read_text()
    for grade,block in re.findall(r'<h3>Bayou Bridges Grade (\d) Teacher and Student Materials</h3>(.*?)(?=<h3>|$)',html,re.S):
        if grade not in '3678':
            continue
        for url,n,title,role in re.findall(r'href="([^"]+\.pdf[^"]*)"[^>]*>\s*<div>Unit (\d+) (.*?) (Teacher Guide|Student Reader|Workbook|Activity Pages and Assessments)</div>',block,re.I):
            key = {'teacher guide':'teacher','student reader':'reader','workbook':'workbook','activity pages and assessments':'activities'}[role.lower()]
            yield f'us/{grade}-{n}-{key}.pdf',unescape(url),unescape(title)


def texas():
    for unit in units():
        path = CACHE/f'tx/{unit}.html'
        if not path.exists():
            continue
        html = path.read_text()
        for lesson in dict.fromkeys(re.findall(r'/units/7/'+unit+r'/([\w-]+)/?"',html)):
            yield f'tx/{unit}/{lesson}.html',WAY+'/'+TX+unit+'/'+lesson+'/'


def collect():
    fetch({k:v for k,v,_ in louisiana() if k.endswith(('reader.pdf','teacher.pdf'))})
    sources()


def decode(path):
    target = path.with_suffix('.txt')
    if target.exists() and target.stat().st_mtime >= path.stat().st_mtime:
        return
    try:
        result = pages(path)
        if not result or not any(p.strip() for p in result):
            raise ValueError('no text')
        target.write_text('\f'.join(result))
    except Exception as exc:
        print(path,exc,flush=True)


def decode_all():
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(decode, sorted(CACHE.rglob('*.pdf'),key=lambda p:'teacher' not in p.name)))


def plans():
    for unit in units():
        path = CACHE/f'tx/{unit}.html'
        if path.exists():
            links = re.findall(r'https://education.texashistory.unt.edu/downloads/[^"]+/unit-plan/[^"]+\.pdf',path.read_text())
            if links:
                yield f'tx/{unit}/plan.pdf',WAY+'id_/'+links[0]


def sources():
    for name,url in plans():
        if (CACHE/name).exists(): continue
        get((name,url))
        time.sleep(1)
    for name,url in texas():
        if not (CACHE/name).exists():
            if get((name,url)) is False:
                time.sleep(5)
            time.sleep(1)


def document(path,url):
    return dict(path=str(path.relative_to(CACHE)),url=url,capture=path.with_suffix('.url').read_text(),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def index():
    catalog=dict(louisiana=LA,unt='https://education.texashistory.unt.edu/units/',us=[],tx=[])
    reviews=json.loads((OUT/'review.json').read_text())
    for key,url,title in sorted(louisiana()):
        if not key.endswith('teacher.pdf'):
            continue
        grade,number=map(int,key[3:6].split('-'))
        unit=dict(grade=grade,unit=number,title=title,license=bayou.LICENSE)
        bodies={}
        for filename,link,_ in louisiana():
            if not filename.startswith(key[:7]):
                continue
            role=filename[7:-4]
            if role in ('teacher','reader'):
                path=CACHE/filename
                body=path.with_suffix('.txt').read_text().split('\f')
                if 'ShareAlike' not in body[3] or '4.0' not in body[3]:
                    raise ValueError(f'Review rights for {filename}')
                bodies[role]=body
                unit[role]=dict(document(path,link),pages=len(body))
            else:
                unit[role]=link
        review = reviews.pop(f'{grade}-{number}', {})
        unit['chapters']=list(history.us_chapters(**bodies,review=review))
        if (grade,number)==(8,2):
            for ch,selected in zip(unit['chapters'],bayou.inventory(ROOT/'assets')['chapters']):
                for item in ch['items']:
                    if item['number'] in selected['items']:
                        item['pilot']='changingnation/'+selected['id']
                        item.pop('choices',None)
                        item.pop('prompt',None)
        catalog['us'].append(unit)
    if reviews:
        raise ValueError(f'Unknown units in review manifest {list(reviews)}')
    for i,unit in enumerate(units(),1):
        path=CACHE/f'tx/{unit}.html'
        html=path.read_text()
        lessons=re.findall(r'<h3 class="title[^"]*">\s*<a href="[^"]*/units/7/'+unit+r'/([\w-]+)/?"',html)
        declared=re.search(r'(\d+)\s+Lessons?',html)
        if len(lessons)!=(int(declared[1]) if declared else 0):
            raise ValueError(f'{unit} lesson count mismatch')
        row=dict(document(path,TX+unit+'/'),slug=unit,overview='unfinished section' not in html,
                 lessons=lessons,related=[Path(k).stem for k,_ in texas() if k.startswith('tx/'+unit+'/') and Path(k).stem not in lessons])
        if len(set(lessons))!=len(lessons):
            raise ValueError(f'{unit} duplicate lessons')
        catalog['tx'].append(row)
    if len(catalog['tx'])!=15 or len(catalog['us'])!=26:
        raise ValueError('Incomplete source catalog')
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')


def build():
    base=ROOT/'assets'
    for name in history.COURSES:
        files,rooms,_=history.generate(base,name)
        for key,data in files.items():
            path=base/key
            path.parent.mkdir(exist_ok=True,parents=True)
            path.write_text(data)
        print(name,len(rooms))


def audit():
    data=json.loads((OUT/'catalog.json').read_text())
    for name in history.COURSES:
        history.check(ROOT/'assets',name)
    by_item={}
    for grade in (3,6,7,8):
        for u,part,items in history.groups([u for u in data['us'] if u['grade']==grade]):
            course=next(c for c,g in history.COURSES.items() if g==grade)
            for j,(n,ch,item) in enumerate(items,1):
                route=course+'/unit'+chr(96+u['unit'])+chr(97+part)
                by_item.setdefault((grade,u['unit'],n,item['number']),[]).append(f'{route} Q{j}')
    for u in data['us']:
        for n,ch in enumerate(u['chapters'],1):
            for item in ch['items']:
                ref=(u['grade'],u['unit'],n,item['number'])
                route=by_item.get(ref) or [item.get('pilot') or item['defer']]
                print('US',*ref,'p.',item['page'],'key p.',item['keyPage'],'->',*route)
            print('US',u['grade'],u['unit'],n,'B p.',ch['paragraph'],'key p.',ch['paragraphKey'],'->', 'changingnation' if (u['grade'],u['unit'])==(8,2) else 'deferred')
    for u in data['tx']:
        print('Texas',u['slug'],len(u['lessons']),'lessons', 'overview compiled' if u['overview'] else 'unfinished at capture')


def resources():
    """List each archived UNT lesson, its printable files and unresolved links."""
    catalog=json.loads((OUT/'catalog.json').read_text())
    records=[]
    for unit in catalog['tx']:
        slug=unit['slug']
        for category in ['lessons','related']:
            for name in unit[category]:
                path=CACHE/'tx'/slug/(name+'.html')
                url=TX+slug+'/'+name+'/'
                record=dict(unit=slug,name=name,category=category,url=url)
                if path.exists():
                    record.update(document(path,url))
                    links=re.findall(r'https://education\.texashistory\.unt\.edu/downloads/[^"<> ]+?\.pdf',path.read_text())
                    record['pdfs']=sorted({unescape(link) for link in links
                        if not re.search(r'slideshow|slide-deck|bingo|game-card',link,re.I)})
                records.append(record)
    for name,url in plans():
        path=CACHE/name
        record=dict(category='plan',url=url.split('id_/')[1],unit=path.parent.name)
        if path.exists():
            decode(path)
            record.update(document(path,record['url']))
            record['pages']=len(path.with_suffix('.txt').read_text().split('\f'))
        records.append(record)
    (OUT/'texas-resources.json').write_text(json.dumps(records,indent=2)+'\n')
    for category in ['lessons','related','plan']:
        subset=[r for r in records if r['category']==category]
        print(category,sum('sha256' in r for r in subset),'of',len(subset),'available')
    print(len({url for r in records for url in r.get('pdfs',[])}),'distinct PDF links')


def packets(lesson='whats-the-story', earlier=False):
    """Stage the grade-level reading, worksheet and key for each matching lesson."""
    resources=json.loads((OUT/'texas-resources.json').read_text())
    for row in resources:
        if row.get('name')!=lesson:
            continue
        timestamp=row['capture'].split('/web/')[1].split('/')[0]
        for url in row['pdfs']:
            if not re.search(r'/(?:readings?-grade-level|worksheet-grade-level|answer-key)\.pdf$',url):
                continue
            if not re.fullmatch(r'https://education\.texashistory\.unt\.edu/downloads/documents/7/units/[a-z0-9/-]+\.pdf',url):
                raise ValueError(f'Unexpected UNT packet URL {url}')
            filename='papers/'+url.split('/units/',1)[1]
            if (CACHE/filename).exists():
                continue
            if earlier:
                if '/en/' not in url or url.endswith('answer-key.pdf'):
                    continue
                url=url.replace('/en/','/all/')
                filename=filename.replace('/en/','/all/')
            get((filename,f'https://web.archive.org/web/{timestamp}id_/{url}'))
            time.sleep(1)


def paper_index():
    resources=json.loads((OUT/'texas-resources.json').read_text())
    papers=[]
    urls={link for row in resources for link in row.get('pdfs',[])}
    for url in sorted(urls | {link.replace('/en/','/all/') for link in urls}):
        if '/units/' not in url:
            continue
        path=CACHE/'papers'/url.split('/units/',1)[1]
        if path.is_file():
            record=document(path,url)
            if url not in urls:
                record['edition']='earlier path, review separately'
            decode(path)
            txt=path.with_suffix('.txt')
            if txt.exists():
                record['pages']=len(txt.read_text().split('\f'))
            papers.append(record)
    (OUT/'texas-packets.json').write_text(json.dumps(papers,indent=2)+'\n')
    print(len(papers),'archived packet files,',sum(d.get('pages',0) for d in papers),'pages')


def verify_cache():
    data=json.loads((OUT/'catalog.json').read_text())
    records=json.loads((OUT/'texas-resources.json').read_text())
    records.extend(json.loads((OUT/'texas-packets.json').read_text()))
    for doc in [u[k] for u in data['us'] for k in ('teacher','reader')]+data['tx']+records:
        if 'sha256' in doc:
            path=CACHE/doc['path']
            if hashlib.sha256(path.read_bytes()).hexdigest()!=doc['sha256']:
                raise ValueError(f'Unexpected edition of {path}')
    print('Archived source checksums verified.')


if __name__=='__main__':
    import argparse
    tasks=dict(papers=paper_index,packets=packets,resources=resources,verify=verify_cache,catalogs=catalogs,collect=collect,sources=sources,decode=decode_all,index=index,build=build,audit=audit)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=tasks,default='audit',nargs='?')
    parser.add_argument('--lesson',default='whats-the-story',help='UNT lesson slug for packets')
    parser.add_argument('--earlier',action='store_true',help='Try legacy /all/ paths for missing student sheets')
    args=parser.parse_args()
    if args.action=='packets':
        packets(args.lesson,args.earlier)
    else:
        tasks[args.action]()
