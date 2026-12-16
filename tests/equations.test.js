const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const scripts = ['curricula/bluebonnet-secondary/equations-data.js','equations-view.js']
  .map(name=>fs.readFileSync(require.resolve('../web/'+name),'utf8'));
const {rooms,advance,newSheet} = vm.runInNewContext(
  scripts.join('\n')+'\n({rooms,advance,newSheet})',{crypto:require('node:crypto').webcrypto});

// Evaluate only the generator's restricted arithmetic grammar at small integer x.
function value(expr,x) {
  expr = expr.replaceAll('−','-').replaceAll(' ','');
  const group = expr.match(/^(\d+)\((.+)\)$/);
  if (group) return Number(group[1])*value(group[2],x);
  if (/^-?\d+$/.test(expr)) return Number(expr);
  const [,a,b] = expr.match(/^(\d*)x([+-]\d+)?$/);
  return Number(a||1)*x + Number(b||0);
}

test('independently verify every rendered equation and key',()=>{
  assert.deepEqual(Object.keys(rooms),['add','multiply','twostep','balance','classify']);
  for(const room of Object.values(rooms)){
    assert.equal(room.sheets.length,12);
    for(const sheet of room.sheets){
      assert.equal(sheet.length,3);
      for(const [prompt,answer] of sheet){
        const [left,right] = prompt.split(' = ');
        const solutions = [];
        for(let x=-20;x<=20;x++) if(value(left,x)===value(right,x)) solutions.push(x);
        assert.equal(answer,solutions.length===41 ? 'all real numbers' :
          solutions.length===0 ? 'no solution' : 'x = '+solutions[0], prompt);
        if(answer==='no solution') assert.equal(value(left,1)-value(left,0),value(right,1)-value(right,0));
      }
    }
  }
});

test('reject skipping, enforce remediation and preserve progress on defects',()=>{
  const active = {room:'twostep',passed:['add','multiply'],seed:1};
  assert.throws(()=>advance(active,'CCCCCC','finish'));
  assert.throws(()=>advance(active,'ICCCCC','balance'));
  assert.throws(()=>advance(active,'UCCCCC','multiply'));
  assert.throws(()=>advance(active,'CCCCCC','defect'));
  const repair = advance(active,'ICCCCC','multiply');
  assert.equal(advance(repair,'CCCCCC','twostep').room,'twostep');
  let next = active;
  for(let i=0;i<12;i++){
    next = newSheet(advance(next,'UUUUUU','defect'),next.seed);
    assert.equal(next.passed.length,2);
    assert(!next.excluded.twostep.includes(next.seed));
  }
  assert(next.blocked);
});
