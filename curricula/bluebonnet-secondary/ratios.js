// Content and potential destinations come from the published worksheets.
// Only the live learner state determines which exits are currently offered.
const methods = Object.keys(ratioBook.rooms).filter(key=>ratioBook.rooms[key].model);
const titles = {}, examples = {}, objectives = {}, drawings = {};
for (const [key,room] of Object.entries(ratioBook.rooms)) {
  titles[key] = room.title;
  examples[key] = room.example;
  objectives[key] = room.objective;
  if (room.drawing) drawings[key] = room.drawing;
}
titles.done = 'Equivalent ratios complete';

function sheet({room, pair: [a,b]}) {
  const values = {};
  for (const [key,n] of Object.entries({a,b})) {
    values[key] = n;
    values[key+'PlusOne'] = n+1;
    values[key+'PlusThree'] = n+3;
    values[key+'Double'] = n*2;
    values[key+'Triple'] = n*3;
    values[key+'Quad'] = n*4;
    values[key+'Five'] = n*5;
  }
  return ratioBook.rooms[room].items.map(([text,rubric])=>[
    text.replace(/\{(\w+)\}/g, (_,name)=>values[name]), rubric
  ]);
}

function routes({room,passed}) {
  const options = {retry:'any', defect:'invalid'};
  const node = ratioBook.rooms[room];
  // Keep the original PDF menu order, including review before new models.
  if (node.repair.includes(ratioBook.entry)) options[ratioBook.entry] = 'repair';
  const pending = node.pass.filter(key=>methods.includes(key) && !passed.includes(key));
  if (node.pass.includes(ratioBook.checkpoint) && !passed.includes(ratioBook.checkpoint)) options[ratioBook.checkpoint] = 'pass';
  else if (pending.length) {
    for (const key of pending) options[key] = 'pass';
  } else {
    for (const key of node.pass) {
      if (!methods.includes(key) && key!==ratioBook.checkpoint) options[key] = 'pass';
    }
  }
  for (const key of node.repair) {
    if (options[key]==='pass') options[key]='either';
    else options[key]='repair';
  }
  return options;
}
function advance(state, marks, exit) {
  const gate = routes(state)[exit];
  if (gate === 'invalid' && marks === 'UUUUUU') {
    // A different numeric pair cannot repair a broken layout. Hold the original work.
    return {room:state.room, passed:state.passed, hold:true};
  }
  const pass = marks === 'CCCCCC';
  if (!/^[CIU]{6}$/.test(marks) || !Object.hasOwn(routes(state),exit) ||
      (gate !== 'any' && (marks.includes('U') || (gate !== 'either' && gate !== (pass ? 'pass' : 'repair'))))) {
    throw Error('Those marks do not permit this exit. Check the grader page.');
  }
  const passed = new Set(state.passed);
  if (pass && exit !== 'retry') passed.add(state.room);
  return {passed:[...passed], room:exit === 'retry' ? state.room : exit === 'finish' ? 'done' : exit};
}
function newSheet(frontier, previous) {
  const pairs = ratioBook.pairs;
  const available = pairs.filter(([a,b])=>a!==previous?.[0] || b!==previous?.[1]);
  // Completion still stores a pair for compatibility with existing v1 records.
  const factor = frontier.room==='done' ? 1 : ratioBook.rooms[frontier.room].factor;
  return {...frontier, pair:available[Math.floor(Math.random()*available.length)].map(n=>n*factor),
    strokes:[], id:identifier()};
}
function identifier() {
  return Array.from(crypto.getRandomValues(new Uint8Array(8)), b=>b.toString(16).padStart(2,'0')).join('');
}
