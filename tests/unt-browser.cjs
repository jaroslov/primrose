const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const print=require('./printed-pages.cjs');
const origin=process.env.PRIMROSE_URL||'http://ha-mbp.local/primrose';
(async()=>{
  const browser=await chromium.launch();
  try{
    const page=await browser.newPage({viewport:{width:840,height:1200},hasTouch:true});
    page.setDefaultTimeout(5000);
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.goto(origin+'/map.html#teacher/texasrevolution/flight');
    const room=page.locator('#social [data-key="flight"]');
    await room.locator('.info').waitFor();
    assert.equal(await room.locator('a[href*="/en/worksheet-grade-level.pdf"]').count(),2);
    await room.locator('a:text("Key p. 2")').waitFor();
    assert.equal(await room.locator('a[href*="web.archive.org"]').count(),3);
    assert.equal(await room.locator('select').count(),0);
    const keys=['beginnings','siege','flight','settlement'];
    for(const [i,key] of keys.entries()){
      await page.goto(origin+'/texasrevolution.html?preview='+key);
      await page.waitForSelector('section.reading-pair canvas');
      assert.equal(await page.evaluate(()=>current.room),key);
      const state=await page.evaluate(()=>JSON.stringify(current));
      for(const width of [390,820]){
        await page.setViewportSize({width,height:1200});
        assert(await page.evaluate(()=>document.querySelector('.direction').getBoundingClientRect().bottom<=
          document.querySelector('li.task').getBoundingClientRect().top),key+' reading overlaps answer');
      }
      if(process.env.SNAP) await page.locator('main section').screenshot({path:process.env.SNAP+'/'+key+'.png'});
      for(let q=1;q<=3;q++){
        await page.getByRole('button',{name:'Drill for question '+q}).tap();
        const dialog=page.locator('dialog[open]');
        assert.equal(await dialog.locator('.practice-choices button').count(),4);
        await dialog.getByText('Back to worksheet').tap();
      }
      assert.equal(await page.evaluate(()=>JSON.stringify(current)),state);
      const pages=print(await page.pdf({preferCSSPageSize:true})).filter(p=>p.trim());
      assert.equal(pages.length,2,pages.map(p=>p.slice(0,80)).join(' / '));
      assert(pages[0].includes('UNT Libraries') && !pages[0].includes('PRIMER1'));
      assert(pages[1].includes('PRIMER1') && pages[1].includes('paraphrases'));
      if(key==='flight') assert(pages[1].includes('January'));
    }
    await page.goto(origin+'/texasrevolution.html');
    await page.waitForSelector('section.reading-pair');
    const grader=await browser.newPage();
    for(const [i,key] of keys.entries()){
      await page.waitForFunction(k=>current?.room===k,key);
      const id=await page.evaluate(()=>current.id);
      await grader.setContent('<pre>PRIMER1 '+id+' CCCCCC '+(keys[i+1]||'finish')+'</pre>');
      await page.setInputFiles('input[type=file]',{name:'graded.pdf',mimeType:'application/pdf',buffer:await grader.pdf()});
    }
    await page.waitForFunction(()=>current.room==='done');
    assert.deepEqual(errors,[]);
    console.log('UNT map, citations, paper layout, 12 drills, PDF keys and four graded transitions passed.');
  }finally{await browser.close()}
})();
