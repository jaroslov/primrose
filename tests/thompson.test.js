const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source=['curricula/bluebonnet-secondary/equations-data.js','preview.js','equations-view.js']
  .map(name=>fs.readFileSync(require.resolve('../web/'+name),'utf8')).join('\n');

test('a prior integration completion can fill inserted rooms without repeating passed work',()=>{
  const {compiled,resumeRoom,advance,routes}=vm.runInNewContext(
    source+'\n({compiled,resumeRoom,advance,routes})',
    {document:{currentScript:{dataset:{course:'integration'}}}});
  const old = ['accumulation','reverse','areas','parts','solutions'];
  let state={room:'done',passed:old};
  state.room=resumeRoom(compiled,state);
  assert.equal(state.room,'initial');
  for(let i=0;i<compiled.required.length && state.room!=='done';i++){
    assert(!old.includes(state.room));
    const pass=Object.entries(routes(state)).filter(([k,v])=>v==='pass');
    assert.equal(pass.length,1);
    state=advance(state,'CCCCCC',pass[0][0]);
  }
  assert.equal(state.room,'done');
  assert.equal(state.passed.length,compiled.required.length);
});
