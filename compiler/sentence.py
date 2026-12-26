"""Conservative Reed–Kellogg baseline extraction and SVG layout."""
from html import escape
import re

HEAD = r"[A-Za-z]+(?: [A-Za-z]+)*"


def parse(block):
    if len(block) != 3:
        raise ValueError('multiple rows or nested branches')
    heads, rule, branches = block
    if not re.fullmatch(r' *=+\|=+', rule):
        raise ValueError('compound or broken baseline')
    divider = rule.index('|')
    if any(row.count('|') != 1 or row.index('|') != divider for row in (heads, branches)):
        raise ValueError('missing or additional divider')
    result = {}
    for role, head, tail in zip(('subject','predicate'), heads.split('|'), branches.split('|')):
        if not re.fullmatch(HEAD, head.strip()):
            raise ValueError('empty or unsupported '+role)
        if not re.fullmatch(r'(?: *\\[A-Za-z]+)* *', tail):
            raise ValueError('unsupported modifiers')
        result[role] = head.strip()
        words = re.findall(r'\\([A-Za-z]+)', tail)
        if words:
            result[role+'Modifiers'] = ' '.join(words)
    return result


def scan(lines, entries):
    """One record per paragraph containing a heavy baseline, even if unsupported."""
    for entry in entries:
        start = entry['start']-1
        for end in range(start, entry['end']+1):
            if end < entry['end'] and lines[end].strip():
                continue
            block = lines[start:end]
            if any('===' in row for row in block):
                record = dict(lesson=entry['lesson'], start=start+1, end=end)
                try:
                    record['diagram'] = parse(block)
                except ValueError as error:
                    record['review'] = str(error)
                yield record
            start = end+1


def describe(model):
    parts = []
    for role in ('subject','predicate'):
        words = model.get(role+'Modifiers')
        parts.append(role.title()+' '+model[role]+(' modified by '+words if words else ''))
    return '. '.join(parts)+'.'


def svg(model):
    """Coordinates in font-relative units. Parallel branches slope 60 degrees."""
    width, height, elements = 0, 43, []
    for role in ('subject','predicate'):
        head = model[role]
        mods = model.get(role+'Modifiers','').split()
        if not re.fullmatch(HEAD, head) or any(not re.fullmatch('[A-Za-z]+', w) for w in mods):
            raise ValueError('Unsupported diagram label')
        span = max(100, 28+10*len(head), 32+45*len(mods))
        elements.append(f'<text x="{width+span/2}" y="21" text-anchor="middle">{escape(head)}</text>')
        for i, word in enumerate(mods):
            x = width+(i+0.5)*span/len(mods)
            length = 14+8*len(word)
            height = max(height, 33+length)
            elements.append(f'<g transform="translate({x} 29) rotate(60)">'
                            f'<path d="M0 0H{length}" stroke="currentColor" stroke-width="1.3"/>'
                            f'<text x="7" y="-3" font-size="15">{word}</text></g>')
        width += span
        if role == 'subject':
            divider = width
    width += 32 if model.get('predicateModifiers') else 0
    label = escape(describe(model))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 0 {width+4} {height}" '
            f'role="img" aria-label="{label}" font-family="Georgia,serif" font-style="italic" font-size="18">'
            f'<path d="M0 29H{width}" stroke="currentColor" stroke-width="3"/>'
            f'<path d="M{divider} 8V40" stroke="currentColor" stroke-width="1.5"/>'
            + ''.join(elements) + '</svg>')
