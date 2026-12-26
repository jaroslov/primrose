"""Align the local illustrated Gutenberg edition with the reviewed TeX outline."""
from hashlib import sha256
from html import escape
from pathlib import Path
import re
from string import Template
from zipfile import ZipFile

from compiler.thompson import NUMERALS, SOURCE
from compiler.thompson_index import check, outline

ARCHIVE = SOURCE.with_name('pg33283-h.zip')
DIGEST = '0aa517e759fba67828626f8a6df63722ad9551ac1ea6ca87da639f6a7e102f1b'
BOOK = 'pg33283-images.html'

# One-based block starts for narrative breaks inside a chapter. Chapter and
# exercise boundaries come from the book's own headings and item numbers.
BREAKS = dict(
    notation=1089, negative=1316, fractional=1334, factors=1454, products=1794,
    quotient=1858, acceleration=2286, angular=2498, nested=2774, optimize=3599,
    quadratic=4263, repeatedfactor=4311, inverse=4450, growth=4657, series=4725,
    logarithms=4802, logequations=4890, logcurve=5193, decay=5234, timeconstant=5311,
    secondtrig=5751, trigchain=5775, total=5962, stationary=6001, initial=6183,
    sumint=6471, constantint=6495, expand=6591, standard=6610, multiple=6641,
    polar=7128, volume=7169, means=7214, parts=7344, squares=7378, repeated=7390,
    radical=7405, substitute=7431, integratefractions=7473, pitfalls=7486, triumphs=7495,
    forced=7655, periodic=7702, integratingfactor=7780, oscillator=7833,
    hyperbolic=7869, damping=7910, wave=7929,
)


def passages(html, sections):
    lines = html.splitlines()
    starts = BREAKS.copy()
    first = {}
    for key,s in sections.items():
        first.setdefault(s['chapter'],key)
    group = None
    for n,line in enumerate(lines,1):
        if 'id="EPILOGUE_AND_APOLOGUE"' in line:
            stop = n-2
            break
        m = re.search(r'id="CHAPTER_([IVX]+)"',line)
        if m:
            starts[first[str(NUMERALS.index(m[1])+1)]] = n-2
        m = re.match(r'<p><i>Exercises ([IVX]+)',line)
        if m:
            group = m[1]
            starts['ex'+group] = n
        if group:
            m = re.match(r'<p[^>]*>\((\d+)\)',line)
            if m:
                key = group+'-'+m[1]
                if key in starts or key not in sections:
                    raise ValueError(f'Unexpected exercise {key}')
                starts[key] = n
                if group+'-'+str(int(m[1])+1) not in sections:
                    group = None
    if sorted(starts, key=starts.get)!=list(sections):
        raise ValueError(f'Check chapter and exercise alignment: {set(starts)^set(sections)}')
    result = {}
    for key,end in zip(sections, list(sorted(starts.values()))[1:]+[stop]):
        start = starts[key]
        body = '\n'.join(lines[start-1:end-1]).strip()
        if not body.startswith(('<p','<div')) or body.count('<div')!=body.count('</div>'):
            raise ValueError(f'Check HTML boundary {key}, line {start}')
        # The complete source edition beside the selections retains all footnotes,
        # tables, answers and cross-references, including those outside chapters.
        result[key] = body.replace('href="#',f'href="{BOOK}#')
    # Some sets change instructions mid-list. Keep those directions with
    # the questions they govern rather than the last preceding problem.
    for group,start,end,prompt in [('III',7,10,'Find the differential coefficients of'),
                                   ('XII',6,12,'Differentiate')]:
        label = f'<p>{prompt}</p>'
        previous = f'{group}-{start-1}'
        if label not in result[previous]:
            raise ValueError(f'Check directions in {group}')
        result[previous] = result[previous].replace(label,'')
        for num in range(start,end+1):
            key = f'{group}-{num}'
            result[key] = label+'\n'+result[key]
    return result


def focus(row):
    """Select one initial passage, retaining the complete set of supporting links."""
    key = row['key']
    preferred = {'fractions':'integratefractions', 'mixed':'methods','identity':'squares',
                 'trigsub':'radical', 'reverse':'powersint', 'direct':'powersint',
                 'decompose':'linear', 'denominators':'quadratic','productrule':'products'}
    return preferred.get(key,key)


def annotate(practice, sections):
    for name,book in practice.items():
        for key,node in book['rooms'].items():
            if 'segments' not in node:
                continue
            ref = node['focus']
            s = sections.get(ref)
            if (not s or s['skill'] or ref not in node['segments']
                    or node['lesson']!='Chapter '+s['chapter']):
                raise ValueError(f'Invalid focused reading for {name}/{key}')
            node['reading'] = dict(title=s['title'],url=f'thompson/{ref}.html')


def fragment(body):
    # Keep paragraph anchors local to their stable section, with no JS required.
    count = 0
    def anchor(match):
        nonlocal count
        count += 1
        return (match[0]+f'<a class="cite" id="p{count}" href="#p{count}" '
                f'aria-label="Link to paragraph {count}">¶</a>')
    body = re.sub(r'^<p(?: class="[^"]*")?>(?!<span class="pagenum")',anchor,body,flags=re.M)
    body = re.sub(r'<hr class="chap [^"]*">','',body)
    return body


def render(base,practice):
    sections,_ = check(base,practice)
    annotate(practice,sections)
    archive = base/'sources/thompson'/ARCHIVE.name
    if not archive.exists():
        archive = ARCHIVE  # XML-only review edition
    if sha256(archive.read_bytes()).hexdigest()!=DIGEST:
        raise ValueError('Changed Gutenberg archive. Review the HTML alignment.')
    with ZipFile(archive) as z:
        source = z.read(BOOK)
        html = source.decode('utf-8')
        bodies = passages(html,sections)
        files = {'thompson/'+BOOK:source}
        for image in set(re.findall(r'(?:src|href)="(images/[^"]+)"',html)):
            if not re.fullmatch(r'images/[\w.-]+\.(svg|jpg|png|gif)',image):
                raise ValueError(f'Invalid illustration {image}')
            files['thompson/'+image] = z.read(image)
    template = Template((Path(__file__).resolve().parents[1]/'templates/passage.html').read_text())
    keys = list(sections)
    def nearby(i,direction):
        if not 0<=i<len(keys):
            return ''
        ref = keys[i]
        return f'<a href="{ref}.html">{direction} · {escape(sections[ref]["title"])}</a>'
    for i,(key,s) in enumerate(sections.items()):
        body = bodies[key]
        context = ''
        chapter = NUMERALS[int(s['chapter'])-1]
        exercise = bool(s['skill'])
        if exercise:
            group = 'ex'+key.split('-')[0]
            prompt = bodies[group]
            if key.startswith('II-') and int(key[3:])>6:
                prompt = prompt.split('</p>')[0]+'</p>'
            context = f'<div class="prompt">{prompt}</div>'
            # End-of-chapter notes belong to the full text, not to the last question.
            body = body.split('<div class="footnotes">')[0]
        elif key=='integratefractions':
            context = ('<aside>For the decomposition step, see Chapter XIII on '
                       '<a href="linear.html">linear</a>, <a href="quadratic.html">quadratic</a> '
                       'and <a href="repeatedfactor.html">repeated factors</a>.</aside>')
        elif key=='methods':
            context = '<nav>'+''.join(f'<a href="{ref}.html">{escape(sections[ref]["title"])}</a>'
                                      for ref in ('powersint','parts','squares','repeated','substitute',
                                                  'linear','integratefractions','radical'))+'</nav>'
        elif key=='radical':
            context = '<aside>Thompson uses integration by parts here. The trig substitution worksheets are a Primrose extension.</aside>'
        if re.fullmatch(r'ex[IVX]+',key):
            prefix = key[2:]+'-'
            body += '<nav aria-label="Questions">'+''.join(
                f'<a href="{ref}.html">{ref[len(prefix):]}</a>' for ref in keys if ref.startswith(prefix)
            )+'</nav>'
        links = []
        for target in s['targets']:
            course,room = target.split('/')
            book = practice[course]
            label = book['title']+' · '+book['rooms'][room]['title']
            links.append(f'<a href="../map.html#learner/{target}">{escape(label)}</a>')
        title = ('Exercise ' if exercise else '')+s['title']
        files[f'thompson/{key}.html'] = template.substitute(
            title=escape(title),chapter=chapter,book=BOOK,ref=key,context=context,
            body=fragment(body),before=nearby(i-1,'Previous'),after=nearby(i+1,'Next'),
            practice=''.join(links) or 'Reading only')
    return files
