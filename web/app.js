const guidance = additionBook.guidance;
function exits(room) {
  const choices = { practice: 'Try fresh sums here. Use for any unreadable work.' };
  choices.defect = 'Worksheet prevents assessment. Use only with UUUUUU.';
  if (room.back) choices.review = 'Return to easier sums if a prerequisite is missing and at least one answer is incorrect.';
  choices[room.next ? 'advance' : 'finish'] = 'Requires all six correct.';
  return choices;
}

function destination(room, marks, exit) {
  if (!/^[CIU]{6}$/.test(marks) || !Object.hasOwn(exits(room), exit)) return;
  if (exit === 'defect') return marks === 'UUUUUU' ? room : undefined;
  if (exit === 'practice') return room;
  if (exit === 'review') return !marks.includes('U') && marks.includes('I') ? rooms[room.back] : undefined;
  if (marks === 'CCCCCC') return room.next ? rooms[room.next] : null;
}

function makePage(room) {
  const pool = [];
  for (let a = 1; a <= 9; a++) {
    for (let b = 1; b <= 9; b++) {
      if (a + b >= room.minimum && a + b <= room.maximum) pool.push([a, b]);
    }
  }
  const sums = Array.from({length: 6}, () => pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
  return { room: Object.keys(rooms).find(key => rooms[key] === room), sums, strokes: [] };
}

const select = selector => document.querySelector(selector);
const statusLine = select('[role=status]');
const eraser = select('#eraser');
const storageKey = 'primer.arithmetic.v1';
const preview = roomPreview('addition', Object.keys(rooms));
let page = preview ? makePage(rooms[preview]) : JSON.parse(localStorage.getItem(storageKey)) || makePage(rooms[additionBook.entry]);
let events;

function save() {
  // An edit invalidates any previously exported copy.
  page.id = Array.from(crypto.getRandomValues(new Uint8Array(8)),
    byte => byte.toString(16).padStart(2, '0')).join('');
  select('code').textContent = 'PRIMER1 ' + page.id + ' MARKS EXIT';
  if (!preview) localStorage.setItem(storageKey, JSON.stringify(page));
}

function render() {
  events?.abort();
  document.querySelector('#assignments')?.remove();
  const assignments = document.createElement('div');
  assignments.id='assignments';
  practiceLinks(assignments,page.assignments,rooms);
  statusLine.after(assignments);
  events = new AbortController();
  if (page.complete) {
    select('main').hidden = true;
    select('header').hidden = true;
    statusLine.textContent = guidance.completion;
    const restart = document.createElement('button');
    restart.textContent = 'Practice again';
    restart.onclick = () => {
      if (!preview) localStorage.removeItem(storageKey);
      location.reload();
    };
    statusLine.append(' ', restart);
    if (!preview) {
      const map = document.createElement('a');
      map.href = 'map.html#learner/addition';
      map.textContent = 'Room map';
      statusLine.append(' ', map);
    }
    return;
  }
  const room = rooms[page.room];
  graderReview('Addition v1 · room '+page.room+' · '+page.sums.map(pair=>pair.join('+')).join(', ')+'.', room.title+'.');
  remediationDirectory(room);
  select('#grading').textContent = guidance.grading;
  select('h1').textContent = room.title;
  select('#example').textContent = room.example;
  select('ol').innerHTML = page.sums.map(([a, b], i) =>
    `<li class="sum"><span>${i + 1}.</span>${a} + ${b} =</li>`).join('');
  select('ul').innerHTML = Object.entries(exits(room)).map(([name, text]) =>
    `<li><b>${name}</b> — ${text}</li>`).join('');
  if (!page.id) save();
  else select('code').textContent = 'PRIMER1 ' + page.id + ' MARKS EXIT';
  eraserMode = false;
  eraser.setAttribute('aria-pressed', 'false');
  const canvas = select('canvas');
  canvas.width = 1;
  attachInkCanvas(canvas, page.strokes, save, events.signal,select('main section'));
  worksheetGestures(select('main section'),room,page,save,events.signal);
  statusLine.textContent=window.worksheetLocale?.lang==='vi'?'Viết trong khung nét chấm. Vuốt vào từ thanh xanh dương để luyện tập hoặc thanh xanh lá để thêm giấy.':
    window.worksheetLocale?.lang==='es'?'Escribe dentro del área punteada. Desliza hacia dentro desde la barra azul para practicar o la verde para añadir papel.':'Write inside the dots. Tap or swipe inward from blue for a drill or green for paper.';
}

eraser.onclick = () => {
  eraserMode = !eraserMode;
  eraser.setAttribute('aria-pressed', String(eraserMode));
};
select('#print').onclick = () => window.print();
select('input').onchange = async event => {
  const file = event.target.files[0];
  event.target.value = '';
  if (!file) return;
  try {
    const [id,marks,exit,...suffix] = await readGrade(file);
    if (page.complete || id !== page.id) throw Error('This grade belongs to a different version of the worksheet.');
    const assignment = assignedPractice(rooms[page.room], marks, suffix);
    if (assignment && !['advance','finish'].includes(exit)) throw Error('C* requires a passing exit.');
    const assignments = {...page.assignments};
    if (assignment) assignments[assignment]=page.room;
    const next = destination(rooms[page.room], marks, exit);
    if (next === undefined) throw Error('That exit is unavailable for these marks.');
    if (!preview) localStorage.setItem('primer.trace.' + id, JSON.stringify({...page, marks, exit, assignment, gradedAt: Date.now()}));
    window.dispatchEvent(new CustomEvent('primrose-use',{detail:'grade'}));
    if (exit === 'defect') {
      page.previous = id;
      save();
      statusLine.textContent = 'Worksheet flagged. Progress unchanged. Keep the returned PDF for the report.';
      return;
    }
    if (!next) {
      page = {complete: true, previous: id, assignments};
      if (!preview) localStorage.setItem(storageKey, JSON.stringify(page));
      render();
      return;
    }
    page = {...makePage(next), previous: id, assignments};
    render();
    statusLine.textContent = 'Grade received. Your next worksheet is ready.';
  } catch (error) {
    statusLine.textContent = error.message;
  }
};
render();
