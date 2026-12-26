"""Compile §18 of Greever & Jones, 1927 printing, Gutenberg 30294 lines 1475–1534."""
from pathlib import Path
import re

PATH = 'century/section18.txt'
SOURCE = 'https://www.gutenberg.org/files/30294/30294-h/30294-h.htm#article_18'
# Identify the clause boundary explicitly. Other commas can belong to a list.
BOUNDARIES = ('this unlocks', 'there is', 'he has', 'in fact', 'in the essay')


def inventory():
    lines = (Path(__file__).resolve().parents[1]/'assets/sources'/PATH).read_text().splitlines()
    return [dict(section=18, title=lines[0].strip('='), source=SOURCE, start=1, end=len(lines))]


def exercises(text):
    model, practice = text.split('Exercise:')
    items = re.split(r'(?m)^\s*(\d+)\. ', practice)[1:]
    if items[::2] != ['1','2','3','4','5']:
        raise ValueError('Check Century §18 exercise numbering')
    pairs = []
    for raw, boundary in zip(items[1::2], BOUNDARIES):
        left, right = ' '.join(raw.split()).split(', '+boundary)
        pairs.append((left, boundary+right))
    parallel = ' '.join(model.split('All was excitement. ')[1].split(' [')[0].split())
    return pairs, parallel


def sheet(seed, pairs, parallel):
    left, right = pairs[seed % len(pairs)]
    original = left+', '+right
    right = right.replace('in fact there', 'in fact, there')
    split = left+'. '+right[0].upper()+right[1:]
    # Contrast the source's intentional series with an opener and a joined pair.
    contrasts = [
        (parallel, 'Keep. Short parallel actions make one scene.'),
        ('When the key turns, the door unlocks.', 'Keep. The opening when clause depends on the rest.'),
        ('The farmer is independent, and he has no task-master.', 'Keep. And joins two complete thoughts.'),
        ('The door opens, the key has turned.', 'Repair. Two separate statements lack a connector.'),
        ('The author keeps us guessing, we cannot predict the ending.', 'Repair. Each side can stand alone.'),
        ('The government changed, in fact, there was a revolution.', 'Repair. “In fact” cannot join two sentences alone.'),
    ]
    sample, reason = contrasts[seed % len(contrasts)]
    a, b = pairs[(seed + 1 + seed//5) % len(pairs)]
    b = b.replace('in fact there', 'in fact, there')
    separate = a+'. '+b[0].upper()+b[1:]
    return [
        (f'Keep the punctuation or change it? Explain. “{sample}”',
         reason+' Accept a justified alternative.', 'Judges the boundary.', 'Explains the clause relationship.'),
        (f'Fix the splice. Explain your choice. “{original}”',
         f'One option: {split} Accept other valid repairs.', 'Fixes the boundary without losing meaning.',
         'Explains the effect of the chosen repair.'),
        (f'Combine into one sentence. “{separate}”',
         f'One option: {a}; {b} Accept coordination or a sensible recast.',
         'Makes one grammatical sentence.', 'Preserves both ideas and their relationship.'),
    ]


def rooms():
    text = (Path(__file__).resolve().parents[1]/'assets/sources'/PATH).read_text()
    pairs, parallel = exercises(text)
    return [dict(key='splice', section=18, source=SOURCE, title='The comma splice',
                 example='The winters were long and cold, so nothing could live without shelter. '
                         '“So” signals a result. A period lets the reader infer the link.',
                 direction='If both sides can stand alone, try a period, a semicolon or a comma with a conjunction. Watch for deliberate parallel lists.',
                 parent='Try a period in place of “, so” in the winter example. What must the reader infer now? '
                        'Find a sentence in your own writing and explain its punctuation.',
                 sheets=[sheet(seed, pairs, parallel) for seed in range(12)])]
