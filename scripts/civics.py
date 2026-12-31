#!/usr/bin/env python3
"""Extract, generate and audit Foundations of Freedom DBQs."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler import civics
from compiler.archive import cached_pdf, pages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true',help='Fetch missing originals and extract')
    parser.add_argument('--extract',action='store_true',help='Verify the archived sources and re-extract')
    parser.add_argument('--write',action='store_true',help='Regenerate the source index and XML')
    args = parser.parse_args()
    base = ROOT/'assets'
    data = json.loads((base/civics.SOURCE/'review.json').read_text())
    target = base/civics.SOURCE/'index.json'
    if args.fetch or args.extract:
        cache = ROOT/'.runtime/civics'
        index = civics.extract(data,{k:pages(cached_pdf(cache,doc,args.fetch)) for k,doc in data['documents'].items()})
        if not args.write:
            civics.require(index==json.loads(target.read_text()),'extraction drift')
    else:
        index = json.loads(target.read_text())
    if args.write:
        files,_ = civics.generate(data,index)
        target.write_text(json.dumps(index,indent=2)+'\n')
        for path,content in files.items():
            (base/path).parent.mkdir(exist_ok=True,parents=True)
            (base/path).write_text(content)
    civics.check(base)
    for code,page,reason in civics.audit(data,index):
        print(code,page,'->',reason)
    for entry in index:
        if 'room' in entry:
            for n,item in enumerate(entry['questions'],1):
                p=item['page']
                print(entry['room'],f'Q{n} -> student p.{p+10} -> teacher p.{p+14}')


if __name__=='__main__':
    main()
