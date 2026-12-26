const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const origin=process.env.PRIMROSE_URL || 'file://'+process.cwd()+'/web';
(async()=>{
  const browser=await chromium.launch();
  try{
    const p=await browser.newPage({viewport:{width:390,height:844}});
    const errors=[];
    p.on('pageerror', e=>errors.push(e.message));
    p.on('requestfailed',req=>errors.push(req.url()));
    p.on('request',req=>{if(!req.url().startsWith(origin+'/')) errors.push(req.url())});
    await p.goto(origin+'/thompson.html');
    const pages=await p.locator('a[href^="thompson/"]').evaluateAll(links=>[...new Set(links.map(a=>a.href))]);
    assert.equal(pages.length,311);
    let images=0;
    for(const url of pages){
      await p.goto(url);
      const result=await p.evaluate(()=>({
        missing:[...document.images].filter(i=>!i.naturalWidth).map(i=>i.src),
        width:document.documentElement.scrollWidth,
        count:document.images.length,
        size:document.querySelector('article').innerHTML.trim().length
      }));
      images+=result.count;
      if(result.width>390 || !result.size || result.missing.length) errors.push([url,result]);
      if(process.env.PASSAGE_SCREEN && /\/(substitute|volume|XIX-9)\.html$/.test(url)){
        await p.screenshot({path:'.runtime/reader-'+url.split('/').pop()+'.png'});
      }
    }
    assert.deepEqual(errors,[]);
    console.log(pages.length,'reading pages and',images,'rendered images loaded locally.');
    await p.goto(origin+'/setup.html?preview=substitute');
    const opened=p.waitForEvent('popup');
    await p.click('#extra-practice');
    const reader=await opened;
    await reader.waitForSelector('article');
    assert.equal(reader.url(),origin+'/thompson/substitute.html');
    await reader.locator('#p2').click();
    assert(reader.url().endsWith('#p2'));
    await reader.locator('a[href="../map.html#learner/setup/substitute"]').click();
    await reader.waitForSelector('#setup [data-key="substitute"] .reading');
    assert.deepEqual(errors,[]);
  } finally {await browser.close()}
})();
