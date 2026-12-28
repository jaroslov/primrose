#!/usr/bin/env python3
"""Regenerate the UNT pilot or check and print the source-page inventory."""
import argparse
import json
import subprocess
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from compiler import unt, unt_source

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Regenerate curriculum and worksheet XML')
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument('--pdf-dir', type=Path, help='Verify all three original UNT PDFs')
    inputs.add_argument('--text-dir', type=Path, help='Verify UTF-8 text with form-feed page breaks')
    parser.add_argument('--review', action='store_true', help='Save extracted evidence in .runtime/unt')
    inputs.add_argument('--archive',action='store_true',help='Audit the earlier Wayback edition offline')
    inputs.add_argument('--fetch',action='store_true',help='Fetch missing Wayback files and audit')
    args = parser.parse_args()
    base = ROOT/'assets'
    if args.archive or args.fetch:
        report, missing = unt_source.archived_packet(base, ROOT/'.runtime/unt/wayback', args.fetch)
        for name, count in report.items():
            print(name, count, 'pages, checksum verified')
        print('Archived Grade Level reading and worksheet match the reviewed event map.')
        for url in missing:
            print('Missing from archive:',url)
    directory = args.pdf_dir or args.text_dir
    if args.review and not directory:
        parser.error('--review requires --pdf-dir or --text-dir')
    if directory:
        packet, _ = unt.inventory(base)
        try:
            report = unt_source.inspect_packet(directory, packet, '.txt' if args.text_dir else '.pdf')
        except (ValueError, OSError, subprocess.CalledProcessError) as error:
            parser.error(str(error))
        if args.review:
            path = ROOT/'.runtime/unt/review.json'
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
            print('Local evidence:', path)
        print('Checked UNT page assignments, headings, chart structure and dates.')
        for page in report['key']:
            for event in page['events']:
                if not event['significance_choice']:
                    print(f"Review event {event['id']}: no explicit significance letter in key.")
        for event in packet['events']:
            if 'reading_date' in event:
                print(f"Event {event['id']}: reading heading {event['reading_date'] or '(no date)'}, "
                      f"key {event['date']}")
    if args.write:
        for path, data in unt.generate(base).items():
            target = base/path
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(data)
    packet, refs = unt.check(base)
    for role,doc in packet['documents'].items():
        for page, ids in enumerate(doc['pages'],1):
            rooms = dict.fromkeys(packet['pairs'][(i-1)//2][0] for i in ids)
            print(f'{role} p.{page}', ids, *rooms, packet['dispositions'].get(f'{role}/{page}',''))
    for event in packet['events']:
        i = event['id']
        print(i,event['name'],refs[i],packet['conflicts'].get(str(i),''))
