const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const printedPages = require('./printed-pages.cjs');
const origin = process.env.PRIMROSE_URL || 'file://'+process.cwd()+'/web';

(async()=>{
  const browser=await chromium.launch();
  try {
    const page=await browser.newPage();
    page.setDefaultTimeout(5000);
    const errors=[];
    page.on('pageerror',e=>errors.push(e));
    await page.goto(origin+'/argument.html');
    const editor=page.locator('#writing textarea');
    await page.locator('#writing .editor summary').click();
    await editor.waitFor();
    await page.click('button:text("Shared paper")');
    const canvas=page.locator('.paper canvas');
    await canvas.click({position:{x:140,y:150}});
    await page.click('.paper button:text("+ Page")');
    await canvas.click({position:{x:160,y:180}});
    await page.click('.paper button:text("Eraser")');
    await canvas.click({position:{x:160,y:180}});
    assert.equal(await page.evaluate(()=>current.paper[1].length),0);
    await page.click('.paper button:text("Undo")');
    await page.click('.paper button:text("Eraser")');
    await page.click('.paper button:text("Previous")');
    assert.deepEqual(await page.evaluate(()=>current.paper.map(p=>p.length)),[1,1]);
    const seed=await page.evaluate(()=>current.seed);
    await page.selectOption('#writing-level select','Stretch');
    const text='My first paragraph.\n\n'+'The same rule can help one person and get in another person’s way. '.repeat(125)+'Final thought.';
    await editor.fill(text);
    await page.evaluate(()=>new Promise(resolve=>{
      const read=db.transaction('state').objectStore('state').get('active');
      read.onsuccess=()=>resolve(read.result);
    }));
    await page.reload();
    await editor.waitFor();
    assert.equal(await editor.inputValue(),text);
    assert.equal(await page.inputValue('#writing-level select'),'Stretch');
    const pages=printedPages(await page.pdf({preferCSSPageSize:true})).filter(p=>p.trim());
    assert(pages.length>=4);
    assert(pages[1].includes('Page 1 of 2') && pages[2].includes('Page 2 of 2'));
    assert(pages[3].includes('My first paragraph'));
    assert(pages.at(-2).includes('Final thought'));
    assert(pages.at(-1).includes('PRIMER1') && pages.at(-1).includes('Stretch'));
    assert(!pages.slice(0,-1).some(p=>p.includes('Grade this worksheet')));
    if(origin.startsWith('http')){
      const grader=await browser.newPage();
      const uploads=[];
      page.on('request',r=>{if(r.method()!=='GET') uploads.push(r.url())});
      async function submit(marks){
        const id=await page.evaluate(()=>current.id);
        await grader.setContent('<pre>PRIMER1 '+id+' '+marks+'</pre>');
        await page.setInputFiles('input[type=file]',{name:'graded.pdf',mimeType:'application/pdf',buffer:await grader.pdf()});
        await page.waitForFunction(id=>current.id!==id,id);
      }
      await submit('CCCCII retry');
      assert.equal(await editor.inputValue(),text);
      assert.equal(await page.evaluate(()=>current.seed),seed);
      assert.equal(await page.evaluate(()=>current.paper.length),2);
      await editor.fill('A revised pitch.');
      await submit('CCCCCC fairness C* splice');
      assert.equal(await page.evaluate(()=>current.room),'fairness');
      assert.equal(await editor.inputValue(),'');
      assert.equal(await page.evaluate(()=>current.seed),seed);
      assert.equal(await page.locator('#writing details .draft').textContent(),'A revised pitch.');
      assert.equal(await page.getAttribute('#assignments a','href'),'map.html#learner/punctuation/splice');
      await page.click('a[href="#teacher"]');
      await page.waitForSelector('#report .draft',{state:'attached'});
      assert.equal(await page.locator('#report .draft').count(),2);
      await page.locator('#report details summary').first().click();
      await page.waitForSelector('#report svg.ruled');
      assert.equal(await page.locator('#report svg.ruled').count(),2);
      assert.deepEqual(uploads,[]);
    }
    assert.deepEqual(errors,[]);
    console.log('Draft persistence, print pagination and writing checks passed at '+origin);
  } finally {await browser.close();}
})();
