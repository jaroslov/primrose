const worksheetRooms = compiled.rooms;
const guidance = compiled.guidance;
const courseId = compiled.id || 'equations';
const courseTitle = compiled.title || 'Equations';
const courseLevel = compiled.level || 'Grades 6–8';
function previewPage(room) {
  const page = newSheet({room,passed:sequence.slice(0,sequence.indexOf(room))});
  const seed = Number(new URLSearchParams(location.search).get('seed'));
  if (Number.isInteger(seed) && rooms[room].sheets[seed]) page.seed = seed;
  return page;
}
const storageName = 'primer.'+courseId+'.v'+compiled.version;
const rooms = compiled.rooms;
const sequence = Object.keys(rooms);
const titles = {done:compiled.title ? courseTitle+' complete' : 'Equation practice complete'};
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
  return {...frontier, seed, strokes:[], id:identifier(), ...(rooms[frontier.room].generated?{native:true}:{})};
}
function sheet({room,seed,native}) {
  if (rooms[room].legacy && !native) return rooms[room].legacy.sheets[seed];
  if (rooms[room].sourcePDF) return rooms[room].sheets[seed];
  return rooms[room].sheets[seed].map(([problem,answer,...visuals])=>[
    problem, rooms[room].rubric.replace('{answer}',()=>answer), ...visuals
  ]);
}
function routes({room,passed}) {
  const choices = {retry:'any',defect:'invalid'};
  for (const dep of rooms[room].requires) choices[dep]='repair';
  const known = new Set([...passed, room]);
  const next = rooms[room].pass.find(key=>key!=='finish' && !known.has(key) &&
    rooms[key].prerequisites.every(dep=>known.has(dep)));
  if (next) choices[next]='pass';
  else if (rooms[room].segments) {
    // Returning learners can already have passed the successor of an inserted room.
    const missing=compiled.required.find(k=>!known.has(k) && rooms[k].prerequisites.every(dep=>known.has(dep)));
    if(missing) choices[missing]='pass';
    else if(compiled.required.every(k=>known.has(k))) choices.finish='pass';
  } else if (rooms[room].pass.includes('finish') && compiled.required.every(key=>known.has(key))) choices.finish='pass';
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
  $('#original').href = rooms[sequence[0]].reading?.url || rooms[sequence[0]].url;
  if(compiled.textbook) return;
  $('#credit').textContent = compiled.credit;
  $('#terms').href = $('#terms').textContent = rooms[sequence[0]].license;
}
function decorate(section,{room,seed,native,level}) {
  const node = rooms[room];
  if(section.closest('main')){
    document.getElementById('extra-practice')?.remove();
    if(compiled.textbook){
      const reading=add($('#tools'),'a',(window.worksheetLocale?.read || 'Read')+' · '+(node.reading?.title || node.lesson)+' ↗');
      reading.id='extra-practice';
      reading.href=node.reading?.url || node.url;
      reading.target='_blank';
      reading.rel='noopener';
    }
    if(node.assignment){
      const extra=add($('#tools'),'a',window.worksheetLocale?.text('Bluebonnet assignment') || 'Bluebonnet assignment');
      extra.id='extra-practice';
      extra.href='assignment.html?course='+courseId+'&room='+room+'&from=learner';
      extra.target='_blank';
      extra.rel='noopener';
    }
  }
  if (node.sourcePDF || (node.legacy && !native)) {
    if (section.closest('main')) {
      graderReview(node.lesson+' · PDF p. '+node.page+' · room '+courseId+'/'+room+'.', 'Grade the three groups listed below.');
      const request = document.createElement('p');
      request.textContent = 'Source fallback · '+node.url+'#page='+node.page+'. Flag defects with the question number. Propose a native replacement for assets/worksheets/'+courseId+'/'+room+'.xml using docs/assets.md. Preserve the gate, remediation IDs and credit. Include an example, variants, keys and print checks.';
      document.querySelector('#review').append(request);
      $('#original').href = node.url+'#page='+node.page;
    }
    return;
  }
  section.querySelector('small').textContent = (node.grade && !window.worksheetLocale ? 'Grade '+node.grade : courseLevel).toUpperCase()+'  /  '+courseTitle.toUpperCase();
  if(node.writing && level) section.querySelector('small').textContent=courseTitle.toUpperCase()+'  /  '+level.toUpperCase();
  const figure=node.figures?.[seed];
  section.classList.toggle('plotted-example',Boolean(figure));
  if(figure) cartesian(section.querySelector('.example'),figure);
  section.querySelector('table.evidence')?.remove();
  if(node.evidenceTable){
    const table=document.createElement('table');
    table.className='evidence';
    table.setAttribute('aria-label',node.title);
    const head=table.createTHead(), body=table.createTBody();
    node.evidenceTable.forEach((cells,i)=>{
      const row=(i ? body : head).insertRow();
      cells.forEach((value,j)=>{
        const cell=document.createElement(i && j ? 'td' : 'th');
        if(!i || !j) cell.scope=i ? 'row' : 'col';
        cell.textContent=value;
        row.append(cell);
      });
    });
    section.querySelector('.example').after(table);
  }
  section.classList.toggle('reading-pair', Boolean(compiled.packet));
  section.classList.toggle('evidence-paragraph', Boolean(compiled.packet?.notice && !compiled.packet.assessment));
  section.classList.toggle('short-context', Boolean(compiled.packet?.shortContext));
  section.classList.toggle('history-review', Boolean(compiled.packet?.assessment));
  section.classList.toggle('extended-review', Boolean(node.extendedReview));
  if(compiled.packet) section.dataset.attribution=compiled.packet.attribution;
  section.querySelector('.direction').textContent = node.direction;
  section.classList.toggle('diagram-model', Boolean(node.diagram));
  if(node.diagram) sentenceImage(section.querySelector('.example'),node.diagram);
  if (section.closest('main')) {
    const reading=compiled.textbook ? node.lesson : node.lesson+' · PDF p. '+node.page;
    graderReview(courseTitle+' v'+compiled.version+' · '+reading+' · room '+room+' · seed '+seed+'.', node.title+'.');
    if(compiled.packet?.notice) add($('#review'),'p',compiled.packet.notice);
    $('#original').href = compiled.textbook ? (node.reading?.url || node.url) : node.url+'#page='+node.page;
  }
}
function teacherHeading(history) {
  add(report,'h2',courseTitle+' · '+courseLevel);
  const defects = history.filter(h=>h.exit==='defect').length;
  add(report,'p',(history.length-defects)+' graded attempts · '+defects+' reported worksheet defect'+(defects===1?'':'s'));
  add(report,'p',guidance.teacher);
}
function teacherSources() {
  add(report,'h3','Lesson and skill references');
  for (const node of Object.values(rooms)) {
    const line = add(report,'p',(node.grade ? 'Grade '+node.grade : courseLevel)+' · '+node.title+' · ');
    if(compiled.textbook){
      add(line,'a',(node.reading?.title || node.lesson)+' ↗').href=node.reading?.url || node.url;
      for(const ref of node.sources || []) {
        line.append(' · ');
        add(line,'a',ref.label+' ↗').href=ref.url;
      }
      continue;
    }
    for (const [label,page] of [['Lesson',node.page],['Self-reflection',node.reflection]]) {
      if (!page) continue;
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
