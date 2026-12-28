function dismiss(){
 if($('panel').open)$('panel').close();
 panelMode=''
}
function closeDetail(focus=false){
 if(selected)$('row-'+selected.key)?.classList.remove('active');
 const back=selected;
 $('details').hidden=true;$('detailShade').hidden=true;
 selected=null;hovered=null;setLink(null);clearTip();queueDraw();
 if(focus&&back)$('row-'+back.key)?.querySelector('.opener')?.focus({preventScroll:true})
}
function select(p,fromMap=false,keyboard=false){
 if(!p)return;
 if(selected&&p!==selected)$('row-'+selected.key)?.classList.remove('active');
 selected=p;hovered=null;clearTip();setLink(p);
 showDetails(p);$('detailShade').hidden=false;
 const item=$('row-'+p.key);
 if(item){
  item.classList.add('active');
  if(fromMap&&!mobile.matches){
   const area=$('scroll');
   const next=item.getBoundingClientRect().top-area.getBoundingClientRect().top+area.scrollTop;
   area.scrollTo({top:Math.max(0,next-15),behavior:'instant'})
  }
 }
 if(!mobile.matches||document.body.classList.contains('showmap'))focusPin(p);
 if(keyboard)$('placeHeading').focus({preventScroll:true});
 queueDraw()
}
function persist(){
 try{localStorage.setItem(memoryKey,JSON.stringify([...saved]))}catch(e){canSave=false}
 syncSaved();
 queueDraw()
}
function toggleSaved(p){
 if(!p)return;
 if(saved.has(p.uid))saved.delete(p.uid);else saved.add(p.uid);
 persist();
 const here=saved.has(p.uid);
 document.querySelectorAll('button.save[data-key="'+p.uid+'"]').forEach(b=>{
  b.classList.toggle('on',here);
  b.setAttribute('aria-pressed',here);
  b.setAttribute('aria-label',(here?'Unsave ':'Save ')+p.name);
  b.title=here?'Remove from saved':'Save this place';
  b.innerHTML=ico('mark',20,here)
 });
 if(panelMode==='saved')showSaved();
 else notifyUser(here?(canSave?'Saved to your list':'Saved for this session'):'Removed from saved');
 if(state.onlySaved&&!here)repaint(false)
}
function repaint(zoom=false,scroll=true){
 closeDetail();calculate();showList(scroll);
 if(zoom&&!state.extent&&pool.length)fit(pool);
 queueDraw()
}
function newCity(k,key=null){
 dismiss();if(!codes.includes(k))k=codes[0];
 closeDetail();code=k;atlas=cities[k];meta=atlas.meta;all=atlas.rows;state=blank();
 document.body.classList.remove('showmap');
 setHeader();mapSetup();repaint();
 if(key&&atlas.lookup.has(key))select(atlas.lookup.get(key),true);
 $('quick').scrollLeft=0
}
function reset(){
 dismiss();state=blank();repaint();homeMap();
 $('quick').scrollLeft=0
}
function setSort(order){
 if(order==='score'){
  showFilters(true);return;
 }
 if(order==='station'){
  $('sorting').value=state.order;
  showStationFinder();return;
 }
 state.order=order;
 if(order!=='score')state.w=45;
 if(order!=='near'&&!state.radius)state.near=null;
 repaint(false)
}
function mapToggle(){
 document.body.classList.toggle('showmap');
 resizeMap();updateMobileButton();queueDraw()
}
function startAt(p){
 if(!p)return;
 state=blank();state.near=p;state.order='near';
 repaint(false);
 if(mobile.matches)document.body.classList.remove('showmap');
 updateMobileButton();easeTo(p.x,p.y,Math.min(V.w,V.h)/3.8)
}
function refocusNearby(){
 if(!state.near||state.extent)return;
 if(state.radius){
  easeTo(state.near.x,state.near.y,Math.min(V.w-54,V.h-176)/2.26);return;
 }
 const points=[state.near,...pool.slice(0,4)];
 fit(points,true,Math.min(V.w,V.h)/3.15);
}
function startAtStation(index){
 const st=stations[Number(index)];if(!st)return;
 dismiss();
 state.near=st;state.radius=false;state.order='near';state.w=45;state.extent=false;state.route=null;
 repaint(false);refocusNearby();
 if(mobile.matches)document.body.classList.remove('showmap');
 updateMobileButton()
}
async function copyAddr(){
 const p=selected;if(!p)return;
 const text=[p.native||p.name,p.addr||p.area,cities[p.city].meta.city].filter(Boolean).join(', ');
 try{await navigator.clipboard.writeText(text);notifyUser('Name and address copied')}
 catch(e){
  const x=document.createElement('textarea');x.value=text;document.body.append(x);x.select();
  let copied=false;
  try{copied=document.execCommand('copy')}catch(e){}
  x.remove();if(copied)notifyUser('Name and address copied');
  else dialogView('copy','Copy the address','<p class="copy">'+esc(text)+'</p>')
 }
}
function act(d,k,button,event){
 switch(d){
  case 'city':newCity(k);break;
  case 'cityDialog':showCities();break;
  case 'select':select(atlas.lookup.get(k),Boolean(button.closest('#cluster')),event.detail===0);break;
  case 'close':closeDetail(event.detail===0);break;
  case 'dismiss':dismiss();break;
  case 'mobileView':mapToggle();break;
  case 'viewPoint':{
   const a=selected;
   if(!a)break;
   if(document.body.classList.contains('showmap')){mapToggle();closeDetail();$('row-'+a.key)?.scrollIntoView({block:'center'})}
   else{mapToggle();showDetails(a);focusPin(a)}
   break
  }
  case 'clearSearch':state.query='';repaint(!state.extent&&!state.near);refocusNearby();$('search').focus();break;
  case 'filters':showFilters();break;
  case 'balance':showFilters(true);break;
  case 'findStation':showStationFinder();break;
  case 'fromStation':startAtStation(k);break;
  case 'distanceLimit':{
   if(!state.near)break;
   state.radius=!state.radius;state.extent=false;state.order=state.radius?'rank':'near';state.w=45;
   repaint(false);refocusNearby();break
  }
  case 'reset':reset();break;
  case 'mark':case 'unsave':toggleSaved(getByUID(k));break;
  case 'saved':showSaved();break;
  case 'importSaved':$('readSaved').click();break;
  case 'confirmImport':{
   const added=toImport.filter(p=>!saved.has(p.uid));
   for(const p of added)saved.add(p.uid);
   toImport=[];persist();dismiss();
   calculate();showList(false);
   if(selected)showDetails(selected);
   showSaved(added.length+' '+(added.length===1?'place':'places')+' added. Your existing bookmarks are unchanged.');
   break
  }
  case 'savedHere':{
   dismiss();state=blank();state.onlySaved=true;
   repaint(true);break
  }
  case 'goSaved':{
   const p=getByUID(k);
   if(p)newCity(p.city,p.key);
   break
  }
  case 'normalWeight':$('weight').value='45';$('weight').oninput();break;
  case 'quick':{
   dismiss();if(k==='first')state=blank();state.quick=k;state.route=null;state.group='';
   repaint(false);if(!state.extent){
    if(state.near)refocusNearby();
    else if(state.area||state.query||state.onlySaved)fit();
    else homeMap()
   }
   break
  }
  case 'category':{
   dismiss();state=blank();state.quick=k;repaint(true);break
  }
  case 'remove':{
   if(k==='near')state.radius=false;
   state[k]=blank()[k];if(k==='near'||k==='order'){state.order='rank';state.w=45}
   repaint(false);if(state.near)refocusNearby();else if(!state.extent&&!state.area&&!state.query)homeMap();break
  }
  case 'export':exportCSV(visible);break;
  case 'saveCSV':exportCSV(Array.from(saved).map(getByUID).filter(Boolean));break;
  case 'near':startAt(selected);break;
  case 'top':$('scroll').scrollTop=0;break;
  case 'walks':showWalks();break;
  case 'areas':showAreas();break;
  case 'loose':state.loose=!state.loose;repaint(!state.extent&&!state.near);refocusNearby();break;
  case 'findArea':showAreas(state.query.trim());break;
  case 'route':{
   dismiss();state=blank();state.route=Number(k);
   repaint(true);break
  }
  case 'goto':{const p=atlas.lookup.get(k);if(p)select(p,true,true);break}
  case 'saveRoute':for(const p of pool)saved.add(p.uid);persist();showList(false);notifyUser('All stops saved');break;
  case 'method':showMethod();break;
  case 'credits':showCredits();break;
  case 'legend':showLegend();break;
  case 'copy':copyAddr();break;
  case 'zoomIn':zoomHere(1.6);break;
  case 'zoomOut':zoomHere(1/1.6);break;
  case 'fit':{
   if(state.extent){state.extent=false;repaint(false)}
   closeDetail();fit();break
  }
  case 'homeMap':closeDetail();homeMap();mapChanged();break;
 }
}
document.addEventListener('click',e=>{
 const button=e.target.closest('[data-do]');
 if(button)act(button.dataset.do,button.dataset.key,button,e);
 else if(e.target===$('panel')){
  const r=$('panel').getBoundingClientRect();
  if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dismiss()
 }
});
$('panel').addEventListener('close',()=>{if(!$('panel').open){panelMode='';$('sorting').value=state.order}});
$('search').addEventListener('input',e=>{
 state.query=e.target.value;state.loose=false;
 const onRoute=state.route!=null;state.route=null;
 if(onRoute)state.quick='all';
 repaint(false);if(!state.extent){
  if(state.near)refocusNearby();else if(state.query&&pool.length)fit(pool,true,145);else if(!state.query)homeMap()
 }
});
$('search').addEventListener('keydown',e=>{
 if(e.key==='Enter'&&visible.length===1)select(visible[0],false,true)
});
$('viewOnly').onchange=e=>{state.extent=e.target.checked;repaint(false)};
$('sorting').onchange=e=>setSort(e.target.value);
$('items').onpointerover=e=>{
 if(mobile.matches||selected||e.pointerType!=='mouse')return;
 const li=e.target.closest('.place');
 if(li&&atlas.lookup.get(li.dataset.id)!==hovered){hovered=atlas.lookup.get(li.dataset.id);queueDraw()}
};
$('items').onpointerleave=()=>{hovered=null;queueDraw()};
window.addEventListener('keydown',e=>{
 if($('panel').open)return;
 if(e.key==='Escape'){
  if(!$('cluster').hidden)clearTip();
  else if(selected)closeDetail(true);
  else if(document.activeElement===$('search')&&state.query){state.query='';repaint(false);if(state.near)refocusNearby();else homeMap()}
 }
 if(e.key==='/'&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!['INPUT','SELECT','TEXTAREA'].includes(document.activeElement.tagName)){
  e.preventDefault();document.body.classList.remove('showmap');updateMobileButton();closeDetail();$('search').focus()
 }
});
function loadAddress(){
 const [dest,key]=location.hash.slice(1).split('/');
 newCity(codes.includes(dest)?dest:codes[0],key||null)
}
loadAddress();
$('readSaved').addEventListener('change',readList);
window.addEventListener('hashchange',loadAddress);
new ResizeObserver(()=>{resizeMap();mapChanged()}).observe($('map'));
new ResizeObserver(queueDraw).observe($('details'));
document.fonts.ready.then(queueDraw);
mobile.addEventListener('change',()=>{document.body.classList.remove('showmap');resizeMap();updateMobileButton();if(selected&&!mobile.matches)focusPin(selected)});

