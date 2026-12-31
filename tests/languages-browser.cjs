const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const origin=process.env.PRIMROSE_URL || 'http://ha-mbp.local/primrose';
(async()=>{
  const browser=await chromium.launch();
  try{
    const page=await browser.newPage({viewport:{width:1100,height:940}});
    page.setDefaultTimeout(6000);
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.goto(origin+'/map.html');
    const english=page.locator('#language [data-target=en]');
    assert.equal(await page.locator('#language [data-target]').count(),1);
    assert.equal(await english.locator('[data-pathway]').count(),1);
    assert.equal(await english.locator('[data-pathway=native] .room').count(),15);
    assert.equal(await english.locator('[data-stage=advanced] .room').count(),10);
    assert.equal(await page.locator('#language .room').count(),25);
    await page.selectOption('#grade','Grade 7');
    await english.locator('[data-stage=advanced]>summary').click();
    await english.locator('#earnest [data-key=tea]>summary').click();
    await english.locator('#earnest .cta').click();
    await page.waitForSelector('section.generated');
    assert.equal(await page.evaluate(()=>current.room),'tea');
    await page.setViewportSize({width:375,height:800});
    await page.goto(origin+'/map.html#teacher/punctuation/splice');
    await english.locator('#punctuation .info').waitFor();
    assert.equal(await page.locator('#punctuation').getAttribute('data-db'),'primer.punctuation.v1');
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.click('#overview');
    await page.goto(origin+'/map.html#parent/earnest/tea');
    await english.getByText('Try together',{exact:true}).waitFor();
    assert.deepEqual(errors,[]);
    console.log('Language paths, worksheet preview, database identity and mobile deep links passed');
  }finally{await browser.close()}
})();
