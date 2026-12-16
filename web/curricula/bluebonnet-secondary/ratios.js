// Primer's proposed path through equivalent ratios, independent of the source order.
const methods = ['scale', 'table', 'lines', 'graph'];
const titles = {
  start: 'Keep the same mix', scale: 'Scale both amounts', table: 'Build a ratio table',
  lines: 'Align two number lines', graph: 'Plot equivalent ratios',
  transfer: 'Try a new situation', compare: 'One ratio, four models', done: 'Equivalent ratios complete',
};
const examples = {
  start: 'A ratio compares amounts in order. For every 2 red beads there are 3 blue. Two batches give 4 red and 6 blue. Adding 2 to each would give 4 and 5, a different mix.',
  scale: 'Multiply or divide both numbers by the same factor. For 4 red to 6 blue, halving gives 2 to 3. Doubling gives 8 to 12.',
  table: 'Each column is one mix. Multiply both entries by the same number to make a new column.',
  lines: 'Start both lines at zero. Each equal step adds one batch. Read matching amounts straight down.',
  graph: 'Use red for x and blue for y. Each batch adds 2 across and 3 up. The points line up with the origin.',
  transfer: 'Choose your own strategy. Show enough work for someone else to follow your reasoning.',
  compare: 'Work independently. Use the same smaller and larger pairs in all four models. Label the quantities.',
};
const drawings = {
  scale: '2 : 3   ← ÷2 —   4 : 6   — ×2 →   8 : 12',
  table: 'Red   │  2  │  4  │  6\nBlue  │  3  │  6  │  9',
  lines: 'Red    0────2────4────6\nBlue   0────3────6────9',
};
function sheet({room, pair: [a,b]}) {
  const ratio = a + ' red to ' + b + ' blue';
  if (room === 'start') return [
    ['One batch has ' + ratio + '. Write red : blue, then blue : red.', 'Correct red-first ratio; correct reverse ratio.'],
    ['How many of each color in three batches? Show your multiplication.', 'Both totals; evidence of multiplying both by three.'],
    ['Sam adds 2 beads of each color to one batch. Is it still the same mix? Explain.', 'Correct decision; valid comparison of proportions.'],
  ];
  if (room === 'transfer') return [
    [a + ' cups of flour need ' + b + ' cups of oats. How many cups of oats for ' + (a*3) + ' cups of flour?', 'Correct oats with units; valid ratio reasoning.'],
    ['A printer makes ' + b + ' labels in ' + a + ' seconds at a steady rate. How long for ' + (b*4) + ' labels?', 'Correct time with units; valid ratio reasoning.'],
    ['One ink mix uses ' + b + ' gold drops to ' + a + ' green. Another uses ' + (b+3) + ' gold to ' + (a+3) + ' green. Are they equivalent? Explain.', 'Correct decision; justified multiplicative comparison.'],
  ];
  if (room === 'compare') return [
    ['Start with ' + ratio + '. Show a smaller and larger equivalent pair by scaling, then in a table.', 'Correct factors and pairs; table with all three pairs.'],
    ['Show the three pairs on a double number line and a coordinate graph.', 'Aligned proportional ticks; correctly labeled and scaled graph with all three points.'],
    ['Which model would you use to find the blue count for ' + (a*5) + ' red? Explain why and solve.', 'Defensible method choice; correct result with work.'],
  ];
  const task = {
    scale: 'Write both multiplications',
    table: 'Draw a labeled table',
    lines: 'Draw aligned, labeled number lines from zero',
    graph: 'Plot the pairs on labeled axes from zero',
  }[room];
  return [
    ['One batch has ' + ratio + '. ' + task + ' for one and two batches.', 'Correct pairs; requested model accurately constructed.'],
    ['Use the same model for 1, 2 and 3 batches of ' + (a+1) + ' red to ' + (b+1) + ' blue.', 'All pairs correct; accurate labeled model or explicit scaling.'],
    ['A mix has ' + (a*2) + ' red to ' + (b*2) + ' blue. Use this method to show half and double the mix.', 'Correct smaller and larger pairs; requested model shows both.'],
  ];
}

// The exact options printed for the grader also validate the returned choice.
function routes(state) {
  const {room, passed} = state;
  const options = {retry: 'any', defect: 'invalid'};
  if (room !== 'start') options.start = 'repair';
  if (room === 'compare') options.finish = 'pass';
  else if (methods.includes(room) && !passed.includes('transfer')) options.transfer = 'pass';
  else {
    const pending = methods.filter(m => m !== room && !passed.includes(m));
    if (!pending.length) options.compare = 'pass';
    for (const m of pending) options[m] = 'pass';
  }
  if (room !== 'start') {
    for (const m of methods) {
      if (m !== room) options[m] = options[m] ? 'either' : 'repair';
    }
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
  const pairs = [[2,3],[3,5],[4,3],[3,2],[2,5],[5,4],[4,5],[5,3]];
  const available = pairs.filter(([a,b])=>a!==previous?.[0] || b!==previous?.[1]);
  const factor = frontier.room === 'compare' ? 2 : 1;
  return {...frontier, pair:available[Math.floor(Math.random()*available.length)].map(n=>n*factor),
    strokes:[], id:identifier()};
}
function identifier() {
  return Array.from(crypto.getRandomValues(new Uint8Array(8)), b=>b.toString(16).padStart(2,'0')).join('');
}
