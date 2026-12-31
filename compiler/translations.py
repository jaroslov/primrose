"""Compile complete worksheet translations without copying grading or graph data."""
import json
import re

LOCALES = ('es', 'vi')
EXPRESSION = 'Evaluate {expression}'
EVALUATE = re.compile(r'Evaluate ([-+×÷()0-9. /]+)')


def translate(book, catalog, locale):
    """Match exact source text. Keep generated mathematical expressions opaque."""
    def lookup(source):
        match = EVALUATE.fullmatch(source)
        key = EXPRESSION if match else source
        value = catalog.get(key, {}).get(locale)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{book['id']} {locale}: missing translation for {key!r}")
        if match:
            if value.count('{expression}') != 1:
                raise ValueError(f"{book['id']} {locale}: expected one expression")
            return value.replace('{expression}', match[1])
        return value

    return project(book, lookup)


def extract(book, catalog):
    """Keep existing translations and leave new or changed strings blank."""
    result = {}

    def collect(source):
        key = EXPRESSION if EVALUATE.fullmatch(source) else source
        result[key] = {lang: catalog.get(key, {}).get(lang, '') for lang in LOCALES}

    project(book, collect)
    return result


def project(book, lookup):
    if book.get('subject', 'Math') not in ('Math', 'Science', 'Social Studies'):
        raise ValueError(f"{book['id']}: subject outside worksheet translation scope")
    rooms = {}
    for key, room in book['rooms'].items():
        rooms[key] = {field: lookup(room[field]) for field in ('title','example','direction','parent')}
        rooms[key]['questions'] = [[lookup(item[0]) for item in variant] for variant in room['sheets']]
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
