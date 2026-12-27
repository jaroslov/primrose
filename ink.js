let eraserMode = false;

function attachInkCanvas(canvas, strokes, save, signal) {
  const context = canvas.getContext("2d");
  let activeStroke = null;
  let erasingPointerId = null;
  let sized = false;
  const touchInk = () => canvas.classList.contains('finger-ink');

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
    const rect = canvas.getBoundingClientRect();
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
  }

  // On iPad, reserve Pencil contacts for ink while Safari scrolls ordinary finger drags.
  function suppressDrawingGesture(event) {
    if (touchInk() || eraserMode || activeStroke?.pointerType === 'pen' ||
        Array.from(event.changedTouches).some(touch => touch.touchType === 'stylus')) {
      if (event.cancelable) event.preventDefault();
    }
  }
  canvas.addEventListener('touchstart', suppressDrawingGesture, { passive: false, signal });
  canvas.addEventListener('touchmove', suppressDrawingGesture, { passive: false, signal });
  canvas.addEventListener('pointerdown', event => {
    if (event.pointerType === 'touch' && ((!eraserMode && !touchInk()) || activeStroke)) return;
    if (event.pointerType !== 'pen' && !event.isPrimary) return;
    event.preventDefault();
    // Recover immediately if Safari omitted the previous pen's pointerup.
    if (activeStroke) finishStroke();
    if (eraserMode) {
      erasingPointerId = event.pointerId;
      eraseAt(event);
      return;
    }
    activeStroke = { pointerId: event.pointerId, pointerType: event.pointerType, points: [] };
    resizeCanvas();
    const rect = canvas.getBoundingClientRect();
    activeStroke.points.push(toPoint(event, rect));
    strokes.push(activeStroke);
    drawPoints(activeStroke.points, rect);
  }, { signal });
  function appendPoints(event) {
    const rect = canvas.getBoundingClientRect();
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
    if (segment.length > 1) drawPoints(segment, rect);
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
function ruledPaper(strokes, index, count, question) {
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
  for(let y=88;y<980;y+=40) shape('line',{x1:0,y1:y,x2:800,y2:y,stroke:'#b3c9d6'});
  shape('line',{x1:74,y1:0,x2:74,y2:1000,stroke:'#d9958c'});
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

function attachPaper(state, save, signal, writing=false, inline=null) {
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
  let index=pages.length-1, controller, redraw, finger=false;
  const undoStacks=new Map();
  function button(title,fn,parent=toolbar) {
    const b=document.createElement('button');
    b.textContent=title;
    b.onclick=fn;
    parent.append(b);
    return b;
  }
  function append() {
    pages.push([]);
    state.paper=pages;
    index=pages.length-1;
    show();
    save();
    (inline?.item || toolbar).scrollIntoView({block:'start'});
  }
  const jump=inline ? null : button('Ruled paper',()=>{
    if(!pages.length) append();
    else toolbar.scrollIntoView({block:'start'});
  },document.querySelector('#tools') || document.querySelector('header'));
  const back=button('‹ Previous',()=>{index--;show()});
  const counter=document.createElement('output');
  toolbar.append(counter);
  const forward=button('Next ›',()=>{index++;show()});
  button('+ Page',append);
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
    save();
  });
  const touch=button('Finger ink',()=>{
    finger=!finger;
    touch.setAttribute('aria-pressed',String(finger));
    paper.querySelector('canvas').classList.toggle('finger-ink',finger);
  });
  touch.setAttribute('aria-pressed','false');
  const zoom=button('Zoom in',()=>{
    const large=paper.classList.toggle('large');
    zoom.textContent=large?'Fit page':'Zoom in';
  });
  if(inline) button('Close paper',inline.close);
  else button('Assignment ↑',()=>window.scrollTo(0,0));
  function show(){
    holder.hidden=!pages.length;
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
    canvas.setAttribute('aria-label','Write on ruled page '+(index+1));
    canvas.classList.toggle('finger-ink',finger);
    paper.replaceChildren(ruledPaper([],index,pages.length,inline?.number),canvas);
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
      state.paper=pages;
      save();
    },controller.signal);
  }
  show();
  if(!inline) window.addEventListener('beforeprint',()=>{
    const answers=questionSheets(state);
    const extra=state.paper || (answers.length ? [] : pages);
    print.replaceChildren(...answers,...extra.map((strokes,i)=>ruledPaper(strokes,i,extra.length)));
  },{signal});
  signal.addEventListener('abort',()=>{controller?.abort();holder.remove();jump?.remove()},{once:true});
  return holder;
}

function questionSheets(state) {
  return Object.entries(state.questionPages || {}).flatMap(([number,pages])=>
    pages.map((strokes,i)=>ruledPaper(strokes,i,pages.length,number)));
}

// The original sheet stays at 4:5, so saved coordinates always mean the same
// thing. Move only the rows below the open notebook and a clipped copy of their ink.
function questionPaper(section,state,save,signal) {
  const canvas=section.querySelector(':scope > canvas');
  const rows=[...section.querySelectorAll('li.task')];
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
    button.setAttribute('aria-expanded','true');
    row.classList.add('current-paper');
    rows.slice(index+1).forEach(item=>item.classList.add('below-paper'));
    const lower=document.createElement('canvas');
    lower.className='lower-ink';
    lower.setAttribute('aria-hidden','true');
    section.append(lower);
    const answer={paper:state.questionPages?.[number] || [[]]};
    const holder=attachPaper(answer,()=>{
      state.questionPages ??= {};
      state.questionPages[number]=answer.paper;
      button.textContent='← Paper · '+answer.paper.length;
      save();
    },controller.signal,true,{item:row,number,close:()=>close()});
    section.classList.add('paper-open');
    function layout(){
      const sheet=section.getBoundingClientRect();
      if(!sheet.height) return;
      const box=row.getBoundingClientRect();
      const prompt=row.querySelector('.question-text').getBoundingClientRect();
      // Retain any quick notes already written in this question's answer area.
      const bottom=(box.bottom-sheet.top)/sheet.height;
      const top=(box.top-sheet.top)/sheet.height;
      const occupied=state.strokes.some(s=>s.points.some(p=>p.y>=top && p.y<=bottom));
      const inset=occupied?box.height:prompt.bottom-box.top+10;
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
    prompt.append(row.firstChild);
    row.prepend(prompt);
    const tab=document.createElement('button');
    tab.className='paper-tab';
    const count=state.questionPages?.[i+1]?.length;
    tab.textContent=count?'← Paper · '+count:'← Swipe for paper';
    tab.setAttribute('aria-label','Ruled paper for question '+(i+1));
    tab.setAttribute('aria-expanded','false');
    tab.onclick=()=>expand(i);
    row.append(tab);
  });
  answerSwipe(section,rows,(row,i,y)=>row!==opened?.row &&
    y>row.querySelector('.question-text').getBoundingClientRect().bottom,expand,signal);
  signal.addEventListener('abort',()=>close(false),{once:true});
}

function answerSwipe(section,rows,accepts,open,signal,{trackpad=false}={}) {
  let swipe;
  function answerAt(x,y){
    return rows.findIndex((row,i)=>{
      const rect=row.getBoundingClientRect();
      return x>=rect.left && x<=rect.right &&
        y>=rect.top && y<=rect.bottom && accepts(row,i,y);
    });
  }
  if(trackpad){
    // Natural scrolling moves the content left with a positive horizontal
    // delta. Accumulate small events, locking each gesture to its first row.
    let last=-Infinity, index=-1, distance=0;
    section.addEventListener('wheel',event=>{
      const {deltaX,deltaY,timeStamp,deltaMode}=event;
      if(!deltaX && !deltaY) return;
      if(timeStamp-last>180){
        index=answerAt(event.clientX,event.clientY);
        distance=0;
      }
      last=timeStamp;
      if(event.ctrlKey || event.metaKey || eraserMode || deltaX<=2*Math.abs(deltaY)){
        index=-1;
        return;
      }
      if(index<0) return;
      event.preventDefault();
      distance+=deltaX*(deltaMode===1?16:deltaMode===2?section.clientWidth:1);
      if(distance>=48){
        open(index);
        index=-1;
      }
    },{passive:false,signal});
  }
  section.addEventListener('pointerdown',event=>{
    swipe=null;
    if(event.pointerType!=='touch'||!event.isPrimary||eraserMode||event.target.closest('.paper')) return;
    const {clientX:x,clientY:y}=event;
    const index=answerAt(x,y);
    if(index>=0) swipe={index,x,y,id:event.pointerId};
  },{signal});
  window.addEventListener('pointercancel',()=>{swipe=null},{signal});
  window.addEventListener('pointerup',event=>{
    if(!swipe||event.pointerId!==swipe.id) return;
    const {index,x,y}=swipe;
    swipe=null;
    const distance=x-event.clientX;
    if(distance>=48 && distance>2*Math.abs(event.clientY-y)) open(index);
  },{signal});
}
