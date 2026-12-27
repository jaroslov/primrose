// Run on a static HTTP origin. Exercise the same last-page contract as the former Python endpoint.
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const origin=process.env.PRIMROSE_URL||'http://127.0.0.1:8123';
(async()=>{
  const browser=await chromium.launch();
  try {
    const page=await browser.newPage(), grader=await browser.newPage();
    const uploads=[];
    page.on('request',r=>{if(r.method()!=='GET' || !r.url().startsWith(origin+'/')) uploads.push(r.url())});
    await page.goto(origin+'/index.html');
    const id=await page.evaluate(()=>page.id);
    const line='PRIMER1 '+id+' CCCCCC advance';
    async function test(html,valid){
      await grader.setContent('<pre style="break-after:page">'+line+'</pre><pre>'+html+'</pre>');
      const buffer=await grader.pdf();
      const result=await page.evaluate(async bytes=>{
        try{return await readGrade(new Blob([new Uint8Array(bytes)]))}
        catch{return null}
      },[...buffer]);
      assert.deepEqual(result,valid,html);
      return buffer;
    }
    await test('  '+line+' C* splice  ',[id,'CCCCCC','advance','C*','splice']);
    await test('PRIMER1 '+id+' <b>CCCCCC</b> advance',[id,'CCCCCC','advance']);
    for(const html of ['Missing',line+'\n'+line,'Feedback: '+line,line.replace('CCCCCC','XCCCCC'),line+' C* ../../signs']){
      await test(html,null);
    }
    const buffer=await test('Feedback\n  '+line,[id,'CCCCCC','advance']);
    await page.setInputFiles('input[type=file]',{name:'grade.pdf',mimeType:'application/pdf',buffer});
    await page.waitForFunction(id=>page.id!==id,id,{timeout:5000});
    assert.deepEqual(uploads,[]);
    console.log('Browser-only PDF import and addition passed.');
  } finally {await browser.close()}
})();
