const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const url=process.env.PRIMROSE_URL || 'http://127.0.0.1:8123';
(async()=>{
 const browser=await chromium.launch();
 try{
 const p=await browser.newPage(),grader=await browser.newPage();
 p.setDefaultTimeout(5000);
 const errors=[];
 p.on('pageerror',e=>errors.push(e));
 const open=async course=>{
   await p.goto(url+'/'+course+'.html');
   await p.waitForSelector('canvas,main .source-picker');
 };
 async function grade(exit){
   const id=await p.evaluate(()=>current.id);
   await grader.setContent('<pre>PRIMER1 '+id+' CCCCCC '+exit+'</pre>');
   await p.locator('input').setInputFiles({name:'grade.pdf',mimeType:'application/pdf',buffer:await grader.pdf()});
   await p.waitForFunction(id=>current.id!==id,id);
 }
 for(const archived of ['powers','congruence']){
   await open(archived);
   const previous=await p.evaluate(async()=>{
     const state={...current,seed:0,strokes:[{points:[{x:.1,y:.2},{x:.2,y:.3}]}]};
     delete state.native;
     await store(state);
     return state;
   });
   await open(archived);
   const restore=async selector=>{
     const picker=p.locator(selector+' .source-picker');
     await picker.waitFor();
     const url=await picker.locator('a').getAttribute('href');
     const file='.runtime/bluebonnet/math/'+url.split('/files/')[1].split('/')[0]+'.pdf';
     const pending=p.waitForEvent('filechooser');
     await picker.locator('button').click();
     await (await pending).setFiles(file);
     await p.waitForSelector(selector+' img.source',{timeout:20000});
     await p.waitForFunction(selector=>{
       const c=document.querySelector(selector+' section canvas');
       return c.getContext('2d').getImageData(0,0,c.width,c.height).data.some(v=>v);
     },selector);
   };
   await restore('main');
   assert.deepEqual(await p.evaluate(()=>current),previous);
   await grade('retry');
   await p.waitForSelector('section.generated');
   await p.goto(url+'/'+archived+'.html#teacher');
   await p.click('#report details summary');
   await restore('#report details');
 }
 if(process.env.LEGACY_ONLY){assert.deepEqual(errors,[]);console.log('Legacy ink and teacher replay passed');return}
 await p.goto(url+'/map.html');
 const courses=await p.evaluate(()=>Object.entries(practiceBooks).filter(([,b])=>['Calculus','Grammar','Geometry','Algebra 2','Algebra 1','Grade 8','Grade 7','Grade 6'].includes(b.level)).map(([id,b])=>[id,Object.keys(b.rooms),b.level]));
 let total=0;
 for(const [course,keys,level] of courses){
   await open(course);
   for(const [i,key] of keys.entries()){
     const seed=await p.evaluate(()=>current.seed);
     assert.equal(await p.evaluate(()=>current.room),key);
     if(level==='Geometry') await p.waitForSelector('section.generated');
     if(i===0){
       await grade('retry');
       const nextSeed=await p.evaluate(()=>current.seed);
       assert.notEqual(nextSeed,seed);
     }
     await grade(keys[i+1]||'finish');
     total++;
   }
   await p.reload();
   await p.waitForFunction(()=>current?.room==='done');
   assert.deepEqual(await p.evaluate(()=>current.passed),keys);
 }
 assert.equal(total,380);assert.deepEqual(errors,[]);
 console.log(total,'graded rooms, retries, completion and legacy replay passed');
 }finally{await browser.close()}
})();
