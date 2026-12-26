"""Check a Primrose XML edition and explore its learner routes without publishing."""
import argparse
from collections import defaultdict, deque
from pathlib import Path
import xml.etree.ElementTree as ET

import publish

RESERVED = {'finish', 'done', 'retry', 'defect', 'practice', 'review', 'advance', 'constructor'}
LIMIT = 100000


def moves(course, book, room, passed):
    """Yield (gate, destination, resulting evidence) for distinct routing outcomes."""
    rooms = book['rooms']
    node = rooms[room]
    if course == 'addition':
        yield 'pass', node.get('next', 'finish'), passed
        if 'back' in node:
            yield 'repair', node['back'], passed
        return

    known = passed | {room}
    if 'required' in book:
        for target in node['requires']:
            yield 'repair', target, passed - {target}
        for target in node['pass']:
            if target == 'finish':
                if known.issuperset(book['required']):
                    yield 'pass', target, known
            elif target not in known and known.issuperset(rooms[target]['prerequisites']):
                yield 'pass', target, known
                break  # The workbook offers the first eligible successor.
        return

    for target in node['repair']:
        yield 'repair', target, passed
    checkpoint = book['checkpoint']
    targets = node['pass']
    models = [key for key in targets if key != 'finish' and rooms[key]['model']]
    pending = [key for key in models if key not in passed]
    if checkpoint in targets and checkpoint not in passed:
        yield 'pass', checkpoint, known
    elif pending:
        for target in pending:
            yield 'pass', target, known
    else:
        for target in targets:
            if target not in models and target != checkpoint:
                yield 'pass', target, known


def explore(course, book):
    rooms = book['rooms']
    reserved = RESERVED.intersection(rooms)
    if reserved:
        raise ValueError(f'reserved room IDs {sorted(reserved)}')
    required = set(book.get('required', []))
    if course == 'ratios':
        models = {key for key, node in rooms.items() if node['model']}
        required = models | {book['entry'], book['checkpoint']}
        if not models or book['checkpoint'] == book['entry']:
            raise ValueError('expected models and a separate transfer checkpoint')

    start = (book['entry'], frozenset())
    previous = {start: None}
    queue = deque([start])
    predecessors = defaultdict(list)
    finishes = set()

    def fail(state, message, finish=False):
        steps = ['finish', 'pass'] if finish else []
        while previous[state]:
            steps.append(state[0])
            state, gate = previous[state]
            steps.append(gate)
        path = ' → '.join([state[0], *reversed(steps)])
        raise ValueError(f'{message}. Route: {path}')

    while queue:
        state = queue.popleft()
        room, passed = state
        missing = set(rooms[room].get('prerequisites', [])) - passed
        if missing:
            fail(state, f'{room} entered without prerequisites {sorted(missing)}')
        if course == 'ratios' and room == book['checkpoint'] and not models.intersection(passed):
            fail(state, 'transfer before demonstrating a model')
        for gate, target, evidence in moves(course, book, room, passed):
            if target == 'finish':
                if required - evidence:
                    fail(state, f'finish skips {sorted(required - evidence)}', finish=True)
                finishes.add(state)
                continue
            successor = (target, evidence)
            if gate == 'pass':
                predecessors[successor].append(state)
            if successor not in previous:
                if len(previous) >= LIMIT:
                    fail(state, f'inconclusive after {LIMIT} states')
                previous[successor] = (state, gate)
                queue.append(successor)

    # Even after any repair, a learner answering correctly must be able
    # to finish without intentionally failing another assessment.
    queue.extend(finishes)
    while queue:
        for state in predecessors[queue.popleft()]:
            if state not in finishes:
                finishes.add(state)
                queue.append(state)
    for state in previous:
        if state not in finishes:
            fail(state, 'no path to completion using successful answers')
    unreachable = set(rooms) - {room for room, _ in previous}
    if unreachable:
        raise ValueError(f'unreachable under mastery gates: {sorted(unreachable)}')
    return len(previous)


def verify(base, report=None):
    readers = {'addition': publish.addition, 'ratios': lambda b: publish.ratios(b)[1],
               'equations': publish.equations}
    for name, kind, _ in publish.practice_courses(base):
        if kind == 'placeholder':
            readers[name] = lambda edition, name=name: publish.placeholder(edition, name)[0]
        else:
            readers[name] = lambda edition, name=name: publish.equations(edition, name=name)
    errors = []
    results = {}
    for course, read in readers.items():
        try:
            book = read(base)
            results[course] = (len(book['rooms']), 0 if book.get('placeholder') else explore(course, book))
            if report:
                report(course, *results[course])
        except (ValueError, KeyError, ET.ParseError, OSError) as error:
            errors.append(f'{course}: {error}')
    expected = {Path('sources/ratios.xml'),Path('sources/assignments.xml')}
    for path in (base/'remediation').glob('*.xml'):
        expected.add(path.relative_to(base))
        try:
            publish.remedy_page(path)
        except (ValueError, KeyError, ET.ParseError, OSError) as error:
            errors.append(f'{path.name}: {error}')
    for name in readers:
        expected.add(Path('curricula') / f'{name}.xml')
        expected.update(path.relative_to(base) for path in (base/'worksheets'/name).glob('*.xml'))
    if (base/'catalogs/classics.xml').exists():
        expected.add(Path('catalogs/classics.xml'))
        try:
            publish.readings(base, {name:read(base) for name,read in readers.items()
                                    if name in publish.ROOM_ALLOWLIST and publish.ROOM_ALLOWLIST[name] is None})
        except (ValueError, KeyError, ET.ParseError, OSError) as error:
            errors.append(f'reading index: {error}')
    path = base/'catalogs/math.xml'
    if path.exists():
        expected.add(Path('catalogs/math.xml'))
        try:
            import catalog
            from compiler.source_index import resources
            _, _, practice, _ = publish.edition(base, publish.ROOM_ALLOWLIST)
            _, linked = resources(base, catalog.read(path)['courses'], practice)
            expected.update(Path('sources')/(name+'.xml') for name in linked)
        except (ValueError, KeyError, ET.ParseError, OSError) as error:
            errors.append(f'math catalog: {error}')
    extra = sorted(str(path.relative_to(base)) for path in base.rglob('*.xml')
                   if path.relative_to(base) not in expected)
    if extra:
        errors.append(f'Unrecognized XML files: {extra}')
    if errors:
        raise ValueError('\n'.join(errors))
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', nargs='?', type=Path, default=publish.ROOT/'assets')
    try:
        def report(name, rooms, states):
            if states == 0:
                print(f'{name}: ungraded placeholder verified', flush=True)
            else:
                print(f'{name}: {rooms} rooms, {states} reachable learner states verified', flush=True)

        verify(parser.parse_args().edition, report)
    except ValueError as error:
        raise SystemExit(str(error))
