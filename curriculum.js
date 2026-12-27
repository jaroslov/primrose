const root = document.querySelector('#courses');
function element(parent,tag,text) {
  const node = document.createElement(tag);
  node.textContent = text;
  parent.append(node);
  return node;
}
function link(parent,label,url) {
  const node=element(parent,'a',label);
  node.href=url;
  return node;
}
let books=0,lessons=0;
const groups=[];
for(const course of mathCatalog.courses) {
  const branch=element(root,'details','');
  const count=course.books.reduce((n,b)=>n+b.lessons.length,0);
  element(branch,'summary',course.title+' · '+count+' lesson openings');
  const nodes=[];
  for(const book of course.books) {
    books++;
    const block=element(branch,'details','');
    element(block,'summary',book.name+' · '+book.pages+' pages');
    link(block,'Open source PDF ↗',book.url);
    if(!book.lessons.length) element(block,'p','Companion material. Search the source PDF for its contents.');
    const list=element(block,'ol','');
    for(const lesson of book.lessons) {
      lessons++;
      const row=element(list,'li',lesson.title);
      element(row,'small',lesson.topic+' · Lesson '+lesson.number+' · PDF page '+lesson.page);
      const actions=element(row,'nav','');
      link(actions,'Source lesson ↗',book.url+'#page='+lesson.page);
      if(lesson.placeholder) link(actions,'Open placeholder',lesson.placeholder);
      else if(lesson.practice) link(actions,'Try generated practice',lesson.practice);
      else if(lesson.status==='no-generator') element(row,'small','Worksheet generation pending');
      else link(actions,'Try generated practice','equations.html?preview='+encodeURIComponent(lesson.status));
    }
    nodes.push({block,book,rows:[...list.children]});
  }
  groups.push({branch,nodes});
}
document.querySelector('#count').textContent=mathCatalog.courses.length+' courses · '+books+' source PDFs · '+lessons+' detected lessons';
for(const finding of mathCatalog.findings) {
  element(document.querySelector('#findings'),'li',finding.code+' · '+finding.detail+
    (finding.book?' · Book '+finding.book:'')+(finding.page?' · Page '+finding.page:''));
}
document.querySelector('#search').addEventListener('input',event=>{
  const query=event.target.value.trim().toLocaleLowerCase();
  for(const {branch,nodes} of groups) {
    for(const {block,book,rows} of nodes) {
      const match=book.name.toLowerCase().includes(query);
      rows.forEach(row=>{row.hidden=!!query&&!match&&!row.textContent.toLowerCase().includes(query)});
      block.hidden=!!query&&!match&&!rows.some(r=>!r.hidden);
      block.open=!!query&&!block.hidden;
    }
    branch.hidden=nodes.every(n=>n.block.hidden);
    branch.open=!!query&&!branch.hidden;
  }
});
