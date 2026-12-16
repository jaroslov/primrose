"""Render a portable curriculum map from the local index."""
import json
import re
from pathlib import Path


def render(db, volume, output):
    row = db.execute("SELECT path, source FROM volume WHERE id=?", (volume,)).fetchone()
    if not row:
        raise ValueError("Unknown volume")
    path, source = row
    pages = db.execute("SELECT pdf, topic, lesson, kind, body FROM page WHERE volume=? ORDER BY pdf",
                       (volume,)).fetchall()
    title = re.sub(r"^.*?Module \d+ ", "", pages[1][4]).capitalize()
    grade, module, edition = re.fullmatch(r"g(K|\d+)m(\d+)e(\d+)", volume).groups()
    topics = {}
    lessons = {}
    for number, topic, objective in db.execute(
            "SELECT number,topic,objective FROM lesson WHERE volume=? ORDER BY number", (volume,)):
        branch = topics.setdefault(topic, dict(id=topic, title="", standards=[], lessons=[]))
        lessons[number] = dict(number=number, objective=objective, materials={})
        branch["lessons"].append(lessons[number])
    for topic, code in db.execute("SELECT topic,code FROM standard WHERE volume=? ORDER BY pdf,code", (volume,)):
        if topic in topics:
            topics[topic]["standards"].append(code)
    for pdf, topic, lesson, kind, body in pages:
        if lesson in lessons:
            lessons[lesson]["materials"].setdefault(kind, []).append(pdf)
        elif kind == "topic" and topic in topics and not topics[topic]["title"]:
            match = re.search(r"MODULE \d+ Topic [A-Z] (.+?) (?=(?:K|\d+)\.\d+[A-Z]|Focus Standards)", body)
            if match:
                topics[topic].update(title=match[1], page=pdf)
    pdf = Path(path)
    link = pdf.as_uri() if pdf.exists() else source
    if pdf.exists() and pdf.parent == output.parent:
        link = pdf.as_uri().rsplit("/", 1)[1]
    data = dict(grade=grade, module=module, edition=edition, title=title, pages=len(pages),
                topics=list(topics.values()), pdf=link)
    template = Path(__file__).with_name("curriculum_map.html").read_text()
    output.write_text(template.replace("/*DATA*/", json.dumps(data).replace("<", r"\u003c")))
    print(output.as_uri())
