// Supplemental pages have independent ink, never a grade or course transition.
async function openAssignment(){
  const params=new URLSearchParams(location.search);
  const course=params.get('course'),key=params.get('room');
  const role=['teacher','parent'].includes(params.get('from'))?params.get('from'):'learner';
  const book=course==='equations'?equationBook:practiceBooks[course];
  const room=book?.rooms?.[key];
  if(!room?.assignment) throw Error('No assignment for this room.');
  document.querySelector('.map-link').href='map.html#'+role+'/'+course+'/'+key;
  document.querySelector('h1').textContent=room.title;
  document.title='Bluebonnet · '+room.title;
  document.querySelector('#credits').hidden=false;
  document.querySelector('#edition').href=room.assignment[0].url;
  const notice=document.querySelector('[role=status]');
  const eraser=document.querySelector('#eraser');
  eraser.onclick=()=>{
    eraserMode=!eraserMode;
    eraser.setAttribute('aria-pressed',String(eraserMode));
  };
  const links=document.querySelector('#pages');
  for(const {page,url} of room.assignment){
    const link=document.createElement('a');
    link.href=url;
    link.target='_blank';
    link.rel='noopener';
    link.textContent='PDF page '+page+' ↗';
    links.append(link);
  }
  notice.textContent='Open the original PDF below. If it downloads, use the listed page numbers. To write here or restore saved ink, choose that PDF from your device.';
  const picker=document.querySelector('#student');
  picker.onchange=async()=>{
    const file=picker.files[0];
    if(!file) return;
    picker.disabled=true;
    notice.textContent='Opening pages on this device…';
    try{
      const {renderPages}=await import('./source-pdf.js');
      const images=await renderPages(file,room,room.assignment.map(item=>item.page));
      await annotate(room,images,notice);
      eraser.disabled=false;
      picker.parentElement.hidden=true;
    }catch(error){
      notice.textContent='Could not open the student edition. '+error.message;
      picker.value='';
      picker.disabled=false;
    }
  };
}

async function annotate(room,images,notice){
  const db=await new Promise(resolve=>{
    const req=indexedDB.open('primrose.sourceInk',1);
    req.onupgradeneeded=()=>req.result.createObjectStore('pages');
    req.onsuccess=()=>resolve(req.result);
    req.onerror=()=>resolve(null);
  }).catch(()=>null);
  const unsaved=()=>{notice.textContent='Ink could not be saved here. Save a PDF before leaving.'};
  notice.textContent='Extra practice · '+room.assignment.length+' pages · Ink saved in this browser. No grade or progress change.';
  if(!db) unsaved();
  const events=new AbortController();
  await Promise.all(room.assignment.map(async({page},i)=>{
    // The old image path is an IndexedDB key only. Never request it.
    const inkKey='source-pages/'+room.sha256+'-'+page+'.png';
    const section=document.createElement('section');
    section.className='embedded';
    const canvas=document.createElement('canvas');
    section.append(images[i],canvas);
    document.querySelector('main').append(section);
    const strokes=await new Promise(resolve=>{
      if(!db) return resolve([]);
      const get=db.transaction('pages').objectStore('pages').get(inkKey);
      get.onsuccess=()=>resolve(get.result||[]);
      get.onerror=()=>{unsaved();resolve([])};
    });
    attachInkCanvas(canvas,strokes,()=>{
      if(!db) return;
      try{
        const tx=db.transaction('pages','readwrite');
        tx.onabort=unsaved;
        tx.objectStore('pages').put(strokes,inkKey);
      }catch{unsaved()}
    },events.signal);
  }));
  const print=document.querySelector('#print');
  print.onclick=()=>window.print();
  print.disabled=false;
}
openAssignment().catch(error=>{
  document.querySelector('[role=status]').textContent='Could not open assignment. '+error.message;
});
