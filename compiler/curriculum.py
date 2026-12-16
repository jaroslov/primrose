"""Local Bluebonnet K–5 English teacher edition index. Page numbers are PDF pages."""
import argparse
import hashlib
import re
import sqlite3
import subprocess
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / ".runtime" / "bluebonnet"
SAMPLE = "BLMath_Gr1_M2_TE_ENG.pdf"
URL = "https://d1yqpar94jqbqm.cloudfront.net/documents/" + SAMPLE

SCHEMA = """
CREATE TABLE IF NOT EXISTS volume (
    id TEXT PRIMARY KEY, path TEXT, sha256 TEXT, source TEXT
);
CREATE TABLE IF NOT EXISTS lesson (
    volume TEXT, number INTEGER, topic TEXT, objective TEXT, start INTEGER,
    PRIMARY KEY(volume, number)
);
CREATE VIRTUAL TABLE IF NOT EXISTS page USING fts5(
    volume UNINDEXED, pdf UNINDEXED, topic UNINDEXED, lesson UNINDEXED,
    kind UNINDEXED, body
);
CREATE TABLE IF NOT EXISTS standard (
    volume TEXT, topic TEXT, code TEXT, pdf INTEGER,
    PRIMARY KEY(volume, topic, code)
);
CREATE VIEW IF NOT EXISTS sequence AS
    SELECT volume, number, lag(number) OVER w AS prior, lead(number) OVER w AS following
    FROM lesson WINDOW w AS (PARTITION BY volume ORDER BY start);
"""


def clean(text):
    text = unicodedata.normalize("NFKC", text).replace("\ufeff", "").replace("\u200b", " ")
    return " ".join(text.replace("\x07", "").split())


def index(db, path, source):
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    raw = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", "-", "-"],
                         input=data, stdout=subprocess.PIPE, check=True).stdout.decode()
    pages = raw.removesuffix("\f").split("\f")
    cover = clean(" ".join(pages[:2]))
    match = re.search(r"Teacher Edition K[–-]5 Math Grade (K|\d+) Module (\d+)", cover)
    edition = re.search(r"EDITION (\d+)", cover)
    if not match or not edition or "ENGLISH" not in cover:
        raise ValueError("Expected an English Bluebonnet K–5 teacher edition cover")
    volume = f"g{match[1]}m{match[2]}e{edition[1]}"
    topic = None
    starts = []
    flagged = []
    with db:
        for table in ("page", "lesson", "standard"):
            db.execute(f"DELETE FROM {table} WHERE volume=?", (volume,))
        db.execute("INSERT OR REPLACE INTO volume VALUES (?,?,?,?)",
                   (volume, str(path.resolve()), digest, source))
        for pdf, text in enumerate(pages, 1):
            body = clean(text)
            header = clean(text.partition("\n")[0])
            page_topic = None
            number = None
            kind = "other" if body else "blank"
            title = re.search(r"MODULE \d+ Topic ([A-Z])\b", body[:180])
            lesson = re.search(r"Lesson (\d+) (.*?)\d+\s*•\s*\d+$", header)
            if title:
                topic = title[1]
                kind = "topic"
                page_topic = topic
                codes = re.findall(r"\b(?:K|\d+)\.\d+[A-Z]\b", body.partition("Focus Standards")[0][:500])
                db.executemany("INSERT OR IGNORE INTO standard VALUES (?,?,?,?)",
                               [(volume, topic, code, pdf) for code in codes])
            elif "Module Overview" in header:
                kind = "overview"
            elif re.search(r"Topic [A-Z]", header):
                kind = "topic"
                page_topic = topic
            elif lesson:
                number = int(lesson[1])
                page_topic = topic
                kind = lesson[2].strip().lower() or "instruction"
                if kind == "answer key":
                    row = db.execute("SELECT topic FROM lesson WHERE volume=? AND number=?",
                                     (volume, number)).fetchone()
                    if not row:
                        raise ValueError(f"Unmatched answer key on PDF page {pdf}")
                    page_topic = row[0]
                if kind == "instruction" and (not starts or starts[-1] != number):
                    objective = re.search(r"Objective: (.*?) Suggested Lesson Structure", body[:900])
                    if not objective or not topic:
                        raise ValueError(f"Missing objective or topic on PDF page {pdf}")
                    starts.append(number)
                    db.execute("INSERT INTO lesson VALUES (?,?,?,?,?)",
                               (volume, number, topic, objective[1], pdf))
            elif "Lesson" in header:
                kind = "unresolved"
                flagged.append(pdf)
                footer = re.search(r"Lesson (\d+):", body[-300:])
                if footer and starts and int(footer[1]) == starts[-1]:
                    number = starts[-1]
                    page_topic = topic
            db.execute("INSERT INTO page VALUES (?,?,?,?,?,?)",
                       (volume, pdf, page_topic,
                        number, kind, body))
        if not starts or starts != list(range(1, len(starts) + 1)):
            raise ValueError(f"Unexpected lesson sequence {starts}")
    print(f"{volume}   {len(pages)} pages   {len(starts)} lessons   unresolved headers {flagged}")


def show(db, volume, number):
    row = db.execute("""SELECT topic, objective, start, prior, following
        FROM lesson JOIN sequence USING(volume, number) WHERE volume=? AND number=?""",
                     (volume, number)).fetchone()
    if not row:
        raise ValueError("Unknown lesson")
    topic, objective, start, prior, following = row
    print(f"{volume} / Topic {topic} / Lesson {number} / PDF p. {start}\n{objective}")
    print(f"Previous {prior}   Next {following}")
    related = db.execute("""SELECT number FROM lesson
        WHERE volume=? AND objective=? AND number!=? ORDER BY number""",
                         (volume, objective, number)).fetchall()
    if related:
        print("Same objective", ", ".join(str(r[0]) for r in related))
    codes = db.execute("SELECT code FROM standard WHERE volume=? AND topic=?", (volume, topic))
    print("Topic standards", " ".join(r[0] for r in codes))
    for kind, pages in db.execute("""SELECT kind, group_concat(pdf, ', ') FROM
        (SELECT kind,pdf FROM page WHERE volume=? AND lesson=? ORDER BY pdf)
        GROUP BY kind ORDER BY min(pdf)""", (volume, number)):
        print(f"{kind:22} {pages}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("sample")
    ingest = commands.add_parser("index")
    ingest.add_argument("files", nargs="+", type=Path)
    search = commands.add_parser("search")
    search.add_argument("phrase")
    search.add_argument("--kind")
    lesson = commands.add_parser("lesson")
    lesson.add_argument("volume")
    lesson.add_argument("number", type=int)
    read = commands.add_parser("read")
    read.add_argument("volume")
    read.add_argument("pdf", type=int)
    diagram = commands.add_parser("map")
    diagram.add_argument("volume")
    args = parser.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(ROOT / "curriculum.sqlite")
    db.executescript(SCHEMA)
    try:
        if args.action == "sample":
            path = ROOT / SAMPLE
            if not path.exists():
                temp = path.with_suffix(".part")
                subprocess.run(["curl", "-fLsS", URL, "-o", str(temp)], check=True)
                temp.replace(path)
            index(db, path, URL)
        elif args.action == "index":
            for path in args.files:
                index(db, path, URL if path.resolve() == ROOT / SAMPLE else None)
        elif args.action == "map":
            from curriculum_map import render
            render(db, args.volume, ROOT / f"{args.volume}.html")
        elif args.action == "read":
            row = db.execute("""SELECT coalesce(source, path), body FROM page
                JOIN volume ON volume.id=page.volume WHERE page.volume=? AND pdf=?""",
                             (args.volume, args.pdf)).fetchone()
            if row is None:
                raise ValueError("Unknown page")
            print(f"{row[0]}#page={args.pdf}\n{row[1]}")
        elif args.action == "lesson":
            show(db, args.volume, args.number)
        else:
            query = '"' + args.phrase.replace('"', '""') + '"'
            for row in db.execute("""SELECT volume, pdf, lesson, kind,
                    snippet(page, 5, '[', ']', '…', 22)
                    FROM page WHERE page MATCH ? AND (? IS NULL OR kind=?)
                    ORDER BY rank LIMIT 8""", (query, args.kind, args.kind)):
                print(f"{row[0]} p.{row[1]} L{row[2] or '-'} {row[3]}   {row[4]}")
    except (ValueError, OSError, sqlite3.Error, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
