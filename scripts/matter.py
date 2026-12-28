#!/usr/bin/env python3
"""Archive, extract, regenerate or audit the Grade 5 science pilot."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler import matter
from compiler.archive import cached_pdf, pages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true',help='Download missing originals and extract')
    parser.add_argument('--extract',action='store_true',help='Recheck cached PDFs and extract offline')
    parser.add_argument('--write',action='store_true',help='Write generated assets')
    parser.add_argument('--cache',type=Path,default=ROOT/'.runtime/matter')
    args = parser.parse_args()
    base = ROOT/'assets'
    data = matter.inventory(base)
    target = base/matter.SOURCE/'assessment.json'
    if args.fetch or args.extract:
        index = matter.extract(pages(cached_pdf(args.cache,data,args.fetch)))
        if not args.write:
            matter.require(index==json.loads(target.read_text()), 'assessment index differs from PDFs')
    else:
        index = json.loads(target.read_text())
    if args.write:
        files,_ = matter.generate(data,index)
        target.write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
        for path,content in files.items():
            (base/path).parent.mkdir(exist_ok=True,parents=True)
            (base/path).write_text(content)
    matter.check(base)
    for start,end,label in data['ranges']:
        for page in range(start,end+1):
            print(page,label)
    for room in data['rooms']:
        for j,(part,points,_,_) in enumerate(room['items'],1):
            item = index[part.rstrip('abcdef')]
            print(f"p.{item['promptPage']} item {part} -> {room['id']} Q{j} -> key p.{item['answerPage']} ({points} pt)")


if __name__=='__main__':
    main()
