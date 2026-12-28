const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const printedPages = require('./printed-pages.cjs');
const origin = process.env.PRIMROSE_URL || 'file://'+process.cwd()+'/web';

(async()=>{
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(8000);
    const errors = [];
    page.on('pageerror', e=>errors.push(e));
    await page.goto(origin+'/map.html');
    await page.selectOption('#grade','Precalculus');
    assert.equal(await page.locator('#math .room:visible').count(),24);
    await page.selectOption('#grade','Calculus');
    assert(await page.locator('#integration').isVisible());
    assert.equal(await page.locator('#math #grammar').count(),0);
    await page.locator('#language .level[data-level="Grammar"] > summary').click();
    assert(await page.locator('#grammar').isVisible());
    const rooms = await page.evaluate(()=>Object.values(practiceBooks)
      .filter(book=>book.textbook && !book.packet)
      .flatMap(book=>Object.keys(book.rooms).map(key=>[book.id,key])));
    assert.deepEqual([...new Set(rooms.map(r=>r[0]))].sort(),['algebratools','argument','calculus','composition','coordinates','diagrams','execute','grammar','integration','planetrig','punctuation','setup','strategy']);
    await page.goto(origin+'/readings.html');
    assert.equal(await page.locator('li').count(),320);
    assert.equal(await page.locator('.model svg').count(),6);
    assert.equal(await page.locator('.guide').count(),30);
    assert.equal(await page.locator('#planetrig-4 svg polyline').count(),1);
    assert.equal(await page.locator('#graded-20 svg g').count(),3);
    assert.equal(await page.locator('li span a').count(),rooms.length);
    await page.goto(origin+'/thompson.html#XIX-9');
    await page.locator('#XIX-9 a[href$="setup/fractions"]').click();
    await page.locator('#setup [data-key="fractions"] a[href="thompson.html#setup/fractions"]').click();
    assert(await page.locator('article[id="setup/fractions"] a[href="#linear"]').count());
    await page.goto(origin+'/map.html#learner/strategy/mixed/4');
    await page.locator('#strategy a[href^="execute.html?preview=mixed"]').click();
    await page.waitForSelector('section.generated canvas');
    assert.equal(await page.evaluate(()=>current.seed),4);
    for(const [course,key] of rooms){
      const target = course+'/'+key;
      await page.goto(origin+'/map.html#learner/'+target);
      const room = page.locator('#'+course+' [data-key="'+key+'"]');
      const reading = await room.locator('a.reading').getAttribute('href');
      if(course==='diagrams') assert.match(reading,/^readings\.html#graded-(20|24)$/);
      await room.locator('.cta').click();
      await page.waitForSelector('section.generated canvas');
      assert.equal(await page.locator('#extra-practice').getAttribute('href'),reading);
      assert.equal(await page.locator('#original').getAttribute('href'),reading);
      if(key==='diagram' || course==='diagrams'){
        const pictures = page.locator('main img.sentence');
        assert.equal(await pictures.count(),course==='diagrams'?2:1);
        await pictures.evaluateAll(images=>Promise.all(images.map(img=>img.decode())));
      }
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
      const pages=printedPages(pdf);
      const writing=['composition','argument'].includes(course);
      assert.equal(pages.length,writing?4:3,target+' overflow');
      assert(!pages[0].includes('PRIMER1'));
      assert(pages.at(-2).includes('PRIMER1') && !pages.at(-2).includes('undefined'),target);
      assert.deepEqual(errors,[]);
    }
    console.log(rooms.length+' rooms passed reading, screen layout and print checks.');
  } finally {await browser.close()}
})();
