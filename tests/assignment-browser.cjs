const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const url=process.env.PRIMROSE_URL||'http://127.0.0.1:8123';
(async()=>{
 const browser=await chromium.launch();
 try{
  const p=await browser.newPage({viewport:{width:800,height:1024}});
  const errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  p.on('response',r=>{if(!r.ok())errors.push(r.url())});
  p.setDefaultTimeout(5000);
  await p.goto(url+'/map.html#learner/functions/quantities');
  const targets=await p.evaluate(()=>Object.entries(books).flatMap(([course,book])=>
   Object.entries(book.rooms).filter(([,r])=>r.assignment).map(([room,r])=>[course,room,r.assignment.length])));
  assert.equal(targets.length,315);
  await p.click('#functions a:text("Bluebonnet assignment")');
  await p.waitForSelector('#print:enabled');
  assert.equal(await p.locator('canvas').count(),3);
  const canvas=p.locator('canvas').nth(1);
  await canvas.evaluate(c=>c.scrollIntoView({block:'center'}));
  const box=await canvas.boundingBox();
  await p.mouse.move(box.x+175,box.y+320);
  await p.mouse.down();
  await p.mouse.move(box.x+275,box.y+370,{steps:8});
  await p.mouse.up();
  await p.waitForFunction(async()=>{
    const db=await new Promise(r=>{let q=indexedDB.open('primrose.sourceInk');q.onsuccess=()=>r(q.result)});
    return new Promise(r=>{let q=db.transaction('pages').objectStore('pages').count();q.onsuccess=()=>{db.close();r(q.result===1)}});
  });
  await p.reload();
  await p.waitForSelector('#print:enabled');
  assert(await p.locator('canvas').nth(1).evaluate(c=>c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(v=>v)));
  const pdf=await p.pdf({preferCSSPageSize:true});
  assert.equal((pdf.toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length,3);
  let pages=0;
  for(const [course,room,count] of targets){
    await p.goto(url+'/assignment.html?course='+course+'&room='+room);
    await p.waitForSelector('#print:enabled');
    assert.equal(await p.locator('canvas').count(),count);
    assert(await p.evaluate(()=>[...document.images].every(i=>i.naturalWidth>0)));
    pages+=count;
  }
  assert.equal(pages,1162);
  assert.deepEqual(errors,[]);
  console.log(targets.length,'assignments',pages,'pages, ink persistence and printing passed');
 }finally{await browser.close()}
})();
