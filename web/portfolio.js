// Private, user-initiated transfer between browser origins. Only the workbook
// stores named in this edition and the source-page ink store participate.
(()=>{
  const source='primrose.sourceInk';
  const names=new Set([source,...Object.values(courses).map(c=>c.db).filter(Boolean)]);
  const arithmetic=k=>/^primer\.(arithmetic\.v1|trace\.[a-f0-9]{16})$/.test(k);
  const panel=document.querySelector('#portfolio');
  const status=panel.querySelector('output');
  const picker=panel.querySelector('input');
  function open(name,create=false) {
    return new Promise((resolve,reject)=>{
      const request=indexedDB.open(name,1);
      request.onupgradeneeded=()=>{
        if(!create){request.transaction.abort();resolve(null);return}
        if(name===source) request.result.createObjectStore('pages');
        else {
          request.result.createObjectStore('state');
          request.result.createObjectStore('history',{autoIncrement:true});
        }
      };
      request.onsuccess=()=>resolve(request.result);
      request.onerror=()=>reject(request.error);
    });
  }
  function stores(name){return name===source?['pages']:['state','history']}
  function complete(tx){
    return new Promise((resolve,reject)=>{
      tx.oncomplete=()=>resolve();
      tx.onabort=()=>reject(tx.error || Error('Unable to save this course.'));
    });
  }
  async function read(name){
    const db=await open(name);
    if(!db) return;
    try{
      const tx=db.transaction(stores(name));
      const requests=stores(name).map(key=>{
        const s=tx.objectStore(key);
        return [s.getAllKeys(),s.getAll()];
      });
      await complete(tx);
      const rows=requests.map(([keys,values])=>keys.result.map((key,i)=>[key,values.result[i]]));
      if(!rows.some(r=>r.length)) return;
      for(const [,entry] of rows[1] || []){
        if(entry.file) entry.file=await new Promise((resolve,reject)=>{
          const reader=new FileReader();
          reader.onload=()=>resolve(reader.result.split(',')[1]);
          reader.onerror=()=>reject(reader.error);
          reader.readAsDataURL(entry.file);
        });
      }
      return rows;
    } finally {db.close()}
  }
  async function backup(){
    const local=Object.keys(localStorage).filter(arithmetic).map(k=>[k,localStorage[k]]);
    const databases=[];
    for(const name of names){
      const rows=await read(name);
      if(rows) databases.push([name,rows]);
    }
    const file=new Blob([JSON.stringify({format:'Primrose-1',local,databases})],{type:'application/json'});
    const link=document.createElement('a');
    link.download='primrose-'+new Date().toISOString().slice(0,10)+'.json';
    link.href=URL.createObjectURL(file);
    link.click();
    setTimeout(()=>URL.revokeObjectURL(link.href),60000);
    status.textContent='Backup prepared. Keep this private file safe.';
  }
  async function restore(file){
    const archive=JSON.parse(await file.text());
    const invalid=()=>{throw Error('Invalid or incompatible Primrose backup.')};
    if(archive?.format!=='Primrose-1'||!Array.isArray(archive.local)||!Array.isArray(archive.databases)) invalid();
    const seen=new Set();
    for(const [key,value] of archive.local){
      if(!arithmetic(key)||typeof value!=='string'||seen.has(key)) invalid();
      seen.add(key);
      const item=JSON.parse(value);
      if(!item.complete && (!Object.hasOwn(books.addition.rooms,item.room) ||
         item.sums?.length!==6 || !item.sums.every(row=>row.length===2 && row.every(Number.isInteger)))) invalid();
    }
    for(const [name,rows] of archive.databases){
      if(!names.has(name)||seen.has(name)||rows.length!==stores(name).length) invalid();
      seen.add(name);
      if(name===source) continue;
      const course=Object.values(courses).find(c=>c.db===name);
      if(rows[0].length!==1 || rows[0][0][0]!=='active') invalid();
      for(const [,entry] of [...rows[0],...rows[1]]){
        if(entry.room!=='done' && !Object.hasOwn(course.nodes,entry.room)) invalid();
        if(entry.file){
          const bytes=Uint8Array.from(atob(entry.file),c=>c.charCodeAt(0));
          entry.file=new File([bytes],'graded.pdf',{type:'application/pdf'});
        }
      }
    }
    let restored=0,skipped=0;
    if(archive.local.length){
      if(Object.keys(localStorage).some(arithmetic)) skipped++;
      else {
        try {
          for(const [key,value] of archive.local) localStorage.setItem(key,value);
          restored++;
        } catch(error){
          for(const [key] of archive.local) localStorage.removeItem(key);
          throw error;
        }
      }
    }
    for(const [name,rows] of archive.databases){
      const db=await open(name,true);
      try{
        const tx=db.transaction(stores(name),'readwrite');
        const done=complete(tx);
        const buckets=stores(name).map(key=>tx.objectStore(key));
        const counts=buckets.map(bucket=>bucket.count());
        counts.at(-1).onsuccess=()=>{
          if(counts.some(c=>c.result)){skipped++;return}
          try {
            rows.forEach((entries,i)=>{
              for(const [key,data] of entries) buckets[i].add(data,key);
            });
            restored++;
          } catch {tx.abort()}
        };
        await done;
      } finally {db.close()}
    }
    status.textContent='Restored '+restored+' stores. Skipped '+skipped+' with existing work. Reload before continuing.';
  }
  async function run(action){
    const button=panel.querySelector('button');
    button.disabled=picker.disabled=true;
    status.textContent='Working locally…';
    try {await action()}
    catch(error){status.textContent='Transfer stopped. '+error.message}
    finally {button.disabled=picker.disabled=false;picker.value=''}
  }
  panel.querySelector('button').onclick=()=>run(backup);
  picker.onchange=()=>{const file=picker.files[0];if(file) run(()=>restore(file))};
})();
