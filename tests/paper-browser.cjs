const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const origin=process.env.PRIMROSE_URL||'http://127.0.0.1:8123';
(async()=>{
  const browser=await chromium.launch();
  try {
    const page=await browser.newPage({hasTouch:true,isMobile:true,viewport:{width:768,height:1024}});
    page.setDefaultTimeout(6000);
    await page.goto(origin+'/equations.html');
    await page.click('button:text("Shared paper")');
    const canvas=page.locator('.paper canvas');
    const spot={position:{x:180,y:180}};
    await canvas.tap(spot);
    assert.equal(await page.evaluate(()=>current.paper[0].length),0);
    await page.tap('button:text("Finger ink")');
    await canvas.tap(spot);
    assert.equal(await page.evaluate(()=>current.paper[0].length),1);
    const before=await canvas.boundingBox();
    await page.tap('button:text("Zoom in")');
    assert((await canvas.boundingBox()).width>before.width);
    await page.tap('button:text("Fit page")');
    await page.tap('button:text("+ Page")');
    await canvas.tap(spot);
    await page.reload();
    await canvas.waitFor();
    assert.deepEqual(await page.evaluate(()=>current.paper.map(p=>p.length)),[1,1]);
    console.log('Touch scrolling mode, finger ink, zoom and two saved math pages passed.');
  } finally {await browser.close()}
})();
