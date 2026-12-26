"""Index Reed and Kellogg's textbooks and generate the opening Graded lessons.

The UTF-8 snapshots are from https://www.gutenberg.org/cache/epub/N/pgN.txt
with newlines normalized and trailing whitespace removed. Keep the license
and the diagrams' leading whitespace when refreshing them.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1] / 'assets' / 'sources' / 'reed'
BOOKS = {
    'graded': (7010, 100, 'CAPITAL LETTERS AND PUNCTUATION.'),
    'higher': (7188, 168, 'A SUMMARY OF THE RULES OF SYNTAX.'),
}
# Descriptive labels for lessons without a printed heading.
LABELS = {
    'graded': {1:'Words and ideas', 2:'Vowels and consonants', 3:'Expressing a thought',
               4:'Recognizing sentences', 13:'Subjects and predicates', 15:'Finding nouns',
               17:'Finding verbs', 26:'Building sentences with modifiers'},
    'higher': {62:'Adjective clause exercises', 112:'Inflections'},
}


def index_book(book, lines):
    number, count, stop = BOOKS[book]
    markers = [(int(m[1]), i) for i, line in enumerate(lines)
               if (m := re.fullmatch(r'LESSON +(\d+)\.?', line))]
    if [n for n, _ in markers] != list(range(1, count+1)):
        raise ValueError(f'{book} must contain lessons 1 through {count} in order')
    ends = [start for _, start in markers[1:]] + [lines.index(stop, markers[-1][1])]
    url = f'https://www.gutenberg.org/cache/epub/{number}/pg{number}.html'
    entries = []
    for (n, start), end in zip(markers, ends):
        heading = next((s for s in lines[start+1:end] if s.strip()), None)
        if not heading:
            raise ValueError(f'{book} lesson {n} is empty')
        heading = heading.split('[Footnote')[0].strip().rstrip('.').replace('--', ' — ')
        title = LABELS[book].get(n, heading.capitalize())
        fragment = lines[start].replace('  ', ' ').replace(' ', '%20')
        entries.append(dict(lesson=n, title=title, start=start+1, end=end,
                            source=f'{url}#:~:text={fragment}'))
    return entries


def _lines(book):
    return (ROOT / f'pg{BOOKS[book][0]}.txt').read_text(encoding='utf8').splitlines()


def inventory():
    """Inclusive one-based lines in the local transcription, excluding appendices."""
    return {book:index_book(book, _lines(book)) for book in BOOKS}


# Each row specifies a lesson's practice objective and worked model.
PRACTICE = [
    ('words', 'Words and ideas', 'A bud grows on a branch. The word “bud” stands for the idea of it.'),
    ('sounds', 'Vowels and consonants', 'In “bud”, u is the vowel. The consonants are b and d.'),
    ('thoughts', 'Expressing a thought', '“Leaves falling” names a scene. “Leaves fall.” makes a statement.'),
    ('sentences', 'Recognizing sentences', '“Gentle cows” names a group. “Cows graze.” tells what they do.'),
    ('reviewwords', 'From words to statements', '“Bird” names an idea. “Birds sing.” expresses a thought.'),
    ('analysis', 'Subject and predicate', 'In “Stars twinkle.” the subject is Stars. The predicate tells what they do.'),
    ('diagram', 'Diagramming a sentence', 'Put the subject on the left. Draw the divider through the baseline.'),
    ('subjects', 'Supplying a subject', '“___ shine.” becomes “Stars shine.” Start with a capital and end with a period.'),
    ('predicates', 'Supplying a predicate', '“Wolves ___.” becomes “Wolves howl.” The verb agrees with the subject.'),
    ('recap', 'Building and diagramming', 'Check the sense, capital letter and period. Then diagram the sentence.'),
    ('helpers', 'Multiword predicates', 'Keep all the helping verbs with the main verb on the right.'),
    ('agreement', 'Choosing helping verbs', 'One sparrow is singing. Two sparrows are singing.'),
]
MODELS = {7:['Planets', 'revolve'], 10:['Stars', 'twinkle'], 11:['Snow', 'is falling']}
WORDS = 'cat pen fin pot sun hat bed pig log cup fan net'.split()
SCENES = [
    ('Buds','swell','swelling'), ('Leaves','fall','falling'), ('Flowers','bloom','blooming'),
    ('Brooks','babble','babbling'), ('Eagles','soar','soaring'), ('Serpents','hiss','hissing'),
    ('Birds','chirp','chirping'), ('Bees','work','working'), ('Cows','graze','grazing'),
    ('Wolves','howl','howling'), ('Frogs','leap','leaping'), ('Lambs','play','playing'),
]
# Accept other sensible completions. The key supplies an example for the grader.
SUBJECTS = 'Ducks Iron Wolves Children Bells Leaves Monkeys Vines Runners People Horses Donkeys Lightning Silk Canoeists Workers Thunder Fire Gases Rabbits Frogs Bulls Wood Water'.split()
PREDICATES = 'paint sail rise dive converse grunt drift laugh ripens spills falls hunt flows forms'.split()
PAIRS = [
    ('Sparrow','Sparrows','singing'), ('Comet','Comets','seen'), ('Carpet','Carpets','woven'),
    ('Towel','Towels','washed'), ('Apple','Apples','picked'), ('Child','Children','reading'),
    ('Goose','Geese','flying'), ('Box','Boxes','packed'), ('Bell','Bells','rung'),
    ('Leaf','Leaves','falling'), ('Mouse','Mice','hiding'), ('Turban','Turbans','worn'),
]


def _examples(lines, entries, lesson, count):
    item = entries[lesson-1]
    examples = [m[1] for line in lines[item['start']:item['end']]
                if (m := re.fullmatch(r'\d+\. (.+?)[.,]', line))]
    if len(examples) != count:
        raise ValueError(f'Unexpected number of examples in Graded lesson {lesson}')
    return examples


def _sheet(n, seed, data):
    tasks = []
    for j in range(3):
        i = (seed + 5*j) % 12
        word = WORDS[i]
        who, verb, ing = SCENES[i]
        sentence = f'{who} {verb}.'
        if n == 1:
            task = [
                [f'You see “{word}” in a book. Name the letters in order. What idea do they call up?',
                 f'{"-".join(word)}. Describe a {word}.', 'Gives each letter in order.', 'Describes a plausible meaning.'],
                [f'You hear someone say “{word}”. How does this differ from seeing “{word}” on paper?',
                 f'Both stand for the same idea of a {word}. One uses sounds, the other letters.',
                 'Identifies sound versus print.', 'Connects both forms to one idea.'],
                [f'Imagine a {word}. Explain how your idea differs from a real {word}.',
                 f'The idea is a mental picture. A real {word} is a physical object.',
                 'Describes a mental representation.', 'Distinguishes it from the object.'],
            ][j]
        elif n == 2:
            task = [f'In “{word}”, name the vowel and both consonants. Say the sounds aloud.',
                    f'Vowel {word[1]}. Consonants {word[0]} and {word[2]}.',
                    'Identifies the vowel letter.', 'Identifies both consonant letters.']
        elif n == 3:
            task = [f'Turn “{who} {ing}” into a two-word statement. What does it tell us?',
                    sentence + f' It tells us what {who.lower()} do.',
                    'Expresses a complete thought.', 'Explains the action expressed.']
        elif n == 4:
            options = [f'{who} {verb}', f'{ing.capitalize()} {who.lower()}', f'{who} {ing}']
            kind = (seed//3+j)%3
            task = [f'Does “{options[kind]}” make a statement on its own? Explain. Rewrite any fragment.',
                    ('Yes. ' if kind == 0 else 'No. ') + sentence,
                    'Distinguishes a statement from a phrase.', 'Explains the action or supplies a complete sentence.']
        elif n == 5:
            task = [
                [f'List the letters of “{word}” and identify the vowel.', f'{"-".join(word)}. Vowel {word[1]}.',
                 'Spells the word.', 'Identifies the vowel.'],
                [f'Explain how the written word “{word}” and its spoken form can express one idea.',
                 'Letters and sounds can refer to the same thing.', 'Distinguishes writing from speech.', 'Links both to one idea.'],
                [f'Make a statement about “{ing} {who.lower()}”. Explain what you added or changed.',
                 sentence + ' The action is now asserted.', 'Supplies a sentence.', 'Explains the new assertion.'],
            ][j]
        elif n in (6,7,11):
            text = data[n][(seed + j*9) % len(data[n])]
            left, right = text.split(' ', 1)
            if n == 6:
                task = [f'Identify the subject and predicate of “{text}.” What does each part do?',
                        f'“{left}” names the subject. “{right}” tells what the subject does.',
                        'Identifies what the sentence is about.', 'Identifies what is said about it.']
            else:
                task = [f'Draw a sentence diagram for “{text}.”', f'{left} | {right}',
                        'Places the subject left of the divider.', 'Places the complete predicate on the right.']
        elif n in (8,9):
            k = (seed + j*9) % (len(SUBJECTS) if n == 8 else len(PREDICATES))
            stem = data[n][k]
            answer = stem.replace('----', SUBJECTS[k] if n == 8 else PREDICATES[k])
            part = 'subject' if n == 8 else 'predicate'
            task = [f'Supply a {part} and write the complete sentence. “{stem.replace("----","___")}.”',
                    f'{answer}. Accept other sensible completions.',
                    'Supplies a matching ' + part + ' that makes sense.', 'Uses a capital and final period.']
        elif n == 10:
            task = [f'Correct “{who.lower()} {verb}” and diagram your sentence.',
                    f'{sentence} Diagram: {who} | {verb}', 'Uses a capital and a period.', 'Separates subject and predicate correctly.']
        else:
            singular, plural, action = PAIRS[i]
            many = (seed//2+j) % 2
            noun = ('Two '+plural.lower()) if many else ('One '+singular.lower())
            options = ('is','are') if action.endswith('ing') or j==0 else ('has been','have been')
            task = [f'Choose “{options[0]}” or “{options[1]}”. Write the sentence and underline its full predicate. “{noun} ___ {action}.”',
                    f'{noun} {options[many]} {action}. Predicate: {options[many]} {action}.',
                    'Chooses the agreeing helping verb.', 'Underlines the whole predicate.']
        tasks.append(task)
    return tasks


def rooms():
    lines = _lines('graded')
    entries = index_book('graded', lines)
    data = {n:_examples(lines, entries, n, count) for n,count in [(6,24),(7,24),(8,24),(9,37),(11,24)]}
    result = []
    for n,(key,title,example) in enumerate(PRACTICE, 1):
        room = dict(key=key, title=title, example=example, lesson=n, source=entries[n-1]['source'],
                    sheets=[_sheet(n, seed, data) for seed in range(12)])
        if n in MODELS:
            room['diagram'] = MODELS[n].copy()
        result.append(room)
    return result
