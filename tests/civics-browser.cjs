const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const printed=require('./printed-pages.cjs');
const origin=process.env.PRIMROSE_URL||'http://ha-mbp.local/primrose';
const world=process.argv.includes('--world-history');
const earth=process.argv.includes('--earth');
const course=earth?'earth':world?'worldhistory':'civics';
const sample=earth?'risk':world?'sumer':'articles';
(async()=>{
  const browser=await chromium.launch();
  try{
    const page=await browser.newPage({viewport:{width:820,height:1200},hasTouch:true});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.setDefaultTimeout(15000);
    await page.goto(origin+'/map.html#teacher/'+course+'/'+sample);
    const room=page.locator(`#${earth?'science':'social'} #${course} [data-key="${sample}"]`);
    await room.locator('.info').waitFor();
    for(const p of earth?[14,15,90]:world?[15,16,17,18,35]:[26,27,28,29,32,33]) assert(await room.locator('a[href$="#page='+p+'"]').count());
    const keys=await page.locator('#'+course+' .room').evaluateAll(nodes=>nodes.map(n=>n.dataset.key));
    assert.equal(keys.length,earth?14:world?24:49);
    for(const lang of ['en','es','vi']) for(const key of keys){
      const id=lang+'/'+key;
      await page.goto(origin+'/'+course+'.html?preview='+key+'&lang='+lang);
      await page.waitForSelector('main .reading-pair .question-text');
      assert.equal(await page.evaluate(()=>current.room),key);
      assert.equal(await page.locator('main .question-text').count(),3);
      assert.match(await page.locator('main .direction').textContent(),(earth?{en:/evidence/,es:/datos/,vi:/dữ kiện/}:{en:/adapted/,es:/adaptado/,vi:/biên soạn/})[lang]);
      if(earth) assert.equal(await page.locator('main table.evidence tr').count(),
        ['risk','everest','mitchell'].includes(key)?3:0,id);
      for(const width of [375,820]){
        await page.setViewportSize({width,height:1200});
        await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
        const issues=await page.evaluate(()=>{
          const s=document.querySelector('main section');
          return [s.querySelector('.direction').getBoundingClientRect().bottom>s.querySelector('ol').getBoundingClientRect().top,
            ...[...s.querySelectorAll('li.task')].map(t=>{
              const pad=t.querySelector('.answer-pad').getBoundingClientRect();
              return pad.height<s.clientWidth*.035 || pad.bottom>t.getBoundingClientRect().bottom+1;
            })];
        });
        if(issues.some(Boolean)) errors.push([id,width,issues]);
      }
      if(process.env.SNAP && key==='metals') await page.locator('main section').screenshot({path:process.env.SNAP+'/'+lang+'.png'});
      if(keys.indexOf(key)>=4){
        await page.locator('main .drill-tab').first().tap();
        assert.equal(await page.locator('dialog[open] .practice-choices button').count(),4);
        await page.locator('dialog[open] button').first().tap();
      }
      const pages=printed(await page.pdf({preferCSSPageSize:true})).filter(p=>p.trim());
      assert.equal(pages.length,2,id);
      assert(!pages[0].includes('PRIMER1') && pages[1].includes('PRIMER1'),id);
      await page.locator('.paper-tab').first().tap();
      assert.equal(await page.locator('.current-paper select').inputValue(),earth?'graph':'ruled');
    }
    await page.goto(origin+'/'+course+'.html?lang=en');
    const grader=await browser.newPage();
    for(const [i,key] of keys.entries()){
      await page.waitForFunction(k=>current?.room===k,key);
      const id=await page.evaluate(()=>current.id);
      await grader.setContent('<pre>PRIMER1 '+id+' CCCCCC '+(keys[i+1]||'finish')+'</pre>');
      await page.setInputFiles('input[type=file]',{name:'graded.pdf',mimeType:'application/pdf',buffer:await grader.pdf()});
    }
    await page.waitForFunction(()=>current.room==='done');
    assert.deepEqual(errors,[]);
    console.log(course,'citations, layouts, answer paper, PDF keys and transitions passed.');
  }finally{await browser.close()}
})();
