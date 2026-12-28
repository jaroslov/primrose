"""Extract the Grade Level event chart and its evidence for editorial review."""
import re
import shutil
import subprocess
import unicodedata

from .unt import FILES

ORDINALS = 'first second third fourth fifth sixth seventh eighth'.split()
HEADINGS = {
    'reading': r'(?<!\d)(\d+)\s*\)\s*The\s+',
    'worksheet': r'\b(' + '|'.join(ORDINALS) + r')\s+significant\s+event\s*\(s\)\s*The\s+',
    'key': r'(?<!\d)(\d+)\s*\.\s*The\s+',
}
FIELDS = re.compile(r'a\.\s*When\s*:\s*(.+?)\s*b\.\s*What happened\s*:\s*(.+?)'
                    r'\s*c\.\s*Significance\s*:\s*(.+)$', re.I)


def pages(path):
    """Poppler uses form feeds to separate pages, including empty ones."""
    if path.suffix == '.txt':
        text = path.read_text(encoding='utf-8')
    elif shutil.which('pdftotext'):
        text = subprocess.run(['pdftotext', '-', '-'], input=path.read_bytes(),
                              stdout=subprocess.PIPE, check=True).stdout.decode('utf-8')
    else:
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ValueError('Install pypdf or pdftotext to read UNT PDFs') from None
        return [p.extract_text() for p in PdfReader(str(path)).pages]
    result = text.split('\f')
    if not result[-1].strip():
        result.pop()
    return result


def normalized_date(date):
    date = re.sub(r'\b(oct|feb|mar)\b', lambda m: dict(
        oct='october', feb='february', mar='march')[m[1]], date.lower())
    return re.findall(r'[a-z]+|\d+', re.sub(r'\bto\b', ' ', date))


def extract(role, source, packet):
    doc = packet['documents'][role]
    if len(source) != len(doc['pages']):
        raise ValueError(f"UNT: {role} has {len(source)} pages, expected {len(doc['pages'])}")
    result = []
    for page, (raw, expected) in enumerate(zip(source, doc['pages']), 1):
        location = f'UNT: {role} p.{page}'
        text = ' '.join(unicodedata.normalize('NFKC', raw).split())
        # UNT's fi ligature can be missing its f in the extracted chart labels.
        text = re.sub(r'Signi\ufffdicant', 'Significant', text, flags=re.I)
        matches = list(re.finditer(HEADINGS[role], text, re.I))
        ids = [ORDINALS.index(m[1].lower())+1 if role == 'worksheet' else int(m[1])
               for m in matches]
        if ids != expected:
            raise ValueError(f'{location}: extracted {ids}, expected {expected}')
        if not expected and not re.search(r'Part II\s*:\s*Comprehension Questions', text, re.I):
            raise ValueError(f'{location}: missing Part II')
        records = []
        for j, (i, match) in enumerate(zip(ids, matches)):
            event = packet['events'][i-1]
            title = event.get('source_name', event['name'])
            end = matches[j+1].start() if j+1 < len(matches) else len(text)
            block = text[match.end():end]
            if not re.match(re.escape(title)+r'\b', block, re.I):
                raise ValueError(f'{location}: event {i} expected {title}')
            body = block[len(title):].strip()
            record = dict(id=i, title=title, room=packet['pairs'][(i-1)//2][0])
            if role == 'key':
                body = re.split(r'Exit Ticket', body, flags=re.I)[0].strip()
                fields = FIELDS.fullmatch(body)
                if not fields:
                    raise ValueError(f'{location}: incomplete event {i} key')
                date, facts, meaning = fields.groups()
                if normalized_date(date) != normalized_date(event['date']):
                    raise ValueError(f'{location}: review event {i} date {date}')
                letter = re.match(r'\(([AB])\)', meaning)
                record.update(date=date, facts=facts, meaning=meaning,
                              significance_choice=letter[1] if letter else None)
            else:
                if role == 'worksheet':
                    choices = re.split(r'\b([A-Z])\s*\)', body)
                    if (not re.search(r'What happened\s*\?', choices[0], re.I)
                            or choices[1::2] != ['A', 'B']
                            or not all(c.strip() for c in choices[2::2])):
                        raise ValueError(f'{location}: incomplete event {i} chart')
                    record['choices'] = dict(zip(choices[1::2], choices[2::2]))
                else:
                    header, marker, passage = body.partition('Grade Level')
                    if not marker or len(passage.split()) < 10:
                        raise ValueError(f'{location}: incomplete event {i} reading')
                    date = header.strip(' –—-')
                    if normalized_date(date) != normalized_date(event.get('reading_date', event['date'])):
                        raise ValueError(f'{location}: review event {i} reading date {date}')
                    record['date'] = date
                record['text'] = body
            records.append(record)
        result.append(dict(page=page, events=records, disposition=packet['dispositions'].get(
            f'{role}/{page}'), remainder=text if not records else None))
    return result


def inspect_packet(directory, packet, suffix='.pdf'):
    report = {}
    for role, (filename, _) in FILES.items():
        path = (directory/filename).with_suffix(suffix)
        if not path.is_file():
            raise ValueError(f'UNT: missing {path}')
        report[role] = extract(role, pages(path), packet)
    return report
