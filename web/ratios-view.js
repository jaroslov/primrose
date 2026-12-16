const courseId = 'ratios';
function previewPage(room) {
  const passed = room==='start' ? [] : ['start'];
  if (room==='transfer') passed.push('scale');
  if (room==='compare') passed.push(...methods,'transfer');
  return newSheet({room,passed});
}
const storageName = 'primer.ratios.v1';
const sequence = ['start',...methods,'transfer','compare'];
const completion = 'You showed four ways to represent a ratio and explained your choice. See your graded work in Teacher.';

function credits() {
  $('#credit').textContent = source.credit;
  $('#terms').href = source.license;
  $('#terms').textContent = source.license;
  $('#original').href = source.base+'SE_Vol_1.pdf#page='+source.student;
}
const objectives = {
  start:'Compare ordered quantities and distinguish scaling from adding a constant.',
  scale:'Apply the same multiplicative factor to both quantities.',
  table:'Organize equivalent ratios in a labeled table.',
  lines:'Represent equivalent ratios on aligned double number lines.',
  graph:'Plot equivalent ratios as ordered pairs and label the quantities. Constructing a coordinate grid from scratch is outside the target. Check whether each response area supports verifiable plotting.',
  transfer:'Use proportional reasoning in unfamiliar contexts and justify the strategy.',
  compare:'Connect four representations and justify a choice. Constructing graph paper is outside the target.',
};
function decorate(section,{room,pair}) {
  if (section.closest('main')) {
    graderReview('Ratios v1 · room '+room+' · pair '+pair.join(' to ')+'.', objectives[room]);
  }
  section.querySelector('pre').textContent = drawings[room] || '';
  section.querySelector('svg').toggleAttribute('hidden',room!=='graph');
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
  add(report,'p','Primer checks transfer after one method. The other models stay open until demonstrated. These gates are a pilot design.');
}
function teacherSources() {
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
