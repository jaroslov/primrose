const assert = require('node:assert/strict');
const printedPages = require('./printed-pages.cjs');
const {chromium} = require('playwright');
const origin = process.env.PRIMROSE_URL || 'http://127.0.0.1:8123';

async function run(browser){
  const page = await browser.newPage({viewport:{width:1320,height:970}});
  page.setDefaultTimeout(15000);
  const errors = [];
  page.on('pageerror',error=>errors.push([page.url(), error.message]));
  page.on('requestfailed',req=>{
    if(req.resourceType()==='script') errors.push([page.url(),req.url(),req.failure()]);
  });
  page.on('response',res=>{
    if(res.request().resourceType()==='script' && res.status()!==304 && !res.ok()) errors.push([page.url(),res.url(),res.status()]);
  });
  const open = path=>page.goto(origin+'/'+path);
  await open('map.html');
  await page.waitForSelector('.room',{state:'attached'});
  assert.deepEqual(await page.locator('#math .level').evaluateAll(nodes=>nodes.map(n=>n.dataset.level)),
    ['Foundations','Grade 6','Grade 7','Grade 8','Algebra 1','Geometry','Algebra 2','Precalculus','Calculus']);
  assert.equal(await page.locator('#branches > .subject').count(),4);
  assert.equal(await page.locator('#science #matter .room').count(),5);
  assert.equal(await page.locator('#social #texasrevolution .room').count(),4);
  assert.equal(await page.locator('#science #chemistry .room').count(),9);
  assert.equal(await page.locator('#science #motion .room').count(),4);
  const calculus = await page.locator('#math [data-level="Calculus"].level .room').count();
  assert(calculus>0);
  assert.equal(await page.locator('#math .level .room').count(),325+24+calculus);
  assert.equal(await page.locator('#language #grammar .room').count(),12);
  await page.pdf({path:'.runtime/overview.pdf',format:'Letter'});
  await page.selectOption('#grade','Grade 6');
  assert.equal(await page.locator('.room:visible').count(),66);
  const english = await page.locator('#language .room').count();
  assert.equal(await page.locator('#language #diagrams .room').count(),2);
  assert.equal(await page.locator('.room').count(),325+24+calculus+english+18+await page.locator('#social .room').count());
  await page.selectOption('#grade','Grade 8');
  assert.equal(await page.locator('.level:visible .module').count(),5);
  assert.equal(await page.locator('.room:visible').count(),50);
  assert.equal(await page.locator('.module:visible #equations .room:visible').count(),2);
  await page.selectOption('#grade','Grade 7');
  assert.equal(await page.locator('.room:visible').count(),52);
  for(const [level,count] of [['Geometry',58],['Algebra 2',50]]){
    await page.selectOption('#grade',level);
    assert.equal(await page.locator('.level:visible .module').count(),5);
    assert.equal(await page.locator('.room:visible').count(),count);
  }
  await page.selectOption('#grade','Algebra 1');
  assert.equal(await page.locator('.room:visible').count(),46);
  await page.click('#powers .room summary');
  await page.click('#powers .cta');
  await page.waitForSelector('#print:enabled');
  assert.equal(await page.locator('section.generated .task').count(),3);
  const sourceGrader=await browser.newPage();
  const sourceId=await page.evaluate(()=>current.id);
  for(const target of ['unknown','signs']){
    await sourceGrader.setContent('<pre>PRIMER1 '+sourceId+' CCCCCC properties C* '+target+'</pre>');
    await page.locator('input').setInputFiles({name:'graded.pdf',mimeType:'application/pdf',buffer:await sourceGrader.pdf()});
    if(target==='unknown') await page.waitForSelector('[role=status]:has-text("Invalid supporting")');
  }
  await page.waitForSelector('#assignments a[href="remedy-signs.html"]');
  assert.equal(await page.evaluate(()=>current.room),'properties');
  await sourceGrader.close();
  await page.click('.preview a');
  await page.click('#powers .room summary');
  await page.selectOption('#grade','Grade 8');
  await page.click('#equations [data-key="balance"] summary');
  await page.click('[href="#teacher"]');
  await page.waitForSelector('.info');
  await page.selectOption('#equations .content select','4');
  await page.click('[href="#parent"]');
  await page.waitForSelector('small:text("Try together")');
  await page.click('[href="#teacher"]');
  await page.waitForSelector('.info');
  if(process.env.MAP_SCREENSHOT) await page.screenshot({path:process.env.MAP_SCREENSHOT,fullPage:true});
  assert.equal(await page.locator('#equations .content select').inputValue(),'4');
  await page.click('.cta');
  await page.waitForSelector('canvas');
  assert.equal(await page.evaluate(()=>current.seed),4);
  await page.click('.preview a');
  await page.waitForSelector('.info');
  assert.equal(await page.locator('nav [aria-current]').innerText(),'Teacher');
  assert.equal(await page.locator('#equations .content select').inputValue(),'4');
  const all = await page.locator('.branch:has(.line:not([hidden])) .room').evaluateAll(els=>els.map(e=>[e.parentElement.dataset.course,e.dataset.key]));
  for(const [course,key] of all){
    await open('map.html#learner/'+course+'/'+key);
    await page.click('[data-course="'+course+'"] [data-key="'+key+'"] .cta');
    await page.waitForLoadState('load');
    await page.waitForSelector('.preview');
    await page.waitForSelector('canvas');
    const embedded=await page.locator('img.source').count();
    if(embedded) await page.waitForSelector('#print:enabled');
    assert.equal(await page.evaluate(()=>typeof current==='undefined'?page.room:current.room),key);
    assert.deepEqual(errors,[]);
    const file=await page.pdf({preferCSSPageSize:true});
    const pages=printedPages(file);
    assert.equal(pages.length,['composition','argument'].includes(course)?4:3,course+' / '+key+' overflow');
    const [front,back]=[pages[0],pages.at(-2)].map(p=>p.replace(/\s+/g,' '));
    assert(!front.includes('Audit the worksheet'));
    assert(back.includes('Audit the worksheet first'));
    assert(back.includes('UUUUUU defect'));
    if(embedded){
      assert(back.includes('room '+course+'/'+key),course+' / '+key);
      assert(back.includes('Source fallback'));
      if(key==='integer') assert(back.includes('C*') && back.includes('signs') && back.includes('reciprocal'));
    }else{
      assert(back.includes('room '+key),course+' / '+key);
    }
    if (key==='graph') {
      assert(back.includes('Constructing a coordinate grid from scratch is outside the target'));
      assert(!front.includes('coordinate grid'));
    }
  }
  assert.deepEqual(await page.evaluate(async()=>[(await indexedDB.databases()).length,Object.keys(localStorage).filter(k=>k!=='primrose.hints.v1').length]),[0,0]);
  await open('map.html#teacher/functions/quantities');
  await page.waitForSelector('#functions a[href$="21754949/download#page=33"]');
  await page.click('[href="#parent"]');
  await page.waitForSelector('#functions a[href$="21754913/download#page=25"]');
  assert.equal(await page.locator('#functions a[href*="21754949"]').count(),0);
  await open('equations.html');
  await page.waitForSelector('canvas');
  await page.locator('.answer-field').first().click();
  assert.equal(await page.evaluate(()=>current.strokes.length),1);
  const saved = await page.evaluate(()=>current);
  await page.click('.map-link');
  await page.waitForSelector('[data-course=equations] .current');
  await page.selectOption('#grade','Grade 8');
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
