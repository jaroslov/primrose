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
  document.querySelector('#edition').href=room.url+'#page='+room.assignment[0].page;
  const notice=document.querySelector('[role=status]');
  const eraser=document.querySelector('#eraser');
  eraser.onclick=()=>{
    eraserMode=!eraserMode;
    eraser.setAttribute('aria-pressed',String(eraserMode));
  };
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
  await Promise.all(room.assignment.map(async({page,image})=>{
    const section=document.createElement('section');
    section.className='embedded';
    const img=new Image(), canvas=document.createElement('canvas');
    img.className='source';
    img.alt=room.title+' · PDF page '+page;
    img.src=image;
    section.append(img,canvas);
    document.querySelector('main').append(section);
    const strokes=await new Promise(resolve=>{
      if(!db) return resolve([]);
      const get=db.transaction('pages').objectStore('pages').get(image);
      get.onsuccess=()=>resolve(get.result||[]);
      get.onerror=()=>{unsaved();resolve([])};
    });
    await img.decode();
    attachInkCanvas(canvas,strokes,()=>{
      if(!db) return;
      try{
        const tx=db.transaction('pages','readwrite');
        tx.onabort=unsaved;
        tx.objectStore('pages').put(strokes,image);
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
