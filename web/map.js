// Catalog entries come from the same definitions as the printable workbooks.
const courses = {
  addition:{name:'Addition',level:'Foundations',url:'index.html',start:additionBook.entry,nodes:rooms},
  ratios:{name:'Equivalent ratios',level:'Grade 6',url:'ratios.html',start:ratioBook.entry,db:'primer.ratios.v1',
    nodes:ratioBook.rooms},
  equations:{name:'Equations',level:'Grades 6–8',url:'equations.html',start:compiled.entry,
    db:'primer.equations.v'+compiled.version,nodes:compiled.rooms}
};
function add(parent,tag,text='',cls=''){
  const el=document.createElement(tag);
  el.textContent=text;
  el.className=cls;
  parent.append(el);
  return el;
}
function link(parent,label,href,cls=''){
  const a=add(parent,'a',label,cls);
  a.href=href;
  return a;
}
function additionState(){
  const state=JSON.parse(localStorage.getItem('primer.arithmetic.v1'));
  if(!state) return null;
  const passed=new Set(), visited=new Set();
  let id=state.previous;
  while(id && !visited.has(id)){
    visited.add(id);
    const attempt=JSON.parse(localStorage.getItem('primer.trace.'+id));
    if(!attempt) break;
    if(['advance','finish'].includes(attempt.exit)) passed.add(attempt.room);
    id=attempt.previous;
  }
  return {room:state.complete?'done':state.room,passed:[...passed]};
}
function snapshot(course){
  if(!course.db) return additionState();
  return new Promise((resolve,reject)=>{
    const open=indexedDB.open(course.db);
    // Visiting the map must not create an empty workbook database.
    open.onupgradeneeded=()=>{open.transaction.abort();resolve(null)};
    open.onerror=()=>reject(open.error);
    open.onsuccess=()=>{
      const db=open.result;
      try {
        const read=db.transaction('state').objectStore('state').get('active');
        read.onsuccess=()=>resolve(read.result);
        read.onerror=()=>reject(read.error);
      } catch(error){reject(error)}
      finally {db.close()}
    };
  });
}
const root=document.querySelector('#branches');
const roles=['learner','teacher','parent'];
const mobile=matchMedia('(max-width:900px)');
let role;
const total=Object.values(courses).reduce((n,c)=>n+Object.keys(c.nodes).length,0);
document.querySelector('#count').textContent='3 courses · '+total+' rooms';
document.querySelector('#credit').textContent=source.credit;

function describe(el,id,key){
  const course=courses[id], node=course.nodes[key];
  const body=el.querySelector('.content');
  body.replaceChildren();
  const seed=Number(el.dataset.seed || 0);
  if(role==='parent'){
    add(body,'small','Try together');
    add(body,'p',node.parent);
  }else{
    add(body,'small',role==='teacher'?'Instruction':'How it works');
    add(body,'p',node.example);
  }
  const actions=add(body,'div','','actions');
  const preview=link(actions,role==='learner'?'Try worksheet':'Preview worksheet',
    course.url+'?preview='+key+'&from='+role,'cta');
  if(node.sheets){
    const select=add(actions,'select');
    select.setAttribute('aria-label','Worksheet variant for '+node.title);
    node.sheets.forEach((_,i)=>select.add(new Option(role==='teacher'?'Seed '+i:'Set '+(i+1),i)));
    select.value=seed;
    preview.href+='&seed='+seed;
    select.onchange=()=>{
      el.dataset.seed=select.value;
      describe(el,id,key);
      body.querySelector('select').focus({preventScroll:true});
    };
  }
  if(role!=='teacher') return;
  const info=add(body,'div','','info');
  if(node.sheets){
    const names=node.prerequisites.map(k=>course.nodes[k].title);
    add(info,'p','Prerequisites · '+(names.join(', ') || 'Entry room'));
    add(info,'small','Questions and key');
    for(const [task,answer] of node.sheets[seed]) add(info,'div',task+' → '+answer);
    const refs=add(info,'div','','actions');
    link(refs,node.lesson+' ↗',node.url+'#page='+node.page);
    link(refs,'Skill reference ↗',node.url+'#page='+node.reflection);
  }else if(id==='ratios'){
    add(info,'p',node.teacher);
    link(info,'Bluebonnet target ↗',source.base+'SE_Vol_1.pdf#page='+source.student);
  }else{
    add(info,'p',node.next?'Advance to '+rooms[node.next].title+'.':'Finish the course.');
    if(node.back) add(info,'p','Review · '+rooms[node.back].title);
  }
}

function build(){
  for(const [id,course] of Object.entries(courses)){
    const branch=add(root,'details','','branch');
    branch.id=id;
    branch.open=!mobile.matches;
    const summary=add(branch,'summary');
    add(summary,'small',course.level);
    add(summary,'b',course.name);
    add(summary,'div',Object.keys(course.nodes).length+' rooms','progress');
    const line=add(branch,'div','','line');
    link(line,'Start course',course.url,'resume');
    link(line,'',course.url,'reports');
    for(const [key,node] of Object.entries(course.nodes)){
      const room=add(branch,'details','','room');
      room.dataset.key=key;
      const label=add(room,'summary',node.title);
      add(label,'span','','status');
      add(room,'div','','content');
      room.ontoggle=()=>{if(room.open) describe(room,id,key)};
    }
  }
}
async function refresh(){
  for(const [id,course] of Object.entries(courses)){
    const branch=document.getElementById(id);
    let state,failed=false;
    try{state=await snapshot(course)}catch{failed=true}
    const passed=state?.passed || [];
    const name=course.nodes[state?.room]?.title;
    const done=state?.room==='done';
    branch.querySelector('.progress').textContent=failed?'Progress unavailable':
      passed.length+' of '+Object.keys(course.nodes).length+' demonstrated';
    branch.querySelector('.resume').textContent=failed?'Open course':done?'View completion':
      name?'Resume · '+name:'Start · '+course.nodes[course.start].title;
    for(const el of branch.querySelectorAll('.room')){
      const key=el.dataset.key;
      const active=key===state?.room;
      el.classList.toggle('current',active);
      const status=active?(state.blocked?'Needs review':'Current'):passed.includes(key)?'✓ Demonstrated':
        !state && !failed && key===course.start?'Start here':id==='addition'&&course.nodes[course.start].back===key?'Review':'';
      el.querySelector('.status').textContent=[course.nodes[key].grade?'Grade '+course.nodes[key].grade:'',status].filter(Boolean).join(' · ');
    }
  }
}
function navigate(){
  const [view,id,key,seed]=location.hash.slice(1).split('/');
  role=roles.includes(view)?view:'learner';
  for(const a of document.querySelectorAll('nav a')){
    if(a.hash==='#'+role) a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
  document.querySelector('#help').textContent={
    learner:'Open a room to try it. Start or resume a course to save your work.',
    teacher:'Inspect instructions, prerequisites and source pages. Open a course report for graded work.',
    parent:'Open a room for an activity to try together. The course summary describes the learner’s progress.'
  }[role];
  for(const b of root.children){
    const report=b.querySelector('.reports');
    report.hidden=role==='learner'||b.id==='addition';
    report.textContent=role==='teacher'?'Course report':'Family summary';
    report.href=courses[b.id].url+'#'+role;
    for(const el of b.querySelectorAll('.room[open]')) describe(el,b.id,el.dataset.key);
  }
  const branch=Array.from(root.children).find(b=>b.id===id);
  if(branch){
    branch.open=true;
    const target=Array.from(branch.querySelectorAll('.room')).find(el=>el.dataset.key===key);
    if(target){
      if(courses[id].nodes[key].sheets?.[Number(seed)]) target.dataset.seed=Number(seed);
      target.open=true;
      describe(target,id,key);
    }
    requestAnimationFrame(()=> (target||branch).scrollIntoView({block:'nearest'}));
  }
}
document.querySelector('#overview').onclick=()=>{
  for(const el of root.querySelectorAll('details')) el.open=false;
  history.replaceState(null,'','#'+role);
};
build();
navigate();
window.addEventListener('hashchange',navigate);
window.addEventListener('pageshow',refresh);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});
