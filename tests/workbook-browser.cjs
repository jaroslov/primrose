// Run with Playwright installed and a local Primrose server. Uses synthetic grades.
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {chromium} = require('playwright');

async function check(browser) {
  const page = await browser.newPage();
  const errors = [];
  page.on('pageerror',e=>errors.push(e));
  const grader = await browser.newPage();
  const origin = process.env.PRIMROSE_URL || 'http://127.0.0.1:8123';
  await page.goto(origin+'/equations.html');
  await page.waitForSelector('canvas');
  const state = ()=>page.evaluate(()=>current);
  const box = await page.locator('canvas').boundingBox();
  await page.mouse.move(box.x+120,box.y+360);
  await page.mouse.down();
  await page.mouse.move(box.x+180,box.y+365);
  await page.mouse.up();
  const first = await state();
  await page.reload();
  await page.waitForSelector('canvas');
  assert.deepEqual(await state(),first);

  async function submit(exit,marks='CCCCCC',stale=false){
    const {id} = await state();
    await grader.setContent('<pre>PRIMER1 '+(stale?'0011223344556677':id)+' '+marks+' '+exit+'</pre>');
    await page.locator('input').setInputFiles({
      name:'grade.pdf',mimeType:'application/pdf',buffer:await grader.pdf()
    });
    await page.waitForFunction(()=>!document.querySelector('input').disabled);
  }

  await submit('multiply','CCCCCC',true);
  await submit('finish');
  assert.deepEqual(await state(),first);
  await submit('defect','UUUUUU');
  assert.notEqual((await state()).seed,first.seed);
  assert.deepEqual((await state()).passed,[]);
  const route = [['add','multiply'],['multiply','twostep'],['twostep','multiply','ICCCCC'],
    ['multiply','twostep'],['twostep','balance'],['balance','classify'],['classify','finish']];
  for(const [room,exit,marks] of route){
    const current = await state();
    assert.equal(current.room,room);
    const file = await page.pdf({preferCSSPageSize:true});
    const [tasks,grade,end] = execFileSync('pdftotext',['-','-'],{input:file}).toString().split('\f');
    assert.equal(end,'');
    assert(!tasks.includes('PRIMER1'));
    assert(grade.includes('PRIMER1 '+current.id));
    assert(grade.includes('room '+room+' · seed '+current.seed));
    assert(grade.includes('creativecommons.org/licenses/by-nc/4.0/'),grade.slice(-430));
    await submit(exit,marks);
  }
  assert.equal((await state()).room,'done');
  await page.click('[href="#teacher"]');
  await page.waitForSelector('#report details');
  assert.equal(await page.locator('#report details').count(),8);
  assert((await page.locator('#report').innerText()).includes('1 reported worksheet defect'));
  await page.click('[href="#parent"]');
  await page.waitForSelector('h3:text("Completed")');
  assert.deepEqual(errors,[]);
  console.log('Equation workbook browser checks passed');
}
(async()=>{
  const browser = await chromium.launch();
  try { await check(browser); } finally { await browser.close(); }
})();
