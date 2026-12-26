const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const scripts = ['curricula/bluebonnet-secondary/equations-data.js', 'equations-view.js']
  .map(name => fs.readFileSync(require.resolve('../web/'+name), 'utf8'));
const {rooms, advance, storageName} = vm.runInNewContext(
  scripts.join('\n')+'\n({rooms, advance, storageName})',
  {document:{currentScript:{dataset:{course:'sequences'}}}});

test('sequence worksheets have correct pattern, family and rule keys', () => {
  for (const [room, node] of Object.entries(rooms)) {
    assert.equal(node.sheets.length, 12);
    for (const sheet of node.sheets) {
      assert.equal(sheet.length, 3);
      for (const [prompt, answer] of sheet) {
        if (room === 'rules') {
          const [, first, change] = prompt.match(/\d+/g).map(Number);
          const factor = change ?? 3;
          const recursive = prompt.includes('cells') ? factor+'a(n−1)' : 'a(n−1) + '+change;
          const explicit = prompt.includes('cells') ? first+'·'+factor+'^(n−1)' : first+' + '+change+'(n−1)';
          assert.equal(answer, 'a(1) = '+first+', a(n) = '+recursive+', a(n) = '+explicit);
          continue;
        }
        const [a,b,c,d] = prompt.split(', ').map(Number);
        if (b-a === c-b) {
          assert.equal(d-c, b-a);
          const prefix = room === 'families' ? 'arithmetic, ' : '';
          const suffix = room === 'patterns' ? ', next = '+(2*d-c) : '';
          assert.equal(answer, prefix+'d = '+(b-a)+suffix);
        } else {
          assert.equal(c/b, b/a);
          assert.equal(d/c, b/a);
          assert.equal(answer, 'geometric, r = '+b/a);
        }
      }
    }
  }
});

test('sequence progress has its own store and supports repair and completion', () => {
  assert.equal(storageName, 'primer.sequences.v1');
  const start = {room:'patterns',passed:[]};
  const middle = advance(start,'CCCCCC','families');
  assert.equal(advance(middle,'ICCCCC','patterns').room, 'patterns');
  assert.throws(() => advance(middle,'CCCCCC','finish'));
  const last = advance(middle,'CCCCCC','rules');
  assert.equal(advance(last,'CCCCCC','finish').room, 'done');
});
