const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const origin=process.env.PRIMROSE_URL || 'file://'+process.cwd()+'/web';
(async()=>{
 const browser=await chromium.launch();
 try{
 const page=await browser.newPage();
 const errors=[];
 page.on('pageerror',err=>errors.push(err));
 await page.goto(origin+'/map.html');
 const courses=await page.evaluate(()=>Object.keys(practiceBooks).filter(id=>['Geometry','Algebra 2','Algebra 1','Grade 8','Grade 7','Grade 6'].includes(practiceBooks[id].level)));
 assert.equal(courses.length,76);
 let rooms=0,total=0;
 for(const course of courses){
   const key=await page.evaluate(id=>practiceBooks[id].entry,course);
   await page.goto(origin+'/'+course+'.html?preview='+key);
   await page.waitForSelector('canvas');
   for(const width of [390,1120]){
    await page.setViewportSize({width,height:960});
    const result=await page.evaluate(()=>{
     const section=document.querySelector('main section');
     const issues=[];
     let variants=0;
     for(const room of sequence){
      const node=rooms[room];
      if(node.image || node.sheets.length!==12) issues.push(room+' missing sets');
      node.sheets.forEach((tasks,seed)=>{
        variants++;
        fillSheet(section,{...previewPage(room),seed});
        const list=section.querySelector('ol');
        const taskEls=[...list.children];
        if((node.generated && !section.classList.contains("generated")) || taskEls.length!==3 || section.querySelector('.direction').getBoundingClientRect().bottom>list.getBoundingClientRect().top) issues.push(room+' header');
        for(const item of taskEls){
          const rect=item.getBoundingClientRect();
          if(item.scrollWidth>item.clientWidth+2 || item.scrollHeight>item.clientHeight+2) issues.push(room+' '+seed+' overflow');
          for(const svg of item.querySelectorAll('.planes > svg')){
            const box=svg.getBoundingClientRect();
            if(box.right>rect.right+2 || box.bottom>rect.bottom+2 || svg.innerHTML.includes('NaN')) issues.push(room+' graph');
          }
        }
      });
     }
     return {count:sequence.length,variants,issues:[...new Set(issues)]};
    });
    if(width===390){rooms+=result.count;total+=result.variants}
    if(result.issues.length) errors.push([course,width,result.issues]);
   }
 }
 console.log(rooms,total);
 assert.equal(rooms,310);assert.equal(total,3720);assert.deepEqual(errors,[]);
 }finally{await browser.close()}
})();
