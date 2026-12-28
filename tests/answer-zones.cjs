const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const printed=require('./printed-pages.cjs');
const origin=process.env.PRIMROSE_URL||'http://ha-mbp.local/primrose';
(async()=>{
 const browser=await chromium.launch();
 try{
  const page=await browser.newPage({viewport:{width:390,height:800},isMobile:true,hasTouch:true});
  page.setDefaultTimeout(5000);
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const cdp=await page.context().newCDPSession(page);
  const row=page.locator('li.task').first();
  const dialog=page.locator('dialog[open]');
  const state=()=>page.evaluate(()=>JSON.stringify(current));
  const count=()=>page.evaluate(()=>current.strokes.length);
  async function drag(target,dx,dy=0){
   await target.scrollIntoViewIfNeeded();
   const box=await target.boundingBox();
   for(let i=0;i<=8;i++){
    const x=box.x+box.width/2+dx*i/8,y=box.y+box.height/2+dy*i/8;
    await cdp.send('Input.dispatchTouchEvent',{type:i?'touchMove':'touchStart',touchPoints:[{x,y}]});
   }
   await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
  }
  await page.goto(origin+'/changingnation.html');
  const field=row.locator('.answer-field'), left=row.locator('.drill-tab'), right=row.locator('.paper-tab');
  await field.waitFor();
  if(process.env.SNAP)await page.screenshot({path:process.env.SNAP+'/compact.png',fullPage:true});
  await drag(row.locator('.question-text'),0,-88);
  await page.waitForFunction(()=>window.scrollY>15);
  assert.equal(await count(),0);
  await page.evaluate(()=>window.scrollTo(0,0));
  await page.waitForTimeout(250);
  await drag(field,-158);
  await drag(field,158);
  await drag(field,0,50);
  assert.equal(await count(),3);
  const saved=await state();
  assert.equal(await dialog.count(),0);
  assert.equal(await page.locator('.current-paper').count(),0);
  await drag(left,-38);
  await drag(right,38);
  assert.equal(await state(),saved);
  assert.equal(await page.locator('.current-paper,dialog[open]').count(),0);
  await drag(left,110);
  await dialog.getByText('Back to worksheet').tap();
  assert.equal(await state(),saved);
  await drag(right,-110);
  await row.locator('.paper').waitFor();
  assert.equal(await state(),saved);
  await drag(field,42,13);
  await drag(page.locator('li.below-paper .answer-field').first(),60);
  assert.equal(await count(),5);
  await row.getByText('Close paper').tap();
  const stroke=await page.evaluate(()=>current.strokes.at(-1).points[0]);
  const rect=await page.locator('main section').boundingBox();
  const lower=await page.locator('li.task .answer-field').nth(1).boundingBox();
  assert(Math.abs(stroke.y*rect.height+rect.y-lower.y-lower.height/2)<3,'lower row ink displaced');
  await page.reload();
  await field.waitFor();
  assert.equal(await count(),5);
  await left.tap();
  await dialog.getByText('Back to worksheet').tap();
  await right.tap();
  await row.getByText('Close paper').tap();
  await page.emulateMedia({media:'print'});
  assert.equal(await page.locator('.answer-pad:visible,.answer-rail:visible').count(),0);
  const pages=printed(await page.pdf({preferCSSPageSize:true})).filter(p=>p.trim());
  assert.equal(pages.length,2);
  assert(pages[1].includes('PRIMER1'));
  await page.emulateMedia({media:'screen'});
  await page.goto(origin+'/functions.html?preview=sorting');
  await field.waitFor();
  if(process.env.SNAP) await page.screenshot({path:process.env.SNAP+'/graphs.png',fullPage:true});
  // Pen contacts starting directly over a control should never navigate.
  const b=await right.boundingBox();
  const x=b.x+b.width/2,y=b.y+b.height/2;
  for(const [type,dx] of [['mousePressed',0],['mouseMoved',-80],['mouseReleased',-80]]){
   await cdp.send('Input.dispatchMouseEvent',{type,pointerType:'pen',button:'left',
     buttons:type==='mouseReleased'?0:1,x:x+dx,y});
  }
  assert.equal(await count(),1);
  assert.equal(await page.locator('.current-paper').count(),0);
  await page.goto(origin+'/index.html?preview=small');
  await drag(page.locator('li.sum .answer-field').first(),40);
  assert.equal(await page.evaluate(()=>page.strokes.length),1);
  assert.deepEqual(errors,[]);
  console.log('Finger ink, boundary crossings, bars, open paper, reload, print and arithmetic passed.');
 }finally{await browser.close()}
})();
