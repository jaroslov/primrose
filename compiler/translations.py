"""Compile complete worksheet translations without copying grading or graph data."""
import json
import re

LOCALES = ('es', 'vi')
EXPRESSION = 'Evaluate {expression}'
EVALUATE = re.compile(r'Evaluate ([-+×÷()0-9. /]+)')


NUMBER = re.compile(r'\d+(?:\.\d+)?')
CHOICES = ('A.  ', 'B.  ', 'C.  ', 'D.  ', 'E.  ', 'F.  ')


def source_key(book, text):
    if EVALUATE.fullmatch(text):
        return EXPRESSION
    if book['id'] == 'motion':
        indices = iter(range(len(NUMBER.findall(text))))
        return NUMBER.sub(lambda _: '{%d}' % next(indices), text)
    return text


def translate(book, catalog, locale):
    """Match exact source text. Keep generated mathematical expressions opaque."""
    def lookup(source):
        match = EVALUATE.fullmatch(source)
        key = source_key(book, source)
        value = catalog.get(key, {}).get(locale)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{book['id']} {locale}: missing translation for {key!r}")
        if match:
            if value.count('{expression}') != 1:
                raise ValueError(f"{book['id']} {locale}: expected one expression")
            return value.replace('{expression}', match[1])
        if book['id'] == 'motion':
            numbers = NUMBER.findall(source)
            slots = re.findall(r'\{(\d+)\}', value)
            if slots != [str(i) for i in range(len(numbers))] or re.search(r'[{}0-9]',re.sub(r'\{\d+\}', '', value)):
                raise ValueError(f"motion {locale}: changed numerical slots in {key!r}")
            return value.format(*numbers)
        if book.get('subject') == 'Social Studies':
            def numbers(text):
                return sorted(re.findall(r'\d+', re.sub(r'(?<=\d)[,. ](?=\d{3}\b)', '', text)))
            count = re.search(r'Select the (two|three) correct answers\.$', source)
            if count:
                words = {'es': ('dos', 'tres'), 'vi': ('hai', 'ba')}
                number = words[locale][int(count[1]=='three')]
                suffix = (f'{number} respuestas correctas.' if locale=='es'
                          else f'{number} đáp án đúng.')
                if '?' not in value or not value.endswith(suffix):
                    raise ValueError(f"{book['id']} {locale}: lost selection count in {key!r}")
            if numbers(value) != numbers(source):
                raise ValueError(f"{book['id']} {locale}: changed numbers in {key!r}")
        return value

    return project(book, lookup)


def extract(book, catalog):
    """Keep existing translations and leave new or changed strings blank."""
    result = {}

    def collect(source):
        key = source_key(book, source)
        result[key] = {lang: catalog.get(key, {}).get(lang, '') for lang in LOCALES}
        return source

    project(book, collect)
    return result


def project(book, lookup):
    if book.get('subject', 'Math') not in ('Math', 'Science', 'Social Studies'):
        raise ValueError(f"{book['id']}: subject outside worksheet translation scope")
    def question(text):
        # Keep the order and lettering used by the grader. Share each choice
        # with the same text in the other rooms' practice cards.
        lines = text.splitlines()
        if len(lines)<5 or tuple(line[:4] for line in lines[1:]) != CHOICES[:len(lines)-1]:
            return lookup(text)
        options = [lookup(line[4:]) for line in lines[1:]]
        if len({s.strip().casefold() for s in options}) != len(options):
            raise ValueError(f"{book['id']}: duplicate translated choices for {lines[0]}")
        return '\n'.join([lookup(lines[0])] + [line[:4]+choice for line,choice in zip(lines[1:],options)])

    def card(item):
        answers = [lookup(answer) for answer in item['answers']]
        if len({s.strip().casefold() for s in answers}) != 4:
            raise ValueError(f"{book['id']}: duplicate translated drill choices for {item['prompt']}")
        return dict(prompt=lookup(item['prompt']), answers=answers,
                    hint=lookup(item['hint']), work=lookup(item['work']))

    rooms = {}
    for key, room in book['rooms'].items():
        rooms[key] = {field: lookup(room[field]) for field in ('title','example','direction','parent')}
        rooms[key]['questions'] = [[question(item[0]) for item in variant] for variant in room['sheets']]
        if room.get('practice'):
            rooms[key]['practice'] = [[card(item) for item in deck] if deck else None
                                      for deck in room['practice']]
    return dict(title=lookup(book['title']), level=lookup(book['level']), rooms=rooms, entry=book['entry'])


def compile_translations(base, books):
    result = {locale: {} for locale in LOCALES}
    for path in sorted((base/'translations').glob('*.json')):
        name = path.stem
        if name in books:
            catalog = json.loads(path.read_text())
            for locale in LOCALES:
                result[locale][name] = translate(books[name], catalog, locale)
    return result
