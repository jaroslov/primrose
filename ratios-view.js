const worksheetRooms = ratioBook.rooms;
const guidance = ratioBook.guidance;
const courseId = 'ratios';
function previewPage(room) {
  const passed = ratioBook.rooms[room].preview;
  return newSheet({room,passed});
}
const storageName = 'primer.ratios.v1';
const sequence = Object.keys(ratioBook.rooms);
const completion = guidance.completion;

function credits() {
  $('#credit').textContent = source.credit;
  $('#terms').href = source.license;
  $('#terms').textContent = source.license;
  $('#original').href = source.base+'SE_Vol_1.pdf#page='+source.student;
}
function decorate(section,{room,pair}) {
  if (section.closest('main')) {
    graderReview('Ratios v1 · room '+room+' · pair '+pair.join(' to ')+'.', objectives[room]);
  }
  section.querySelector('pre').textContent = drawings[room] || '';
  section.querySelector('svg').toggleAttribute('hidden',ratioBook.rooms[room].illustration!=='ratioPlot');
}
function reference(parent, book, page, title) {
  const a = add(parent,'a',title+' ↗');
  a.href = source.base + book + '.pdf#page=' + page;
  a.target = '_blank';
  a.rel = 'noopener';
}
function teacherHeading(history) {
  add(report,'h2','Equivalent ratios');
  const defects = history.filter(item=>item.exit==='defect').length;
  add(report,'p','Grade 6 · Module 2 · Topic 1 · '+(history.length-defects)+' graded attempts · Worksheet reports: '+defects);
  add(report,'p',guidance.teacher);
}
function teacherSources() {
  add(report,'h3','Bluebonnet source sequence');
  add(report,'p',guidance.scope);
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
  add(report,'h2',guidance.parent);
  const {room, passed} = current;
  const models = methods.filter(m=>passed.includes(m));
  add(report,'p',passed.includes(ratioBook.checkpoint)
    ? guidance.transfer
    : guidance.goal);
  add(report,'h3','What the work shows');
  add(report,'p',models.length ? 'Demonstrated on graded work — '+models.map(m=>titles[m]).join(', ')+'.'
    : passed.includes(ratioBook.entry) ? guidance.foundation : 'No model has been demonstrated yet.');
  add(report,'h3',room==='done'?'Completed':'Working on now');
  add(report,'p',titles[room]);
  add(report,'h3','Try this together');
  add(report,'p',guidance.activity);
  const hint = add(report,'details','');
  add(hint,'summary','What to listen for');
  add(hint,'p',guidance.hint);
  reference(report,'FG',source.family,'Bluebonnet family guide');
}
