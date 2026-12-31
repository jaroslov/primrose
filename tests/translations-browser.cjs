const assert = require('node:assert/strict');
const {chromium} = require('playwright');
const printedPages = require('./printed-pages.cjs');
const origin = process.env.PRIMROSE_URL || 'file://'+process.cwd()+'/web';
(async()=>{
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage();
    page.setDefaultTimeout(5000);
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.goto(origin+'/integers.html');
    await page.waitForSelector('.answer-field');
    const box=await page.locator('.answer-field').first().boundingBox();
    await page.mouse.move(box.x+20,box.y+20);
    await page.mouse.down();
    await page.mouse.move(box.x+60,box.y+30,{steps:5});
    await page.mouse.up();
    await page.waitForFunction(()=>current.strokes.length && !pendingEdits.size);
    const original=await page.evaluate(()=>current);
    for (const lang of ['es','vi']) {
      await page.goto(origin+'/map.html');
      await page.selectOption('#worksheet-language',lang);
      await page.waitForURL('**/map.html?lang='+lang);
      await page.goto(origin+'/integers.html');
      await page.waitForSelector('.answer-field');
      assert.deepEqual(await page.evaluate(()=>current),original);
      assert.equal(await page.locator('section').getAttribute('lang'),lang);
      await page.goto(origin+'/map.html?lang='+lang);
      const courses = await page.evaluate(()=>window.worksheetLocale.translations);
      assert.equal(await page.locator('#translated-courses a').count(),3);
      assert.equal(await page.locator('#language>summary').innerText(),'Language Arts');
      const branches=await page.locator('#math .branch,#science .branch,#social .branch')
        .evaluateAll(nodes=>nodes.map(n=>[n.dataset.course,n.querySelector('summary b').textContent]));
      for(const [id,title] of branches) assert.equal(title,courses[id].title,id);
      const subjectCourses=await page.locator('#social .branch,#science .branch')
        .evaluateAll(nodes=>nodes.map(n=>n.dataset.course));
      await page.locator('#translated-courses a[href*="/integers/"]').click();
      await page.locator('#integers .room[open] .cta').click();
      await page.waitForSelector('section.generated');
      assert.equal(await page.locator('section').getAttribute('lang'),lang);
      for (const [id,course] of Object.entries(courses)) {
        const special=['addition','ratios','equations'].includes(id);
        for (const [key,room] of Object.entries(course.rooms)) {
          if(!special && key!==course.entry && !subjectCourses.includes(id)) continue;
          const target=(id==='addition'?'index':id)+'.html?lang='+lang+'&preview='+key+'&seed=0';
          await page.goto(origin+'/'+target);
          await page.waitForSelector('section h1:not(:empty)');
          assert.equal(await page.locator('section h1').textContent(),room.title);
          assert.equal(await page.locator('section .example,section #example').evaluate(el=>el.firstChild.data),room.example);
          for (const width of [375,1100]) {
            await page.setViewportSize({width,height:950});
            // Answer pads are repositioned by ResizeObserver after the viewport changes.
            await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done()))));
            const issues=await page.evaluate(()=>{
              const s=document.querySelector('section'), list=s.querySelector('ol');
              const issues=[];
              if(s.querySelector('.direction')?.getBoundingClientRect().bottom>list.getBoundingClientRect().top) issues.push('header');
              for(const task of list.children){
                if(task.scrollHeight>task.clientHeight+2 || task.scrollWidth>task.clientWidth+2) issues.push('overflow');
                const pad=task.querySelector('.answer-pad');
                if(pad && pad.getBoundingClientRect().height < s.clientWidth*.035) issues.push('small pad');
              }
              return issues;
            });
            if(issues.length) errors.push([target,width,issues]);
          }
          if(room.practice?.some(Boolean)){
            const i=room.practice.findIndex(Boolean);
            const deck=room.practice[i];
            await page.locator('.drill-tab').nth(i).click();
            const dialog=page.locator('dialog[open]');
            const prompt=await dialog.locator('.practice-prompt').textContent();
            const shown=deck.find(card=>card.prompt===prompt);
            assert(shown,target+' untranslated drill');
            const answers=await dialog.locator('.practice-choices button').evaluateAll(els=>els.map(b=>b.lastChild.textContent));
            assert.deepEqual(answers.sort(),[...shown.answers].sort(),target);
            await dialog.locator('.practice-hints button').first().click();
            assert((await dialog.textContent()).includes(shown.hint),target);
            await dialog.locator('button').first().click();
          }
          if(!special && key===course.entry){
            for(const width of [375,1100]){
              await page.setViewportSize({width,height:950});
              const findings=await page.evaluate(()=>{
                const s=document.querySelector('section').cloneNode(true);
                document.body.append(s);
                const issues=new Set();
                for(const [room,spec] of Object.entries(worksheetRooms)){
                  for(let seed=0;seed<spec.sheets.length;seed++){
                    fillSheet(s,{room,seed,native:true});
                    const list=s.querySelector('ol');
                    if(s.querySelector('.direction').getBoundingClientRect().bottom>list.getBoundingClientRect().top)
                      issues.add(room+' header');
                    for(const task of list.children){
                      if(task.scrollHeight>task.clientHeight+2 || task.scrollWidth>task.clientWidth+2)
                        issues.add(room+' task');
                    }
                  }
                }
                s.remove();
                return [...issues];
              });
              if(findings.length) errors.push([target,width,findings]);
            }
          }
          const pages=printedPages(await page.pdf({preferCSSPageSize:true}));
          if(pages.length!==3 || !pages[1].includes('PRIMER1') || !pages[1].includes(lang==='es'?'Spanish':'Vietnamese')) errors.push([target,'print',pages.length]);
        }
      }
    }
    if(errors.length) console.error(JSON.stringify(errors.slice(0,80)));
    assert.deepEqual(errors,[]);
    console.log('Spanish and Vietnamese layouts and grading PDFs passed.');
  } finally {await browser.close()}
})();
