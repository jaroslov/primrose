// Contextual help is private browser UI. No worksheet, grade or learner IDs here.
(()=>{
  const translate=s=>window.worksheetLocale?.text(s) || s;
  const find=s=>document.querySelector(s);
  const map=!!find('#branches');
  const preview=!!find('.preview');
  const home=!map && !preview && !find('header nav');
  const role=()=>find('nav [aria-current]')?.hash.slice(1) || new URLSearchParams(location.search).get('from') || 'learner';
  const key='primrose.hints.v1';
  let state={};
  function read(){
    try{
      const saved=JSON.parse(localStorage.getItem(key));
      state=saved && typeof saved==='object'?saved:{};
    }catch{} // Help still works with storage disabled.
  }
  read();
  function save(){
    try{localStorage.setItem(key,JSON.stringify(state))}catch{}
  }
  const id=name=>map?role()+'.'+name:name;
  const count=name=>state[id(name)]||0;
  function used(name){
    const k=id(name);
    if(count(name)<3){state[k]=count(name)+1;save()}
  }
  function make(parent,tag,cls){
    const el=document.createElement(tag);
    if(cls) el.className=cls;
    parent.append(el);
    return el;
  }
  const tools=make(find('header'),'div');
  tools.id='guide-tools';
  const toggle=make(tools,'button','guide-toggle');
  toggle.textContent=translate('Show me');
  const menu=make(tools,'div');
  menu.id='guide-menu';
  menu.hidden=true;
  toggle.setAttribute('aria-controls',menu.id);
  toggle.setAttribute('aria-expanded','false');
  const mark=make(document.body,'div');
  mark.id='guide-mark';
  mark.setAttribute('aria-hidden','true');
  const note=make(document.body,'div');
  note.id='guide-note';
  note.setAttribute('aria-atomic','true');
  note.setAttribute('aria-live','polite');
  note.hidden=mark.hidden=true;
  let active,expiry,pending;
  const demonstrated=new Set();
  const visible=el=>el && !el.parentElement?.closest('details:not([open])>*:not(summary)') &&
    el.getBoundingClientRect().height>0;
  const inView=el=>{
    const r=el.getBoundingClientRect();
    return r.top>=0 && r.bottom<=innerHeight;
  };
  function target(selector,root=document){
    let first;
    for(const el of root.querySelectorAll(selector)){
      if(!visible(el)) continue;
      if(inView(el)) return el;
      first ||= el;
    }
    return first;
  }
  function tips(root=document){
    if(map){
      const level=target('.level:not([hidden])>summary',root)||target('.subject>summary');
      const action=target('.room[open] .cta',root);
      const room=target('.room>summary',root)||target('.branch>summary,.module>summary',root);
      const course=target('.resume',root);
      const teacher=role()==='teacher', parent=role()==='parent';
      return {
        course:[level,'Find a curriculum','Open a subject, then a grade or topic. Use Grade to narrow the math list.'],
        sheet:[action||room||level,'Open a worksheet',action?
          (teacher?'Choose a set if available. Preview the page and check the key below.':parent?
          'Read “Try together” and open a preview. Preview work lasts until you leave.':
          'Try worksheet opens a temporary copy. Start or resume the course to keep progress.'):
          'Expand the course and pick a room to see its worksheet link.'],
        start:[course||level,'Keep your progress',course?'Start or resume a course here. Work stays in this browser on this device.':'Open a grade and course to find Start course.'],
        report:[target('.reports'),teacher?'Review graded work':'See family progress',
          teacher?'Open the course report to inspect returned work.':'Open the family summary for this course.']
      };
    }
    const mapLink=target('.map-link,.preview a');
    const pad=target('main .answer-field');
    const grade=target('header label:has(input[type=file]),#tools label:has(input[type=file])');
    return {
      course:[mapLink,'Find a curriculum','Choose a subject on the Room map. Switch roles there.'],
      write:[pad||target('main section.embedded canvas'),'Write an answer',pad?
        'Write inside the dots with a finger, pen or mouse. Use Eraser to correct a stroke.':
        'Use a pen or mouse on the worksheet. Open paper for more space.'],
      paper:[target('main .paper-tab'),'More writing space','Tap the green edge or swipe left from it. Use + Page for more space.'],
      drill:[target('main .drill-tab:enabled'),'Practice a similar problem','Tap the blue edge or swipe right from it. Drills are ungraded. Tap outside to return.'],
      save:[target('#print:enabled'),'Save a copy', (preview?'This preview disappears when you leave. ':'Drafts stay in this browser. ')+
        'Open Print and choose Save as PDF. Include every page, especially the grading instructions.'],
      grade:[grade,'Get a grade and open it here','Send all pages to your teacher or AI grader. Ask them to follow the last page and return a graded PDF. Open it here before editing your answers.'+
        (preview?' Keep this preview open.':'')]
    };
  }
  function hide(){
    clearTimeout(expiry);
    clearTimeout(pending);
    active=null;
    note.hidden=mark.hidden=true;
  }
  function place(){
    if(!active) return;
    const el=active;
    if(!visible(el)||!inView(el)) return hide();
    const r=el.getBoundingClientRect();
    const center=r.left+r.width/2;
    const x=Math.max(8,Math.min(center-note.offsetWidth/2,innerWidth-note.offsetWidth-8));
    const prompt=el.closest('.answer-pad')?.parentElement.querySelector('.question-text');
    const top=prompt?.getBoundingClientRect().top ?? r.top;
    const above=top>note.offsetHeight+20;
    if(!above && r.bottom+note.offsetHeight+20>innerHeight) return hide();
    Object.assign(mark.style,{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px'});
    note.classList.toggle('above',above);
    note.classList.toggle('below',!above);
    note.style.left=x+'px';
    note.style.top=(above?top-note.offsetHeight-14:r.bottom+14)+'px';
    note.style.setProperty('--tip',Math.max(14,Math.min(center-x-6,note.offsetWidth-26))+'px');
  }
  function show(name,manual=false,root=document){
    hide();
    if(!manual && (state.quiet||count(name)>=3||!menu.hidden||find('dialog[open],.paper-open'))) return;
    const [el,title,copy]=tips(root)[name]||[];
    if(!el) return;
    if(manual && !inView(el)) el.scrollIntoView({block:'center',behavior:'instant'});
    if(!inView(el)) return;
    const familiar=!manual && count(name)>0;
    demonstrated.add(name);
    active=el;
    note.replaceChildren();
    make(note,'b').textContent=translate(title);
    if(!familiar) note.append(translate(copy));
    note.className=mark.className=familiar?'familiar':'';
    mark.dataset.tip=name;
    mark.style.setProperty('--travel',({paper:'-74px',drill:'74px'})[name]||'0px');
    mark.innerHTML=name==='write'?
      '<svg viewBox="0 0 100 32"><path pathLength="1" d="M32 10 Q37 -1 45 7 Q50 13 32 26 L48 26 M52 7 Q68 1 66 10 Q65 15 56 15 Q71 13 66 23 Q60 30 52 24"/></svg>':'<i></i>';
    note.hidden=mark.hidden=false;
    place();
    expiry=setTimeout(hide,manual?15000:familiar?3600:7800);
  }
  function close(){
    menu.hidden=true;
    toggle.setAttribute('aria-expanded','false');
  }
  function option(label,action,setting=false){
    const b=make(menu,'button',setting?'guide-setting':'');
    b.textContent=translate(label);
    b.onclick=()=>{close();toggle.focus({preventScroll:true});action()};
  }
  toggle.onclick=()=>{
    hide();
    if(!menu.hidden) return close();
    menu.replaceChildren();
    for(const [name,[el,title]] of Object.entries(tips())) if(el) option(title,()=>show(name,true));
    option(state.quiet?'Turn automatic hints on':'Turn automatic hints off',()=>{
      state.quiet=!state.quiet;save();
      if(!state.quiet) suggest();
    },true);
    option('Reset hints only',()=>{state={};save();suggest()},true);
    menu.hidden=false;
    toggle.setAttribute('aria-expanded','true');
    const r=toggle.getBoundingClientRect();
    menu.style.left=Math.max(6,Math.min(r.left,innerWidth-menu.offsetWidth-6))+'px';
    menu.style.top=(r.bottom+4)+'px';
    menu.style.maxHeight=Math.max(80,innerHeight-r.bottom-12)+'px';
  };
  function suggest(){
    if(map){
      if(target('.room[open] .cta')) return show('sheet');
      return show('course');
    }
    if(home && !count('map') && !state['learner.course']) return show('course');
    const options=tips();
    const order=['write','paper','drill','save'];
    if(count('save')) order.push('grade');
    const name=order.find(k=>options[k][0]&&!count(k)) || order.find(k=>options[k][0]&&count(k)<3);
    if(!name) return;
    show(name);
  }
  document.addEventListener('pointerdown',e=>{
    hide();
    if(!tools.contains(e.target)) close();
  },true);
  document.addEventListener('keydown',e=>{
    hide();
    if(e.key==='Escape'&&!menu.hidden){close();toggle.focus()}
  });
  document.addEventListener('focusin',e=>{if(!tools.contains(e.target)) close()});
  window.addEventListener('resize',()=>{close();place()});
  window.addEventListener('scroll',()=>{close();if(active) place()},{passive:true});
  window.addEventListener('beforeprint',()=>{hide();close()});
  window.addEventListener('pagehide',()=>{hide();close()});
  window.addEventListener('pageshow',e=>{if(e.persisted) read()});
  window.addEventListener('storage',e=>{if(e.key===key){read();hide()}});
  window.addEventListener('hashchange',()=>{hide();close();if(map) requestAnimationFrame(suggest)});
  if(map){
    document.addEventListener('click',e=>{
      const el=e.target;
      if(el.closest('.cta,.resume')) used('sheet');
      if(el.closest('.room>summary,.module>summary,.level>summary,.branch>summary,.subject>summary')){
        const group=el.closest('details');
        if(group.matches('.level')&&!group.open) used('course');
        pending=setTimeout(()=>{
          if(!group.open) return;
          show(group.matches('.subject')?'course':'sheet',false,group);
        },100);
      }
    });
    find('#grade').addEventListener('change',()=>{used('course');show('sheet')});
  }else{
    let printed=false;
    const fields=new WeakSet();
    let field;
    document.addEventListener('pointerdown',e=>{field=e.target.closest('.answer-field')||e.target},true);
    document.addEventListener('click',e=>{
      if(e.target.closest('.map-link,.preview a')) used('map');
      if(e.target.closest('#print')) printed=true;
    },true);
    window.addEventListener('afterprint',()=>{
      if(!printed) return;
      printed=false;used('save');show('grade');
    });
    window.addEventListener('primrose-use',e=>{
      const name=e.detail;
      if(name==='write'){
        if(!field||fields.has(field)) return;
        fields.add(field);
      }
      used(name);
      hide();
      if(name==='write') pending=setTimeout(()=>{
        const options=tips();
        const next=['paper','drill','save'].find(k=>!count(k)&&options[k][0]&&inView(options[k][0])&&!demonstrated.has(k));
        if(next) show(next);
      },2200);
    });
  }
  if(!map && find('main').hidden){
    const observer=new MutationObserver(()=>{
      if(!find('main').hidden){observer.disconnect();requestAnimationFrame(suggest)}
    });
    observer.observe(find('main'),{attributes:true,attributeFilter:['hidden']});
  }else requestAnimationFrame(suggest);
})();
