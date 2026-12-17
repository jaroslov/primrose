"""Extract the Grade 6 M2T1 source map from three Bluebonnet editions."""
from proposals import propose, ratios
import re
import subprocess

from curriculum import ROOT, clean
from credits import CREDIT, LICENSE

BASE = 'https://d1yqpar94jqbqm.cloudfront.net/documents/BL_G6_'


def pages(book, first, last):
    file = ROOT / f'BL_G6_{book}.pdf'
    if not file.exists():
        tmp = file.with_suffix('.part')
        subprocess.run(['curl', '-fLsS', BASE + book + '.pdf', '-o', str(tmp)], check=True)
        tmp.replace(file)
    result = subprocess.check_output(['pdftotext', '-layout', '-f', str(first), '-l',
                                      str(last), str(file), '-'])
    return {i: clean(text) for i, text in enumerate(result.decode().split('\f'), first)}


def locate(book, *phrases):
    matches = [i for i, text in book.items() if all(p in text for p in phrases)]
    if len(matches) != 1:
        raise ValueError(f'Check source edition for {phrases}: {matches}')
    return matches[0]


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    student = pages('SE_Vol_1', 251, 360)
    teacher = pages('TE_Vol_1', 450, 610)
    family = pages('FG', 37, 43)
    lessons = []
    for n in range(1, 7):
        tag = f'MODULE 2 • TOPIC 1 • LESSON {n}'
        s = locate(student, tag, 'OBJECTIVES')
        t = locate(teacher, tag, 'Setting the Stage', 'OBJECTIVES')
        title = re.match(r'\d+ (.+?) OBJECTIVES', student[s])[1]
        lessons.append(dict(title=title, student=s, teacher=t))
    target = 'In Goes the Kitchen Sink'
    data = dict(base=BASE, license=LICENSE,
                credit=CREDIT, lessons=lessons, student=locate(student, target),
                teacher=locate(teacher, target, 'Sample answers'),
                family=locate(family, 'Family Guide MODULE 2', 'TOPIC 1 Ratios and Rates'))
    propose(ratios(data))


if __name__ == '__main__':
    main()
