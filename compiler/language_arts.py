"""Course-level Language Arts paths. Room mastery stays within each workbook."""
from xml.etree import ElementTree as ET

LANGUAGES = {'en': 'English', 'es': 'Spanish', 'vi': 'Vietnamese'}


def metadata(course):
    """Validate declarations on the material, independently of the reader's locale."""
    target = course.get('targetLanguage')
    instruction = course.get('instructionLanguage')
    stage = course.get('stage')
    pathway = course.get('entryPathway')
    name = course.get('id')
    if target not in LANGUAGES or instruction not in LANGUAGES:
        raise ValueError(f'{name}: unknown or missing target or instruction language')
    result = dict(targetLanguage=target, instructionLanguage=instruction, stage=stage)
    if stage == 'foundations':
        if pathway not in pathways(target):
            raise ValueError(f'{name}: invalid {target} foundation pathway {pathway!r}')
        result['entryPathway'] = pathway
    elif stage != 'advanced' or pathway is not None:
        raise ValueError(f'{name}: expected foundations with a pathway or shared advanced material')
    return result


def pathways(target):
    labels = {'native': LANGUAGES[target]+' for native speakers'}
    if target == 'en':
        labels['esl'] = 'English as a second language'
    return labels


def compile_paths(books):
    """Expose alternative paths to one shared competency per target language.

    Empty entries make reserved paths inspectable in the compiler. Publication
    only renders paths with courses. No path implies a mandatory sequence.
    """
    graph = {}
    for code,title in LANGUAGES.items():
        competency = code+'.proficiency'
        graph[code] = dict(title=title,
            foundations={key: dict(title=label, courses=[], provides=competency)
                         for key,label in pathways(code).items()},
            advanced=dict(courses=[], buildsOn=competency))
    for name,book in books.items():
        if book.get('subject') != 'Language Arts':
            continue
        info = metadata(book)
        target = graph[info['targetLanguage']]
        group = target[info['stage']]
        if 'entryPathway' in info:
            group = group[info['entryPathway']]
        group['courses'].append(name)
    return graph


def inventory(base):
    books = {}
    for path in sorted((base/'curricula').glob('*.xml')):
        course = ET.parse(path).getroot()
        if course.get('subject') == 'Language Arts':
            if course.get('id') != path.stem:
                raise ValueError(f'Invalid Language Arts course ID in {path}')
            books[path.stem] = course.attrib
    return compile_paths(books)
