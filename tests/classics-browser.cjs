const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const {execFileSync} = require('node:child_process');
const origin = process.env.PRIMROSE_URL || 'file://'+process.cwd()+'/web';

(async()=>{
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(8000);
    const errors = [];
    page.on('pageerror', e=>errors.push(e));
    await page.goto(origin+'/map.html');
    await page.selectOption('#grade','Calculus');
    assert(await page.locator('#integration').isVisible());
    assert.equal(await page.locator('#math #grammar').count(),0);
    await page.locator('#language .level > summary').click();
    assert(await page.locator('#grammar').isVisible());
    const rooms = await page.evaluate(()=>Object.values(practiceBooks)
      .filter(book=>book.textbook)
      .flatMap(book=>Object.keys(book.rooms).map(key=>[book.id,key])));
    assert.deepEqual([...new Set(rooms.map(r=>r[0]))].sort(),['calculus','grammar','integration']);
    await page.goto(origin+'/readings.html');
    assert.equal(await page.locator('li').count(),289);
    assert.equal(await page.locator('li span a').count(),rooms.length);
    for(const [course,key] of rooms){
      const target = course+'/'+key;
      await page.goto(origin+'/map.html#learner/'+target);
      const room = page.locator('#'+course+' [data-key="'+key+'"]');
      const reading = await room.locator('a[href^="https://www.gutenberg"]').getAttribute('href');
      await room.locator('.cta').click();
      await page.waitForSelector('section.generated canvas');
      assert.equal(await page.locator('#extra-practice').getAttribute('href'),reading);
      assert.equal(await page.locator('#original').getAttribute('href'),reading);
      if(key==='diagram') assert.equal(await page.locator('.sentence span').count(),2);
      assert(!/Bluebonnet|undefined/.test(await page.locator('body').innerText()));
      for(const width of [390,1120]){
        await page.setViewportSize({width,height:960});
        const overflow = await page.evaluate(()=>{
          const section=document.querySelector('main section');
          const issues=[];
          for(let seed=0;seed<12;seed++){
            fillSheet(section,{...current,seed});
            const list=section.querySelector('ol');
            if(section.querySelector('.direction').getBoundingClientRect().bottom>list.getBoundingClientRect().top)
              issues.push('header '+seed);
            for(const task of list.children){
              if(task.scrollHeight>task.clientHeight+2 || task.scrollWidth>task.clientWidth+2) issues.push('task '+seed);
            }
          }
          fillSheet(section,current);
          return issues;
        });
        assert.deepEqual(overflow,[],target+' at '+width+'px '+overflow.join());
      }
      const pdf = await page.pdf({preferCSSPageSize:true});
      const pages=execFileSync('pdftotext',['-','-'],{input:pdf}).toString().split('\f');
      assert.equal(pages.length,3,target+' overflow');
      assert(!pages[0].includes('PRIMER1'));
      assert(pages[1].includes('PRIMER1') && !pages[1].includes('undefined'),target);
      assert.deepEqual(errors,[]);
    }
    console.log(rooms.length+' rooms passed reading, screen layout and print checks.');
  } finally {await browser.close()}
})();
