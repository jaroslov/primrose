// Plot mathematical coordinates directly in the worksheet's SVG layer.
function cartesian(parent,{bounds,plots,label,xLabel='x',yLabel='y'}){
  if(globalThis.worksheetLocale) label=worksheetLocale.graphLabel(label);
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
  // Geometry diagrams use equal scales and no axes. Mark order encodes equality.
  if(plots[0]?.kind==='triangle'){
    const {vertices,points,ticks,arcs,right}=plots[0];
    const pts=points.map(([x,y])=>[X(x),Y(y)]);
    const at=name=>pts[vertices.indexOf(name)];
    const unit=([x,y],[u,v])=>{
      const d=Math.hypot(u-x,v-y);
      return [(u-x)/d,(v-y)/d];
    };
    const stroke={fill:'none',stroke:'#124997','stroke-width':4,'stroke-linejoin':'round'};
    draw(svg,'polygon',{points:pts.map(p=>p.join(',')).join(' '),...stroke});
    const descriptions=['Triangle '+vertices];
    const sideMarks=ticks.split(' ').filter(Boolean);
    sideMarks.forEach((edge,i)=>{
      const a=at(edge[0]), b=at(edge[1]), [dx,dy]=unit(a,b);
      descriptions.push(edge+' has '+(i+1)+' ticks');
      for(let j=0;j<=i;j++){
        const x=(a[0]+b[0])/2+(j-i/2)*10*dx, y=(a[1]+b[1])/2+(j-i/2)*10*dy;
        line(x-10*dy,y+10*dx,x+10*dy,y-10*dx,ink,4);
      }
    });
    pts.forEach((p,i)=>{
      const name=vertices[i], [x,y]=p;
      const [a,b]=unit(p,pts[(i+1)%3]),[c,d]=unit(p,pts[(i+2)%3]);
      const [dx,dy]=unit([0,0],[a+c,b+d]);
      note(x-dx*24,y-dy*24+9,name,30).setAttribute('font-weight','600');
      if(name===right){
        const square=[[a,b],[a+c,b+d],[c,d]].map(([u,v])=>[x+22*u,y+22*v]);
        draw(svg,'polyline',{...stroke,points:square.map(q=>q.join(',')).join(' ')});
        descriptions.push('right angle at '+name);
      }
      const count=arcs.indexOf(name)+1;
      if(count) descriptions.push(name+' has '+count+' arcs');
      for(let j=0;j<count;j++){
        const r=30+9*j, sweep=a*d-b*c>0?1:0;
        draw(svg,'path',{...stroke,d:'M '+[x+r*a,y+r*b]+' A '+r+' '+r+' 0 0 '+sweep+' '+[x+r*c,y+r*d]});
      }
    });
    svg.setAttribute('aria-label',descriptions.join(', '));
    return;
  }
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
