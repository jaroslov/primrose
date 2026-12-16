const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const origin = process.env.PRIMROSE_URL || 'http://127.0.0.1:8123';

async function check(browser) {
  const page = await browser.newPage();
  const grader = await browser.newPage();
  page.setDefaultTimeout(4000);
  const state = ()=>page.evaluate(()=>current);
  async function submit(marks,exit){
    const {id} = await state();
    await grader.setContent('<p>Worksheet report</p><pre>PRIMER1 '+id+' '+marks+' '+exit+'</pre>');
    await page.locator('input').setInputFiles({
      name:'report.pdf', mimeType:'application/pdf', buffer:await grader.pdf()
    });
    await page.waitForFunction(()=>!document.querySelector('input').disabled);
  }
  for (const query of ['?preview=graph&from=parent','']) {
    await page.goto(origin+'/ratios.html'+query);
    await page.waitForSelector('canvas');
    if (!query) await submit('CCCCCC','graph');
    const box = await page.locator('canvas').boundingBox();
    await page.mouse.click(box.x+110,box.y+320);
    const before = await state();
    assert.equal(before.room,'graph');
    await submit('ICCCCC','defect');
    assert.deepEqual(await state(),before);
    await submit('UUUUUU','defect');
    const after = await state();
    assert.notEqual(before.id,after.id);
    assert.deepEqual({...after,id:before.id},before);
    assert.match(await page.locator('[role=status]').innerText(),/Progress unchanged/);
    if (!query) {
      await page.reload();
      await page.waitForSelector('canvas');
      assert.deepEqual(await state(),after);
      await page.click('[href="#teacher"]');
      await page.click('summary:text("Worksheet defect")');
      await page.waitForSelector('details[open] a:text("Open returned PDF")');
      assert.doesNotMatch(await page.locator('details[open]').innerText(),/Unclear/);
    }
  }
  console.log('Grader defect handoff passed');
}
(async()=>{
  const browser=await chromium.launch();
  try { await check(browser); } finally { await browser.close(); }
})();
