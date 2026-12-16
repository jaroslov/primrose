"""Compile Bluebonnet Grade 6–8 student editions into a local index and workbook."""
import argparse
import hashlib
import json
import re
import sqlite3
import subprocess
import tempfile
from pathlib import Path

from curriculum import ROOT, clean
from equations import link, worksheet
from credits import CREDIT, LICENSE

SITE = Path(__file__).resolve().parents[1] / 'web/curricula/bluebonnet-secondary'
DB = ROOT / 'secondary.sqlite'
BASE = 'https://d1yqpar94jqbqm.cloudfront.net/documents/'
SCHEMA = """
CREATE TABLE book (grade INTEGER, volume INTEGER, url TEXT, sha TEXT, license TEXT,
                   PRIMARY KEY(grade,volume));
CREATE VIRTUAL TABLE page USING fts5(grade UNINDEXED, volume UNINDEXED, pdf UNINDEXED, body);
CREATE TABLE topic (id TEXT PRIMARY KEY, title TEXT, grade INTEGER, volume INTEGER, pdf INTEGER);
CREATE TABLE lesson (id TEXT PRIMARY KEY, topic TEXT REFERENCES topic, title TEXT, pdf INTEGER);
CREATE TABLE skill (topic TEXT REFERENCES topic, pdf INTEGER, statement TEXT);
CREATE TABLE edge (src TEXT, relation TEXT, dst TEXT, PRIMARY KEY(src,relation,dst));
CREATE TABLE warning (location TEXT, message TEXT);
"""


def read_book(grade, volume, offline):
    path = ROOT / f'BL_G{grade}_SE_Vol_{volume}.pdf'
    url = BASE + path.name
    if not path.exists():
        if offline:
            raise ValueError(f'Missing {path.name}. Run build without --offline.')
        temp = path.with_suffix('.part')
        subprocess.run(['curl', '-fLsS', '--retry', '2', url, '-o', str(temp)], check=True)
        temp.replace(path)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    cache = ROOT / f'{digest}.utf8.layout'
    if not cache.exists():
        text = subprocess.check_output(['pdftotext', '-layout', '-enc', 'UTF-8', str(path), '-'])
        with tempfile.NamedTemporaryFile(dir=ROOT, delete=False) as tmp:
            tmp.write(text)
        Path(tmp.name).replace(cache)
    pages = cache.read_text().removesuffix('\f').split('\f')
    if not clean(pages[0]).startswith(f'EDITION 1 Grade {grade} Volume {volume} STUDENT EDITION'):
        raise ValueError(f'Unexpected cover in {path.name}')
    if LICENSE not in clean(pages[-1]) or 'Carnegie Learning' not in clean(pages[-1]):
        raise ValueError(f'Check license in {path.name} before compiling')
    return pages, url, digest


def skills(raw):
    # Preserve row breaks where possible. These are evidence candidates, not gates.
    rows = re.split(r'of Topic\s+Topic\s+Topic', raw, maxsplit=1)
    if len(rows) != 2:
        return []
    body = re.split(r'At the end of the topic|continued on the next page|MODULE \d', rows[1])[0]
    parts = re.split(r'\n\s*\n|(?<=\.)\n *(?=[a-z]+ing\b)', body)
    return [clean(s) for s in parts if clean(s)]


def parse(db, grade, volume, pages):
    last_topic = None
    for pdf, raw in enumerate(pages, 1):
        body = clean(raw).replace('\u00ad','')
        db.execute('INSERT INTO page VALUES(?,?,?,?)', (grade, volume, pdf, body))
        tag = re.search(r'MODULE (\d+) • TOPIC (\d+) • LESSON (\d+) \d+$', body)
        title = re.match(r'^(\d+) (.+?) OBJECTIVES?\b', body[:350])
        if tag and title:
            m, t, n = tag.groups()
            if title[1] != n:
                raise ValueError(f'Conflicting lesson numbers at {grade}/{volume}/{pdf}')
            key = f'g{grade}m{m}t{t}'
            db.execute('INSERT INTO lesson VALUES(?,?,?,?)', (key+'l'+n,key,title[2],pdf))
        heading = re.match(r'TOPIC (\d+) SELF-REFLECTION Name: (.+?) When you', body)
        if heading:
            ref = re.search(r'MODULE (\d+) • TOPIC (\d+) • SELF-REFLECTION', body)
            if not ref or ref[2] != heading[1]:
                raise ValueError(f'Check reflection at {grade}/{volume}/{pdf}')
            last_topic = f'g{grade}m{ref[1]}t{ref[2]}'
            db.execute('INSERT INTO topic VALUES(?,?,?,?,?)',
                       (last_topic,heading[2],grade,volume,pdf))
        if last_topic and re.match(r'TOPIC \d+ SELF-REFLECTION',body):
            for statement in skills(raw):
                db.execute('INSERT INTO skill VALUES (?,?,?)',(last_topic,pdf,statement))
        else:
            last_topic = None


def validate(db):
    for grade, expected in [(6,14),(7,13),(8,13)]:
        topics = db.execute('SELECT id FROM topic WHERE grade=? ORDER BY volume,pdf',(grade,)).fetchall()
        if len(topics) != expected:
            raise ValueError(f'Grade {grade}: found {len(topics)} topics, expected {expected}')
        if len({key.split('t')[0] for (key,) in topics}) != 5:
            raise ValueError(f'Grade {grade}: expected five modules')
        previous = None
        for (key,) in topics:
            lessons = db.execute('SELECT id FROM lesson WHERE topic=? ORDER BY pdf',(key,)).fetchall()
            if not lessons or not db.execute('SELECT 1 FROM skill WHERE topic=?',(key,)).fetchone():
                raise ValueError(f'{key}: missing lessons or reflection statements')
            for i,(lesson,) in enumerate(lessons,1):
                if lesson != key+'l'+str(i):
                    raise ValueError(f'{lesson}: gap in published sequence')
                if previous:
                    db.execute("INSERT INTO edge VALUES(?,'published_next',?)",(previous,lesson))
                previous = lesson
        toc = db.execute("""SELECT body FROM page WHERE grade=? AND volume=1
                            AND body LIKE 'Course Table of Contents%' ORDER BY pdf""",(grade,))
        listed = sum(len(re.findall(r'\bLESSON \d+',r[0])) for r in toc)
        actual = db.execute('SELECT count(*) FROM lesson JOIN topic ON topic.id=lesson.topic WHERE grade=?',(grade,)).fetchone()[0]
        if (listed,actual) != {6:(59,59),7:(51,52),8:(50,50)}[grade]:
            raise ValueError(f'Grade {grade}: check {listed} TOC entries against {actual} openings')
        if listed != actual:
            db.execute('INSERT INTO warning VALUES(?,?)',(f'G{grade}',f'{listed} TOC entries vs {actual} lesson openings'))
    if db.execute('PRAGMA foreign_key_check').fetchall():
        raise ValueError('Lesson refers to a missing topic')


def report(db):
    for grade in (6,7,8):
        counts = [db.execute('SELECT count(*) FROM '+table+' WHERE '+column+' LIKE ?',
                             (f'g{grade}%',)).fetchone()[0]
                  for table,column in [('topic','id'),('lesson','id'),('skill','topic')]]
        print(f'Grade {grade}: {counts[0]} topics, {counts[1]} lessons, {counts[2]} skill candidates')
    for row in db.execute('SELECT * FROM warning'):
        print('CHECK', *row)
    for row in db.execute("SELECT * FROM edge WHERE relation != 'published_next'"):
        print(*row)


def build(offline, check):
    ROOT.mkdir(parents=True,exist_ok=True)
    output = SITE / 'equations-data.js'
    with tempfile.TemporaryDirectory(dir=ROOT) as folder:
        temp = Path(folder) / DB.name
        db = sqlite3.connect(temp)
        try:
            db.executescript(SCHEMA)
            for grade in (6,7,8):
                for volume in (1,2):
                    pages, url, digest = read_book(grade,volume,offline)
                    db.execute('INSERT INTO book VALUES(?,?,?,?,?)',(grade,volume,url,digest,LICENSE))
                    parse(db,grade,volume,pages)
            validate(db)
            rooms = link(db)
            payload = json.dumps(dict(version=1,credit=CREDIT,rooms=rooms),indent=2,ensure_ascii=False)
            data = '// Generated by compiler/secondary.py build\nconst compiled = '+payload+';\n'
            report(db)
            db.commit()
        finally:
            db.close()
        if check and output.read_text() != data:
            raise ValueError('Workbook differs. Rebuild and inspect the diff.')
        if not check:
            draft = Path(folder) / output.name
            draft.write_text(data)
            draft.replace(output)
        temp.replace(DB)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cmds = cli.add_subparsers(dest='command', required=True)
    make = cmds.add_parser('build')
    make.add_argument('--offline',action='store_true')
    make.add_argument('--check',action='store_true')
    cmds.add_parser('report')
    cmds.add_parser('catalog')
    cmds.add_parser('search').add_argument('phrase')
    cmds.add_parser('topic').add_argument('id')
    replay = cmds.add_parser('replay')
    replay.add_argument('room')
    replay.add_argument('seed',type=int)
    args = cli.parse_args()
    if args.command=='build':
        return build(args.offline,args.check)
    if args.command=='replay':
        print(json.dumps(worksheet(args.room,args.seed),indent=2,ensure_ascii=False))
        return
    if not DB.exists():
        cli.error('Run build first')
    with sqlite3.connect(DB) as db:
        if args.command=='report':
            report(db)
        elif args.command=='catalog':
            for row in db.execute('''SELECT t.id,t.title,
                    (SELECT count(*) FROM lesson WHERE topic=t.id),
                    (SELECT count(*) FROM skill WHERE topic=t.id)
                    FROM topic t ORDER BY grade,volume,pdf'''):
                print(f'{row[0]:8} {row[2]} lessons  {row[3]:2} skills  {row[1]}')
        elif args.command=='topic':
            row = db.execute('SELECT title,volume,pdf FROM topic WHERE id=?',(args.id,)).fetchone()
            if not row:
                cli.error('Unknown topic')
            print(row[0], 'volume',row[1],'reflection p.',row[2])
            for item in db.execute('SELECT id,pdf,title FROM lesson WHERE topic=?',(args.id,)):
                print(*item)
            for item in db.execute('SELECT pdf,statement FROM skill WHERE topic=?',(args.id,)):
                print(*item)
        else:
            phrase = '"'+args.phrase.replace('"','""')+'"'
            for item in db.execute("""SELECT grade,volume,pdf,snippet(page,3,'[',']','…',18)
                                      FROM page WHERE page MATCH ? ORDER BY rank LIMIT 10""",(phrase,)):
                print(*item)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.CalledProcessError, sqlite3.Error) as error:
        raise SystemExit(str(error))
