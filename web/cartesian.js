// Plot mathematical coordinates directly in the worksheet's SVG layer.
function cartesian(parent,{bounds,plots,label,xLabel='x',yLabel='y'}){
  const ns='http://www.w3.org/2000/svg';
  function draw(parent,tag,attrs,text){
    const el=document.createElementNS(ns,tag);
    for(const [k,v] of Object.entries(attrs)) el.setAttribute(k,v);
    if(text!==undefined) el.textContent=text;
    parent.append(el);
    return el;
  }
  const [lo,hi,bottom,top]=bounds, W=220,H=220;
  const X=x=>(x-lo)*W/(hi-lo), Y=y=>(top-y)*H/(top-bottom);
  const ink='#162f36', grid='#b9cbd1';
  const svg=draw(parent,'svg',{viewBox:'-34 -28 284 276',role:'img',
    'aria-label':(label||'Cartesian grid')+' · '+xLabel+' '+lo+' to '+hi+', '+yLabel+' '+bottom+' to '+top});
  const line=(x1,y1,x2,y2,stroke,width=1)=>draw(svg,'line',{x1,y1,x2,y2,stroke,'stroke-width':width});
  const note=(x,y,text,size=13)=>draw(svg,'text',{x,y,fill:ink,'font-size':size,'font-family':'system-ui','text-anchor':'middle'},text);
  if(label) note(W/2,-10,label,20).setAttribute('font-weight','bold');
  for(const horizontal of [false,true]){
    const min=horizontal?bottom:lo,max=horizontal?top:hi;
    const step=Math.ceil((max-min)/20);
    const every=Math.ceil((max-min)/step/8);
    for(let i=Math.ceil(min/step);i<=Math.floor(max/step);i++){
      const t=i*step;
      if(horizontal) line(0,Y(t),W,Y(t),grid);
      else line(X(t),0,X(t),H,grid);
      if(i%every===0 && i) note(horizontal?-16:X(t),horizontal?Y(t)+4:H+17,t,15);
    }
  }
  line(0,Y(0),W,Y(0),ink,2);
  line(X(0),0,X(0),H,ink,2);
  note(W+12,Y(0)+4,xLabel,16);
  note(X(0),label?13:-9,yLabel,16).setAttribute('dx',label?10:0);
  const area=draw(svg,'svg',{width:W,height:H,overflow:'hidden'});
  for(const [i,p] of plots.entries()){
    const color=['#124997','#aa421b','#6e3585'][i%3];
    const style={stroke:color,'stroke-width':3.5,fill:'none','stroke-linejoin':'round'};
    const dot=(x,y)=>draw(area,'circle',{cx:X(x),cy:Y(y),r:5,fill:color});
    const path=pts=>draw(area,'polyline',{...style,points:pts.map(([x,y])=>X(x)+','+Y(y)).join(' ')});
    const fn=(f,start=lo)=>path(Array.from({length:401},(_,j)=>{
      const x=start+(hi-start)*j/400;
      return [x,Math.max(bottom-1000,Math.min(top+1000,f(x)))];
    }));
    switch(p.kind){
      case 'point':dot(p.x,p.y);break;
      case 'points':for(const [x,y] of p.points) dot(x,y);break;
      case 'polygon':path([...p.points,p.points[0]]);break;
      case 'polyline':path(p.points);break;
      case 'ellipse':draw(area,'ellipse',{...style,cx:X(p.cx),cy:Y(p.cy),rx:p.rx*W/(hi-lo),ry:p.ry*H/(top-bottom)});break;
      case 'line':fn(x=>p.m*x+p.b);break;
      case 'quadratic':fn(x=>p.a*(x-p.h)**2+p.k);break;
      case 'cubic':fn(x=>((p.a*x+p.b)*x+p.c)*x+p.d);break;
      case 'exponential':fn(x=>p.a*p.base**x+p.k);break;
      case 'radical':if(p.h<=hi){fn(x=>p.a*Math.sqrt(x-p.h)+p.k,Math.max(lo,p.h));dot(p.h,p.k)}break;
      case 'sideways':path([[p.h+Math.abs(bottom-p.k),bottom],[p.h,p.k],[p.h+Math.abs(top-p.k),top]]);break;
      case 'ray':
      case 'segment':{
        const dx=p.x2-p.x1,dy=p.y2-p.y1;
        const t=p.kind==='ray'?300/Math.max(Math.abs(dx),Math.abs(dy)):1;
        path([[p.x1,p.y1],[p.x1+t*dx,p.y1+t*dy]]);
        dot(p.x1,p.y1);
        if(p.kind==='segment') dot(p.x2,p.y2);
        break;
      }
    }
  }
}
