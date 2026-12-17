"""Stage TEA Bluebonnet math course files locally. Never write reviewed assets."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess

from curriculum import ROOT, clean

# Public course IDs from https://bluebonnet.tea.texas.gov/
COURSES = dict(zip('K 1 2 3 4 5 6 7 8 AlgI Geometry AlgII'.split(),
                   [9533,9539,9540,9541,9542,9543,9535,9544,9545,9546,11098,11097]))
HOST = 'https://tealearn.instructure.com'
CACHE = ROOT/'math'


def download(url, path, size=None):
    tmp = path.with_suffix('.part')
    subprocess.run(['curl','-fsSL','--retry-all-errors','--retry','2','--max-time','300','--proto','=https',
                    '-o',str(tmp),url],check=True)
    if size is not None and tmp.stat().st_size != size:
        raise ValueError('unexpected file size')
    tmp.replace(path)


def catalog(course):
    records = []
    for page in range(1,101):
        path = CACHE/f'{course}-{page}.json'
        download(f'{HOST}/api/v1/courses/{COURSES[course]}/files?per_page=100&page={page}',path)
        rows = json.loads(path.read_text())
        for row in rows:
            if row["display_name"].endswith("-ESP.pdf"):
                continue
            records.append(dict(course=course,id=row['id'],name=row['display_name'],
                                size=row['size'],mime=row['content-type']))
        if len(rows)<100:
            return records
    raise ValueError(f'{course}: pagination limit exceeded')


def inventory():
    CACHE.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        files = [row for group in pool.map(catalog,COURSES) for row in group]
    (CACHE/'inventory.json').write_text(json.dumps(files,indent=2))
    print(len(files),'files',sum(r['size'] for r in files)//1000000,'MB')


def primary(name):
    return bool(re.search(r'(-M\d+-Teacher|-Student-V\d+)-ENG\.pdf$',name))


def fetch(row):
    path = CACHE/f"{row['id']}.pdf"
    if path.exists() and path.stat().st_size == row['size']:
        return
    try:
        download(f"{HOST}/files/{int(row['id'])}/download",path,row['size'])
    except (ValueError,subprocess.CalledProcessError) as error:
        print(row['name'],str(error),flush=True)


def fetch_all():
    files = rows()
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(fetch,sorted(files,key=lambda r:not primary(r['name']))))


SCHEMA = """
CREATE TABLE IF NOT EXISTS book(id INTEGER PRIMARY KEY, course, name, sha256, pages, spine);
CREATE VIRTUAL TABLE IF NOT EXISTS page USING fts5(book UNINDEXED, pdf UNINDEXED, body);
CREATE TABLE IF NOT EXISTS lesson(book, pdf, topic, number, title, status, PRIMARY KEY(book,pdf));
CREATE TABLE IF NOT EXISTS issue(book, pdf, code, detail);
"""


def rows():
    return [r for r in json.loads((CACHE/'inventory.json').read_text())
            if r['course'] in COURSES and not r['name'].endswith('-ESP.pdf')]


def extract(row):
    path = CACHE/f"{row['id']}.pdf"
    if not path.exists() or path.stat().st_size != row['size']:
        return None,'missing or incomplete PDF'
    result = subprocess.run(['pdftotext','-layout','-enc','UTF-8',str(path),'-'],
                            stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if result.returncode:
        return None,result.stderr.decode(errors='replace')[:300]
    pages = result.stdout.decode().removesuffix('\f').split('\f')
    return hashlib.sha256(path.read_bytes()).hexdigest(),[clean(p).replace('\u00ad','') for p in pages]


def index(db):
    existing = set(db.execute('SELECT id,name FROM book'))
    todo = [r for r in rows() if (r['id'],r['name']) not in existing]
    with ThreadPoolExecutor(3) as pool:
        for i in range(0,len(todo),12):
            batch = todo[i:i+12]
            for row,(digest,pages) in zip(batch,pool.map(extract,batch)):
                if digest is None:
                    print(row['name'],pages,flush=True)
                    continue
                key = row['id']
                with db:
                    db.execute('INSERT INTO book VALUES(?,?,?,?,?,?)',
                               (key,row['course'],row['name'],digest,len(pages),primary(row['name'])))
                    db.executemany('INSERT INTO page VALUES(?,?,?)',
                                   ((key,n,body) for n,body in enumerate(pages,1)))
            print('Processed',min(i+12,len(todo)),'of',len(todo),flush=True)


def database():
    db = sqlite3.connect(CACHE/'english.sqlite')
    db.executescript(SCHEMA)
    return db


def scan(name, pages):
    """Return lesson anchors and review findings. Page text remains the evidence."""
    lessons, issues = [], []
    expected, seen = set(), set()
    module = re.search(r'-M(\d+)-Teacher-',name)
    topic = None
    for pdf, body in pages:
        if not body:
            issues.append((pdf,'empty-text','blank page or image only'))
            continue
        if module:
            heading = re.search(r'MODULE (\d+) Topic ([A-Z])\b',body[:190],re.I)
            if heading:
                topic = heading[2].upper()
            header = re.search(r'Lesson (\d+[AB]?)\b',body[:85])
            if header and body.startswith('BLUEBONNET'):
                expected.add((module[1],header[1]))
            start = re.search(r'Lesson (\d+[AB]?) Objectives?:\s*',body[:230])
            if not start:
                start = re.search(r'Lesson (\d+[AB]?)\b.{0,100}?Objectives?:\s*',body[:230])
            if not start or 'Lesson Objective:' in body[:start.end()]:
                continue
            number = start[1]
            title = re.split(r' Suggested Lesson| NOTES ON| ■ ',
                             body[start.end():start.end()+350])[0]
            code = (module[1],number)
            section = 'm'+module[1]+'t'+(topic or '?')
            if not topic or not title:
                issues.append((pdf,'ambiguous-opening',section+' lesson '+number))
        else:
            footer = re.search(r'MODULE (\d+) • TOPIC (\d+) • LESSON (\d+)\b',body[-120:])
            if not footer or 'COURSE GUIDE' in body[-60:]:
                continue
            m,t,number = footer.groups()
            section = f'm{m}t{t}'
            code = (section,number)
            expected.add(code)
            start = re.match(r'(\d+) (.+?) OBJECTIVES?\b',body[:350])
            if not start:
                continue
            if start[1] != number:
                issues.append((pdf,'number-mismatch',section+' lesson '+number))
                continue
            title = start[2]
        if code in seen:
            issues.append((pdf,'duplicate-opening',str(code)))
            continue
        seen.add(code)
        lessons.append((pdf,section,number,title))
    for key in sorted(expected-seen):
        issues.append((None,'missing-opening',' '.join(key)))
    if not lessons:
        issues.append((None,'unsupported-layout',name))
    return lessons,issues


def compile_equations(db):
    """Apply the existing evidence and license checks to the new portal copies."""
    import secondary
    evidence = sqlite3.connect(':memory:')
    evidence.executescript(secondary.SCHEMA)
    books = list(db.execute("SELECT id,course,name,sha256 FROM book WHERE spine AND course IN ('6','7','8')"))
    if len(books) != 6:
        raise ValueError('need six student volumes')
    for key,course,name,digest in books:
        volume = int(re.search(r'-V(\d+)-',name)[1])
        path = CACHE/f'{key}.pdf'
        raw = subprocess.check_output(['pdftotext','-layout','-enc','UTF-8',str(path),'-'],
                                      stderr=subprocess.DEVNULL)
        pages = raw.decode().removesuffix('\f').split('\f')
        if not any(clean(p).startswith(f'EDITION 1 Grade {course} Volume {volume} STUDENT EDITION')
                   for p in pages[:2]):
            raise ValueError(f'check cover of {name}')
        if not any(secondary.LICENSE in clean(p) and 'Carnegie Learning' in clean(p) for p in pages[-2:]):
            raise ValueError(f'check license of {name}')
        url = f'{HOST}/files/{key}/download'
        evidence.execute('INSERT INTO book VALUES(?,?,?,?,?)',(int(course),volume,url,digest,secondary.LICENSE))
        secondary.parse(evidence,int(course),volume,pages)
    secondary.validate(evidence)
    rooms = secondary.link(evidence)
    return rooms, secondary.equations(rooms,secondary.CREDIT), list(evidence.execute('SELECT * FROM warning'))


def audit(db):
    import csv
    import xml.etree.ElementTree as ET
    from proposals import S
    from tempfile import TemporaryDirectory

    issues = []
    bindings = {}
    output = CACHE/'proposals'
    if output.exists():
        # Never leave proposals from a previous build looking current.
        import time
        output.rename(CACHE/f'proposals-{time.time_ns()}')
    try:
        rooms, files, warnings = compile_equations(db)
        for location,detail in warnings:
            issues.append((None,None,'source-warning',location+' '+detail))
        with TemporaryDirectory(dir=CACHE) as tmp:
            for name,data in files.items():
                path = Path(tmp)/name
                path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(data)
            Path(tmp).rename(output)
        for key,room in rooms.items():
            book = int(room['url'].split('/')[-2])
            bindings[book,room['page']] = key
            reviewed = Path(__file__).resolve().parents[1]/'assets/worksheets/equations'/f'{key}.xml'
            if reviewed.exists():
                old = ET.parse(reviewed).find(S+'student')
                if old is None or old.get('sha256') != room['sha256']:
                    prior = old.get('page') if old is not None else '?'
                    issues.append((book,room['page'],'source-changed',f'{key} previously p. {prior}'))
    except (ValueError, OSError, subprocess.CalledProcessError, sqlite3.Error) as error:
        issues.append((None,None,'generator-failed',str(error)))

    sources = {}
    for key,pdf,body in db.execute('SELECT * FROM page WHERE book IN (SELECT id FROM book WHERE spine)'):
        sources.setdefault(key,[]).append((pdf,body))
    books = dict(db.execute('SELECT id,name FROM book'))
    lessons = []
    for row in rows():
        key = row['id']
        if key not in books:
            issues.append((key,None,'not-indexed',row['name']))
        elif primary(row['name']):
            found, flags = scan(row['name'], sorted(sources.get(key,[])))
            issues.extend((key,*flag) for flag in flags)
            for pdf,section,number,title in found:
                status = bindings.pop((key,pdf),None)
                if not status:
                    status = 'no-generator'
                    issues.append((key,pdf,status,section+' lesson '+number))
                lessons.append((key,pdf,section,number,title,status))
        elif not row['name'].endswith('-ENG.pdf'):
            issues.append((key,None,'unknown-file',row['name']))
    for (key,pdf),room in bindings.items():
        issues.append((key,pdf,'unmatched-binding',room))
    with db:
        db.execute('DELETE FROM lesson')
        db.execute('DELETE FROM issue')
        db.executemany('INSERT INTO lesson VALUES(?,?,?,?,?,?)',lessons)
        db.executemany('INSERT INTO issue VALUES(?,?,?,?)',issues)
    for table in ('lesson','issue'):
        result = db.execute(f"""SELECT b.course,b.name,t.*,b.sha256 FROM {table} t
                                LEFT JOIN book b ON b.id=t.book ORDER BY b.course,b.name,t.pdf""")
        with (CACHE/f'{table}.csv').open('w',newline='') as stream:
            writer = csv.writer(stream)
            writer.writerow([col[0] for col in result.description])
            writer.writerows(result)
    report(db)
    return not any(i[2] in ('not-indexed','generator-failed','unmatched-binding') for i in issues)


def report(db):
    print('Course | PDFs | pages | lesson openings | generated rooms')
    for course in COURSES:
        counts = db.execute('SELECT count(*),sum(pages) FROM book WHERE course=?',(course,)).fetchone()
        lessons = db.execute("""SELECT count(*),count(nullif(status,'no-generator'))
                                FROM lesson JOIN book ON id=book WHERE course=?""",(course,)).fetchone()
        print(course,*counts,*lessons,sep=' | ')
    print('Review findings')
    for code,count in db.execute('SELECT code,count(*) FROM issue GROUP BY code ORDER BY code'):
        print(code,count)
    print('See',CACHE/'issue.csv')



def export(db):
    """Export a complete source catalog proposal without changing reviewed assets."""
    import xml.etree.ElementTree as ET
    N = '{urn:primrose:catalog:1}'
    ET.register_namespace('i',N[1:-1])
    root = ET.Element(N+'catalog',version='1')
    for course in COURSES:
        node = ET.SubElement(root,N+'course',id=course,
                             title='Grade '+course if course in 'K 1 2 3 4 5 6 7 8'.split()
                             else {'AlgI':'Algebra I','AlgII':'Algebra II'}.get(course,course))
        for key,name,digest,pages,spine in db.execute(
                'SELECT id,name,sha256,pages,spine FROM book WHERE course=? ORDER BY name',(course,)):
            book = ET.SubElement(node,N+'book',id=str(key),name=name,sha256=digest,
                                 pages=str(pages),primary=str(spine),url=f'{HOST}/files/{key}/download')
            for page,topic,number,title,status in db.execute(
                    'SELECT pdf,topic,number,title,status FROM lesson WHERE book=? ORDER BY pdf',(key,)):
                ET.SubElement(book,N+'lesson',id=str(page),page=str(page),topic=topic,number=number,
                              status=status).text=title
    for book,page,code,detail in db.execute("SELECT * FROM issue WHERE code!='no-generator' ORDER BY code,book,pdf"):
        ET.SubElement(root,N+'finding',id=hashlib.sha256(repr((book,page,code,detail)).encode()).hexdigest()[:20],book=str(book or ''),page=str(page or ''),code=code,detail=detail)
    ET.indent(root)
    target=CACHE/'catalog-proposal/catalogs/math.xml'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(ET.tostring(root,encoding='unicode')+'\n')
    print(target)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['inventory','fetch','build','report','search','export'])
    parser.add_argument('query',nargs='?')
    args = parser.parse_args()
    if args.action == 'inventory':
        inventory()
    elif args.action == 'fetch':
        fetch_all()
    else:
        db = database()
        if args.action == 'build':
            index(db)
            complete = audit(db)
            export(db)
            if not complete:
                raise SystemExit('Incomplete import. Inspect issue.csv.')
        if args.action == 'export':
            export(db)
        if args.action == 'report':
            report(db)
        if args.action == 'search':
            if not args.query:
                parser.error('search requires a phrase')
            phrase = '"' + args.query.replace('"','""') + '"'
            for hit in db.execute("""SELECT name,pdf,snippet(page,2,'[',']','...',14)
                                     FROM page JOIN book ON id=book WHERE page MATCH ?
                                     ORDER BY rank LIMIT 15""",(phrase,)):
                print(*hit)
