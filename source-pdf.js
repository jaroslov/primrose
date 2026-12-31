// Render only the requested pages of a student edition selected on this device.
export async function renderPages(file,room,numbers){
  const bytes=await file.arrayBuffer();
  if(globalThis.crypto?.subtle){
    const digest=await crypto.subtle.digest('SHA-256',bytes);
    const hex=Array.from(new Uint8Array(digest),v=>v.toString(16).padStart(2,'0')).join('');
    if(hex!==room.sha256) throw Error('Choose the original student edition linked above.');
  }
  const pdfjs=await import('./vendor/pdfjs/pdf.min.js');
  pdfjs.GlobalWorkerOptions.workerSrc=new URL('./vendor/pdfjs/pdf.worker.min.js',import.meta.url).href;
  const task=pdfjs.getDocument({data:new Uint8Array(bytes),isEvalSupported:false,useWorkerFetch:false,useWasm:false});
  try{
    const pdf=await task.promise;
    if(pdf.numPages!==room.pageCount) throw Error('This PDF has the wrong page count.');
    const pages=[];
    const canvas=document.createElement('canvas');
    for(const number of numbers){
      const page=await pdf.getPage(number);
      const viewport=page.getViewport({scale:3});
      if(viewport.width*viewport.height>16000000) throw Error('Unexpected page size.');
      canvas.width=Math.ceil(viewport.width);
      canvas.height=Math.ceil(viewport.height);
      await page.render({canvasContext:canvas.getContext('2d'),viewport}).promise;
      const image=new Image();
      image.className='source';
      image.alt=room.title+' · PDF page '+number;
      image.src=canvas.toDataURL('image/jpeg',0.95);
      await image.decode();
      pages.push(image);
      page.cleanup();
    }
    return pages;
  }finally{await task.destroy()}
}
