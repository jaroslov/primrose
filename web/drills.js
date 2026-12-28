function drillDialog(){
  const dialog=document.createElement('dialog');
  dialog.className='drill';
  // The backdrop reports the dialog as its target. Keep drags that started
  // inside the card and clicks on empty space within the dialog harmless.
  function outside(event){
    if(event.target!==dialog) return false;
    const box=dialog.getBoundingClientRect();
    return event.clientX<box.left || event.clientX>=box.right ||
      event.clientY<box.top || event.clientY>=box.bottom;
  }
  let startedOutside=false;
  dialog.addEventListener('pointerdown',event=>{
    startedOutside=event.isPrimary && event.button===0 && outside(event);
  });
  dialog.addEventListener('click',event=>{
    if(startedOutside && outside(event)) dialog.close();
    startedOutside=false;
  });
  return dialog;
}

// Use the sibling static site's own quiz entry points inside its own window.
// Restrict the session to one card, retaining any follow-up and reveal ladder.
function drillBox(route,number,signal,eligible) {
  const [deck,skills]=route.split('/');
  const dialog=drillDialog();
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
  const practice=room.practiceSets?.[state.seed] ?? room.practice;
  if(!practice && !routes.some(Boolean)) return;
  function eligible(card){
    if(!state.sums) return true;
    // Addition rooms share a deck but have different number ranges.
    const match=card.prompt.replace(/<[^>]*>/g,'').match(/^(\d+)\+(\d+)$/);
    if(!match) return false;
    const a=Number(match[1]), b=Number(match[2]);
    return a+b>=room.minimum && a+b<=room.maximum && !state.sums.some(([x,y])=>x===a && y===b);
  }
  function available(i){return practice?.[i] || routes[i]}
  function open(i){
    const tutor=routes[i] && (()=>drillBox(routes[i],i+1,signal,eligible));
    if(practice?.[i]) practiceBox(practice[i],i+1,signal,tutor && {open:tutor,deck:routes[i].split('/')[0]});
    else tutor();
  }
  routes.forEach((route,i)=>{
    if(!available(i)) return;
    const button=document.createElement('button');
    button.textContent=String(i+1);
    button.setAttribute('aria-label','Drill for question '+(i+1));
    button.onclick=()=>open(i);
    controls.append(button);
  });
  section.before(controls);
  signal.addEventListener('abort',()=>controls.remove(),{once:true});
  answerSwipe(section,rows,(row,i,y)=>available(i) && y>row.getBoundingClientRect().top+row.clientHeight*.2,open,signal,{trackpad:true});
}

// Primrose-generated cards run from the worksheet origin. No external deck,
// grade transaction or worksheet state is needed to play them.
async function practiceBox(route,number,signal,extra){
  const dialog=drillDialog();
  dialog.innerHTML='<div><b></b><button>Back to worksheet</button></div><div class="practice-card"></div>';
  const title='Question '+number;
  dialog.setAttribute('aria-label',title+' practice');
  dialog.querySelector('b').textContent=title;
  const body=dialog.querySelector('.practice-card');
  const close=()=>dialog.close();
  dialog.querySelector('button').onclick=close;
  signal.addEventListener('abort',close,{once:true});
  dialog.onclose=()=>{
    signal.removeEventListener('abort',close);
    dialog.remove();
  };
  document.body.append(dialog);
  dialog.showModal();
  body.textContent='Opening practice…';
  const review=typeof route==='string' && route.startsWith('review/');
  let deck;
  try {
    if(Array.isArray(route)) deck=route;
    else {
      const module=await import('./algebra-drills.js');
      deck=module.default[route.split('/').pop()];
    }
    if(!deck?.length) throw Error('Missing drill');
  } catch {
    body.textContent='Could not load the practice cards. Reload the worksheet to try again.';
    return;
  }
  if(!dialog.open) return;
  function shuffle(items){
    for(let i=items.length-1;i>0;i--){
      const j=Math.floor(Math.random()*(i+1));
      [items[i],items[j]]=[items[j],items[i]];
    }
    return items;
  }
  const cards=shuffle([...deck]);
  let index=0;
  function next(){
    const card=cards[index++%cards.length];
    body.replaceChildren();
    add(body,'div',review?'Prerequisite review':'Practice','practice-caption');
    const prompt=add(body,'div',card.prompt,'practice-prompt');
    if(card.graph) cartesian(prompt,card.graph);
    const choices=add(body,'div','','practice-choices');
    const feedback=add(body,'div','','practice-feedback');
    feedback.setAttribute('role','status');
    const hints=add(body,'div','','practice-hints');
    const help=add(hints,'button','Show a hint');
    let level=0, misses=0;
    help.onclick=()=>{
      const step=document.createElement('p');
      step.textContent=level===0?card.hint:card.work+' Answer: '+card.answers[0]+'.';
      help.before(step);
      if(++level===2) help.remove();
      else help.textContent='Show worked answer';
      step.scrollIntoView({block:'nearest'});
    };
    const buttons=[];
    shuffle([0,1,2,3]).forEach((id,i)=>{
      const button=add(choices,'button','');
      add(button,'b','ABCD'[i]);
      button.append(card.answers[id]);
      buttons[id]=button;
      button.onclick=()=>{
        if(id!==0){
          button.disabled=true;
          if(++misses===1) buttons.slice(1).find(b=>!b.disabled).disabled=true;
          feedback.textContent=misses===1?'Try one of the two remaining choices.':'Select the remaining answer to finish.';
          return;
        }
        for(const b of buttons) b.disabled=true;
        button.className='correct';
        feedback.textContent='Correct. '+card.work;
        hints.replaceChildren();
        const again=add(hints,'button','Another problem');
        again.onclick=next;
        if(extra){
          // An independent static edition can omit the sibling AutoTutor site.
          fetch('/autotutor/'+extra.deck+'/',{method:'HEAD',signal}).then(response=>{
            if(!response.ok || !again.isConnected) return;
            const more=add(hints,'button','AutoTutor review');
            more.onclick=()=>{close();extra.open()};
          }).catch(()=>{});
        }
        again.focus();
      };
    });
    body.scrollTop=0;
  }
  next();
}
