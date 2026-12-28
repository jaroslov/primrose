const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const origin=process.env.PRIMROSE_URL || 'http://ha-mbp.local/primrose';
(async()=>{
  const browser=await chromium.launch();
  try {
    const page=await browser.newPage({hasTouch:true,isMobile:true,viewport:{width:390,height:820}});
    page.setDefaultTimeout(5000);
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    const cdp=await page.context().newCDPSession(page);
    const dialog=page.locator('dialog[open]');
    const buttons=dialog.locator('.practice-choices button');
    const prompt=dialog.locator('.practice-prompt');
    // Simulate an independent Pages project without a sibling deck.
    await page.route('**/autotutor/**',r=>r.fulfill({status:404,body:''}));
    async function serveBuild(tab){
      if(!process.env.STATIC_BUILD) return;
      await tab.route(origin+'/**',r=>{
        const file=new URL(r.request().url()).pathname.slice(new URL(origin).pathname.length+1);
        return r.fulfill({path:require('node:path').join(process.env.STATIC_BUILD,file)});
      });
    }
    await serveBuild(page);
    await page.goto(origin+'/functions.html?preview=sorting');
    const row=page.locator('li.task').first();
    await row.scrollIntoViewIfNeeded();
    const rect=await row.boundingBox();
    await page.mouse.click(rect.x+80,rect.y+rect.height*.65);
    const rail=await row.locator('.drill-tab').boundingBox();
    const state=await page.evaluate(()=>JSON.stringify(current));
    for(let i=0;i<=6;i++) await cdp.send('Input.dispatchTouchEvent',{type:i?'touchMove':'touchStart',
      touchPoints:[{x:rail.x+rail.width/2+i*18,y:rail.y+rail.height/2}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    await prompt.locator('svg[role=img]').waitFor();
    if(process.env.SNAP) await page.screenshot({path:process.env.SNAP});
    assert.equal(await buttons.count(),4);
    const key=await page.evaluate(async()=>{
      const cards=(await import('./algebra-drills.js')).default.symmetry;
      const svg=document.querySelector('.practice-prompt svg');
      // Compare the rendered curve with the parameters of each available variant.
      const match=cards.find(c=>{
        const div=document.createElement('div');
        cartesian(div,c.graph);
        return div.innerHTML===svg.outerHTML;
      });
      return match.answers[0];
    });
    for(const n of [2,1]){
      const wrong=await buttons.evaluateAll((list,key)=>list.findIndex(b=>!b.disabled&&b.lastChild.textContent!==key),key);
      await buttons.nth(wrong).tap();
      assert.equal(await dialog.locator('.practice-choices button:enabled').count(),n);
    }
    await dialog.getByText('Show a hint').tap();
    await dialog.getByText('Show worked answer').tap();
    assert((await dialog.locator('.practice-hints').innerText()).includes(key));
    await dialog.locator('.practice-choices button:enabled').tap();
    await dialog.getByText('Another problem').tap();
    await page.mouse.click(4,300);
    await dialog.waitFor({state:'detached'});
    assert.equal(await page.evaluate(()=>JSON.stringify(current)),state);
    for(const [course,key] of [['functions','quantities'],['linear','regression'],['linear','correlation'],
        ['linechanges','transform'],['linechanges','translations'],['systems','decisions'],['systems','halfplanes'],
        ['polynomials','divide'],['sequences','rules'],['powers','integer'],['quadratics','model']]){
      await page.goto(origin+'/'+course+'.html?preview='+key+'&seed=0');
      for(let i=1;i<=3;i++){
        await page.getByRole('button',{name:'Drill for question '+i}).tap();
        await prompt.waitFor();
        assert.equal(await buttons.count(),4);
        assert(await dialog.evaluate(d=>d.scrollWidth===d.clientWidth));
        if(key==='rules')assert.match(await prompt.textContent(),i===2?/geometric/:/arithmetic/);
        await dialog.getByText('Back to worksheet').tap();
      }
    }
    const desktop=await browser.newPage({viewport:{width:1200,height:900}});
    desktop.setDefaultTimeout(5000);
    desktop.on('pageerror',e=>errors.push(e.message));
    await serveBuild(desktop);
    await desktop.goto(origin+'/sequences.html?preview=rules&seed=0');
    const second=desktop.locator('li.task').nth(1);
    await second.scrollIntoViewIfNeeded();
    const box=await second.boundingBox();
    const modal=desktop.locator('dialog[open]');
    await desktop.mouse.move(box.x+100,box.y+box.height*.6);
    await desktop.mouse.wheel(2,40);
    await desktop.waitForFunction(()=>scrollY>0);
    await desktop.waitForTimeout(220);
    await desktop.mouse.wheel(95,0);
    await second.locator('.paper-sheet').waitFor();
    assert.equal(await modal.count(),0);
    await second.getByText('Close paper').click();
    await desktop.waitForTimeout(220);
    const restored=await second.boundingBox();
    await desktop.mouse.move(restored.x+100,restored.y+restored.height*.6);
    await desktop.mouse.wheel(-20,1);
    await desktop.mouse.wheel(-20,1);
    assert.equal(await modal.count(),0);
    await desktop.mouse.wheel(-20,1);
    await modal.locator('.practice-prompt').waitFor();
    assert.equal(await modal.locator('b').first().textContent(),'Question 2');
    await modal.locator('.practice-prompt').click();
    assert.equal(await modal.count(),1);
    await desktop.mouse.click(10,400);
    await modal.waitFor({state:'detached'});
    assert.deepEqual(errors,[]);
    console.log('Algebra I practice, charts, four choices, hints, retries, standalone and ink preservation passed.');
  } finally {await browser.close()}
})();
