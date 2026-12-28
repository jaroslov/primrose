const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const origin=process.env.PRIMROSE_URL || 'http://ha-mbp.local/primrose';
(async()=>{
  const browser=await chromium.launch();
  try{
    const page=await browser.newPage({hasTouch:true,isMobile:true,viewport:{width:390,height:820}});
    page.setDefaultTimeout(6000);
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    const cdp=await page.context().newCDPSession(page);
    const dialog=page.locator('dialog.drill');
    async function card(family) {
      await dialog.locator('iframe:not([hidden])').waitFor();
      const frame=page.frames().find(f=>f.url().includes('/autotutor/'));
      await frame.waitForSelector('button.choice');
      assert.equal(await frame.locator('.choice').count(),4);
      assert.equal(await frame.locator('body').evaluate(el=>getComputedStyle(el).backgroundColor),'rgb(255, 255, 255)');
      assert.equal(await frame.locator('.choice').first().evaluate(el=>getComputedStyle(el).color),
        await dialog.evaluate(el=>getComputedStyle(el).color));
      assert.equal(await frame.evaluate(()=>S.quiz[0].family),family);
      return frame;
    }
    async function choose(frame,correct){
      const i=await frame.evaluate(right=>{
        const c=S.quiz[0];
        return (S.phase==='firstmove'?c.firstMove:c).choices.findIndex((v,j)=>!S.eliminated.has(j)&&v.correct===right);
      },correct);
      assert(i>=0);
      await frame.locator('button.choice').nth(i).tap();
    }
    await page.goto(origin+'/equations.html?preview=twostep');
    const routes=await page.evaluate(()=>{
      const books=[equationBook,...Object.values(practiceBooks)];
      return [...new Set(books.flatMap(book=>Object.values(book.rooms)
        .flatMap(room=>[room.drill,room.drillSets].flat(3))).filter(Boolean))];
    });
    const row=page.locator('li.task').nth(1);
    await row.scrollIntoViewIfNeeded();
    const rect=await row.boundingBox();
    const x=rect.x+rect.width*.25,y=rect.y+rect.height*.65;
    await page.mouse.click(x,y);
    const rail=await row.locator('.drill-tab').boundingBox();
    const state=await page.evaluate(()=>JSON.stringify(current));
    for(let i=0;i<=6;i++)await cdp.send('Input.dispatchTouchEvent',{type:i?'touchMove':'touchStart',touchPoints:[{x:rail.x+rail.width/2+i*20,y:rail.y+rail.height/2}]});
    await cdp.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    let frame=await card('linear_solve');
    assert.equal(await dialog.locator('b').textContent(),'Question 2');
    const printed=require('./printed-pages.cjs')(await page.pdf({preferCSSPageSize:true})).join('');
    assert(printed.includes('PRIMER1')&&!/AutoTutor|Swipe left|Back to worksheet/.test(printed));
    if(process.env.SNAP) await page.screenshot({path:process.env.SNAP});
    const id=await frame.evaluate(()=>S.quiz[0].id);
    await choose(frame,false);
    assert.equal(await frame.locator('.choice.dead').count(),2);
    await choose(frame,false);
    assert.equal(await frame.locator('.choice.dead').count(),3);
    await choose(frame,true);
    await dialog.getByText('Another problem').tap();
    frame=await card('linear_solve');
    assert.notEqual(await frame.evaluate(()=>S.quiz[0].id),id);
    await page.touchscreen.tap(4,300);
    await dialog.waitFor({state:'detached'});
    assert.equal(await page.evaluate(()=>JSON.stringify(current)),state);
    for(const [path,family] of [['index.html?preview=small','add'],['planetrig.html?preview=identities','complete'],['equations.html?preview=classify','equation_strategy_numeric'],['setup.html?preview=parts','ibp'],['strategy.html?preview=mixed&seed=1','ibp_cycling']]){
      await page.goto(origin+'/'+path);
      await page.getByRole('button',{name:'Drill for question 1'}).tap();
      frame=await card(family);
      if(family==='add'){
        const [a,b]=await frame.evaluate(()=>Array.from(document.querySelectorAll('.prompt mn'),e=>Number(e.textContent)));
        assert(a+b<=5);
        assert(!await page.evaluate(([a,b])=>page.sums.some(([x,y])=>x===a&&y===b),[a,b]));
      }
      if(family==='equation_strategy_numeric'){
        await frame.locator('#more').tap();
        assert(await frame.locator('#reveal').innerText());
      }
      const follow=await frame.evaluate(()=>!!S.quiz[0].firstMove);
      await choose(frame,true);
      if(follow) await choose(frame,true);
      await dialog.getByText('Another problem').waitFor();
      await dialog.getByText('Back to worksheet').tap();
    }
    await page.goto(origin+'/argument.html');
    await page.waitForSelector('.paper-tab');
    assert.equal(await page.locator('.drill-tab:enabled').count(),0);
    for(const deck of new Set(routes.map(r=>r.split('/')[0]))){
      await page.goto(new URL('/autotutor/'+deck+'/',origin).href);
      const families=routes.filter(r=>r.startsWith(deck+'/')).map(r=>r.split('/')[1]);
      const missing=await page.evaluate(names=>names.filter(name=>
        !buildQuiz('audit',true,new Set([name])).some(card=>card.family===name &&
          card.choices.length===4 && card.choices.filter(c=>c.correct).length===1)),families);
      assert.deepEqual(missing,[],deck+' missing '+missing);
    }
    console.log(routes.length+' linked AutoTutor families checked');
    assert.deepEqual(errors,[]);
    console.log('AutoTutor swipe, retries, hints, follow-ups, return and four decks passed.');
  } finally {await browser.close()}
})();
