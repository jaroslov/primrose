#!/usr/bin/env python3
"""Look up reviewed ELAR passages in either direction. No network or publishing."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill", help="exact skill name, e.g. comma-splice")
    parser.add_argument("--book", type=int, help="Gutenberg ebook number")
    parser.add_argument("--cache", type=Path, default=ROOT / ".runtime/elar")
    parser.add_argument("--check", action="store_true", help="verify selected local texts")
    parser.add_argument("--show", action="store_true", help="verify and print selected passages")
    args = parser.parse_args()
    books = json.loads((ROOT / "docs/elar-sources.json").read_text())
    found = False
    for book in books:
        number = book["id"]
        if args.book is not None and number != args.book:
            continue
        spans = [s for s in book["passages"] if args.skill in (None, s["skill"])]
        if not spans:
            continue
        found = True
        print(f'{number}  {book["title"]} ({book["edition"]}) [{book["status"]}]')
        print(f"https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt")
        if args.check or args.show:
            path = args.cache / f"{number}.txt"
            if not path.is_file():
                parser.error(f"Missing {path}")
            text = path.read_text(encoding="utf-8")
            if hashlib.sha256(text.encode()).hexdigest() != book["sha256_lf"]:
                parser.error(f"{path} changed. Review passage locations before updating the index.")
            lines = text.split("\n")
        for span in spans:
            start, end = span["lines"]
            print(f'  {span["skill"]}  L{start}-{end}  {span["label"]}')
            if args.check or args.show:
                if not 1 <= start <= end <= len(lines):
                    parser.error(f"Invalid range in {number}")
                if args.show:
                    print("\n".join(lines[start - 1:end]))
    if not found:
        parser.error("No matching passages")


if __name__ == "__main__":
    main()
