const $ = selector => document.querySelector(selector);
const notice = $('[role=status]');
const report = $('#report');
$('#credit').textContent = source.credit;
$('#terms').href = source.license;
$('#terms').textContent = source.license;
$('#original').href = source.base+'SE_Vol_1.pdf#page='+source.student;
let db, current, events, savedId;
const urls = [];
function add(parent, tag, text, className='') {
  const el = document.createElement(tag);
  el.textContent = text;
  el.className = className;
  parent.append(el);
  return el;
}
function fail(error) {
  notice.textContent = error.message || 'Unable to save locally. Check browser storage and reload.';
}

// Update the active sheet and its history atomically, even across browser tabs.
function store(next, attempt) {
  const tx = db.transaction(['state','history'], 'readwrite');
  const state = tx.objectStore('state');
  const read = state.get('active');
  const expected = savedId;
  savedId = next.id;
  const snapshot = structuredClone(next);
  read.onsuccess = () => {
    if (read.result?.id !== expected) {
      tx.abort();
      return;
    }
    if (attempt) tx.objectStore('history').add(attempt);
    state.put(snapshot,'active');
  };
  return new Promise((resolve,reject)=>{
    tx.oncomplete = resolve;
    tx.onabort = ()=>reject(Error('Could not save. Check storage or reload to pick up another tab’s changes.'));
  });
}

function updateCall() {
  $('code').textContent = 'PRIMER1 ' + current.id + ' MARKS EXIT';
}
function fillSheet(section, page) {
  const {room} = page;
  section.querySelector('h1').textContent = titles[room];
  section.querySelector('.example').textContent = examples[room];
  section.querySelector('pre').textContent = drawings[room] || '';
  section.querySelector('svg').toggleAttribute('hidden',room!=='graph');
  const list = section.querySelector('ol');
  list.replaceChildren();
  for (const [task] of sheet(page)) add(list,'li',task,'task');
}
function learner() {
  $('main').hidden = false;
  const {room, strokes} = current;
  fillSheet($('main section'),current);
  $('#rubric').replaceChildren();
  sheet(current).forEach(([, criteria],i)=>{

    add($('#rubric'),'p',(i+1)+'. '+criteria);
  });
  $('ul').replaceChildren();
  for (const [exit,gate] of Object.entries(routes(current))) {
    const rule = {pass:'Pass',repair:'Repair',either:'Pass or repair',any:'Any marks'}[gate];
    const label = exit==='retry' ? 'fresh practice here' : exit==='finish' ? 'complete the unit' : titles[exit];
    add($('ul'),'li',exit+' — '+rule+' · '+label);
  }
  updateCall();
  eraserMode = false;
  $('#eraser').setAttribute('aria-pressed','false');
  events = new AbortController();
  attachInkCanvas($('canvas'),strokes,()=>{
    current.id = identifier();
    updateCall();
    store(current).catch(fail);
  },events.signal);
  notice.textContent = 'Write with Pencil or mouse. Save both PDF pages and send them to your grader.';
}

function reference(parent, book, page, title) {
  const a = add(parent,'a',title+' ↗');
  a.href = source.base + book + '.pdf#page=' + page;
  a.target = '_blank';
  a.rel = 'noopener';
}
function teacher(history) {
  add(report,'h2','Equivalent ratios');
  add(report,'p','Grade 6 · Module 2 · Topic 1 · '+history.length+' graded attempts');
  add(report,'p','Primer checks transfer after one method. The other models stay open until demonstrated. These gates are a pilot design.');
  const track = add(report,'div','','track');
  for (const room of ['start',...methods,'transfer','compare']) {
    const passed = current.passed.includes(room);
    const active = current.room===room;
    const box = add(track,'div',titles[room],'step '+(active?'active':passed?'passed':''));
    add(box,'b',active?(passed?'Revisiting':'Current'):passed?'Demonstrated':'Pending');
  }
  add(report,'h3','Graded work');
  if (!history.length) add(report,'p','The first imported grade will appear here.');
  for (const entry of history.reverse()) {
    const details = add(report,'details','');
    add(details,'summary',titles[entry.room]+' → '+titles[entry.next]+' · '+new Date(entry.at).toLocaleString());
    sheet(entry).forEach(([task,criteria],i)=>{
      add(details,'p',task);
      const labels = [...entry.marks.slice(i*2,i*2+2)].map(c=>({C:'Correct',I:'Incorrect',U:'Unclear'})[c]);
      add(details,'div',labels.join(' / ')+' — '+criteria);
    });
    const a = add(details,'a','Open returned PDF ↗');
    a.href = URL.createObjectURL(entry.file);
    urls.push(a.href);
    details.addEventListener('toggle',()=>{
      if (!details.open || details.querySelector('section')) return;
      const original = $('main section').cloneNode(true);
      fillSheet(original,entry);
      details.append(original);
      const canvas = original.querySelector('canvas');
      canvas.width = 1280;
      canvas.height = 1600;
      const ctx = canvas.getContext('2d');
      ctx.lineWidth = 4;
      ctx.lineCap = 'round';
      ctx.strokeStyle = '#18594b';
      for (const {points} of entry.strokes) {
        ctx.beginPath();
        for (const point of points) ctx.lineTo(point.x*1280,point.y*1600);
        ctx.lineTo(points.at(-1).x*1280,points.at(-1).y*1600);
        ctx.stroke();
      }
    });
    a.target='_blank';
    a.rel='noopener';
  }
  add(report,'h3','Bluebonnet source sequence');
  add(report,'p','The full topic also covers rates. This pilot targets the four-model task in Lesson 6.');
  const list = add(report,'ol','');

  for (const lesson of source.lessons) {
    const li = add(list,'li',lesson.title+' · ');
    reference(li,'TE_Vol_1',lesson.teacher,'Teacher');
    li.append(' · ');
    reference(li,'SE_Vol_1',lesson.student,'Student');
  }
  reference(report,'TE_Vol_1',source.teacher,'Teacher model');
  report.append(' · ');
  reference(report,'SE_Vol_1',source.student,'Student task');
}

function parent() {
  add(report,'h2','Keeping a ratio the same');
  const {room, passed} = current;
  const models = methods.filter(m=>passed.includes(m));
  add(report,'p',passed.includes('transfer')
    ? 'Your learner has solved unfamiliar problems involving equivalent ratios on a graded worksheet.'
    : 'The goal is to change the size of a batch while keeping the same mix. We’re still looking for evidence of independent use.');
  add(report,'h3','What the work shows');
  add(report,'p',models.length ? 'Demonstrated on graded work — '+models.map(m=>titles[m]).join(', ')+'.'
    : passed.includes('start') ? 'The learner can identify ratios and scale a batch.' : 'No model has been demonstrated yet.');
  add(report,'h3',room==='done'?'Completed':'Working on now');
  add(report,'p',titles[room]);
  add(report,'h3','Try this together');
  add(report,'p','A drink uses 2 cups of juice for every 5 cups of water. If we use 6 cups of juice, how much water keeps the taste the same? Ask how they know.');
  const hint = add(report,'details','');
  add(hint,'summary','What to listen for');
  add(hint,'p','Both amounts triple. Look for 15 cups of water and an explanation of why adding four to each amount changes the taste.');
  reference(report,'FG',source.family,'Bluebonnet family guide');
}

function render() {
  events?.abort();
  urls.splice(0).forEach(url=>URL.revokeObjectURL(url));
  const view = ['#teacher','#parent'].includes(location.hash) ? location.hash : '#learner';
  for (const a of document.querySelectorAll('nav a')) {
    if (a.hash===view) a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
  $('main').hidden = true;
  report.replaceChildren();
  report.hidden = false;
  notice.textContent = 'One learner · Saved in this browser on this device';
  if (view==='#teacher') {
    const read = db.transaction('history').objectStore('history').getAll();
    read.onsuccess = ()=>{ if (location.hash==='#teacher') teacher(read.result); };
  } else if (view==='#parent') parent();
  else if (current.room==='done') {
    add(report,'h2',titles.done);
    add(report,'p','You showed four ways to represent a ratio and explained your choice. See your graded work in Teacher.');
  } else {
    report.hidden = true;
    learner();
  }
  window.scrollTo(0,0);
}
$('#eraser').onclick = ()=>{
  eraserMode = !eraserMode;
  $('#eraser').setAttribute('aria-pressed',String(eraserMode));
};
$('#print').onclick = ()=>window.print();
$('input').onchange = async event=>{
  const input = event.target;
  const file = input.files[0];
  input.value = '';
  if (!file) return;
  input.disabled = true;
  try {
    const response = await fetch('/grade',{method:'POST',headers:{'Content-Type':'application/pdf'},body:file});
    if (!response.ok) throw Error('Cannot read the grade. Check the final PRIMER1 line.');
    const [id,marks,exit] = (await response.text()).split(' ');
    if (id!==current.id || current.room==='done') throw Error('This grade belongs to a different worksheet version.');
    const next = newSheet(advance(current,marks,exit),current.pair);
    events?.abort();
    await store(next,{...current,marks,exit,next:next.room,file,at:Date.now()});
    current = next;
    render();
    notice.textContent = 'Grade saved. '+titles[next.room]+'.';
  } catch(error) {
    if (events?.signal.aborted) render();
    fail(error);
  } finally {
    input.disabled=false;
  }
};

const openDB = indexedDB.open('primer.ratios.v1',1);
openDB.onupgradeneeded = ()=>{
  openDB.result.createObjectStore('state');
  openDB.result.createObjectStore('history',{autoIncrement:true});
};
openDB.onerror = fail;
openDB.onsuccess = ()=>{
  db = openDB.result;
  const read = db.transaction('state').objectStore('state').get('active');
  read.onsuccess = async ()=>{
    current = read.result || newSheet({room:'start',passed:[]});
    savedId = read.result?.id;
    if (!read.result) {
      try { await store(current); } catch (error) { fail(error); return; }
    }
    window.addEventListener('hashchange',render);
    render();
  };
};
