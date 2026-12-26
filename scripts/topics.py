"""Compile topic definitions into curriculum, worksheet and gate assets."""
import xml.etree.ElementTree as ET

from algebra import ROOT, build
import tranches
from compiler.credits import CREDIT
from compiler.proposals import C, S, W, xml


def generate_topics(topics, grade, labels, models, embedded=None):
    groups = tranches.plan(tranches.ASSETS)
    files = {}
    for tranche, (name, title, keys, hint) in topics.items():
        if grade and not tranche.startswith(grade+'-'):
            continue
        level, topic = tranche.split('-')
        course = ET.Element(C+'curriculum', id=name, version='1', kind='placeholder',
                            level=labels[level], title=title, tranche=tranche)
        ET.SubElement(course, S+'credit').text = CREDIT
        guidance = ET.SubElement(course, C+'guidance')
        for field, value in dict(completion='You completed '+title+'.', teacher=hint, parent=title,
                                 goal='Practice '+title.lower()+'.', activity=hint, hint=hint).items():
            ET.SubElement(guidance, C+field).text = value
        files[ROOT/'assets/curricula'/(name+'.xml')] = xml(course)
        prev = None
        model = models(level,topic)
        for row,key in zip(groups[tranche],keys.split(),strict=True):
            if key=='-':
                if not row['rooms'].startswith('equations/'):
                    raise ValueError(f"Missing shared lesson {row['title']}")
                continue
            node = ET.Element(W+'worksheet',id=key)
            ET.SubElement(node,W+'title').text = row['title']
            gate = ET.SubElement(node,W+'gate',competency=name,level=key)
            gate.set('after' if prev else 'entry',prev or 'yes')
            prev = key
            student = ET.SubElement(node,S+'student',book=row['book_id'],page=str(row['opening']))
            path = ROOT/'assets/worksheets'/name/(key+'.xml')
            if embedded and level in embedded:
                # Preserve the source page and its rubric for earlier saved attempts.
                embedded[level](row,node,student,hint)
            else:
                work = ET.SubElement(node,W+'work',kind='native')
                sample, answer, _ = model.generate(topic,row['lesson'],10000)[0]
                ET.SubElement(work,W+'objective').text = sample+' '+answer.split(' | ')[0]
                ET.SubElement(work,W+'probe').text = hint
            files[path] = build(path,lambda _,__,seed: model.generate(topic,row['lesson'],seed),node)
    return files


def emit(files, args, parser):
    for path,data in files.items():
        if args.check:
            if not path.exists() or path.read_text()!=data:
                parser.error(f'Stale asset {path}')
        else:
            dest=path if args.write else ROOT/'.runtime/proposals'/path.relative_to(ROOT/'assets')
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text(data)
    print(f'{len(files)} curriculum and worksheet assets')
