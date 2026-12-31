const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const printed=require('./printed-pages.cjs');
const origin=process.env.PRIMROSE_URL||'http://ha-mbp.local/primrose';
(async()=>{
  const browser=await chromium.launch();
  try{
    const page=await browser.newPage({viewport:{width:820,height:1200},hasTouch:true});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.setDefaultTimeout(6000);
    await page.goto(origin+'/map.html#teacher/chemistry/powder');
    const room=page.locator('#chemistry [data-key="powder"]');
    await room.locator('.info').waitFor();
    for(const p of [345,349]) assert(await room.locator('a[href$="#page='+p+'"]').count());
    const keys=await page.locator('#chemistry .room').evaluateAll(nodes=>nodes.map(n=>n.dataset.key));
    assert.equal(keys.length,9);
    for(const lang of ['en','es','vi']) for(const key of keys){
      const id=lang+'/'+key;
      await page.goto(origin+'/chemistry.html?preview='+key+'&lang='+lang);
      await page.waitForSelector('main table.evidence');
      assert.equal(await page.evaluate(()=>current.room),key);
      if(key==='powder') assert.match(await page.locator('table.evidence').innerText(),/1\.70/);
      for(const width of [375,820]){
        await page.setViewportSize({width,height:1200});
        await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
        const issues=await page.evaluate(()=>{
          const s=document.querySelector('main section');
          return [s.scrollWidth>s.clientWidth+1,s.scrollHeight>s.clientHeight+1,
            ...[...s.querySelectorAll('li.task')].map(t=>{
              const pad=t.querySelector('.answer-pad').getBoundingClientRect();
              return pad.height<s.clientWidth*.035 || pad.bottom>t.getBoundingClientRect().bottom+1;
            })];
        });
        assert(!issues.some(Boolean),id+' '+width+' '+issues);
      }
      if(process.env.SNAP && key==='powder') await page.locator('main section').screenshot({path:process.env.SNAP+'/'+lang+'.png'});
      if(['water','products','rain'].includes(key)){
        await page.locator('main .drill-tab').first().tap();
        assert.equal(await page.locator('dialog[open] .practice-choices button').count(),4);
        await page.locator('dialog[open] button').first().tap();
      }
      const pages=printed(await page.pdf({preferCSSPageSize:true})).filter(p=>p.trim());
      assert.equal(pages.length,2,id);
      assert(!pages[0].includes('PRIMER1') && pages[1].includes('PRIMER1'),id);
      assert(pages[1].includes('OpenSciEd'),id);
    }
    await page.goto(origin+'/chemistry.html?lang=en');
    await page.waitForSelector('main table.evidence');
    const grader=await browser.newPage();
    for(const [i,key] of keys.entries()){
      await page.waitForFunction(k=>current?.room===k,key);
      assert.equal(await page.locator('main table.evidence').count(),1);
      const id=await page.evaluate(()=>current.id);
      await grader.setContent('<pre>PRIMER1 '+id+' CCCCCC '+(keys[i+1]||'finish')+'</pre>');
      await page.setInputFiles('input[type=file]',{name:'graded.pdf',mimeType:'application/pdf',buffer:await grader.pdf()});
    }
    await page.waitForFunction(()=>current.room==='done');
    assert.deepEqual(errors,[]);
    console.log('Nine rooms in three languages passed layout, practice and PDF checks.');
  }finally{await browser.close()}
})();
