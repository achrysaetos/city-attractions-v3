function showStationFinder(){
 const matches=[],base=state.radius?all.filter(p=>passesFilters(p,true)):pool;
 for(const s of stations){
  let n=0,closest=Infinity,local=null;
  for(const p of base){
   const gap=dist(s,p);
   if(gap<=1000)n++;
   if(gap<closest){closest=gap;local=p}
  }
  matches.push({s,n,closest,local});
 }
 matches.sort((a,b)=>b.n-a.n||a.closest-b.closest||a.s.name.localeCompare(b.s.name,'en'));
 const combined=[];
 for(const m of matches){
  const key=norm(m.s.name).replace(/ /g,'');
  if(!combined.some(o=>o.key===key&&dist(o.s,m.s)<650))combined.push({...m,key})
 }
 dialogView('rail','Near a rail station',`<div class="railPick"><label for="railFind">Station name or area in ${esc(meta.city)}</label><div class="railSearch">${ico('search',19)}<input type="search" placeholder="Search in English or the local language" id="railFind" autocomplete="off" spellcheck="false"></div></div>
 <p class="small railHint">Choose a stop to sort the current list by distance. Counts show places within 1 km in a straight line. Nearby platforms with the same name are grouped. Check services and exits before travel.</p>
 <div id="railOptions"></div>`);
 const field=$('railFind');
 function update(){
  const key=norm(field.value).replace(/\bstation\b/g,'').replace(/[\s站駅]+$/g,'').replace(/ /g,'');
  const subset=key?combined.filter(o=>o.s.search.includes(key)):[...combined];
  if(key)subset.sort((a,b)=>weight(b)-weight(a));
  function weight(o){return (o.key===key?4:o.key.startsWith(key)?3:o.key.includes(key)?2:0)+(norm(o.s.native).includes(key)?1:0)}
  const pending=subset.slice(0,key?36:12);
  const remaining=subset.length-pending.length;
  $('railOptions').innerHTML=pending.length?pending.map(({s,n,closest,local})=>{
   let sub=s.native?.replace(s.name,'').trim();
   const lead=local&&closest<2500?' · '+lengthText(closest)+' to '+local.name:'';
   return `<button class="choice railChoice" data-do="fromStation" data-key="${s.index}"><span class="choiceicon">${ico('train',19)}</span><span><b>${esc(s.name)}</b> ${sub&&norm(sub)!==norm(s.name)?'<em>'+esc(sub)+'</em>':''}<span class="sub">${esc(s.area+lead)}</span></span><span class="push" title="Places within 1 km">${n} ${ico('right',15)}</span></button>`
  }).join('')+(remaining?`<p class="small railHint">${key?'Refine your search for more stops.':'Showing stations with the most matches. Search for any mapped stop.'}</p>`:''):'<p class="railHint">No mapped station found. Try a shorter name.</p>';
 }
 field.oninput=()=>{update();$('panel').scrollTop=0};
 field.onkeydown=e=>{
  if(e.key==='Enter'&&!e.isComposing){
   e.preventDefault();
   $('railOptions').querySelector('button')?.click();
  }
 };
 update();field.focus({preventScroll:true})
}
