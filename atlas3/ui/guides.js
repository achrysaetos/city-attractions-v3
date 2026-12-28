/* The guide sample is kept separate from admission and ranking. */
const guideChoices={
 overlap:'Also in guides',multi:'At least two publishers',recent:'Guide dated 2024–26',extra:'Outside the top two publishers',alone:'No direct guide match',addition:'Added since the first shortlist'
};
const reachChoices={r5:'Within 5 km',r10:'Within 10 km',r20:'Within 20 km',far:'More than 20 km',near:'Within 800 m of rail'};
function editorialPass(p,k){
 const a=p.guides;
 if(!k)return true;
 if(!a)return false;
 switch(k){
  case 'overlap':return !!a.links.length;
  case 'multi':return a.families>1;
  case 'recent':return a.recent;
  case 'extra':return a.beyond;
  case 'alone':return !a.links.length;
  case 'addition':return a.origin!=='Kept';
 }
 return false
}
function distancePass(p,k){
 if(!k)return true;
 if(k==='near')return p.station!=null&&p.station[1]<=800;
 if(p.range==null)return false;
 if(k==='far')return p.range>20000;
 return p.range<=Number(k.slice(1))*1000
}
function stationName(p){return cities[p.city].meta.origin?.name||''}
function guideQuery(k,v,fn){
 return Object.entries(v).map(([key,text])=>[key,text,all.filter(p=>fn(p,key)).length]).filter(([key,text,n])=>n||key===state[k])
  .map(([key,text,n])=>[key,text+'  ·  '+n])
}
function extraFields(){
 const g=meta.study?`<div class="field wide"><label for="fGuide">Guide coverage</label><select id="fGuide">${options([['','All places'],...guideQuery('guide',guideChoices,editorialPass)],state.guide)}</select></div>`:'';
 const range=meta.origin?`<div class="field wide"><label for="fReach">Distance from ${esc(meta.origin.name)} station</label><select id="fReach">${options([['','Any distance'],...guideQuery('reach',reachChoices,distancePass)],state.reach)}</select><p class="small">Distances are straight lines from the station to each pin. The rail option uses the station nearest the pin.</p></div>`:'';
 return g+range
}
function guideLine(p){
 const g=p.guides,m=[];
 if(g){
  if(g.links.length){
   m.push('<span class="linkCount">'+esc(g.links.length)+(g.links.length===1?' guide':' guides')+(g.families>1?' · '+g.families+' publishers':'')+'</span>');
  }else m.push('<span>No direct guide match</span>');
 }
 if(p.range>20000||state.reach&&state.reach!=='near'&&p.range!=null)m.push(`<span class="outDist">${esc(lengthText(p.range))} from ${esc(stationName(p))}</span>`);
 if(state.reach==='near'&&p.station)m.push(`<span class="outDist">${esc(lengthText(p.station[1]))} to rail</span>`);
 return m.length?`<div class="guideLine" title="Guide counts are for this sample. Distances are straight lines.">${m.join('')}</div>`:''
}
function whereFrom(p){
 const a=cities[p.city].meta.origin;
 if(!a||p.range==null)return '';
 return `<div class="fact rangeFact">${ico('target',15)}<div>${esc(lengthText(p.range))} from ${outbound(a.name+' station',a.url)} in a straight line</div></div>`
}
function guideDetail(p){
 const links=p.guides;
 if(!links)return '';
 const b=cities[p.city].meta.study,entries=links.links,how=links.because?`<p><b>What changed.</b> ${esc(links.because)}</p>`:'';
 const match=entries.length>0;
 const clip=(s,n)=>s.length>n?s.slice(0,n-1).trim()+'…':s;
 const title=match?`${entries.length} guide${entries.length===1?'':'s'} · ${links.families} publisher${links.families===1?'':'s'}`:'No direct guide match';
 const intro=match?`These articles recommend this specific visit. Related sites and other branches are excluded. Publishers with shared ownership or authorship are grouped where identified.`:`We found no exact recommendation among the ${fmt(b.total)} guides surveyed. This place passed the same review and visitor tests as the rest. A match may still exist under a different name.`;
 const item=i=>{
  const x=b.register[i],date=(x.modified||x.published||'').slice(0,10);
  const caption=[x.publisher,x.language,date].filter(Boolean).map(esc).join(' · ');
  return `<li lang="${esc(x.language)}"><span>${caption}</span>${outbound(clip(x.title,160),x.url)}${links.body[i]?'<p>'+esc(links.body[i])+'</p>':''}</li>`
 };
 const extra=entries.length>3?`<details class="restGuides"><summary>${entries.length-3} more ${entries.length===4?'article':'articles'}</summary><ul>${entries.slice(3).map(item).join('')}</ul></details>`:'';
 return `<details class="more links"><summary>${title}</summary><p>${intro}</p>${how}${match?'<ul>'+entries.slice(0,3).map(item).join('')+'</ul>':''}${extra}</details>`
}
function guideMethod(){
 const s=meta.study;
 if(!s)return '';
 return `<h3>Two ways to find a place</h3>
 <p>We compared the first shortlist with a separately collected sample of ${fmt(s.total)} guides and lists from ${fmt(s.families)} publisher groups. We checked exact names, aliases, branches and significant omissions. New leads had to pass the same visitor and review tests.</p>
 <p>In ${esc(meta.city)}, ${fmt(s.overlap)} of ${fmt(all.length)} current picks have a direct guide match. ${fmt(s.multi)} appear in at least two publisher groups. If we leave out the two most sampled groups, ${esc(s.publishers.join(' and '))}, ${fmt(s.common)} still have a match.</p>
 <p>Guides contribute no points. Coverage varies by language, subject and publisher. A “No direct guide match” label refers to our article sample and can include places checked via other sources. Older articles may contain outdated directions.</p>`
}
function guideCSV(p){
 const ref=cities[p.city].meta,a=p.guides;
 return [ref.origin?.name,p.range,a?.links.length,a?.families,a?.origin,a?.because,a?.links.map(i=>ref.study.register[i].url).join(' | ')]
}
function activityPanel(p){
 const a=p.activity;
 if(!a)return '';
 return `<div class="onthis extraAction"><b>${esc(a.title)}</b><p>${esc(a.note)}</p>
 ${a.links.map(q=>`<div class="srow">${outbound(q.source,q.url)}<span>${printedStars(q.rating)} ★ · ${esc(countText(q))} reviews</span></div>`).join('')}</div>`
}
