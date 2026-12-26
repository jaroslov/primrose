"""Editorial boundaries for the narrative, mechanical indexing of each numbered exercise."""
from bisect import bisect_right
from hashlib import sha256
from pathlib import Path
import re

from compiler.thompson import SOURCE

OUTLINE = Path(__file__).with_name('thompson_outline.txt')
EDITION = '44a279c5a93407301c2d5220bd14a6c1dce3b7def2fb0334c24d6016441e7f13'
PAGE = 'https://www.gutenberg.org/files/33283/33283-h/33283-h.htm#Page_'

# A related skill is weaker evidence than an equivalent exercise.
# Map the individual numbers separately from the grouping of the book.
ITEMS = {
    'I': 'powers fractional powers fractional fractional fractional fractional factors fractional fractional',
    'II': 'constants fractional fractional fractional factors factors - - - - - -',
    'III':'sums sums products products products products quotient quotient quotient quotient - - - -',
    'IV':'successive successive successive successive',
    'V':'motion motion motion motion acceleration angular motion motion motion motion',
    'VI':'chain chain chain chain chain chain chain chain chain',
    'VII':'nested nested nested',
    'VIII':'tangents tangents tangents tangents tangents tangents tangents - tangents tangents',
    'IX':'extrema extrema optimize optimize extrema extrema optimize optimize optimize optimize optimize optimize',
    'X':'extrema extrema extrema extrema extrema extrema extrema optimize optimize optimize extrema extrema',
    'XI':'linear linear linear linear linear linear linear linear quadratic - quadratic repeatedfactor repeatedfactor repeatedfactor repeatedfactor repeatedfactor repeatedfactor repeatedfactor',
    'XII':'growth growth growth growth growth logarithms decay products logarithms products quotient products - extrema logarithms logarithms',
    'XIII':'decay decay growth decay growth decay decay decay decay decay extrema extrema extrema',
    'XIV':'trigonometric - trigchain trigchain logarithms trigchain - products trigchain trigchain trigchain trigchain trigchain trigchain extrema',
    'XV':'partial partial partial total total total stationary stationary stationary stationary stationary stationary',
    'XVI':'accumulation - series initial initial',
    'XVII':'powersint powersint powersint sumint powersint sumint sumint - expand expand powersint standard squares squares squares standard standard standard',
    'XVIII':'areas areas areas areas areas volume - volume volume means means means means areas polar volume',
    'XIX':'radical parts parts substitute substitute repeated substitute substitute integratefractions integratefractions integratefractions integratefractions integratefractions -',
}

BINDINGS = {
    'powers':'powers negative','constants':'constants factors','products':'sums products quotient',
    'productrule':'products','motion':'motion acceleration','extrema':'extrema optimize',
    'inverse':'linear inverse','decompose':'linear','denominators':'quadratic repeatedfactor',
    'growth':'growth decay logarithms','decay':'decay timeconstant','trigonometric':'trigonometric secondtrig trigchain',
    'accumulation':'accumulation initial','reverse':'powersint sumint constantint',
    'standard':'standard pitfalls',
}


def outline(source=SOURCE):
    raw = source.read_bytes()
    if sha256(raw).hexdigest()!=EDITION:
        raise ValueError('Thompson edition changed. Review the line boundaries before rebuilding.')
    lines = raw.decode().splitlines()
    chapters, pages, exercises = [], {}, {}
    for i,line in enumerate(lines,1):
        if line.startswith(r'\ChapterStar{Epilogue'):
            stop = i
            break
        if re.match(r'^\\Chapter[\[{]',line):
            chapters.append(i)
        m = re.search(r'\\DPPageSep\{[^}]+\}\{(\d+)\}',line)
        if m:
            page = int(m[1])
        if chapters:
            pages[i] = page
        m = re.match(r'^\\Exercises(?:\[.*?\])?\{([IVX]+)\}',line)
        if m:
            exercises[i] = m[1]
    rows = [line.split(' ',2) for line in OUTLINE.read_text().splitlines()]
    starts = [int(row[0]) for row in rows]+[stop]
    if starts!=sorted(set(starts)) or not set(chapters+list(exercises))<=set(starts) or starts[0]!=chapters[0]:
        raise ValueError('Missing or unordered Thompson boundaries')
    result = {}
    def add(key,first,last,title,skill=''):
        if key in result or first>last:
            raise ValueError(f'Invalid Thompson segment {key}')
        result[key] = dict(id=key,chapter=str(bisect_right(chapters,first)),first=str(first),
                           last=str(last),endpage=str(pages[last]),page=str(pages[first]),title=title,skill=skill)
    for (_,key,title),first,end in zip(rows,starts,starts[1:]):
        if first not in exercises:
            add(key,first,end-1,title)
            continue
        label = exercises[first]
        nums = [(n,int(m[1])) for n in range(first,end)
                if (m:=re.search(r'\\Item(?:\[.*?\])?\{\((\d+)\)\}',lines[n-1]))]
        skills = ITEMS[label].split()
        if key!='ex'+label or [i for _,i in nums]!=list(range(1,len(skills)+1)):
            raise ValueError(f'Check exercise mapping {label}')
        add(key, first,nums[0][0]-1,title)
        for (line,num),nextline,skill in zip(nums,[n for n,_ in nums[1:]]+[end],skills):
            add(f'{label}-{num}',line,nextline-1,f'{label} · {num}',skill)
    if len(chapters)!=21 or sum(bool(s['skill']) for s in result.values())!=223:
        raise ValueError('Incomplete Thompson index')
    for s in result.values():
        if s['skill'] not in ('','-') and s['skill'] not in result:
            raise ValueError(f'Unknown related topic {s}')
    return result


def references(row, sections):
    key = row['key']
    refs = row.get('refs', BINDINGS.get(key,key)).split()
    if key=='mixed':
        refs.append('methods')
    if not any(int(sections[k]['chapter'])==row['chapter'] for k in refs):
        raise ValueError(f'No primary reading for {key}')
    return [k for k,s in sections.items() if k in refs or s['skill'] in refs]


def check(base,practice):
    """Validate both copies of each edge, including links across chapters."""
    import xml.etree.ElementTree as ET
    from compiler.proposals import S
    catalog = ET.parse(base/'catalogs/classics.xml')
    volume = catalog.find(S+"book[@id='thompson']")
    if volume is None or volume.get('sha256') != EDITION:
        raise ValueError('Missing or unrecognized Thompson source')
    # A merged XML review directory may omit original transcriptions.
    source = base/'sources'/volume.attrib['path']
    sections = outline(source if source.exists() else SOURCE)
    nodes = {name+'/'+key:room for name,book in practice.items() if book.get('textbook')==volume.get('title')
             for key,room in book['rooms'].items()}
    reverse = {k:[] for k in nodes}
    seen = []
    for chapter in volume.findall(S+'reading'):
        count = 0
        for segment in chapter.findall(S+'segment'):
            record = dict(segment.attrib)
            targets = record.pop('rooms').split()
            key = record['id']
            if record!=sections.get(key) or record['chapter']!=chapter.get('id'):
                raise ValueError(f'Changed or misplaced source segment {key}')
            count += bool(record['skill'])
            seen.append(key)
            if len(set(targets))!=len(targets):
                raise ValueError(f'Duplicate room for {key}')
            for target in targets:
                if target not in nodes:
                    raise ValueError(f'Unknown Thompson room {target} for {key}')
                reverse[target].append(key)
            sections[key]['targets'] = targets
        if count!=int(chapter.get('exercises')):
            raise ValueError(f'Exercise count mismatch in chapter {chapter.get("id")}')
    if seen!=list(sections):
        raise ValueError('Incomplete, repeated or out-of-order Thompson segments')
    for target,node in nodes.items():
        keys = reverse[target]
        if node.get('focus') not in keys or sections[node['focus']]['skill'] or (
                'Chapter '+sections[node['focus']]['chapter']!=node['lesson']):
            raise ValueError(f'Thompson source mismatch for {target} focus')
        if keys!=node.get('segments'):
            raise ValueError(f'Thompson source mismatch for {target}')
    return sections,reverse


def describe(sections):
    for label,items in [('Narrative', [r for r in sections.values() if not r['skill'] and not re.fullmatch('ex[IVX]+',r['id'])]),
                        ('Numbered exercises',[r for r in sections.values() if r['skill']])]:
        linked = sum(bool(r['targets']) for r in items)
        yield f'{label} · {linked}/{len(items)} with related practice · {len(items)-linked} reading only'


def render(base,practice):
    from html import escape
    from string import Template
    from compiler.thompson import inventory
    sections,reverse = check(base,practice)
    def room_link(target):
        name,key = target.split('/')
        book = practice[name]
        label = book['title']+' · '+book['rooms'][key]['title']
        return f'<a href="map.html#learner/{target}">{escape(label)}</a>'
    def source_link(s):
        return f'<a href="thompson/{s["id"]}.html">{escape(s["title"])}</a>'
    chapters = inventory()
    content = []
    for ch in chapters:
        n = ch['chapter']
        content.append(f'<article id="chapter-{n}"><h2>{n}. {escape(ch["title"])}</h2>')
        for ref,s in sections.items():
            if int(s['chapter'])!=n:
                continue
            if ref.startswith('ex') and ref[2:].isupper():
                content.append(f'<h3 id="{ref}">{source_link(s)}</h3>')
                continue
            first,last = s['first'],s['last']
            links = ' · '.join(map(room_link,s['targets'])) or 'Reading only'
            kind = 'Exercise ' if s['skill'] else ''
            content.append(f'<div id="{ref}" class="row"><div>{kind}{source_link(s)}'
                           f'<small>TeX lines {first}–{last}</small></div><div>{links}</div></div>')
        content.append('</article>')
    for target,refs in reverse.items():
        content.append(f'<article id="{target}"><h2>{room_link(target)}</h2>')
        for ref in refs:
            s = sections[ref]
            prefix = 'Exercise' if s['skill'] else 'Chapter '+s['chapter']
            content.append(f'<p>{prefix} · {source_link(s)} · <a href="#{ref}">Related rooms</a></p>')
        content.append('</article>')
    nav = ' '.join(f'<a href="#chapter-{n}">{n}</a>' for n in range(1,22))
    return Template(Path(__file__).resolve().parents[1].joinpath('templates/thompson.html').read_text()).substitute(
        counts=''.join(f'<p>{line}</p>' for line in describe(sections)),nav=nav,content='\n'.join(content))
