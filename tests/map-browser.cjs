const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {chromium} = require('playwright');
const origin = process.env.PRIMROSE_URL || 'http://127.0.0.1:8123';

async function run(browser){
  const page = await browser.newPage({viewport:{width:1320,height:970}});
  page.setDefaultTimeout(4000);
  const errors = [];
  page.on('pageerror',error=>errors.push(error));
  const open = path=>page.goto(origin+'/'+path);
  await open('map.html');
  await page.waitForSelector('.room');
  assert.equal(await page.locator('.room').count(),15);
  await page.click('#equations [data-key="balance"] summary');
  await page.click('[href="#teacher"]');
  await page.waitForSelector('.info');
  await page.selectOption('.content select','4');
  await page.click('[href="#parent"]');
  await page.waitForSelector('small:text("Try together")');
  await page.click('[href="#teacher"]');
  await page.waitForSelector('.info');
  if(process.env.MAP_SCREENSHOT) await page.screenshot({path:process.env.MAP_SCREENSHOT,fullPage:true});
  assert.equal(await page.locator('.content select').inputValue(),'4');
  await page.click('.cta');
  await page.waitForSelector('canvas');
  assert.equal(await page.evaluate(()=>current.seed),4);
  await page.click('.preview a');
  await page.waitForSelector('.info');
  assert.equal(await page.locator('nav [aria-current]').innerText(),'Teacher');
  assert.equal(await page.locator('.content select').inputValue(),'4');
  const all = await page.locator('.room').evaluateAll(els=>els.map(e=>[e.parentElement.id,e.dataset.key]));
  for(const [course,key] of all){
    await open('map.html#learner/'+course+'/'+key);
    await page.click('#'+course+' [data-key="'+key+'"] .cta');
    await page.waitForSelector('canvas');
    assert.equal(await page.evaluate(()=>typeof current==='undefined'?page.room:current.room),key);
    const file=await page.pdf({preferCSSPageSize:true});
    const pages=execFileSync('pdftotext',['-','-'],{input:file}).toString().split('\f');
    assert.equal(pages.length,3,course+' / '+key+' overflow');
    const [front,back]=pages.map(p=>p.replace(/\s+/g,' '));
    assert(!front.includes('Audit the worksheet'));
    assert(back.includes('Audit the worksheet first'));
    assert(back.includes('UUUUUU defect'));
    assert(back.includes('room '+key));
    if (key==='graph') {
      assert(back.includes('Constructing a coordinate grid from scratch is outside the target'));
      assert(!front.includes('coordinate grid'));
    }
  }
  assert.deepEqual(await page.evaluate(async()=>[(await indexedDB.databases()).length,localStorage.length]),[0,0]);
  await open('equations.html');
  await page.waitForSelector('canvas');
  const box = await page.locator('canvas').boundingBox();
  await page.mouse.click(box.x+80,box.y+360);
  const saved = await page.evaluate(()=>current);
  await page.click('.map-link');
  await page.waitForSelector('#equations .current');
  await page.click('#equations [data-key="balance"] summary');
  await page.click('#equations [data-key="balance"] .cta');
  await page.waitForSelector('canvas');
  const grader=await browser.newPage();
  await grader.setContent('<pre>PRIMER1 '+await page.evaluate(()=>current.id)+' CCCCCC classify</pre>');
  await page.locator('input').setInputFiles({name:'grade.pdf',mimeType:'application/pdf',buffer:await grader.pdf()});
  await page.waitForSelector('h1:text("How many solutions")');
  await open('equations.html');
  await page.waitForSelector('canvas');
  assert.deepEqual(await page.evaluate(()=>current),saved);
  await page.setViewportSize({width:375,height:800});
  await open('map.html#teacher/equations/classify');
  await page.waitForSelector('.info');
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  assert.deepEqual(errors,[]);
  console.log('Room map and preview checks passed');
}
(async()=>{
  const browser=await chromium.launch();
  try{await run(browser)}finally{await browser.close()}
})();
