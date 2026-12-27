// Use the sibling static site's own quiz entry points inside its own window.
// Restrict the session to one card, retaining any follow-up and reveal ladder.
function drillBox(route,number,signal,eligible) {
  const [deck,skills]=route.split('/');
  const dialog=document.createElement('dialog');
  dialog.className='drill';
  dialog.setAttribute('aria-label','Practice for question '+number);
  dialog.innerHTML='<div><b></b><button>Back to worksheet</button></div><p role="status">Opening AutoTutor…</p><iframe title="AutoTutor practice" hidden></iframe><button hidden>Another problem</button>';
  const [back,again]=dialog.querySelectorAll('button');
  const frame=dialog.querySelector('iframe'), status=dialog.querySelector('p');
  dialog.querySelector('b').textContent='Question '+number;
  back.onclick=()=>dialog.close();
  const close=()=>dialog.close();
  signal.addEventListener('abort',close,{once:true});
  let size;
  dialog.onclose=()=>{
    size?.disconnect();
    signal.removeEventListener('abort',close);
    dialog.remove();
  };
  function unavailable(){
    status.hidden=false;
    status.textContent='This drill needs AutoTutor on the same site at /autotutor/'+deck+'/.';
    frame.hidden=true;
    again.hidden=true;
  }
  frame.onload=()=>{
    if(!dialog.open) return;
    try {
      const tutor=frame.contentWindow;
      const build=tutor.buildQuiz;
      const families=new Set([skills]);
      let last;
      function next(){
        try {
          let card;
          for(let n=0;n<64;n++){
            const quiz=build(String(Math.random()),true,families);
            card=quiz.find(c=>c.id!==last && eligible(c) && [c,c.firstMove].filter(Boolean).every(step=>
              step.choices.length===4 && step.choices.filter(a=>a.correct).length===1 &&
              new Set(step.choices.map(a=>a.text??a.mathml)).size===4));
            if(card) break;
          }
          if(!card) return unavailable();
          last=card.id;
          tutor.buildQuiz=()=>[card];
          tutor.screenEnd=()=>{
            frame.hidden=true;
            status.textContent='Correct! Try another or return to your worksheet.';
            status.hidden=false;
            again.hidden=false;
            again.focus();
          };
          again.hidden=status.hidden=true;
          frame.hidden=false;
          tutor.startQuiz('AutoTutor · Drill',1,true,families);
          tutor.scrollTo(0,0);
        } catch { unavailable() }
      }
      again.onclick=next;
      const theme=tutor.document.createElement('link');
      theme.rel='stylesheet';
      theme.href=new URL('drill.css',document.baseURI).href;
      theme.onload=()=>{
        if(!dialog.open) return;
        const app=tutor.document.getElementById('app');
        size=new ResizeObserver(()=>{
          if(app.offsetHeight) frame.height=app.offsetHeight;
        });
        size.observe(app);
        next();
      };
      theme.onerror=unavailable;
      tutor.document.head.append(theme);
    } catch { unavailable() }
  };
  frame.onerror=unavailable;
  frame.src='/autotutor/'+deck+'/';
  document.body.append(dialog);
  dialog.showModal();
}

function attachDrills(section,room,state,signal){
  if(!/^https?:$/.test(location.protocol)||section.classList.contains('embedded')) return;
  const rows=[...section.querySelectorAll('li.task,li.sum')];
  const controls=document.createElement('div');
  controls.className='drill-links';
  controls.textContent='← Swipe left for a drill or choose a question';
  const target=room.drillSets?.[state.seed] ?? room.drill;
  const routes=rows.map((row,i)=>Array.isArray(target)?target[i]:target);
  if(!routes.some(Boolean)) return;
  function eligible(card){
    if(!state.sums) return true;
    // Addition rooms share a deck but have different number ranges.
    const match=card.prompt.replace(/<[^>]*>/g,'').match(/^(\d+)\+(\d+)$/);
    if(!match) return false;
    const a=Number(match[1]), b=Number(match[2]);
    return a+b>=room.minimum && a+b<=room.maximum && !state.sums.some(([x,y])=>x===a && y===b);
  }
  function open(i){drillBox(routes[i],i+1,signal,eligible)}
  routes.forEach((route,i)=>{
    if(!route) return;
    const button=document.createElement('button');
    button.textContent=String(i+1);
    button.setAttribute('aria-label','Drill for question '+(i+1));
    button.onclick=()=>open(i);
    controls.append(button);
  });
  section.before(controls);
  signal.addEventListener('abort',()=>controls.remove(),{once:true});
  answerSwipe(section,rows,(row,i,y)=>routes[i] && y>row.getBoundingClientRect().top+row.clientHeight*.2,open,signal);
}
