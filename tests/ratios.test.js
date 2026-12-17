const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const {advance, routes, methods, newSheet} = vm.runInNewContext(
  ['ratios-source.js','ratios.js'].map(file=>
    fs.readFileSync(require.resolve('../web/curricula/bluebonnet-secondary/'+file),'utf8')).join('\n')+'\n({advance,routes,methods,newSheet})',{crypto:require('node:crypto').webcrypto});
const initial = {room:'start',passed:[]};
const pass = (state,exit)=>advance(state,'CCCCCC',exit);

test('failures and unreadable answers cannot unlock transfer',()=>{
  const state = pass(initial,'graph');
  assert.throws(()=>advance(state,'ICCCCC','transfer'));
  assert.throws(()=>advance(state,'UCCCCC','table'));
  assert.throws(()=>pass(state,'finish'));
  assert.equal(advance(state,'UCCCCC','retry').room,'graph');
  const repair = advance(state,'ICCCCC','table');
  assert(!repair.passed.includes('graph'));
  assert.equal(pass(repair,'transfer').room,'transfer');
});

test('every first model leads to transfer and every remaining model is required',()=>{
  function visit(state){
    const pending = methods.filter(m=>!state.passed.includes(m) && m!==state.room);
    if (!pending.length) {
      const compare = pass(state,'compare');
      assert.throws(()=>advance(compare,'CCCCCI','finish'));
      assert.equal(newSheet(pass(compare,'finish')).room,'done');
    } else {
      assert.throws(()=>pass(state,'compare'));
      for (const method of pending) visit(pass(state,method));
    }
  }
  for (const method of methods) {
    const first = pass(initial,method);
    assert.equal(routes(first).transfer,'pass');
    visit(pass(first,'transfer'));
  }
});

test('a compromised worksheet holds the room without scoring learner work',()=>{
  const graph = pass(initial,'graph');
  assert.equal(routes(graph).defect,'invalid');
  for (const marks of ['CCCCCC','ICCCCC','UUUUIU']) {
    assert.throws(()=>advance(graph,marks,'defect'));
  }
  const result = advance(graph,'UUUUUU','defect');
  assert(result.hold);
  assert.equal(result.room,graph.room);
  assert.deepEqual(result.passed,graph.passed);
});
