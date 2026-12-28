const canvas=$('canvas'),ctx=canvas.getContext('2d',{alpha:false});
const V={x:0,y:0,z:50,w:0,h:0,ratio:1,lon:0,lat:0,factor:1,min:.4,max:680,land:false};
let chart={},names=[],roads=[],stations=[],marks=[],frameID=0,panEvent=0,animID=0;
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function point(lat,lon){return {x:(lon-V.lon)*V.factor,y:(V.lat-lat)*111.195}}
function position(o){return {x:V.w/2+(o.x-V.x)*V.z,y:V.h/2+(o.y-V.y)*V.z}}
function inView(o){
 const {x,y}=position(o);return x>=0&&y>=0&&x<=V.w&&y<=V.h;
}
function mapSetup(){
 const [lat,lon]=meta.center;
 V.lat=lat;V.lon=lon;V.factor=Math.cos(lat*Math.PI/180)*111.195;
 for(const p of all)Object.assign(p,point(p.lat,p.lon));
 const bytes=Uint8Array.from(atob(atlas.geo),c=>c.charCodeAt(0));
 let cur=0;
 function u(){
  let n=0,shift=0,v;
  do{v=bytes[cur++];n|=(v&127)<<shift;shift+=7}while(v&128);
  return n>>>0
 }
 function delta(){const a=u();return (a>>>1)^-(a&1)}
 chart={};
 for(let l=0;l<layers.length;l++){
  const layer=layers[l],n=u(),polygons=l<3,tiles=new Map();
  if(!l)V.land=Boolean(n);
  for(let j=0;j<n;j++){
   let left=Infinity,top=Infinity,right=-Infinity,bottom=-Infinity;
   const polys=[];
   for(let p=0,num=u();p<num;p++){
    const len=u(),vals=new Float32Array(2*len);
    let lng=0,lt=0,area=0;
    for(let z=0;z<len;z++){
     lng+=delta();lt+=delta();
     const x=(lng/50000-lon)*V.factor,y=(lat-lt/50000)*111.195;
     if(x<left)left=x;if(y<top)top=y;if(x>right)right=x;if(y>bottom)bottom=y;
     vals[2*z]=x;vals[2*z+1]=y;
     if(polygons&&z)area+=vals[2*z-2]*y-vals[2*z-1]*x
    }
    if(polygons)area+=vals[vals.length-2]*vals[1]-vals[vals.length-1]*vals[0];
    polys.push({vals,reverse:polygons&&(p===0?area<0:area>0)})
   }
   const span=Math.max(right-left,bottom-top);
   const cell=span>10?'big':Math.floor(left/4)+','+Math.floor(top/4)+','+(span>.4?'L':'S');
   if(!tiles.has(cell))tiles.set(cell,{path:new Path2D(),left,top,right,bottom,small:span<.4});
   const tile=tiles.get(cell),path=tile.path;
   tile.left=Math.min(tile.left,left);tile.top=Math.min(tile.top,top);
   tile.right=Math.max(tile.right,right);tile.bottom=Math.max(tile.bottom,bottom);
   for(const {vals,reverse} of polys){
    const n=vals.length;
    if(!reverse){path.moveTo(vals[0],vals[1]);for(let q=2;q<n;q+=2)path.lineTo(vals[q],vals[q+1])}
    else{path.moveTo(vals[n-2],vals[n-1]);for(let q=n-4;q>=0;q-=2)path.lineTo(vals[q],vals[q+1])}
    if(polygons)path.closePath()
   }
  }
  chart[layer]=Array.from(tiles.values())
 }
 if(cur!==bytes.length)console.warn('Unexpected vector length');
 names=atlas.labels.map(([name,lat,lon,area])=>({...point(lat,lon),name,area})).sort((a,b)=>b.area-a.area);
 roads=(atlas.roads||[]).map(([lat,lon,ang,span,kind,name])=>({...point(lat,lon),ang:ang*Math.PI/180,span,kind,name}));
 stations=atlas.stations.map(([lat,lon,name,id,native,area],index)=>({
  ...point(lat,lon),lat,lon,name,id,native,area,index,isRail:true,
  search:norm(name+' '+native+' '+area+' '+(atlas.words?.['#'+id]||[]).join(' ')).replace(/ /g,'')
 }));
 resizeMap();homeMap()
}
function resizeMap(){
 const r=canvas.getBoundingClientRect(),factor=Math.min(2.4,devicePixelRatio||1);
 V.w=r.width;V.h=r.height;V.ratio=factor;
 if(!V.w||!V.h)return;
 canvas.width=Math.round(V.w*factor);canvas.height=Math.round(V.h*factor);
 V.min=Math.max(.15,Math.min(V.w,V.h)/(code==='tw'?41:code==='bj'?370:230));
 queueDraw()
}
function homeMap(){
 clearTip();cancelAnimationFrame(animID);
 V.x=0;V.y=0;
 const [a,b,span]=meta.center;
 V.z=Math.min(V.w,V.h)/span;
 V.z=Math.max(V.z,V.min);
 queueDraw()
}
function easeTo(x,y,z,animated=true){
 cancelAnimationFrame(animID);clearTip();
 const old={x:V.x,y:V.y,z:V.z},t0=performance.now();
 const target=clamp(z,V.min,V.max);
 if(!animated||matchMedia('(prefers-reduced-motion:reduce)').matches){
  V.x=x;V.y=y;V.z=target;queueDraw();return
 }
 function move(t){
  const f=Math.min(1,Math.max(0,(t-t0)/255)),w=1-(1-f)**3;
  V.x=old.x+(x-old.x)*w;V.y=old.y+(y-old.y)*w;V.z=old.z*(target/old.z)**w;
  queueDraw();
  if(f<1)animID=requestAnimationFrame(move)
 }
 animID=requestAnimationFrame(move)
}
function fit(rows=pool,animate=true,max=260){
 if(!rows.length){homeMap();return}
 const xs=rows.map(a=>a.x),ys=rows.map(a=>a.y);
 const L=Math.min(...xs),R=Math.max(...xs),T=Math.min(...ys),B=Math.max(...ys);
 let z=Math.min((V.w-105)/Math.max(.25,R-L),(V.h-164)/Math.max(.25,B-T),max);
 z=clamp(z,V.min,V.max);
 easeTo((L+R)/2,(T+B)/2-9/z,z,animate)
}
function focusPin(p){
 const z=clamp(Math.max(V.z,Math.min(V.w,V.h)/3.9),V.min,V.max);
 let targetY=V.h*.33,targetX=V.w*.5;
 if(mobile.matches){targetY=Math.min(V.h*.31,Math.max(105,V.h*.245))}
 else if(V.w>=759){targetY=V.h*.40;targetX=Math.min(V.w*.34,(V.w-444)*.55)}
 else targetY=Math.min(153,Math.max(100,V.h*.19),Math.max(70,(V.h-$('details').offsetHeight-28)*.62));
 easeTo(p.x+(V.w/2-targetX)/z,p.y+(V.h/2-targetY)/z,z)
}
function zoomHere(factor,x=V.w/2,y=V.h/2){
 cancelAnimationFrame(animID);
 const z=clamp(V.z*factor,V.min,V.max);
 V.x+=(x-V.w/2)*(1/V.z-1/z);V.y+=(y-V.h/2)*(1/V.z-1/z);
 V.z=z;clearTip();queueDraw();mapChanged()
}
function queueDraw(){
 if(!frameID)frameID=requestAnimationFrame(draw)
}
function mapChanged(){
 clearTimeout(panEvent);
 if(!state.extent)return;
 panEvent=setTimeout(()=>{
  if(state.extent){calculate();showList(true);queueDraw()}
 },110)
}
function background(){
 const {w,h,x,y,z}=V;
 const land='#efede5',water='#abcfd6',green='#cbddc6';
 ctx.fillStyle=V.land?water:land;ctx.fillRect(0,0,w,h);
 ctx.save();ctx.translate(w/2-x*z,h/2-y*z);ctx.scale(z,z);
 ctx.lineJoin='round';ctx.lineCap='round';
 const L=x-w/(2*z)-.03,R=x+w/(2*z)+.03,T=y-h/(2*z)-.03,B=y+h/(2*z)+.03;
 function shapes(k,col,width=0){
  if(width){ctx.lineWidth=width/z;ctx.strokeStyle=col}else ctx.fillStyle=col;
  for(const t of chart[k]||[]){
   if(t.left>R||t.right<L||t.top>B||t.bottom<T||(t.small&&z<5))continue;
   if(width)ctx.stroke(t.path);else ctx.fill(t.path)
  }
 }
 shapes('land',land);
 shapes('park',green);
 shapes('water',water);
 if(z>2)shapes('river',water,clamp(z*.029,.7,4.1));
 if(z>5){
  const scale=clamp(Math.sqrt(z/55),.42,2.7);
  if(z>65)shapes('street','#fffefa',.85*scale);
  if(z>21)shapes('small','#fffefa',1.22*scale);
  if(z>10)shapes('mid','#fffefa',1.75*scale);
  shapes('main','#d8d6cc',2.85*scale);
  shapes('major','#d4d4c8',3.8*scale);
  shapes('main','#fefdf8',2.03*scale);
  shapes('major','#fffdf6',2.8*scale);
  if(z>22){
   shapes('rail','#aaa998ac',.88*scale);
   ctx.setLineDash([2.6/z,3/z]);shapes('rail','#f4f2e3',.65*scale);ctx.setLineDash([])
  }
 }else{
  shapes('major','#fbf6e9',1.1)
 }
 ctx.setLineDash([3/z,4/z]);shapes('district','#667f744e',.8);ctx.setLineDash([]);
 ctx.restore();
}
function markerGroups(){
 const bucket=[],r=state.route!=null?0:V.z>420?18:V.z>130?22:V.z>43?26:30;
 const focus=selected||hovered;
 for(const p of pool){
  if(p===focus)continue;
  const {x,y}=position(p);
  if(x < -8||x>V.w+8||y < -8||y>V.h+8)continue;
  let v=null;
  if(r)for(const e of bucket){
   const dx=x-e.x,dy=y-e.y;
   if(dx*dx+dy*dy<r*r){v=e;break}
  }
  if(v){
   v.points.push(p);
   const size=v.points.length;v.x+=(x-v.x)/size;v.y+=(y-v.y)/size;
  }else bucket.push({x,y,points:[p]})
 }
 if(r){
  // Group nearby markers at the current scale until their symbols no longer cover one another.
  for(let pass=0;pass<4;pass++){
   let merges=0;
   for(let i=0;i<bucket.length;i++){
    const m=bucket[i];
    for(let j=i+1;j<bucket.length;j++){
     const q=bucket[j];
     const radius=n=>n===1?7:n<10?13:15;
     const tol=radius(m.points.length)+radius(q.points.length)+3;
     if(Math.abs(q.x-m.x)>=tol||Math.abs(q.y-m.y)>=tol)continue;
     if(Math.hypot(q.x-m.x,q.y-m.y)>=tol)continue;
     const f=q.points.length/(m.points.length+q.points.length);
     m.x+=f*(q.x-m.x);m.y+=f*(q.y-m.y);
     m.points.push(...q.points);bucket.splice(j,1);j--;merges++
    }
   }
   if(!merges)break
  }
 }
 if(focus)bucket.push({...position(focus),points:[focus],focus:true});
 for(const m of bucket)m.rad=m.focus?13:m.points.length>1?(m.points.length<10?12.5:15):(state.route!=null?13:V.z>130?7:6.2);
 return bucket
}
function occupied(boxes,x,y,w,h,border=6){
 if(x<border||y<border||x+w>V.w-border||y+h>V.h-border)return true;
 for(const q of boxes)if(x+w>q[0]&&x<q[2]&&y+h>q[1]&&y<q[3])return true;
 return false
}
function routeLine(){
 if(state.route==null)return;
 ctx.beginPath();
 pool.forEach((p,i)=>{const {x,y}=position(p);i?ctx.lineTo(x,y):ctx.moveTo(x,y)});
 ctx.lineWidth=5;ctx.lineJoin='round';ctx.strokeStyle='#fffdf6';ctx.stroke();
 ctx.lineWidth=2.6;ctx.strokeStyle='#b54326';ctx.setLineDash([7,5]);ctx.stroke();ctx.setLineDash([])
}
function roadText(boxes){
 if(V.z<98)return;
 const used=new Set(),limit=Math.max(4,Math.ceil(V.w*V.h/29400));
 ctx.save();ctx.textAlign='center';ctx.textBaseline='middle';ctx.lineJoin='round';
 ctx.fillStyle='#6f7167';ctx.strokeStyle='#fffef9e6';ctx.lineWidth=3;
 ctx.font='500 '+(V.z>225?11:10)+'px DM,sans-serif';
 if(state.route!=null)for(let i=1;i<pool.length;i++){
  const a=position(pool[i-1]),b=position(pool[i]);
  const d=Math.min(180,Math.ceil(Math.hypot(b.x-a.x,b.y-a.y)/12));
  for(let j=1;j<d;j++){
   const x=a.x+(b.x-a.x)*j/d,y=a.y+(b.y-a.y)*j/d;
   boxes.push([x-4,y-4,x+4,y+4])
  }
 }
 for(const o of roads){
  if(used.size>=limit)break;
  if(used.has(o.name)||o.kind>3&&V.z<190||!inView(o))continue;
  const n=ctx.measureText(o.name).width,t=o.ang;
  if(o.span*V.z/1000<n*.88+3)continue;
  const a=Math.abs(Math.cos(t)),b=Math.abs(Math.sin(t));
  const w=n*a+12*b+5,h=n*b+12*a+4,{x,y}=position(o);
  if(occupied(boxes,x-w/2,y-h/2,w,h,14))continue;
  boxes.push([x-w/2-28,y-h/2-26,x+w/2+28,y+h/2+26]);used.add(o.name);
  ctx.save();ctx.translate(x,y);ctx.rotate(t);
  ctx.strokeText(o.name,0,0);ctx.fillText(o.name,0,0);ctx.restore()
 }
 ctx.restore()
}
function drawMarkers(){
 marks=markerGroups();
 const boxes=[[0,0,Math.min(V.w-45,309),68],[V.w-69,0,V.w,226],[0,V.h-84,123,V.h],[V.w-235,V.h-25,V.w,V.h]],texts=[];
 const count=pool.filter(inView).length;
 $('mapCount').textContent=count+' in view';
 if(selected&&!$('details').hidden){
  const box=$('details').getBoundingClientRect(),map=$('canvas').getBoundingClientRect();
  boxes.push([box.left-map.left-8,box.top-map.top-8,box.right-map.left+8,box.bottom-map.top+8]);
 }
 if(state.near?.isRail){
  const {x,y}=position(state.near);
  boxes.push([x-13,y-13,x+13,y+13]);
 }
 for(const m of marks){
  const {x,y,rad}=m;
  boxes.push([x-rad-2,y-rad-2,x+rad+2,y+rad+2])
 }
 let n=0;
 for(const m of marks.slice().sort((a,b)=>Number(!!b.focus)-Number(!!a.focus))){
  if(m.points.length>1&&((m.points[0].rank||999)>8||m.points.length>32)||(!m.focus&&n>Math.max(5,V.w/105)))continue;
  const {x,y,rad}=m,p=m.points[0];
  const sz=m.focus?14:12;
  ctx.font='650 '+sz+'px DM,sans-serif';
  const max=Math.min(206,V.w*.47);
  let nm=p.name.split(' · ')[0],width=ctx.measureText(nm).width;
  if(width>max){
   while(nm.length>7&&ctx.measureText(nm+'…').width>max)nm=nm.slice(0,-1);
   nm=nm.trim()+'…';width=ctx.measureText(nm).width
  }
  let found=false;
  const W=width+12,H=sz+10;
  for(const [a,b] of [[x+rad+4,y-H/2],[x-rad-4-W,y-H/2],[x-W/2,y-rad-H-3],[x-W/2,y+rad+4]]){
   if(occupied(boxes,a,b,W,H))continue;
   texts.push([nm,a,b,W,H,sz,m]);boxes.push([a-5,b-4,a+W+6,b+H+4]);found=true;n++;break
  }
  if(m.focus&&!found&&x>0&&x<V.w&&y>0&&y<V.h){
   const a=clamp(x-W/2,8,V.w-W-8),b=y-rad-H-5;
   texts.push([nm,a,b,W,H,sz,m]);boxes.push([a,b,a+W,b+H])
  }
 }
 function label(o,txt,size,bold,color,station=false){
  const {x,y}=position(o);
  if(x<4||y<4||x>V.w-4||y>V.h-4)return;
  ctx.font=bold+' '+size+'px DM,sans-serif';
  const W=ctx.measureText(txt).width,H=size+5;
  const x1=station?x+7:x-W/2,y1=y-H/2;
  if(occupied(boxes,x1-(station?11:2),y1,W+(station?14:4),H))return;
  boxes.push([x1-10,y1-7,x1+W+10,y1+H+7]);
  ctx.textAlign='left';ctx.textBaseline='middle';ctx.lineJoin='round';
  ctx.strokeStyle='#faf9f2d9';ctx.lineWidth=3;ctx.strokeText(txt,x1,y);
  ctx.fillStyle=color;ctx.fillText(txt,x1,y);
  if(station){
   ctx.beginPath();ctx.arc(x,y,3.6,0,2*Math.PI);ctx.fillStyle='white';ctx.fill();ctx.lineWidth=1.55;ctx.strokeStyle='#647378';ctx.stroke()
  }
 }
 for(const a of names){
  if(Math.sqrt(a.area)*V.z<40)continue;
  const text=a.name;
  label(a,text.toUpperCase(),V.z>13?13.5:11,600,'#657b74')
 }
 const shownStations=new Set();
 if(V.z>42)for(const a of stations){
  if(state.near?.isRail&&state.near.name===a.name&&dist(state.near,a)<650)continue;
  let nm=a.name.replace(/^Site of the First CPC National Congress[ ·–-]+/i,'');
  if(shownStations.has(nm))continue;
  const prev=boxes.length;label(a,nm,V.z<85?10:11,500,'#526871',true);
  if(boxes.length>prev)shownStations.add(nm)
 }
 roadText(boxes);routeLine();
 for(const m of marks){
  if(m.focus)continue;
  drawMark(m)
 }
 function drawMark(m){
  const {x,y,points,rad,focus}=m;
  const count=points.length,p=points[0],route=state.route!=null,hot=points.some(q=>saved.has(q.uid));
  const base=count>1?'#143f3d':colors[p.group];
  ctx.save();
  if(focus){
   ctx.beginPath();ctx.arc(x,y,rad+7,0,Math.PI*2);ctx.fillStyle='#b2402323';ctx.fill()
  }
  ctx.beginPath();ctx.arc(x,y,rad,0,Math.PI*2);
  ctx.shadowColor='#20362f38';ctx.shadowBlur=4;ctx.shadowOffsetY=1.5;
  ctx.fillStyle=base;ctx.fill();ctx.shadowBlur=0;ctx.shadowOffsetY=0;ctx.shadowColor='transparent';
  ctx.strokeStyle=hot?'#efb34c':'#fffef8';ctx.lineWidth=hot?3:1.9;ctx.stroke();
  if(route||count>1){
   const val=route?String(pool.indexOf(p)+1):String(count);
   ctx.font='700 '+(val.length>2?10.5:12.5)+'px DM,sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
   ctx.fillStyle='white';ctx.fillText(val,x,y+.25)
  }else if(focus||hot){
   ctx.beginPath();ctx.arc(x,y,focus?4:2.6,0,Math.PI*2);ctx.fillStyle=hot?'#ffe2a2':'white';ctx.fill()
  }
  ctx.restore()
 }
 for(const [txt,x,y,W,H,sz,m] of texts.reverse()){
  ctx.beginPath();ctx.roundRect(x,y,W,H,5.5);
  ctx.fillStyle=m.focus?'#113d39':'#fffef8ee';
  ctx.fill();
  ctx.strokeStyle=m.focus?'#fffefa':'#d7dcd2';ctx.lineWidth=.85;ctx.stroke();
  ctx.textAlign='left';ctx.textBaseline='middle';ctx.fillStyle=m.focus?'white':'#1f403b';
  ctx.font='650 '+sz+'px DM,sans-serif';ctx.fillText(txt,x+6,y+H/2+.35);
  m.rect=[x,y,x+W,y+H]
 }
 for(const m of marks)if(m.focus)drawMark(m)
}
function draw(){
 frameID=0;if(!V.w||!V.h)return;
 ctx.setTransform(V.ratio,0,0,V.ratio,0,0);
 background();
 if(state.near){
  const {x,y}=position(state.near);
  ctx.save();
  ctx.lineWidth=1.8;ctx.setLineDash([5,5]);ctx.strokeStyle='#336f98';
  ctx.beginPath();ctx.arc(x,y,Math.max(.5,V.z),0,Math.PI*2);
  ctx.fillStyle='rgba(32,114,171,.054)';ctx.fill();ctx.stroke();
  if(state.near.isRail){
   ctx.setLineDash([]);ctx.strokeStyle='#185685';ctx.lineWidth=2.3;
   ctx.fillStyle='#fafdff';ctx.beginPath();ctx.arc(x,y,8.5,0,Math.PI*2);ctx.fill();ctx.stroke();
   ctx.fillStyle='#185685';ctx.beginPath();ctx.arc(x,y,4,0,Math.PI*2);ctx.fill();
  }
  ctx.restore()
 }
 drawMarkers();
 const meter=84*1000/V.z,unit=10**Math.floor(Math.log10(meter)),scale=unit*(meter/unit>=5?5:meter/unit>=2?2:1);
 $('scalebar').style.width=(V.z*scale/1000)+'px';
 $('scalebar').textContent=scale>=1000?scale/1000+' km':scale+' m'
}
function hit(x,y){
 for(let i=marks.length-1;i>=0;i--){
  const m=marks[i],r=m.rect;
  if(Math.hypot(m.x-x,m.y-y)<=m.rad+5||r&&x>=r[0]&&x<=r[2]&&y>=r[1]&&y<=r[3])return m
 }
 return null
}
function clearTip(){clearTimeout(tipTimer);$('tip').hidden=true;$('cluster').hidden=true;canvas.classList.remove('hover')}
function floatAt(node,x,y){
 node.hidden=false;
 node.style.left=clamp(x-node.offsetWidth/2,8,V.w-node.offsetWidth-8)+'px';
 node.style.top=clamp(y-node.offsetHeight-18,6,V.h-node.offsetHeight-6)+'px'
}
function inspectMark(m){
 if(!m){closeDetail();return}
 const pts=m.points;
 if(pts.length===1){select(pts[0],true);return}
 closeDetail();clearTip();
 let width=0;
 for(const p of pts)width=Math.max(width,dist(pts[0],p));
 if(width<50||V.z>V.max*.9){
  const el=$('cluster');
  el.innerHTML=pts.map(p=>`<button data-do="select" data-key="${p.key}"><span class="num">${p.rank||'•'}</span>${esc(p.name)}</button>`).join('');
  floatAt(el,m.x,m.y)
 }else{
  fit(pts,true,V.max);
  if(state.extent)setTimeout(mapChanged,275)
 }
}
function pointerXY(e){
 const r=canvas.getBoundingClientRect();
 return {x:e.clientX-r.left,y:e.clientY-r.top}
}
let pointers=new Map(),moved=false,pinch=0;
function spanPointers(){const [a,b]=Array.from(pointers.values());return Math.hypot(a.x-b.x,a.y-b.y)}
canvas.onpointerdown=e=>{
 if(e.button!==0)return;
 cancelAnimationFrame(animID);clearTip();canvas.setPointerCapture(e.pointerId);canvas.classList.add('drag');
 if(!pointers.size)moved=false;
 const p=pointerXY(e);p.ox=p.x;p.oy=p.y;
 pointers.set(e.pointerId,p);
 if(pointers.size===2){moved=true;pinch=spanPointers()}
};
canvas.onpointermove=e=>{
 const xy=pointerXY(e),prev=pointers.get(e.pointerId);
 if(!prev){
  if(e.pointerType!=='mouse'||!$('cluster').hidden)return;
  const m=hit(xy.x,xy.y);clearTip();
  if(!m)return;
  canvas.classList.add('hover');
  tipTimer=setTimeout(()=>{
   const node=$('tip'),p=m.points[0];
   node.innerHTML=m.points.length===1?`<strong>${esc(p.name)}</strong>${printedStars(p.rating)} ★ · ${esc(countText(p))} reviews · ${esc(p.area)}`:`<strong>${m.points.length} places</strong>${m.points.slice(0,3).map(q=>esc(q.name)).join(' · ')}${m.points.length>3?' …':''}`;
   floatAt(node,m.x,m.y)
  },130);
  return;
 }
 xy.ox=prev.ox;xy.oy=prev.oy;
 if(!moved&&Math.hypot(xy.x-prev.ox,xy.y-prev.oy)<4)return;
 moved=true;pointers.set(e.pointerId,xy);
 const fraction=pointers.size===2?.5:1;
 V.x-=(xy.x-prev.x)*fraction/V.z;V.y-=(xy.y-prev.y)*fraction/V.z;
 if(pointers.size===2){
  const q=spanPointers(),[a,b]=Array.from(pointers.values());
  if(pinch>0)zoomHere(q/pinch,(a.x+b.x)/2,(a.y+b.y)/2);
  pinch=q
 }
 queueDraw();mapChanged()
};
function endPointer(e,cancel){
 if(!pointers.has(e.pointerId))return;
 pointers.delete(e.pointerId);
 if(pointers.size)return;
 canvas.classList.remove('drag');
 const {x,y}=pointerXY(e);if(!cancel&&!moved)inspectMark(hit(x,y))
}
canvas.onpointerup=e=>endPointer(e,false);
canvas.onpointercancel=e=>endPointer(e,true);
canvas.onpointerleave=()=>{clearTimeout(tipTimer);$('tip').hidden=true};
canvas.addEventListener('wheel',e=>{
 e.preventDefault();
 const xy=pointerXY(e);
 zoomHere(Math.exp(-clamp((e.deltaMode===1?e.deltaY*12:e.deltaY)*.0033,-.8,.8)),xy.x,xy.y)
},{passive:false});
canvas.onkeydown=e=>{
 const key=e.key;
 if(key==='+'||key==='=')zoomHere(1.5);
 else if(key==='-')zoomHere(1/1.5);
 else if(key.startsWith('Arrow')){
  if(key==='ArrowLeft'||key==='ArrowRight')V.x+=(key==='ArrowLeft'?-1:1)*95/V.z;
  else V.y+=(key==='ArrowUp'?-1:1)*95/V.z;
  queueDraw();mapChanged()
 }else return;
 e.preventDefault()
};

