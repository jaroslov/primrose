const worksheetRooms = compiled.rooms;
const guidance = compiled.guidance;
const courseId = 'equations';
function previewPage(room) {
  const page = newSheet({room,passed:sequence.slice(0,sequence.indexOf(room))});
  const seed = Number(new URLSearchParams(location.search).get('seed'));
  if (Number.isInteger(seed) && rooms[room].sheets[seed]) page.seed = seed;
  return page;
}
const storageName = 'primer.equations.v'+compiled.version;
const rooms = compiled.rooms;
const sequence = Object.keys(rooms);
const titles = {done:'Equation practice complete'};
const examples = {};
const completion = guidance.completion;
for (const [key,room] of Object.entries(rooms)) {
  titles[key] = room.title;
  examples[key] = room.example;
}

function identifier() {
  return Array.from(crypto.getRandomValues(new Uint8Array(8)), b=>b.toString(16).padStart(2,'0')).join('');
}
function newSheet(frontier, previous) {
  if (frontier.room==='done') return frontier;
  const excluded = frontier.excluded?.[frontier.room] || [];
  const eligible = rooms[frontier.room].sheets.map((_,i)=>i).filter(i=>!excluded.includes(i));
  if (!eligible.length) return {...frontier, blocked:true};
  const choices = eligible.length===1 ? eligible : eligible.filter(i=>i!==previous);
  const seed = choices[Math.floor(Math.random()*choices.length)];
  return {...frontier, seed, strokes:[], id:identifier()};
}
function sheet({room,seed}) {
  return rooms[room].sheets[seed].map(([problem,answer])=>[
    problem, rooms[room].rubric.replace('{answer}',()=>answer)
  ]);
}
function routes({room,passed}) {
  const choices = {retry:'any',defect:'invalid'};
  for (const dep of rooms[room].requires) choices[dep]='repair';
  const known = new Set([...passed, room]);
  const next = rooms[room].pass.find(key=>key!=='finish' && !known.has(key) &&
    rooms[key].prerequisites.every(dep=>known.has(dep)));
  if (next) choices[next]='pass';
  else if (rooms[room].pass.includes('finish') && compiled.required.every(key=>known.has(key))) choices.finish='pass';
  return choices;
}
function advance(state,marks,exit) {
  const choices = routes(state);
  const permission = choices[exit];
  const allowed = {pass:marks==='CCCCCC', repair:marks.includes('I') && !marks.includes('U'),
    any:true, invalid:marks==='UUUUUU'};
  if (!/^[CIU]{6}$/.test(marks) || !Object.hasOwn(choices,exit) || !allowed[permission]) {
    throw Error('Those marks do not permit this exit. Check the grader page.');
  }
  const excluded = {...state.excluded};
  if (exit==='defect') excluded[state.room] = [...(excluded[state.room] || []), state.seed];
  const passed = new Set(state.passed);
  if (permission==='pass') passed.add(state.room);
  if (permission==='repair') passed.delete(exit);
  return {room:exit==='finish'?'done':permission==='any'||permission==='invalid'?state.room:exit,
    passed:[...passed], excluded};
}
function credits() {
  $('#credit').textContent = compiled.credit;
  $('#terms').href = $('#terms').textContent = rooms[sequence[0]].license;
  $('#original').href = rooms[sequence[0]].url;
}
function decorate(section,{room,seed}) {
  const node = rooms[room];
  section.querySelector('small').textContent = 'GRADE '+node.grade+'  /  EQUATIONS';
  section.querySelector('.direction').textContent = node.direction;
  if (section.closest('main')) {
    graderReview('Equations v'+compiled.version+' · '+node.lesson+' · PDF p. '+node.page+' · room '+room+' · seed '+seed+'.', node.title+'.');
    $('#original').href = node.url+'#page='+node.page;
  }
}
function teacherHeading(history) {
  add(report,'h2','Equations · Grades 6–8');
  const defects = history.filter(h=>h.exit==='defect').length;
  add(report,'p',(history.length-defects)+' graded attempts · '+defects+' reported worksheet defect'+(defects===1?'':'s'));
  add(report,'p',guidance.teacher);
}
function teacherSources() {
  add(report,'h3','Lesson and skill references');
  for (const node of Object.values(rooms)) {
    const line = add(report,'p','Grade '+node.grade+' · '+node.title+' · ');
    for (const [label,page] of [['Lesson',node.page],['Self-reflection',node.reflection]]) {
      const link = add(line,'a',label+' ↗');
      link.href = node.url+'#page='+page;
      link.target = '_blank';
      link.rel = 'noopener';
      line.append(' ');
    }
  }
}
function parent() {
  add(report,'h2',guidance.parent);
  add(report,'p',guidance.goal);
  add(report,'h3','Demonstrated so far');
  add(report,'p',current.passed.map(k=>titles[k]).join(' · ') || 'Waiting for the first successful page.');
  add(report,'h3',current.room==='done'?'Completed':'Working on now');
  add(report,'p',titles[current.room]);
  add(report,'h3','Try this together');
  add(report,'p',guidance.activity);
  const hint = add(report,'details','');
  add(hint,'summary','What to listen for');
  add(hint,'p',guidance.hint);
}
