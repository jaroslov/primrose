#!/usr/bin/env python3
"""Extract, generate and audit CKSci Grade 7 Unit 1."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler import chemistry
from compiler.archive import cached_pdf, pages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true',help='Fetch missing originals and extract')
    parser.add_argument('--extract',action='store_true',help='Verify the archived sources and re-extract')
    parser.add_argument('--write',action='store_true',help='Regenerate indexed fields and XML')
    args = parser.parse_args()
    base = ROOT/'assets'
    data = json.loads((base/chemistry.SOURCE/'chemistry.json').read_text())
    target = base/chemistry.SOURCE/'chemistry-fields.json'
    if args.fetch or args.extract:
        cache = ROOT/'.runtime/chemistry'
        fields = chemistry.extract(data,{k:pages(cached_pdf(cache,doc,args.fetch)) for k,doc in data['documents'].items()})
        if not args.write:
            chemistry.require(fields==json.loads(target.read_text()),'extraction drift')
    else:
        fields = json.loads(target.read_text())
    if args.write:
        files,_ = chemistry.generate(data,fields)
        target.write_text(json.dumps(fields,indent=2)+'\n')
        for path,content in files.items():
            (base/path).parent.mkdir(exist_ok=True,parents=True)
            (base/path).write_text(content)
    chemistry.check(base)
    for code,page,reason in chemistry.audit(data):
        print(code,page,'->',reason)
    for room in data['rooms']:
        print(room['id'],'->',*(f'{code} p.{page}' for code,page,_ in room['refs']))


if __name__=='__main__':
    main()
