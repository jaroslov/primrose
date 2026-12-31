#!/usr/bin/env python3
"""Build Core Knowledge World History and report source coverage in both directions."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler import worldhistory as world
from compiler.archive import cached_pdf


def extract(data, fetch):
    from pypdf import PdfReader
    books = {}
    for role, doc in data['documents'].items():
        reader = PdfReader(cached_pdf(ROOT/'.runtime/world',doc,fetch))
        # Only parse the license, contents and assigned evidence in large readers.
        # Some unrelated maps exceed pypdf's content stream limits.
        needed = {4,5}
        if role != 'guide':
            for room in data['rooms']:
                if world.VOLUMES[room['volume']-1] == role:
                    for item in room['items']:
                        needed.update(item['pages'])
        books[role] = [page.extract_text() if role=='guide' or n in needed else ''
                       for n,page in enumerate(reader.pages,1)]
    return world.extract(data,books)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true',help='Download missing PDFs and extract')
    parser.add_argument('--extract',action='store_true',help='Verify local PDFs and repeat extraction')
    parser.add_argument('--write',action='store_true',help='Write the index and generated XML')
    args = parser.parse_args()
    base = ROOT/'assets'
    root = base/world.SOURCE
    data = json.loads((root/'review.json').read_text())
    path = root/'index.json'
    if args.fetch or args.extract:
        index = extract(data,args.fetch)
        if not args.write:
            world.require(index==json.loads(path.read_text()),'index drift')
    else:
        index = json.loads(path.read_text())
    if args.write:
        files,_ = world.generate(data,index)
        path.write_text(json.dumps(index,indent=2,ensure_ascii=False)+'\n')
        for name,content in files.items():
            (base/name).parent.mkdir(exist_ok=True,parents=True)
            (base/name).write_text(content)
    world.check(base)
    for book,page,reason in world.audit(data,index):
        print(book,page,'->',reason)
    for room in data['rooms']:
        for n,item in enumerate(room['items'],1):
            print(room['id'],f"Q{n} -> volume {room['volume']} {item['pages']} -> guide {item['guide']}")


if __name__ == '__main__':
    main()
