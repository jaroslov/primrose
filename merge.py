"""Merge XML editions into a fresh review directory without editing any input."""
import argparse
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

import publish

for prefix, namespace in [('w', publish.W), ('c', publish.C), ('s', publish.S)]:
    ET.register_namespace(prefix, namespace[1:-1])


def identity(node):
    if node.tag == publish.W+'variant':
        return node.tag, node.attrib['seed']
    if node.tag == publish.C+'pair':
        return node.tag, node.attrib['a']+','+node.attrib['b']
    return node.tag, node.get('id')


def label(key):
    tag, value = key
    return tag.split('}')[-1] + (f'[{value}]' if value is not None else '')


def children(node):
    if node is None:
        return {}
    index = {identity(child): child for child in node}
    if len(index) != len(node):
        raise ValueError(f'Duplicate identity under {label(identity(node))}')
    return index


def load(path):
    root = ET.parse(path).getroot()
    for node in root.iter():
        if (node.tail or '').strip() or (len(node) and (node.text or '').strip()):
            raise ValueError(f'{path}: mixed content is unsupported')
        children(node)
        node.tail = None
        if len(node):
            node.text = None
    return root


def signature(node):
    if node is None:
        return None
    return node.tag, node.attrib, node.text, [signature(child) for child in node]


class Merger:
    def __init__(self):
        self.conflicts = []

    def field(self, path, base, ours, theirs):
        if ours == base:
            return theirs
        if theirs != base and ours != theirs:
            self.conflicts.append(f'{path}  base={base!r}  ours={ours!r}  theirs={theirs!r}')
        return ours

    def element(self, path, base, ours, theirs):
        before, local, incoming = map(signature, (base, ours, theirs))
        if incoming == before or local == incoming:
            return ours
        if local == before:
            return theirs
        if any(n is None for n in (base, ours, theirs)):
            self.conflicts.append(f'{path}  concurrent addition or deletion versus edit')
            return ours
        if identity(base) != identity(ours) or identity(base) != identity(theirs):
            self.conflicts.append(f'{path}  incompatible identities')
            return ours
        result = ET.Element(ours.tag)
        nodes = (base, ours, theirs)
        for key in dict.fromkeys([*ours.attrib, *theirs.attrib, *base.attrib]):
            value = self.field(f'{path}/@{key}', *(node.get(key) for node in nodes))
            if value is not None:
                result.set(key, value)
        result.text = self.field(path+'/text()', *(node.text for node in nodes))
        old, left, right = map(children, nodes)
        merged = {}
        for key in dict.fromkeys([*left, *right, *old]):
            child = self.element(path+'/'+label(key), old.get(key), left.get(key), right.get(key))
            if child is not None:
                merged[key] = child
        # Preserve order for shared siblings. Place insertions before the next
        # surviving sibling from their own edition, retaining each side's order.
        common = old.keys() & left.keys() & right.keys()
        order = self.field(path+'/order', *([k for k in side if k in common]
                                            for side in (old, left, right)))
        for side in (left, right):
            anchor = None
            for key in reversed(side):
                if key not in merged:
                    continue
                if key not in order:
                    order.insert(len(order) if anchor is None else order.index(anchor), key)
                anchor = key
        result.extend(merged[k] for k in order)
        return result


def merge(base, ours, theirs, output):
    roots = (base, ours, theirs)
    for root in roots:
        if not root.is_dir() or not any(root.rglob('*.xml')):
            raise ValueError(f'Missing or empty XML input: {root}')
        if root.resolve() in output.resolve().parents:
            raise ValueError('Output must be outside input directories')
    if output.exists():
        raise ValueError(f'Choose a new output directory: {output}')
    merger = Merger()
    files = [{p.relative_to(root):p for p in root.rglob('*.xml')} for root in roots]
    results = {}
    # Preserve compiler inputs and catalogs when validating a merged edition.
    # Require manual review if both sides changed the same JSON document.
    for name in sorted({p.relative_to(root) for root in roots for p in root.rglob('*.json')}):
        sides = [(root/name).read_bytes() if (root/name).is_file() else None for root in roots]
        before, local, incoming = sides
        if local != before and incoming != before and local != incoming:
            merger.conflicts.append(f'{name}: conflicting JSON changes')
            continue
        data = incoming if local == before else local
        if data is not None:
            results[name] = data
    for name in sorted(set().union(*files)):
        before, local, incoming = [load(side[name]) if name in side else None for side in files]
        result = merger.element(str(name), before, local, incoming)
        if result is not None:
            if signature(result) == signature(local):
                results[name] = files[1][name].read_bytes()
            else:
                ET.indent(result)
                results[name] = ET.tostring(result, encoding='utf-8') + b'\n'
    if merger.conflicts:
        raise ValueError('Conflicts\n'+'\n'.join(merger.conflicts))
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        review = Path(tmp)/'edition'
        for name, data in results.items():
            path = review/name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        publish.artifacts(review)
        review.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('base','ours','theirs','output'):
        parser.add_argument(arg, type=Path)
    try:
        merge(**vars(parser.parse_args()))
    except (ValueError, KeyError, ET.ParseError, OSError) as error:
        raise SystemExit(f'Merge stopped: {error}')
