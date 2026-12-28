const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const printedPages=require('./printed-pages.cjs');
const origin=process.env.PRIMROSE_URL || 'file://'+process.cwd()+'/web';
(async()=>{
  const browser=await chromium.launch();
  try {
    const page=await browser.newPage({hasTouch:true,isMobile:true,viewport:{width:768,height:1024}});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.setDefaultTimeout(5000);
    const cdp=await page.context().newCDPSession(page);
    const rows=page.locator('main section li.task');
    const active=page.locator('li.current-paper');
    async function swipe(index,direction=-1,kind='touch',prompt=false) {
      await rows.nth(index).scrollIntoViewIfNeeded();
      const r=await (prompt?rows.nth(index):rows.nth(index).locator(direction>0?'.drill-tab':'.paper-tab')).boundingBox();
      const y=r.y+(prompt?13:r.height*0.58);
      const x=r.x+r.width*0.55;
      for(let i=0;i<=6;i++){
        const contact={x:x+direction*i*18,y};
        if(kind==='touch') await cdp.send('Input.dispatchTouchEvent',{type:i?'touchMove':'touchStart',touchPoints:[contact]});
        else await cdp.send('Input.dispatchMouseEvent',{type:i?'mouseMoved':'mousePressed',button:'left',buttons:1,pointerType:kind,...contact});
      }
      if(kind==='touch') await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
      else await cdp.send('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',pointerType:kind,x:x+direction*108,y});
    }
    await page.goto(origin+'/argument.html');
    await page.waitForSelector('.paper-tab');
    const id=await page.evaluate(()=>current.id);
    await swipe(0,1);
    await swipe(0,-1,'touch',true);
    assert.equal(await active.count(),0);
    await swipe(2,-1,'pen');
    assert.equal(await active.count(),0);
    assert.equal(await page.evaluate(()=>current.strokes.length),1);
    const before=await page.evaluate(()=>current.id);
    assert.notEqual(before,id);
    await swipe(1);
    await active.waitFor();
    assert.equal(await page.evaluate(()=>current.id),before);
    assert.equal(await rows.nth(1).locator('.paper').count(),1);
    const box=await active.locator('.paper').boundingBox();
    assert((await rows.nth(2).boundingBox()).y>=box.y+box.height);
    assert((await rows.nth(1).boundingBox()).y>=-1);
    if(process.env.SNAP) await page.screenshot({path:process.env.SNAP});
    await active.getByText('Finger ink').tap();
    await active.locator('canvas').tap({position:{x:210,y:120}});
    await active.getByText('+ Page').tap();
    await active.locator('canvas').tap({position:{x:190,y:120}});
    await active.getByText('Close paper').tap();
    await rows.first().locator('.paper-tab').tap();
    await active.locator('canvas').click({position:{x:95,y:118}});
    await active.getByText('Close paper').tap();
    await page.reload();
    await page.waitForSelector('.paper-tab');
    assert.deepEqual(await page.evaluate(()=>Object.values(current.questionPages).map(a=>a.map(p=>p.length))),[[1],[1,1]]);
    await swipe(1);
    await active.waitFor();
    assert.equal(await active.locator('output').textContent(),'2 / 2');
    const pages=printedPages(await page.pdf({preferCSSPageSize:true})).filter(p=>p.trim());
    assert.equal(pages.length,5,pages.map(p=>p.slice(0,50)).join(' | '));
    for(const [i,label] of ['Question 1 · Page 1 of 1','Question 2 · Page 1 of 2','Question 2 · Page 2 of 2'].entries()){
      assert(pages[i+1].includes(label),pages[i+1]);
    }
    assert(pages[4].includes('PRIMER1'));
    assert(!pages[0].includes('Swipe'));
    await page.setViewportSize({width:390,height:820});
    await page.waitForFunction(()=>document.querySelector('.below-paper').getBoundingClientRect().top>=document.querySelector('.current-paper .paper').getBoundingClientRect().bottom);
    await active.getByText('Close paper').tap();
    await swipe(2);
    await active.waitFor();
    assert.equal(await rows.last().locator('.paper').count(),1);
    await page.goto(origin+'/equations.html');
    await swipe(0);
    await active.waitFor();
    const style=active.getByLabel('Paper style');
    assert.equal(await style.inputValue(),'dotted');
    await active.locator('canvas').click({position:{x:92,y:108}});
    const ink=await page.evaluate(()=>JSON.stringify(current.questionPages));
    await style.selectOption('graph');
    assert.equal(await page.evaluate(()=>JSON.stringify(current.questionPages)),ink);
    await active.getByText('Close paper').tap();
    await page.reload();
    await rows.first().locator('.paper-tab').tap();
    assert.equal(await style.inputValue(),'graph');
    assert.equal(await page.evaluate(()=>JSON.stringify(current.questionPages)),ink);
    await active.getByText('Close paper').tap();
    const math=printedPages(await page.pdf({preferCSSPageSize:true})).filter(p=>p.trim());
    assert.equal(math.length,3,math.map(p=>p.slice(0,50)).join(' | '));
    assert(math[1].includes('Question 1 · Page 1 of 1'));
    assert(math[2].includes('PRIMER1'));
    assert.equal(await page.locator('.paper-print svg[data-style=graph]').count(),1);
    assert.equal(await page.evaluate(()=>questionSheets({questionPages:current.questionPages})[0].dataset.style),'ruled');
    await page.goto(origin+'/changingnation.html');
    await swipe(2,1);
    assert.equal(await page.locator('dialog[open],.current-paper').count(),0);
    await swipe(0,1);
    await page.locator('dialog[open]').getByText('Back to worksheet').tap();
    await swipe(0);
    await active.waitFor();
    assert.equal(await style.inputValue(),'ruled');
    for(const [course,defaultStyle] of [['changingnation','ruled'],['euclidean','graph'],['index','dotted']]){
      await page.goto(origin+'/'+course+'.html');
      await page.locator('.paper-tab').nth(1).tap();
      assert.equal(await style.inputValue(),defaultStyle,course);
      const bounds=await active.locator('.paper').boundingBox();
      assert(bounds.x>=0 && bounds.x+bounds.width<=390,course);
      await active.getByText('Close paper').tap();
    }
    assert.deepEqual(errors,[]);
    console.log('Question swipes, pen isolation, layout, saved pages, PDF order and subject defaults and style persistence passed.');
  }finally{await browser.close()}
})();
