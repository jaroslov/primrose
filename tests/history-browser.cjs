const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const printed=require('./printed-pages.cjs');
const origin=process.env.PRIMROSE_URL||'http://ha-mbp.local/primrose';
(async()=>{
 const browser=await chromium.launch();
 try {
  const page=await browser.newPage({viewport:{width:820,height:1150},hasTouch:true});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  page.setDefaultTimeout(7000);
  await page.goto(origin+'/map.html');
  const courses=['ushistoryprimary','ushistorycolonies','ushistoryrepublic','ushistorymodern','texaseras'];
  let total=0;
  for(const course of courses){
   const keys=await page.locator('#social #'+course+' .room').evaluateAll(nodes=>nodes.map(x=>x.dataset.key));
   assert(keys.length,course);
   for(const key of keys){
    await page.goto(origin+'/'+course+'.html?preview='+key);
    await page.waitForSelector('main .reading-pair .question-text');
    for(const width of [390,820]){
     await page.setViewportSize({width,height:1150});
     // Wait for the post-rotation layout and the ResizeObserver callback.
     await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
     const issues=await page.evaluate(()=>{
      const tasks=[...document.querySelectorAll('main li.task')];
      const issues=[];
      if(document.querySelector('.direction').getBoundingClientRect().bottom>tasks[0].getBoundingClientRect().top) issues.push('intro');
      tasks.forEach((t,i)=>{
       const q=t.querySelector('.question-text').getBoundingClientRect();
       const b=t.querySelector('.paper-tab').getBoundingClientRect();
       if(b.bottom>t.getBoundingClientRect().bottom+1) issues.push([i,'overflows']);
       if(q.bottom>b.top && q.right>b.left) issues.push([i,Math.round(q.bottom-b.top)]);
      });
      return issues;
     });
     if(issues.length) errors.push([course,key,width,issues]);
    }
    if(key===keys[0] || key===keys.at(-1) || process.env.ALL_PDFS){
     if(course!=='texaseras'){
      await page.getByRole('button',{name:'Drill for question 1'}).tap();
      assert.equal(await page.locator('.practice-choices button').count(),4);
      await page.getByText('Back to worksheet').tap();
     }
     await page.locator('.paper-tab').first().tap();
     assert.equal(await page.locator('.current-paper select').inputValue(),'ruled');
     await page.getByText('Close paper').tap();
     const sheets=printed(await page.pdf({preferCSSPageSize:true})).filter(s=>s.trim());
     if(sheets.length!==2 || !sheets[1]?.includes('PRIMER1'))errors.push([course,key,'pdf',sheets.length]);
    }
    total++;
   }
   await page.goto(origin+'/map.html');
  }
  console.log(total,'history rooms checked',JSON.stringify(errors));
  assert.equal(errors.length,0);
 }finally{await browser.close()}
})();
