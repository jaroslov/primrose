// Catalog entries come from the same definitions as the printable workbooks.
const books = {addition:additionBook, ratios:ratioBook, equations:compiled, ...practiceBooks};
const courses = {};
for(const branch of document.querySelectorAll('#branches .branch')){
  const book=books[branch.dataset.course];
  courses[branch.dataset.course]={
    url:branch.querySelector('.resume').getAttribute('href'),
    start:book.entry,
    placeholder:book.placeholder,
    nodes:book.rooms,
    db:branch.dataset.db
  };
}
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
const branches=Array.from(root.querySelectorAll('.branch'));
const levelsOnMap=root.querySelectorAll('#math .level');

const roles=['learner','teacher','parent'];
const mobile=matchMedia('(max-width:900px)');
let role;
document.querySelector('#credit').textContent=source.credit;

function describe(el,id,key){
  const course=courses[id], node=course.nodes[key];
  const body=el.querySelector('.content');
  body.replaceChildren();
  if(node.placeholder){
    add(body,'p','This room has an optional warm-up. Save both pages to request the worksheet.');
    link(body,'Open placeholder',course.url,'cta');
    return;
  }
  const locale=window.worksheetLocale?.translations[id] && window.worksheetLocale;
  const seed=Number(el.dataset.seed || 0);
  if(role==='parent'){
    add(body,'small',locale?.text('Try together') || 'Try together');
    add(body,'p',node.parent);
  }else{
    add(body,'small',locale?.example || (role==='teacher'?'Instruction':'How it works'));
    add(body,'p',node.example);
  }
  const actions=add(body,'div','','actions');
  const preview=link(actions,role==='learner'?(locale?.try || 'Try worksheet'):(locale?.preview || 'Preview worksheet'),
    course.url+'?preview='+key+'&from='+role+(locale?'&lang='+locale.lang:''),'cta');
  if(node.reading) link(actions,'Read · '+node.reading.title,node.reading.url,'reading');
  else if(books[id].textbook) link(actions,'Read '+node.lesson+' ↗',node.url,'reading');
  if(node.segments) link(actions,'Source outline','thompson.html#'+id+'/'+key);
  if(['strategy','setup','execute'].includes(id)){
    for(const other of ['strategy','setup','execute']){
      if(other!==id && books[other]?.rooms[key]){
        link(actions,books[other].title+' · Set '+(seed+1),
          other+'.html?preview='+key+'&from='+role+'&seed='+seed);
      }
    }
  }
  if(node.assignment) link(actions,locale?.text('Bluebonnet assignment') || 'Bluebonnet assignment',
    'assignment.html?course='+id+'&room='+key+'&from='+role);
  if(node.sheets?.length>1 && !node.sourcePDF){
    const select=add(actions,'select');
    select.setAttribute('aria-label','Worksheet variant for '+node.title);
    const label=locale?.lang==='vi'?'Đề ':locale?.lang==='es'?'Serie ':'Set ';
    node.sheets.forEach((_,i)=>select.add(new Option(role==='teacher'?'Seed '+i:label+(i+1),i)));
    select.value=seed;
    preview.href+='&seed='+seed;
    select.onchange=()=>{
      el.dataset.seed=select.value;
      describe(el,id,key);
      body.querySelector('select').focus({preventScroll:true});
    };
  }
  for(const edge of Object.values(node.remediation || {})){
    link(actions,locale?.text(edge.title) || edge.title,edge.url);
  }
  if(role!=='learner' && books[id].resources){
    const refs=add(body,'div','','info');
    add(refs,'small','Bluebonnet resources');
    for(const ref of books[id].resources){
      if((ref.room && ref.room!==key) || !['both',role].includes(ref.audience)) continue;
      const pages=ref.first===ref.last?ref.first:ref.first+'–'+ref.last;
      link(add(refs,'p'),ref.label+' · PDF '+pages+' ↗',ref.url+'#page='+ref.first);
    }
  }
  if(role!=='teacher') return;
  const info=add(body,'div','','info');
  if(node.sheets){
    const names=node.prerequisites.map(k=>course.nodes[k].title);
    add(info,'p','Prerequisites · '+(names.join(', ') || 'Entry room'));
    add(info,'small',node.sourcePDF?'Source questions and criteria':'Questions and key');
    if(node.figures?.[seed]){
      const plot=add(info,'div','','source-plot');
      cartesian(plot,node.figures[seed]);
    }
    if(books[id].packet?.variants) add(info,'p',books[id].packet.attribution);
    for(const [task,answer] of node.sheets[seed]) add(info,'div',task+' → '+answer);
    const refs=add(info,'div','','actions');
    for(const ref of node.sources || []) link(refs,ref.label+' ↗',ref.url);
    if(!books[id].textbook) link(refs,node.lesson+' ↗',node.url+'#page='+node.page);
    if(node.reflection) link(refs,'Skill reference ↗',node.url+'#page='+node.reflection);
  }else if(id==='ratios'){
    add(info,'p',node.teacher);
    link(info,'Bluebonnet target ↗',source.base+'SE_Vol_1.pdf#page='+source.student);
  }else{
    add(info,'p',node.next?'Advance to '+rooms[node.next].title+'.':'Finish the course.');
    if(node.back) add(info,'p','Review · '+rooms[node.back].title);
  }
}

function bindRooms(){
  for(const branch of branches){
    branch.open=!mobile.matches;
    for(const room of branch.querySelectorAll('.room')){
      room.ontoggle=()=>{if(room.open) describe(room,branch.dataset.course,room.dataset.key)};
    }
  }
}
async function refresh(){
  const snapshots=new Map();
  for(const branch of branches){
    const id=branch.dataset.course, course=courses[id];
    if(course.placeholder){
      branch.querySelector('.line').hidden=true;
      branch.querySelector('.status').textContent='Ungraded placeholder';
      continue;
    }
    let state,failed=false;
    try{
      if(!snapshots.has(id)) snapshots.set(id,snapshot(course));
      state=await snapshots.get(id);
    }catch{failed=true}
    const passed=state?.passed || [];
    const activeRoom=resumeRoom(books[id],state);
    const name=course.nodes[activeRoom]?.title;
    const done=activeRoom==='done';
    const keys=Array.from(branch.querySelectorAll('.room'),r=>r.dataset.key);
    branch.querySelector('.progress').textContent=failed?'Progress unavailable':
      keys.filter(k=>passed.includes(k)).length+' of '+keys.length+' demonstrated';
    const locale=window.worksheetLocale?.translations[id] && window.worksheetLocale;
    if(locale) branch.querySelector('.resume').href=course.url+'?lang='+locale.lang;
    if(locale && !failed){
      const passedCount=keys.filter(k=>passed.includes(k)).length;
      branch.querySelector('.progress').textContent=locale.lang==='es'?
        passedCount+' de '+keys.length+' dominadas':'Đã đạt '+passedCount+'/'+keys.length;
    }
    branch.querySelector('.resume').textContent=failed?'Open course':done?'View completion':
      name?(locale?.resume || 'Resume')+' · '+name:(locale?.start || 'Start')+' · '+course.nodes[course.start].title;
    for(const el of branch.querySelectorAll('.room')){
      const key=el.dataset.key;
      const active=key===activeRoom;
      el.classList.toggle('current',active);
      const status=active?(state.blocked?'Needs review':'Current'):passed.includes(key)?'✓ Demonstrated':
        !state && !failed && key===course.start?'Start here':id==='addition'&&course.nodes[course.start].back===key?'Review':'';
      el.querySelector('.status').textContent=[course.nodes[key].grade?(locale?.level('Grade '+course.nodes[key].grade) || 'Grade '+course.nodes[key].grade):'',locale?.text(status) || status].filter(Boolean).join(' · ');
    }
  }
}
const grade=document.querySelector('#grade');
const levels=new Set(Array.from(levelsOnMap,g=>g.dataset.level));
for(const level of levels) grade.add(new Option(window.worksheetLocale?.level(level) || level,level));
function filterRooms(){
  for(const group of levelsOnMap){
    group.hidden=!!grade.value && group.dataset.level!==grade.value;
    group.open=!!grade.value && !group.hidden;
    for(const module of group.querySelectorAll('.module')) module.open=group.open && !mobile.matches;
  }
  const shown=branches.filter(b=>!b.closest('.level').hidden);
  const count=shown.reduce((n,b)=>n+b.querySelectorAll('.room').length,0);
  const mathCount=shown.filter(b=>b.closest('#math')).reduce((n,b)=>n+b.querySelectorAll('.room').length,0);
  const science=root.querySelectorAll('#science .room').length;
  const social=root.querySelectorAll('#social .room').length;
  document.querySelector('#count').textContent=grade.value
    ? mathCount+' math rooms · '+(count-mathCount-social-science)+' language arts rooms · '+social+' social studies rooms · '+science+' science rooms'
    : count+(count===1?' room':' rooms');
}
grade.onchange=()=>{
  history.replaceState(null,'','#'+role);
  filterRooms();
  try{sessionStorage.setItem('primrose.map.grade',grade.value)}catch{}
};
try{
  const saved=sessionStorage.getItem('primrose.map.grade');
  if(levels.has(saved)) grade.value=saved;
}catch{}
filterRooms();

function navigate(){
  const [view,id,key,seed]=location.hash.slice(1).split('/');
  role=roles.includes(view)?view:'learner';
  for(const a of document.querySelectorAll('nav a')){
    if(a.hash==='#'+role) a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
  document.querySelector('#help').textContent=window.worksheetLocale && role==='learner' ?
    (window.worksheetLocale.lang==='es'?'Abre una sala para probarla. Empieza o continúa un curso para guardar tu trabajo.':'Mở một phòng để làm thử. Bắt đầu hoặc tiếp tục khóa học để lưu bài làm.') : {
    learner:'Open a room to try it. Start or resume a course to save your work.',
    teacher:'Inspect instructions, prerequisites and source pages. Open a course report for graded work.',
    parent:'Open a room for an activity to try together. The course summary describes the learner’s progress.'
  }[role];
  for(const b of branches){
    const report=b.querySelector('.reports');
    report.hidden=role==='learner'||b.dataset.course==='addition';
    const reportTitle=role==='teacher'?'Course report':'Family summary';
    report.textContent=window.worksheetLocale?.text(reportTitle) || reportTitle;
    report.href=courses[b.dataset.course].url+'#'+role;
    for(const el of b.querySelectorAll('.room[open]')) describe(el,b.dataset.course,el.dataset.key);
  }
  const branch=branches.find(b=>b.dataset.course===id &&
    Array.from(b.querySelectorAll('.room')).some(r=>r.dataset.key===key)) ||
    branches.find(b=>b.dataset.course===id);
  if(branch){
    branch.open=true;
    const target=Array.from(branch.querySelectorAll('.room')).find(el=>el.dataset.key===key);
    if(branch.closest('.level').hidden){
      grade.value='';
      filterRooms();
    }
    for(let parent=branch.parentElement;parent!==root;parent=parent.parentElement){
      if(parent.matches('details')) parent.open=true;
    }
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
bindRooms();
navigate();
window.addEventListener('hashchange',navigate);
window.addEventListener('pageshow',refresh);
document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()});
