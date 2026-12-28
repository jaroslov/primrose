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
    await page.goto(origin+'/map.html#teacher/motion/velocity');
    const room=page.locator('#motion [data-key="velocity"]');
    await room.locator('.info').waitFor();
    assert.equal(await room.locator('a:text("Example 2.4.1")').count(),1);
    await room.locator('a:text("Solution 2.4.1")').waitFor();
    assert.equal(await room.locator('select option').count(),12);
    await room.locator('select').selectOption('11');
    const preview=await room.locator('svg[role=img]').innerHTML();
    const keys=['displacement','rates','position','velocity'];
    for(const [i,key] of keys.entries()){
      await page.goto(origin+'/motion.html?preview='+key+'&seed=11');
      await page.waitForSelector('section.reading-pair canvas');
      assert.equal(await page.evaluate(()=>current.room),key);
      for(const width of [390,820]){
        await page.setViewportSize({width,height:1200});
        assert(await page.evaluate(()=>document.querySelector('.direction').getBoundingClientRect().bottom<=
          document.querySelector('li.task').getBoundingClientRect().top),key+' reading overlaps answer');
      }
      if(process.env.SNAP) await page.locator('main section').screenshot({path:process.env.SNAP+'/'+key+'.png'});
      if(i>=2){
        const graph=page.locator('main .example svg').first();
        await graph.waitFor();
        if(key==='velocity') assert.equal(await graph.innerHTML(),preview);
        assert.equal(await graph.locator('circle').count(),2);
        assert((await graph.boundingBox()).height>200);
      }
      await page.getByRole('button',{name:'Drill for question '+(i<2?1:3)}).tap();
      assert.equal(await page.locator('dialog[open] .practice-choices button').count(),4);
      await page.getByText('Back to worksheet').tap();
      const pages=print(await page.pdf({preferCSSPageSize:true})).filter(p=>p.trim());
      assert.equal(pages.length,2,pages.map(p=>p.slice(0,80)).join(' / '));
      assert(pages[0].includes('Access for free') && !pages[0].includes('PRIMER1'));
      assert(pages[1].includes('PRIMER1') && pages[1].includes('rounding'));
      assert(pages[1].includes('Access for free'));
      await page.locator('.paper-tab').last().tap();
      await page.locator('.current-paper .paper svg.ruled line[x1="16"][x2="16"]').waitFor({state:"attached"});
    }
    await page.goto(origin+'/motion.html');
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
    console.log('Motion map, citations, paper layout, PDF keys and four graded transitions passed.');
  }finally{await browser.close()}
})();
