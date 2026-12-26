# /// script
# requires-python = ">=3.10"
# dependencies = ["pypdfium2==5.15.2", "pillow==13.0.0"]
# ///
"""Render only reviewed, catalog-bound fallback pages into the local cache."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT/'.runtime/bluebonnet/math'


def filename(digest, page):
    return f'{digest}-{page}.png'


def source_page(base, ref):
    catalog = ET.parse(base/'catalogs/math.xml')
    books = [book for book in catalog.iterfind('.//{*}book') if book.get('id') == ref.get('book')]
    if len(books) != 1 or not ref.attrib['book'].isdigit():
        raise ValueError('Expected one catalog book for embedded assignment')
    book = books[0]
    if not re.fullmatch('[a-f0-9]{64}', book.get('sha256', '')):
        raise ValueError('Invalid source digest')
    start, page = int(ref.attrib['page']), int(ref.attrib['exercise'])
    openings = [int(item.attrib['page']) for item in book.findall('{*}lesson')]
    end = min((p for p in openings if p > start), default=int(book.attrib['pages'])+1)
    if start not in openings or not start <= page < end:
        raise ValueError(f'Exercise {page} outside catalog lesson {start}–{end-1}')
    return book.attrib, page


def render(book, page, offline):
    import pypdfium2 as pdf
    from math_import import download

    CACHE.mkdir(parents=True, exist_ok=True)
    source = CACHE/(book['id']+'.pdf')
    target = CACHE/filename(book['sha256'], page)
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        candidate = source
        if not source.exists():
            if offline:
                raise ValueError(f'Missing local PDF: {source}')
            candidate = Path(tmp)/'source.pdf'
            download('https://tealearn.instructure.com/files/'+book['id']+'/download', candidate)
        if hashlib.sha256(candidate.read_bytes()).hexdigest() != book['sha256']:
            raise ValueError(f'Catalog checksum mismatch for {book["name"]}')
        if candidate != source:
            os.replace(candidate, source)
        with pdf.PdfDocument(source) as document:
            if len(document) != int(book['pages']):
                raise ValueError('Unexpected source page count')
            sheet = document[page-1]
            bitmap = sheet.render(scale=3)
            image = bitmap.to_pil()
            output = Path(tmp)/'page.png'
            image.save(output)
            os.replace(output, target)
    print(f'{book["name"]} · PDF {page} → {target}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--offline', action='store_true')
    parser.add_argument('--edition', type=Path, default=ROOT/'assets')
    parser.add_argument('--missing', action='store_true')
    args = parser.parse_args()
    base = args.edition
    for path in sorted((base/'worksheets').glob('*/*.xml')):
        node = ET.parse(path)
        if node.find("{*}work[@kind='placeholder']") is None:
            continue
        for ref in node.findall('{*}student[@exercise]'):
            book, page = source_page(base, ref)
            if not args.missing or not (CACHE/filename(book['sha256'], page)).is_file():
                render(book, page, args.offline)
    import sys
    sys.path.insert(0,str(ROOT))
    from compiler.source_index import assignment_runs
    for _, book, _, pages, _ in assignment_runs(base):
        for page in pages:
            if not args.missing or not (CACHE/filename(book['sha256'], page)).is_file():
                render(book,page,args.offline)
