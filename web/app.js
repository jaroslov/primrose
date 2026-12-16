const rooms = {
  small: {
    title: 'Add within five',
    example: 'Start at 2. Count two steps to 3, then 4. Now try these.',
    accepts: (a, b) => a + b <= 5,
    next: 'ten',
  },
  ten: {
    title: 'Add within ten',
    example: 'Start at 5. Count on 3 more → 6, 7, 8. Write each sum.',
    accepts: (a, b) => a + b >= 6 && a + b <= 10,
    back: 'small', next: 'bridge',
  },
  bridge: {
    title: 'Make ten to add',
    example: '8 + 5 = 8 + 2 + 3 = 13. Show how you make ten.',
    accepts: (a, b) => a + b > 10,
    back: 'ten',
  },
};

function exits(room) {
  const choices = { practice: 'Try fresh sums here. Use for any unreadable work.' };
  if (room.back) choices.review = 'Return to easier sums if a prerequisite is missing and at least one answer is incorrect.';
  choices[room.next ? 'advance' : 'finish'] = 'Requires all six correct.';
  return choices;
}

function destination(room, marks, exit) {
  if (!/^[CIU]{6}$/.test(marks) || !Object.hasOwn(exits(room), exit)) return;
  if (exit === 'practice') return room;
  if (exit === 'review') return !marks.includes('U') && marks.includes('I') ? rooms[room.back] : undefined;
  if (marks === 'CCCCCC') return room.next ? rooms[room.next] : null;
}

function makePage(room) {
  const pool = [];
  for (let a = 1; a <= 9; a++) {
    for (let b = 1; b <= 9; b++) {
      if (room.accepts(a, b)) pool.push([a, b]);
    }
  }
  const sums = Array.from({length: 6}, () => pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
  return { room: Object.keys(rooms).find(key => rooms[key] === room), sums, strokes: [] };
}

const select = selector => document.querySelector(selector);
const statusLine = select('[role=status]');
const eraser = select('#eraser');
const storageKey = 'primer.arithmetic.v1';
let page = JSON.parse(localStorage.getItem(storageKey)) || makePage(rooms.ten);
let events;

function save() {
  // An edit invalidates any previously exported copy.
  page.id = Array.from(crypto.getRandomValues(new Uint8Array(8)),
    byte => byte.toString(16).padStart(2, '0')).join('');
  select('code').textContent = 'PRIMER1 ' + page.id + ' MARKS EXIT';
  localStorage.setItem(storageKey, JSON.stringify(page));
}

function render() {
  events?.abort();
  events = new AbortController();
  if (page.complete) {
    select('main').hidden = true;
    select('header').hidden = true;
    statusLine.textContent = 'Addition complete. Well done!';
    const restart = document.createElement('button');
    restart.textContent = 'Practice again';
    restart.onclick = () => {
      localStorage.removeItem(storageKey);
      location.reload();
    };
    statusLine.append(' ', restart);
    return;
  }
  const room = rooms[page.room];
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
  attachInkCanvas(canvas, page.strokes, save, events.signal);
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
    const response = await fetch('/grade', {
      method: 'POST', headers: {'Content-Type': 'application/pdf'}, body: file,
    });
    if (!response.ok) throw Error('Cannot read the final page. Check the PRIMER1 line.');
    const [id, marks, exit] = (await response.text()).split(' ');
    if (page.complete || id !== page.id) throw Error('This grade belongs to a different version of the worksheet.');
    const next = destination(rooms[page.room], marks, exit);
    if (next === undefined) throw Error('That exit is unavailable for these marks.');
    localStorage.setItem('primer.trace.' + id, JSON.stringify({...page, marks, exit, gradedAt: Date.now()}));
    if (!next) {
      page = {complete: true, previous: id};
      localStorage.setItem(storageKey, JSON.stringify(page));
      render();
      return;
    }
    page = {...makePage(next), previous: id};
    render();
    statusLine.textContent = 'Grade received. Your next worksheet is ready.';
  } catch (error) {
    statusLine.textContent = error.message;
  }
};
render();
