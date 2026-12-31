#!/usr/bin/env python3
"""Write one course's current translation catalog to stdout for review."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import publish
from compiler.translations import extract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('course', help='Practice workbook ID, e.g. matter')
    args = parser.parse_args()
    base = ROOT/'assets'
    _, all_books, books, _ = publish.edition(base, publish.ROOM_ALLOWLIST)
    if args.course == 'math':
        from compiler.algebra_drills import compile_links
        from compiler.math_languages import localize
        catalog = json.loads((base/'translations/math.json').read_text())
        source = {}
        decks, _, _ = compile_links(base, all_books)
        localize(all_books, publish.COURSE_PAGES, decks, source, None)
        print(json.dumps({k:catalog.get(k,v) for k,v in source.items()}, ensure_ascii=False, indent=2))
        return
    book = books.get(args.course)
    if not book or book.get('subject') == 'Language Arts':
        parser.error('Choose a published Math, Science or Social Studies practice workbook.')
    path = base/'translations'/(args.course+'.json')
    catalog = json.loads(path.read_text()) if path.exists() else {}
    print(json.dumps(extract(book, catalog), ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
