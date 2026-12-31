"""Share translated prose across numerical variants while retaining literal notation."""
import re

# Protect complete expressions, including the named slots of the ratios workbook.
ATOM = (r'\{[a-zA-Z]+\}|\d+(?:\.\d+)?|(?![aA] (?![=+−]))[A-Za-z](?![a-zA-Z])|[a-z]{2,3}(?=[(=²³^])|(?:mn|rt|Bx|kx|mx|xy|yz|ab|bc|ac|ax|bx|cx|dx|dy|dt|du|dv|uv|ln|log)(?![a-zA-Z])|'
        r'(?:sin|cos|tan|sec|csc|cot|ln|log|lim|sqrt|det|exp|arctan|arcsin|arccos)(?![a-zA-Z])|'
        r'(?:d[xyut]|[A-Z]{2,5})(?![a-zA-Z])|'
        r'[+−×÷*/=<>≤≥≠≈√∫∞→Δ∠⊥∥≅∼∑θπαβγλδεμσ²³⁰¹⁴⁵⁶⁷⁸⁹⁻ˣ°%$^_|()\[\]{}-]')
MATH = re.compile(r'(?<![a-zA-Z])(?:' + ATOM + r')(?:(?: *,? *)(?:' + ATOM + r'))*')
SLOT = re.compile(r'\{(\d+)\}')


def template(text):
    slots = []

    def hide(match):
        token = match.group()
        if token == 's' and text[:match.start()].endswith(('’', "'")):
            return token
        if token in ('a','A','-','(',')','a-'):
            return token
        if token in ('x-', 'y-', 'u-') and text[match.end():].startswith(('axis','intercept','values','substitution')):
            token = token[:-1]
        slots.append(token)
        return '{%d}' % (len(slots)-1)

    return MATH.sub(hide, text), slots


def render(text, catalog, locale):
    key, slots = template(text)
    if not re.search('[A-Za-z]', key):
        return text
    if locale is None:
        catalog.setdefault(key, {'es':'', 'vi':''})
        return text
    value = catalog.get(key, {}).get(locale, '')
    if (not isinstance(value, str) or not value.strip()
            or list(map(int, SLOT.findall(value))) != list(range(len(slots)))
            or re.search(r'[{}0-9]', SLOT.sub('', value))
            or key.count('(')-key.count(')') != value.count('(')-value.count(')')
            or any(key.count(symbol) != value.count(symbol) for symbol in '±ⁿ₁△·′')):
        raise ValueError(f'Missing or invalid {locale} math translation: {key!r}')
    return SLOT.sub(lambda m: slots[int(m[1])], value)


def localize(books, pages, drills, catalog, locale):
    def tr(text):
        return render(text, catalog, locale)

    result = {}
    for name, book in books.items():
        if book.get('subject','Math') != 'Math' or name == 'integers':
            continue
        level, title = pages[name][:2] if name in pages else (book['level'], book['title'])
        rooms = {}
        for key, room in book['rooms'].items():
            fields = {field:tr(room[field]) for field in ('title','example','direction','parent') if field in room}
            if 'sheets' in room:
                fields['questions'] = [[tr(item[0]) for item in variant] for variant in room['sheets']]
            if 'items' in room:
                fields['prompts'] = [tr(item[0]) for item in room['items']]
            rooms[key] = fields
        result[name] = dict(title=tr(title), level=tr(level), rooms=rooms, entry=book['entry'])
    decks = {}
    for name, cards in drills.items():
        decks[name] = [dict(prompt=tr(c['prompt']), answers=[tr(a) for a in c['answers']],
                            hint=tr(c['hint']), work=tr(c['work'])) for c in cards]
        for card in decks[name]:
            if len(set(card['answers'])) != 4:
                raise ValueError(f'{name}: duplicate {locale} drill choices')
    return result, decks
