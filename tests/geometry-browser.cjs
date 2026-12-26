const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const origin = process.env.PRIMROSE_URL || 'file://'+process.cwd()+'/web';

(async()=>{
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(8000);
    const errors = [];
    page.on('pageerror', e=>errors.push(e));
    await page.goto(origin+'/map.html');
    const rooms = await page.evaluate(()=>Object.values(practiceBooks)
      .filter(book=>book.level==='Geometry')
      .flatMap(book=>Object.keys(book.rooms).map(key=>[book.id,key])));
    assert.equal(rooms.length,58);
    for(const [course,key] of rooms){
      await page.goto(origin+'/'+course+'.html?preview='+key+'&seed=0&from=learner');
      await page.waitForSelector('section.generated canvas');
      assert.equal(await page.evaluate(()=>current.room),key);
      if(course==='congruence' && key==='theorems'){
        assert.equal(await page.locator('.planes > svg').count(),6);
        if(process.env.PRIMROSE_SCREENSHOT)
          await page.locator('main section').first().screenshot({path:process.env.PRIMROSE_SCREENSHOT});
      }
      const pdf = await page.pdf({preferCSSPageSize:true});
      assert.equal((pdf.toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length,2,course+'/'+key);
      assert.deepEqual(errors,[]);
    }
    console.log(rooms.length+' Geometry previews print on two pages each.');
  } finally {await browser.close()}
})();
