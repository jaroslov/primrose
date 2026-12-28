#!/usr/bin/env python3
"""Archive, extract, regenerate or audit the CKLA Wilde pilot."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler import earnest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true',help='Download missing originals and extract')
    parser.add_argument('--extract',action='store_true',help='Recheck cached PDFs and extract offline')
    parser.add_argument('--write',action='store_true',help='Write generated assets')
    parser.add_argument('--cache',type=Path,default=ROOT/'.runtime/ckla')
    args = parser.parse_args()
    base = ROOT/'assets'
    data = earnest.inventory(base)
    target = base/earnest.SOURCE/'passages.json'
    if args.fetch or args.extract:
        index = earnest.extract(data,args.cache,args.fetch)
        if not args.write:
            earnest.require(index==json.loads(target.read_text()), 'passage index differs from PDFs')
    else:
        index = json.loads(target.read_text())
    if args.write:
        files,_ = earnest.generate(data,index)
        target.write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
        for path,content in files.items():
            (base/path).parent.mkdir(exist_ok=True,parents=True)
            (base/path).write_text(content)
    rooms,_ = earnest.check(base)
    for role,doc in data['documents'].items():
        for start,end,reason in doc.get('ranges',[]):
            for page in range(start,end+1):
                uses = [f"{room['id']} Q{i}" for room in data['rooms']
                        for i,item in enumerate(room['items'],1)
                        if item.get(role)==page or (role=='reader' and str(page) in room['reader'])]
                print(role,page,reason,', '.join(uses) or 'unused')
    for room in data['rooms']:
        print(room['id'],room['lines'],*[v['label'] for v in rooms[room['id']]['sources']])


if __name__=='__main__':
    main()
