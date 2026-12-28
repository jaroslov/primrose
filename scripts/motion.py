#!/usr/bin/env python3
"""Audit Physics chapter 2 worked examples or rebuild the motion practice sets."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler import motion


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch',action='store_true',help='Fetch missing HTML and compare worked examples')
    parser.add_argument('--extract',action='store_true',help='Check cached examples offline')
    parser.add_argument('--write',action='store_true',help='Regenerate the index and assets')
    parser.add_argument('--cache',type=Path,default=ROOT/'.runtime/motion')
    args = parser.parse_args()
    base = ROOT/'assets'
    target = base/motion.SOURCE/'examples.json'
    if args.fetch or args.extract:
        index = motion.extract(args.cache,args.fetch)
        if not args.write:
            motion.require(index==json.loads(target.read_text()),'source changed, review before updating')
    else:
        index = json.loads(target.read_text())
    if args.write:
        files,_ = motion.generate(index)
        target.write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
        for path,content in files.items():
            (base/path).parent.mkdir(exist_ok=True,parents=True)
            (base/path).write_text(content)
    motion.check(base)
    for i,(key,uses) in enumerate(zip(motion.LESSONS,motion.USES),1):
        for j,tasks in enumerate(uses,1):
            number = f'2.{i}.{j}'
            row = index[number]
            print(number,row['anchor'],row['solution'],key+' Q'+','.join(tasks) if tasks else '',
                  motion.NOTES.get(number,''))


if __name__=='__main__':
    main()
