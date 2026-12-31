"""Compile worksheet competency levels and gates into ordered room graphs."""
import argparse
from collections import defaultdict
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

W = '{urn:primrose:worksheet:1}'
GATE_FIELDS = {'competency', 'level', 'after', 'priority', 'entry', 'pass', 'repair'}


def tokens(gate, field):
    values = gate.get(field, '').split()
    if len(values) != len(set(values)):
        raise ValueError(f'duplicate {field} level in {values}')
    return values


def remediation_edges(node, base):
    edges = {}
    for edge in node.findall(W+'remediation'):
        key = edge.get('id', '')
        trigger = (edge.text or '').strip()
        if not re.fullmatch('[a-z]+', key) or key in edges or not trigger:
            raise ValueError(f'Invalid or duplicate remediation edge {key!r}')
        course = edge.get('course')
        if course is not None:
            if not re.fullmatch('[a-z]+',course):
                raise ValueError('Invalid remediation course')
            path = base/'worksheets'/course/f'{key}.xml'
            url = f'map.html#learner/{course}/{key}'
        else:
            path = base/'remediation'/f'{key}.xml'
            url = f'remedy-{key}.html'
        if not path.is_file():
            raise ValueError(f'Unknown remediation worksheet {key}')
        target = ET.parse(path).getroot()
        title = target.findtext(W+'title')
        if target.tag != W+'worksheet' or target.get('id') != key or not title:
            raise ValueError(f'Invalid remediation worksheet {key}')
        edges[key] = dict(title=title, trigger=trigger, url=url)
    return edges


def compile_graph(name, nodes, base=Path(__file__).resolve().parent/'assets'):
    """Levels form a DAG. Pass and repair routes may revisit earlier levels."""
    gates = {}
    providers = defaultdict(list)
    parents = {}
    priorities = {}
    entries = []
    warnings = []
    for key, node in sorted(nodes.items()):
        declarations = node.findall(W+'gate')
        if len(declarations) != 1 or node.find(W+'links') is not None:
            raise ValueError(f'{name}/{key}: expected one competency gate')
        gate = declarations[0]
        unknown = set(gate.attrib) - GATE_FIELDS
        if unknown:
            raise ValueError(f'{name}/{key}: unknown gate fields {sorted(unknown)}')
        if gate.get('competency') != name:
            raise ValueError(f'{name}/{key}: incorrect competency')
        level = gate.get('level', '')
        if not re.fullmatch(r'[a-z][a-z0-9.-]*', level) or level == 'finish':
            raise ValueError(f'{name}/{key}: invalid level {level!r}')
        if gate.get('entry', 'no') not in ('yes', 'no'):
            raise ValueError(f'{name}/{key}: invalid entry flag')
        if gate.get('entry') == 'yes':
            entries.append(key)
        after = tokens(gate, 'after')
        if level in parents and parents[level] != after:
            raise ValueError(f'{name}/{level}: conflicting predecessor declarations')
        parents[level] = after
        providers[level].append(key)
        try:
            priorities[key] = int(gate.get('priority', '0'))
        except ValueError as error:
            raise ValueError(f'{name}/{key}: priority must be an integer') from error
        gates[key] = gate
    if len(entries) != 1:
        raise ValueError(f'{name}: expected one entry, found {entries}')
    successors = defaultdict(list)
    for level, dependencies in parents.items():
        for dependency in dependencies:
            if dependency not in parents:
                raise ValueError(f'{name}/{level}: missing predecessor {dependency}')
            successors[dependency].append(level)
    sorter = TopologicalSorter(parents)
    try:
        sorter.prepare()
    except CycleError as error:
        raise ValueError(f'{name}: competency cycle {" → ".join(error.args[1])}') from error
    order = []
    while sorter.is_active():
        levels = sorter.get_ready()
        peers = [key for level in levels for key in providers[level]]
        peers.sort(key=lambda key: (priorities[key], key))
        if len(set(priorities[key] for key in peers)) < len(peers):
            warnings.append(f'{name}: tied priorities among {peers}, ordered by worksheet ID')
        order.extend(peers)
        sorter.done(*levels)

    rank = {key: index for index, key in enumerate(order)}
    for keys in providers.values():
        keys.sort(key=rank.get)
    for levels in successors.values():
        levels.sort(key=lambda level: rank[providers[level][0]])

    def expand(levels, key):
        result = []
        for level in levels:
            if level not in providers:
                raise ValueError(f'{name}/{key}: unknown gate level {level}')
            result.extend(other for other in providers[level] if other != key)
        return result

    rooms = {}
    incoming = {key: [] for key in order}
    for key in order:
        gate = gates[key]
        level = gate.attrib['level']
        forward = tokens(gate, 'pass') if 'pass' in gate.attrib else successors[level] or ['finish']
        back = tokens(gate, 'repair') if 'repair' in gate.attrib else parents[level]
        passed = forward if forward == ['finish'] else expand(forward, key)
        if not passed:
            raise ValueError(f'{name}/{key}: empty pass gate')
        repair = expand(back, key)
        for target in dict.fromkeys(passed + repair):
            if target != 'finish':
                incoming[target].append(key)
        rooms[key] = {'remediation': remediation_edges(nodes[key], base),
                      'level': level, 'after': parents[level], 'inputs': incoming[key],
                      'pass': passed, 'repair': repair,
                      'prerequisites': expand(parents[level], key)}
    reached = set()
    pending = entries.copy()
    while pending:
        key = pending.pop()
        if key != 'finish' and key not in reached:
            reached.add(key)
            pending.extend(rooms[key]['pass'] + rooms[key]['repair'])
    if reached != set(rooms):
        raise ValueError(f'{name}: unreachable rooms {sorted(set(rooms) - reached)}')
    pending = [key for key in order if rooms[key]['pass'] == ['finish']]
    can_finish = set(pending)
    while pending:
        for previous in incoming[pending.pop()]:
            if previous not in can_finish:
                can_finish.add(previous)
                pending.append(previous)
    if can_finish != set(rooms):
        raise ValueError(f'{name}: no route to finish from {sorted(set(rooms) - can_finish)}')
    return {'entry': entries[0], 'rooms': rooms, 'warnings': warnings}


def read_nodes(base, name, allowed=None):
    nodes = {}
    for path in sorted((base/'worksheets'/name).glob('*.xml')):
        if allowed is not None and path.stem not in allowed:
            continue
        node = ET.parse(path).getroot()
        if (node.tag != W+'worksheet' or node.get('id') != path.stem or
                not re.fullmatch('[a-z]+', path.stem) or path.stem in {'finish', 'done'}):
            raise ValueError(f'Invalid worksheet ID or namespace: {path}')
        nodes[path.stem] = node
    if allowed is not None and set(nodes) != allowed:
        raise ValueError(f'{name}: missing allowed worksheets {sorted(allowed - set(nodes))}')
    return nodes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('edition', nargs='?', type=Path, default=Path(__file__).parent/'assets')
    parser.add_argument('--languages', action='store_true',
                        help='Show Language Arts pathways and shared proficiency connections')
    args = parser.parse_args()
    graphs = {}
    try:
        if args.languages:
            from compiler.language_arts import inventory
            print(json.dumps(inventory(args.edition), indent=2))
            return
        for folder in sorted((args.edition/'worksheets').iterdir()):
            if folder.is_dir():
                graph = compile_graph(folder.name, read_nodes(args.edition, folder.name), args.edition)
                graphs[folder.name] = graph
                for warning in graph['warnings']:
                    print(f'warning: {warning}', file=sys.stderr)
        if not graphs:
            raise ValueError('no worksheet competencies found')
    except (OSError, ValueError, ET.ParseError) as error:
        parser.exit(1, f'Graph compilation failed: {error}\n')
    print(json.dumps(graphs, indent=2))


if __name__ == '__main__':
    main()
