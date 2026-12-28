#!/usr/bin/env python3
"""Archive, extract, regenerate or audit the Bayou Bridges pilot."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler import bayou


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true',help='Download missing originals and extract')
    parser.add_argument('--extract',action='store_true',help='Recheck cached PDFs and extract offline')
    parser.add_argument('--write',action='store_true',help='Write generated assets')
    parser.add_argument('--cache',type=Path,default=ROOT/'.runtime/bayou')
    args = parser.parse_args()
    base = ROOT/'assets'
    data = bayou.inventory(base)
    target = base/bayou.SOURCE/'assessment.json'
    if args.fetch or args.extract:
        documents = {k:bayou.archive(args.cache,v,args.fetch) for k,v in data['documents'].items()}
        index = bayou.extract(documents['teacher'],documents['reader'],data)
        if not args.write:
            bayou.require(index==json.loads(target.read_text()), 'assessment index differs from PDFs')
    else:
        index = json.loads(target.read_text())
    if args.write:
        files,_ = bayou.generate(data,index)
        target.write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
        for path,content in files.items():
            (base/path).parent.mkdir(exist_ok=True,parents=True)
            (base/path).write_text(content)
    rooms,_ = bayou.check(base)
    for role,doc in data['documents'].items():
        for start,end,reason in doc['ranges']:
            print(role,start,end,reason)
    for n,(ch,source) in enumerate(zip(data['chapters'],index['chapters']),1):
        print(ch['id'],*[v['label'] for v in rooms[ch['id']]['sources']])
        for item in source['items']:
            i = item['id']
            route = f"{ch['id']} Q{ch['items'].index(i)+1} + drill" if i in ch['items'] else 'deferred'
            print(f"Teacher p.{item['page']} Ch.{n} A{i} -> {route} (key p.98)")
        print(f"Teacher p.{source['page']} Ch.{n} B -> {ch['id']} Q3 (key p.98)")


if __name__=='__main__':
    main()
