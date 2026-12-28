"""Compile the worked-example sequence in OpenStax Physics, chapter 2."""
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

from .proposals import C,S,W,xml

COURSE = 'motion'
SOURCE = Path('sources/motion')
ROOT = 'https://openstax.org/books/physics/pages/'
LICENSE = 'https://creativecommons.org/licenses/by-nc-sa/4.0/'
ACCESS = 'Access for free at '+ROOT+'1-introduction'
CREDIT = ('Physics · Paul Peter Urone and Roger Hinrichs · OpenStax · © Texas Education Agency. '
          'Primrose adapted the worked examples with new values, questions, plots and keys. '
          'CC BY-NC-SA 4.0. '+ACCESS)
SECTIONS = ('2-1-relative-motion-distance-and-displacement','2-2-speed-and-velocity',
            '2-3-position-vs-time-graphs','2-4-velocity-vs-time-graphs')
LESSONS = {
    'displacement': ('Distance and displacement','A cyclist rides along a straight east–west road. Take east as positive. Use the same trip for all three questions.'),
    'rates': ('Speed and velocity','Use distance for average speed and signed displacement for average velocity. Treat each journey separately.'),
    'position': ('Position over time','The line tracks a car on a straight test track. Time t is in seconds. Position x is in meters, with east positive.'),
    'velocity': ('Velocity over time','The line tracks a car moving east. Time t is in seconds. Velocity v is in meters per second.'),
}
# Each entry maps a worked example to the tasks it informs.
USES = [('123',),('1','2','3','3'),('123',''),('123','')]
NOTES = {'2.3.2':'Deferred curved graph and tangent.',
         '2.4.1':'Method only. The stated rise of 140 over 30 s disagrees with the keyed slope of 5. Recompute all quantities from generated endpoints.',
         '2.4.2':'Deferred curved graph and numerical approximation.'}


def require(test,message):
    if not test:
        raise ValueError('Motion: '+message)


class Examples(HTMLParser):
    """Collect the stable anchors and text of each worked note, ignoring page chrome."""
    def __init__(self):
        super().__init__()
        self.rows = []
        self.depth = 0

    def handle_starttag(self,tag,attrs):
        a = dict(attrs)
        if tag=='div' and 'worked-example' in a.get('class','').split():
            require(not self.depth,'nested example')
            self.rows.append(dict(anchor=a['id'],text=[]))
        if self.depth or (tag=='div' and 'worked-example' in a.get('class','').split()):
            if tag=='div':
                self.depth += 1
            if a.get('data-type')=='solution':
                self.rows[-1]['solution'] = a['id']

    def handle_endtag(self,tag):
        if tag=='div' and self.depth:
            self.depth -= 1

    def handle_data(self,text):
        if self.depth:
            self.rows[-1]['text'].append(text)


def extract(cache,fetch=False):
    result = {}
    for i,slug in enumerate(SECTIONS,1):
        path = cache/(slug+'.html')
        if fetch and not path.exists():
            cache.mkdir(parents=True,exist_ok=True)
            body = subprocess.check_output(['curl','-fsSL','--max-time','60','--proto','=https',ROOT+slug])
            require(b'worked-example' in body,slug)
            path.write_bytes(body)
        html = path.read_text()
        require(LICENSE in html,'check license '+slug)
        parser = Examples()
        parser.feed(html)
        require(len(parser.rows)==len(USES[i-1]) and not parser.depth,slug)
        for j,row in enumerate(parser.rows,1):
            key = f'2.{i}.{j}'
            body = ' '.join(' '.join(row.pop('text')).split())
            require('solution' in row and 'Solution' in body and 'Strategy' in body,key)
            row['digest'] = hashlib.sha256(body.encode()).hexdigest()
            row['section'] = ROOT+slug
            result[key] = row
    return result


def problems(key,seed):
    """Return three paired prompts and keys and an optional shared graph."""
    if key=='displacement':
        west = 3+seed
        east = 2 if seed%2==0 else west+3
        delta = east-west
        direction = 'east' if delta>0 else 'west'
        return [
            (f'The cyclist travels {west} km west, then {east} km east. What is the signed displacement?',
             f'−{west} + {east} = {delta} km, or {abs(delta)} km {direction}.'),
            ('How far did the cyclist ride in all?',f'Add both lengths for {west+east} km.'),
            ('Give the magnitude of the displacement. Why does it differ from distance?',
             f'{abs(delta)} km. Reversing direction cancels part of the outward journey.')],None
    if key=='rates':
        seconds = 3+seed
        speed = 2+seed%4
        velocity = 3+seed%5
        time = 20+seed
        inverse = seed%2
        return [
            (f'A marble rolls {speed*seconds} m in {seconds} s. Find its average speed.',f'{speed*seconds} ÷ {seconds} = {speed} m/s.'),
            (f'A runner finishes {time*velocity} m north of the start after {time} s. Find the average velocity.',
             f'{time*velocity} ÷ {time} = {velocity} m/s north.'),
            (f'A walker goes {2*time} m west at 2 m/s west. How long does this take?',f'{2*time} ÷ 2 = {time} s.')
            if inverse else
            (f'A jogger averages 2 m/s east for {time} s. Find the displacement.',f'2 × {time} = {2*time} m east.')],None

    position = key=='position'
    t = 4+2*(seed%3)
    low = 2+2*(seed%2)
    rise = (4,8,12,6)[seed//3]
    start,end = low,low+rise
    if position and seed%2:
        start,end = end,start
    slope = (end-start)/t
    graph = dict(bounds=[0,8,0,16],xLabel='t',yLabel='x' if position else 'v',
                 plots=[dict(kind='segment',x1=0,y1=start,x2=t,y2=end)])
    if position:
        return [
            ('Read the initial and final positions from the graph.',f'{start} m and {end} m, respectively.'),
            ('What is the displacement over the trip?',f'{end} − {start} = {end-start} m.'),
            ('Use the slope to calculate average velocity. Which way is the car moving?',
             f'{end-start} m ÷ {t} s = {slope:.3g} m/s, heading '+('east.' if slope>0 else 'west.'))],graph
    mean = (start+end)//2
    return [
        (f'Read the velocity at {t//2} s and at {t} s.',f'{mean} m/s and {end} m/s east.'),
        ('Find the acceleration using the slope.',f'({end} − {start}) ÷ {t} = {slope:.3g} m/s² east.'),
        ('Find the displacement from the area under the line. Then calculate the average velocity.',
         f'{start*t} + {t*(end-start)//2} = {mean*t} m east. Divide by {t} s for {mean} m/s east.')],graph


def drill(key):
    question,prompt,answers,hint,work = {
        'displacement': (1,'East is positive. You walk 8 m west, then 3 m east. What is your signed displacement?',
                         ['−5 m','5 m','11 m','−11 m'],'Assign a sign to each leg.',
                         'Add the signed legs. −8 + 3 = −5 m.'),
        'rates': (1,'A ball travels 24 m in 6 s. What is its average speed?',
                  ['4 m/s','144 m/s','0.25 m/s','18 m/s'],'Read the units as meters per second.',
                  'Divide distance by elapsed time. 24 ÷ 6 = 4 m/s.'),
        'position': (3,'A straight position–time line falls from 9 m to 3 m in 2 s. What is the velocity?',
                     ['−3 m/s','3 m/s','−6 m/s','1.5 m/s'],'Find the signed rise before dividing by time.',
                     'The slope is (3 − 9) ÷ 2 = −3 m/s.'),
        'velocity': (3,'Which quantity gives displacement on a velocity–time graph?',
                     ['Signed area','Slope','Final height','Change in height'],'Look for units of length.',
                     'Velocity multiplied by elapsed time has units of length. Count area below zero as negative.')
    }[key]
    deck = [None,None,None]
    deck[question-1] = [dict(prompt=prompt,answers=answers,hint=hint,work=work)]
    return deck


def generate(index):
    ids = list(LESSONS)
    expected = {f'2.{i}.{j}' for i,uses in enumerate(USES,1) for j in range(1,len(uses)+1)}
    require(set(index)==expected,'example coverage')
    course = ET.Element(C+'curriculum',id=COURSE,version='1',kind='equations',
                        level='High school · Physics',subject='Science',
                        title='Motion in one dimension',textbook='Physics')
    ET.SubElement(course,S+'credit').text = CREDIT
    guide = ET.SubElement(course,C+'guidance')
    for tag,value in dict(completion='You analyzed motion with distances, rates and graphs.',
                          teacher='Accept equivalent units, signs and clear directional descriptions.',
                          parent='Reading motion graphs',goal='Connect displacement, time and velocity.',
                          activity='Describe a journey that could produce the graph.',
                          hint='Check the units on both axes before interpreting a slope.').items():
        ET.SubElement(guide,C+tag).text = value
    ET.SubElement(course,C+'mastery',required=' '.join(ids))
    files = {f'curricula/{COURSE}.xml':xml(course)}
    rooms = {}
    for n,(key,(title,context)) in enumerate(LESSONS.items()):
        node = ET.Element(W+'worksheet',id=key)
        for tag,value in dict(title=title,example=context,
                              direction='Show your work. Include units and direction where needed.',
                              parent='What does the sign of your answer mean?',
                              rubric='Credit method and result separately. Accept reasonable rounding. {answer}').items():
            ET.SubElement(node,W+tag).text = value
        ref = ET.SubElement(node,S+'reading',lesson=f'Physics 2.{n+1}',license=LICENSE,url=ROOT+SECTIONS[n])
        sources = []
        for j,tasks in enumerate(USES[n],1):
            number = f'2.{n+1}.{j}'
            row = index[number]
            require(row['section']==ROOT+SECTIONS[n] and re.fullmatch('[a-f0-9]{64}',row['digest'])
                    and row['anchor'] and row['solution'],number)
            if not tasks:
                continue
            url = row['section']+'#'+row['anchor']
            solution = row['section']+'#'+row['solution']
            seeds = ('even' if j==3 else 'odd') if key=='rates' and j>=3 else 'all'
            ET.SubElement(ref,S+'reference',id=number,url=url,solution=solution,tasks=tasks,seeds=seeds)
            sources.extend([dict(label=f'Example {number}',url=url),dict(label=f'Solution {number}',url=solution)])
        ET.SubElement(node,W+'gate',competency=COURSE,level=key,
                      **({'entry':'yes'} if not n else {'after':ids[n-1]}))
        work = ET.SubElement(node,W+'work',kind='equations',surface='blank')
        rooms[key] = dict(sources=sources,practice=drill(key))
        for seed in range(12):
            items,graph = problems(key,seed)
            variant = ET.SubElement(work,W+'variant',seed=str(seed))
            if graph:
                rooms[key].setdefault('figures',[]).append(graph)
            for j,(prompt,answer) in enumerate(items,1):
                ET.SubElement(variant,W+'item',id=str(j),answer=answer).text = prompt
        files[f'worksheets/{COURSE}/{key}.xml'] = xml(node)
    return files,rooms


def check(base):
    files,rooms = generate(json.loads((base/SOURCE/'examples.json').read_text()))
    for path,content in files.items():
        require((base/path).read_text()==content,'stale '+path)
    return rooms,dict(variants=12,index=ROOT+SECTIONS[0],license=LICENSE,notice=CREDIT,
                      attribution='TEA · Adapted · CC BY-NC-SA 4.0 · '+ACCESS)
