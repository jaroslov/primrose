let eraserMode = false;

function attachInkCanvas(canvas, strokes, save, signal, surface=canvas) {
  const context = canvas.getContext("2d");
  let activeStroke = null;
  let erasingPointerId = null;
  let sized = false;
  const touchInk = () => canvas.classList.contains('finger-ink');
  // The lower rows move as a group when a notebook opens. Ink always
  // belongs to the original page, regardless of which half received it.
  let origin=canvas;
  function bounds(){
    return origin.isConnected ? origin.getBoundingClientRect() : canvas.getBoundingClientRect();
  }
  function mirror(){
    if(surface===canvas) return;
    const copy=surface.querySelector(':scope > .lower-ink');
    if(!copy) return;
    const ctx=copy.getContext('2d');
    ctx.clearRect(0,0,copy.width,copy.height);
    ctx.drawImage(canvas,0,0);
  }

  function draw() {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    context.clearRect(0, 0, rect.width, rect.height);
    context.lineCap = 'round';
    context.lineJoin = 'round';
    context.lineWidth = 2.4;
    context.strokeStyle = '#27372c';
    context.fillStyle = '#27372c';
    for (const stroke of strokes) drawPoints(stroke.points, rect);
  }

  function drawPoints(points, rect = canvas.getBoundingClientRect()) {
    context.lineCap = 'round';
    context.lineJoin = 'round';
    context.lineWidth = 2.4;
    context.strokeStyle = '#27372c';
    context.fillStyle = '#27372c';
    if (points.length && points.every(p => p.x === points[0].x && p.y === points[0].y)) {
      context.beginPath();
      context.arc(points[0].x * rect.width, points[0].y * rect.height, 1.2, 0, Math.PI * 2);
      context.fill();
      return;
    }
    context.beginPath();
    context.moveTo(points[0].x * rect.width, points[0].y * rect.height);
    for (let i = 1; i < points.length; i++) context.lineTo(points[i].x * rect.width, points[i].y * rect.height);
    context.stroke();
  }

  function distanceToSegment(px, py, ax, ay, bx, by) {
    const dx = bx - ax;
    const dy = by - ay;
    const lengthSquared = dx * dx + dy * dy;
    const t = lengthSquared ? Math.max(0, Math.min(1, ((px - ax) * dx + (py - ay) * dy) / lengthSquared)) : 0;
    return Math.hypot(px - (ax + t * dx), py - (ay + t * dy));
  }

  function eraseAt(event) {
    const rect = bounds();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;
    const radius = 13;
    const removed = strokes.filter(stroke => stroke.points.some((point, index, points) => {
      const px = point.x * rect.width;
      const py = point.y * rect.height;
      return index === 0
        ? Math.hypot(x - px, y - py) <= radius
        : distanceToSegment(x, y, points[index - 1].x * rect.width, points[index - 1].y * rect.height, px, py) <= radius;
    }));
    if (!removed.length) return;
    for (const stroke of removed) strokes.splice(strokes.indexOf(stroke), 1);
    draw();
    mirror();
    save();
  }

  function resizeCanvas() {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const pixelRatio = Math.min(window.devicePixelRatio || 1, 3);
    const width = Math.round(rect.width * pixelRatio);
    const height = Math.round(rect.height * pixelRatio);
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
    } else if (sized) {
      return;
    }
    sized = true;
    context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
    draw();
  }

  function toPoint(event, rect) {
    const point = {
      x: Math.max(0, Math.min(1, (event.clientX - rect.left) / rect.width)),
      y: Math.max(0, Math.min(1, (event.clientY - rect.top) / rect.height)),
      time: Math.max(0, event.timeStamp),
      pressure: Number.isFinite(event.pressure) ? event.pressure : 0.5,
      tiltX: Number.isFinite(event.tiltX) ? event.tiltX : 0,
      tiltY: Number.isFinite(event.tiltY) ? event.tiltY : 0,
    };
    return point;
  }

  function finishStroke() {
    if (!activeStroke) return;
    activeStroke = null;
    save();
    window.dispatchEvent(new CustomEvent('primrose-use',{detail:'write'}));
  }

  // Leave the prompt and outer margins available for vertical scrolling.
  function suppressDrawingGesture(event) {
    if(surface!==canvas && event.target.closest('.paper')) return;
    if (event.target.closest('.answer-field') || touchInk() || eraserMode || activeStroke?.pointerType === 'pen' ||
        Array.from(event.changedTouches).some(touch => touch.touchType === 'stylus')) {
      if (event.cancelable) event.preventDefault();
    }
  }
  surface.addEventListener('touchstart', suppressDrawingGesture, { passive: false, signal });
  surface.addEventListener('touchmove', suppressDrawingGesture, { passive: false, signal });
  surface.addEventListener('pointerdown', event => {
    if(surface!==canvas && event.target.closest('.paper')) return;
    const rail=event.target.closest('.answer-rail');
    if(rail && event.pointerType!=='pen') return;
    const field=event.target.closest('.answer-field');
    if(event.pointerType==='touch' && (activeStroke || (!field && !touchInk() && !eraserMode))) return;
    if(event.pointerType==='mouse' && event.button!==0) return;
    if (event.pointerType !== 'pen' && !event.isPrimary) return;
    event.preventDefault();
    // Recover immediately if Safari omitted the previous pen's pointerup.
    if (activeStroke) finishStroke();
    origin=event.target.closest('.below-paper,.lower-ink') ?
      surface.querySelector(':scope > .lower-ink') || canvas : canvas;
    if (eraserMode) {
      erasingPointerId = event.pointerId;
      eraseAt(event);
      return;
    }
    activeStroke = { pointerId: event.pointerId, pointerType: event.pointerType, points: [] };
    resizeCanvas();
    const rect = bounds();
    activeStroke.points.push(toPoint(event, rect));
    strokes.push(activeStroke);
    drawPoints(activeStroke.points, rect);
    mirror();
  }, { signal });
  function appendPoints(event) {
    const rect = bounds();
    const coalesced = event.getCoalescedEvents?.();
    const samples = coalesced?.length ? coalesced : [event];
    const segment = [activeStroke.points.at(-1)];
    for (const sample of samples) {
      const point = toPoint(sample, rect);
      const previous = activeStroke.points.at(-1);
      if (!previous || ['x', 'y', 'time', 'pressure', 'tiltX', 'tiltY'].some(key => previous[key] !== point[key])) {
        activeStroke.points.push(point);
        segment.push(point);
      }
    }
    if (segment.length > 1) {drawPoints(segment, rect);mirror()}
  }
  window.addEventListener('pointermove', event => {
    if (erasingPointerId === event.pointerId) {
      if (eraserMode) eraseAt(event);
    } else if (activeStroke?.pointerId === event.pointerId) {
      appendPoints(event);
    }
  }, { signal });
  function endPointer(event) {
    if (activeStroke?.pointerId === event.pointerId) {
      if (event.type === 'pointerup') appendPoints(event);
      finishStroke();
    }
    if (erasingPointerId === event.pointerId) erasingPointerId = null;
  }
  window.addEventListener('pointerup', endPointer, { signal });
  window.addEventListener('pointercancel', endPointer, { signal });
  resizeCanvas();
  const observer = new ResizeObserver(resizeCanvas);
  observer.observe(canvas);
  signal.addEventListener('abort', () => {
    observer.disconnect();
  }, { once: true });
  return draw;
}

// Use vector rules and strokes in print. Only the current page needs a bitmap.
function paperDefault(room, book={}) {
  if(room.paperStyle) return room.paperStyle;
  if(['Language Arts','Social Studies'].includes(book.subject)) return 'ruled';
  if(book.subject==='Science' || book.level==='Geometry' || room.surface==='grid') return 'graph';
  return 'dotted';
}

function notebookPage(strokes, index, count, question, style='ruled') {
  const svg = document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 800 1000');
  svg.setAttribute('class','ruled');
  const prefix=question ? 'Question '+question+' · ' : '';
  svg.setAttribute('aria-label',prefix+'Handwriting page '+(index+1)+' of '+count);
  function shape(tag,attrs) {
    const el=document.createElementNS(svg.namespaceURI,tag);
    for(const [k,v] of Object.entries(attrs)) el.setAttribute(k,v);
    svg.append(el);
    return el;
  }
  svg.dataset.style=style;
  if(style==='graph'){
    for(let x=16;x<800;x+=32) shape('line',{x1:x,y1:64,x2:x,y2:992,stroke:'#b8d0db'});
    for(let y=64;y<=992;y+=32) shape('line',{x1:16,y1:y,x2:784,y2:y,stroke:'#b8d0db'});
  } else if(style==='dotted'){
    // One path keeps even long printed notebooks small.
    let d='';
    for(let y=64;y<=992;y+=32) for(let x=16;x<800;x+=32) d+='M'+x+' '+y+'h.01';
    shape('path',{d,stroke:'#9aafb7','stroke-linecap':'round','stroke-width':3.2});
  } else {
    for(let y=88;y<980;y+=40) shape('line',{x1:0,y1:y,x2:800,y2:y,stroke:'#b3c9d6'});
    shape('line',{x1:74,y1:0,x2:74,y2:1000,stroke:'#d9958c'});
  }
  shape('text',{x:766,y:45,'text-anchor':'end',fill:'#486257','font-size':16})
    .textContent=prefix+'Page '+(index+1)+' of '+count;
  for(const {points} of strokes) {
    if(!points.length) continue;
    const xy=points.map(p=>(p.x*800).toFixed(2)+','+(p.y*1000).toFixed(2));
    shape('path',{d:'M'+xy.join(' L')+' l0 0',stroke:'#27372c','stroke-width':2.4,
      'stroke-linejoin':'round','stroke-linecap':'round',fill:'none'});
  }
  return svg;
}

function attachPaper(state, save, signal, initial, writing=false, inline=null) {
  const main=document.querySelector('main');
  const holder=document.createElement('div');
  holder.className='paper';
  if(inline) inline.item.append(holder);
  else main.querySelector('section').after(holder);
  const toolbar=document.createElement('div');
  toolbar.className='paper-tools';
  const viewport=document.createElement('div');
  viewport.className='paper-view';
  const paper=document.createElement('div');
  paper.className='paper-sheet';
  viewport.append(paper);
  const print=document.createElement('div');
  print.className='paper-print';
  holder.append(toolbar,viewport,print);
  const pages=state.paper || (writing ? [[]] : []);
  // Older portfolios have stroke arrays with no style. They were always ruled.
  const translate=s=>window.worksheetLocale?.text(s) || s;
  const styles=state.paperStyles || pages.map(()=>state.paper?'ruled':initial);
  function persist(){
    state.paper=pages;
    state.paperStyles=styles;
    save();
  }
  let index=pages.length-1, controller, redraw, finger=false;
  const undoStacks=new Map();
  function button(title,fn,parent=toolbar) {
    const b=document.createElement('button');
    b.textContent=translate(title);
    b.onclick=fn;
    parent.append(b);
    return b;
  }
  function append() {
    styles.push(styles[index] || initial);
    pages.push([]);
    index=pages.length-1;
    show();
    persist();
    (inline?.item || toolbar).scrollIntoView({block:'start'});
  }
  const jump=inline ? null : button('Shared paper',()=>{
    if(!pages.length) append();
    else toolbar.scrollIntoView({block:'start'});
  },document.querySelector('#tools') || document.querySelector('header'));
  const back=button('‹ Previous',()=>{index--;show()});
  const counter=document.createElement('output');
  toolbar.append(counter);
  const forward=button('Next ›',()=>{index++;show()});
  button('+ Page',append);
  const picker=document.createElement('select');
  picker.setAttribute('aria-label',translate('Paper style'));
  for(const name of ['Ruled','Dotted','Graph']) picker.add(new Option(translate(name),name.toLowerCase()));
  picker.onchange=()=>{
    styles[index]=picker.value;
    paper.querySelector('svg').replaceWith(notebookPage([],index,pages.length,inline?.number,picker.value));
    paper.querySelector('canvas').setAttribute('aria-label','Write on '+picker.value+' page '+(index+1));
    persist();
  };
  toolbar.append(picker);
  const eraser=document.querySelector('#eraser');
  const erase=button('Eraser',()=>eraser.click());
  const reflect=()=>erase.setAttribute('aria-pressed',String(eraserMode));
  eraser.addEventListener('click',()=>queueMicrotask(reflect),{signal});
  reflect();
  const undo=button('Undo',()=>{
    const stack=undoStacks.get(index);
    const strokes=pages[index];
    strokes.splice(0,strokes.length,...stack.pop());
    undo.disabled=!stack.length;
    redraw();
    persist();
  });
  const touch=button('Finger ink',()=>{
    finger=!finger;
    touch.setAttribute('aria-pressed',String(finger));
    paper.querySelector('canvas').classList.toggle('finger-ink',finger);
  });
  touch.setAttribute('aria-pressed','false');
  const zoom=button('Zoom in',()=>{
    const large=paper.classList.toggle('large');
    zoom.textContent=translate(large?'Fit page':'Zoom in');
  });
  if(inline) button('Close paper',inline.close);
  else button('Assignment ↑',()=>window.scrollTo(0,0));
  function show(){
    holder.classList.toggle('empty-notebook',!pages.length);
    if(!pages.length) return;
    controller?.abort();
    controller=new AbortController();
    const strokes=pages[index];
    const stack=undoStacks.get(index)||[];
    undoStacks.set(index,stack);
    back.disabled=index===0;
    forward.disabled=index===pages.length-1;
    counter.textContent=(index+1)+' / '+pages.length;
    undo.disabled=!stack.length;
    const canvas=document.createElement('canvas');
    picker.value=styles[index];
    canvas.setAttribute('aria-label','Write on '+styles[index]+' page '+(index+1));
    canvas.classList.toggle('finger-ink',finger);
    paper.replaceChildren(notebookPage([],index,pages.length,inline?.number,styles[index]),canvas);
    viewport.scrollTo(0,0);
    let before;
    canvas.addEventListener('pointerdown',()=>{before=strokes.slice()},{signal:controller.signal});
    redraw=attachInkCanvas(canvas,strokes,()=>{
      if(before){
        stack.push(before);
        if(stack.length>40) stack.shift();
        before=null;
      }
      undo.disabled=!stack.length;
      persist();
    },controller.signal);
  }
  show();
  if(!inline) window.addEventListener('beforeprint',()=>{
    const answers=questionSheets(state);
    const extra=state.paper || (answers.length ? [] : pages);
    print.replaceChildren(...answers,...extra.map((strokes,i)=>notebookPage(strokes,i,extra.length,null,styles[i])));
  },{signal});
  signal.addEventListener('abort',()=>{controller?.abort();holder.remove();jump?.remove()},{once:true});
  if(jump) return {openPaper:()=>jump.click()};
  return holder;
}

function questionSheets(state) {
  return Object.entries(state.questionPages || {}).flatMap(([number,pages])=>
    pages.map((strokes,i)=>notebookPage(strokes,i,pages.length,number,state.questionStyles?.[number]?.[i])));
}

// The original sheet stays at 4:5, so saved coordinates always mean the same
// thing. Move only the rows below the open notebook and a clipped copy of their ink.
function worksheetGestures(section,room,state,save,signal,book) {
  const initial=paperDefault(room,book);
  const shared=attachPaper(state,save,signal,initial,Boolean(room.writing));
  if(section.classList.contains('embedded')){
    const button=answerRail('paper','Shared paper for this page',()=>{
      shared.openPaper();
      window.dispatchEvent(new CustomEvent('primrose-use',{detail:'paper'}));
    },signal);
    section.append(button);
    signal.addEventListener('abort',()=>button.remove(),{once:true});
    return;
  }
  const drill=drillActions(section,room,state,signal);
  const canvas=section.querySelector(':scope > canvas');
  const rows=[...section.querySelectorAll('li.task,li.sum')];
  let opened;
  function close(scroll=true) {
    if(!opened) return;
    const {controller,row,button}=opened;
    opened=null;
    controller.abort();
    section.classList.remove('paper-open');
    section.style.removeProperty('--push');
    section.style.removeProperty('--cut');
    rows.forEach(item=>item.classList.remove('below-paper','current-paper'));
    button.setAttribute('aria-expanded','false');
    if(eraserMode) document.querySelector('#eraser').click();
    if(scroll) {
      button.focus({preventScroll:true});
      row.scrollIntoView({block:'nearest'});
    }
  }
  function expand(index) {
    const row=rows[index];
    if(opened?.row===row){close();return}
    close(false);
    const controller=new AbortController();
    const number=index+1;
    const button=row.querySelector('.paper-tab');
    opened={controller,row,button};
    window.dispatchEvent(new CustomEvent('primrose-use',{detail:'paper'}));
    button.setAttribute('aria-expanded','true');
    row.classList.add('current-paper');
    rows.slice(state.sums ? index-index%2+2 : index+1).forEach(item=>item.classList.add('below-paper'));
    const lower=document.createElement('canvas');
    lower.className='lower-ink';
    lower.setAttribute('aria-hidden','true');
    section.append(lower);
    const saved=state.questionPages?.[number];
    const answer={paper:saved || [[]],paperStyles:state.questionStyles?.[number] || (saved ? saved.map(()=>'ruled') : [initial])};
    const holder=attachPaper(answer,()=>{
      state.questionPages ??= {};
      state.questionPages[number]=answer.paper;
      state.questionStyles ??= {};
      state.questionStyles[number]=answer.paperStyles;
      button.title='Paper · '+answer.paper.length+' pages';
      save();
    },controller.signal,initial,true,{item:row,number,close:()=>close()});
    section.classList.add('paper-open');
    function layout(){
      const sheet=section.getBoundingClientRect();
      if(!sheet.height) return;
      const box=row.getBoundingClientRect();
      // Keep the compact answer visible and writable above the notebook.
      const inset=box.height;
      holder.style.top=inset+'px';
      section.style.setProperty('--cut',(box.top-sheet.top+inset)+'px');
      section.style.setProperty('--push',Math.max(0,inset+holder.offsetHeight-box.height+12)+'px');
      lower.width=canvas.width;
      lower.height=canvas.height;
      lower.getContext('2d').drawImage(canvas,0,0);
    }
    const observer=new ResizeObserver(layout);
    observer.observe(holder);
    observer.observe(section);
    controller.signal.addEventListener('abort',()=>{observer.disconnect();lower.remove()},{once:true});
    layout();
    row.scrollIntoView({block:'start'});
  }
  rows.forEach((row,i)=>{
    const prompt=document.createElement('span');
    prompt.className='question-text';
    if(state.sums) prompt.append(...row.childNodes);
    else prompt.append(row.firstChild);
    row.prepend(prompt);
    const pad=document.createElement('div');
    pad.className='answer-pad';
    const field=document.createElement('div');
    field.className='answer-field';
    const left=answerRail('drill','Drill for question '+(i+1),drill?.[i],signal);
    const right=answerRail('paper','Paper for question '+(i+1),()=>expand(i),signal);
    right.setAttribute('aria-expanded','false');
    const count=state.questionPages?.[i+1]?.length;
    if(count) right.title='Paper · '+count+' pages';
    pad.append(left,field,right);
    row.append(pad);
  });
  function positionPads(){
    for(const row of rows){
      const box=row.getBoundingClientRect();
      const prompt=row.querySelector('.question-text').getBoundingClientRect();
      const pad=row.querySelector('.answer-pad');
      // Keep the inset proportional between resize events, including rotation.
      if(box.height) pad.style.top=((prompt.bottom-box.top+2)/box.height*100)+'%';
    }
  }
  const observer=new ResizeObserver(positionPads);
  rows.forEach(row=>observer.observe(row));
  window.addEventListener('resize',positionPads,{signal});
  positionPads();
  trackpad(section,rows,expand,drill,signal);
  signal.addEventListener('abort',()=>{observer.disconnect();close(false)},{once:true});
}

// Only the starting bar can navigate. A stroke crossing a bar stays ink.
// Native keyboard and assistive clicks work even without pointer events.
function answerRail(type,label,action,signal){
  const button=document.createElement('button');
  button.type='button';
  button.className='answer-rail '+type+'-tab';
  button.setAttribute('aria-label',label);
  button.title=label;
  if(!action){
    button.disabled=true;
    button.title='No drill for this question';
    return button;
  }
  let start;
  button.addEventListener('pointerdown',e=>{
    if(!e.isPrimary || e.pointerType==='pen' || e.button!==0) return;
    start={id:e.pointerId,x:e.clientX,y:e.clientY};
    button.setPointerCapture(e.pointerId);
  },{signal});
  button.addEventListener('pointercancel',()=>{start=null},{signal});
  button.addEventListener('pointerup',e=>{
    if(start?.id!==e.pointerId) return;
    const dx=(e.clientX-start.x)*(type==='paper'?-1:1);
    const dy=Math.abs(e.clientY-start.y);
    start=null;
    if(Math.hypot(dx,dy)<10 || (dx>=32 && dx>2*dy)) action();
  },{signal});
  button.addEventListener('click',e=>{
    if(e.detail===0 && e.pointerType!=='pen') action();
  },{signal});
  return button;
}

function trackpad(section,rows,paper,drills,signal){
  // A two-finger trackpad scroll never draws. Lock the gesture to its
  // starting answer and ignore scrolling inside an expanded notebook.
  let last=-Infinity, index=-1, distance=0;
  section.addEventListener('wheel',event=>{
    const {deltaX,deltaY,timeStamp,deltaMode}=event;
    if(event.target.closest('.paper') || (!deltaX && !deltaY)) return;
    if(timeStamp-last>180){
      index=rows.findIndex(row=>{
        const r=row.querySelector('.answer-pad').getBoundingClientRect();
        return event.clientX>=r.left && event.clientX<=r.right &&
          event.clientY>=r.top && event.clientY<=r.bottom;
      });
      distance=0;
    }
    last=timeStamp;
    if(event.ctrlKey || event.metaKey || eraserMode || Math.abs(deltaX)<=2*Math.abs(deltaY)){
      index=-1;
      return;
    }
    if(index<0) return;
    event.preventDefault();
    distance+=deltaX*(deltaMode===1?16:deltaMode===2?section.clientWidth:1);
    if(Math.abs(distance)>=48){
      if(distance>0) paper(index);
      else drills?.[index]?.();
      index=-1;
    }
  },{passive:false,signal});
}
