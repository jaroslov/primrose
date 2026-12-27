"""Generate Algebra I sequence worksheet proposals from the reviewed lesson catalog."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

if __package__:
    from .proposals import W, S, propose, xml
else:
    from proposals import W, S, propose, xml

ROOT = Path(__file__).resolve().parents[1]
LESSONS = [
    ('patterns', 'Recognize a pattern',
     'In 7, 11, 15, each step adds 4. The next term is 19.',
     'Assume a constant difference. Give the difference and the next term.',
     'Count by threes from 8. How can you predict the next number?'),
    ('families', 'Arithmetic or geometric?',
     'In 3, 6, 12, each term doubles. A constant ratio makes this geometric.',
     'Classify each sequence. Give the common difference or common ratio.',
     'Compare adding 2 each day with doubling each day. When do the totals differ?'),
    ('rules', 'Write two sequence rules',
     'Start at 5 and add 3. From term 2, add 3 to the prior term. Term n is 5 + 3(n − 1).',
     'Write a recursive rule with its first term and an explicit rule. Start at n = 1.',
     'Why does the tenth term use nine changes from the first term?'),
]


def is_geometric(key, seed, index):
    return key != 'patterns' and (seed + index) % 2 == 1


def item(key, seed, index):
    first = 2 + seed + 2 * index
    step = 2 + (seed + index) % 4
    geometric = is_geometric(key, seed, index)
    if geometric:
        step = 2 + (seed + index) % 3
        terms = [first * step**i for i in range(4)]
    else:
        if index == 1 and key != 'rules':
            step = -step
        terms = [first + step * i for i in range(4)]
    prompt = ', '.join(map(str, terms))
    if key == 'patterns':
        return prompt, f'd = {step}, next = {terms[-1] + step}'
    if key == 'families':
        return prompt, f'geometric, r = {step}' if geometric else f'arithmetic, d = {step}'
    if geometric:
        prompt = f'Day 1 has {first} cells. Each day the count triples.' if step == 3 else (
            f'Day 1 has {first} cells. Each day the count multiplies by {step}.')
        return prompt, f'a(1) = {first}, a(n) = {step}a(n−1), a(n) = {first}·{step}^(n−1)'
    prompt = f'Day 1 ends with ${first}. Save ${step} more each day.'
    return prompt, f'a(1) = {first}, a(n) = a(n−1) + {step}, a(n) = {first} + {step}(n−1)'


def worksheets():
    catalog = ET.parse(ROOT/'assets/catalogs/math.xml')
    book = catalog.find(".//{*}course[@id='AlgI']/{*}book[@id='21754941']")
    files = {}
    previous = ''
    for number, (key, title, example, direction, parent) in enumerate(LESSONS, 1):
        lesson = book.find(f"{{*}}lesson[@topic='m1t2'][@number='{number}']")
        node = ET.Element(W+'worksheet', id=key)
        for field, value in [('title', title), ('example', example), ('direction', direction),
                             ('parent', parent), ('rubric', 'Correct result: {answer}. Award the second mark for reasoning that supports the result.')]:
            ET.SubElement(node, W+field).text = value
        ET.SubElement(node, S+'student', lesson=f'AlgI M1 T2 L{number}', page=lesson.attrib['page'],
                      url=book.attrib['url'], sha256=book.attrib['sha256'],
                      license='https://creativecommons.org/licenses/by-nc/4.0/')
        gate = ET.SubElement(node, W+'gate', competency='sequences', level=key, after=previous)
        if not previous:
            gate.set('entry', 'yes')
        previous = key
        work = ET.SubElement(node, W+'work', kind='equations', surface='blank')
        for seed in range(12):
            variant = ET.SubElement(work, W+'variant', seed=str(seed))
            for index in range(3):
                prompt, answer = item(key, seed, index)
                ET.SubElement(variant, W+'item', id=str(index + 1), answer=answer).text = prompt
        files[f'worksheets/sequences/{key}.xml'] = xml(node)
    return files


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    propose(worksheets(), parser.parse_args().check)
