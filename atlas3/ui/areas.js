/* Neighbourhoods with no separate rank. Each links to a walk the reader can use. */
function areaMatches(query,allNotes=meta.contexts||[]){
 const q=norm(query),tight=q.replace(/ /g,'');
 if(!tight)return allNotes;
 const match=[];
 for(const a of allNotes){
  const terms=[a.name,a.local,...a.extra,...(atlas.words?.['@'+a.k]||[])].map(f=>norm(f).replace(/ /g,''));
  const score=terms.includes(tight)?4:terms.some(f=>f.startsWith(tight))?3:terms.some(f=>f.includes(tight))?2:q.split(' ').every(t=>terms.some(f=>f.includes(t)))?1:0;
  if(score)match.push({a,score})
 }
 return match.sort((x,y)=>y.score-x.score).map(o=>o.a)
}
function searchLink(){
 if(!state.query||!queryParts(state.query).others)return '';
 return `<button class="areaLink areaStrip matchType" data-do="loose">${ico('search',14)}<span>${state.loose?'All words':'Exact phrase'}</span><b>${state.loose?'Use exact phrase':'Allow separate words'}</b></button>`
}
function contextLink(compact=false){
 const opts=meta.contexts;
 if(!opts?.length)return '';
 if(!compact)return `<button class="areaLink" data-do="areas">${ico('A',17)}<span>Find a neighbourhood along a walk</span>${ico('right',16)}</button>`;
 const q=norm(state.query);
 if(!q&&state.quick==='A')return `<button class="areaLink areaStrip" data-do="areas">${ico('walk',17)}<span>${opts.length} more areas covered by walks</span>${ico('right',16)}</button>`;
 if(!q||q.replace(/ /g,'').length<(/[\u3000-\u9FFF]/.test(q)?2:3))return '';
 const matched=areaMatches(q);
 if(!matched.length)return '';
 const first=matched[0];
 const title=matched.length===1?first.name+' · no separate rank':matched.length+' area notes for “'+state.query.trim()+'”';
 return `<button class="areaLink areaStrip" data-do="findArea">${ico('walk',18)}<span><b>${esc(title)}</b><small>${matched.length>1?'See nearby walks':esc('See '+first.walks.length+' related '+(first.walks.length===1?'walk':'walks')+' and guide sources')}</small></span>${ico('right',16)}</button>`
}
function areaNote(a,expand=false){
 const why={'Other guide lead':'No precise review match','Review threshold':'Below the review threshold','Visitor test':'No separate visit','Unconfirmed pin':'No confirmed visit point'}[a.group]||'Outside the shortlist';
 const card=`<div class="areaWalks">${a.walks.map(i=>`<button data-do="route" data-key="${i}">${ico('walk',15)}<span>${esc(meta.routes[i].title)}</span>${ico('right',14)}</button>`).join('')}</div>`;
 const info=a.url&&a.rating?`<span class="areaRating">${outbound(a.source+' · '+printedStars(a.rating)+' from '+a.count,a.url)}</span>`:'';
 const sources=a.links.map(i=>{const q=meta.study.register[i];return `<li>${outbound(q.publisher+' · '+q.title,q.url)}</li>`}).join('');
 return `<details class="areaNote" ${expand?'open':''}><summary><span>${esc(a.name)}</span><em>${esc(a.local)}</em></summary>
 <p>${esc(a.note)}</p>${card}<details class="areaSources"><summary>${esc(why)} · ${a.n} ${a.n===1?'publisher':'publishers'}</summary>
 <p>${esc(a.reason)} ${info}</p><ul>${sources}</ul></details></details>`
}
function showAreas(filter=''){
 dialogView('areas','Areas along the walks',`<div class="copy"><p>These names appear in guides to ${esc(meta.city)}. Each has a walk through it or nearby. Only the stops have ranks. Open a note for the route, the reason and the sources.</p></div>
 <div class="railSearch">${ico('search',17)}<input type="search" id="contextQuery" aria-label="Find an area along a walk" value="${esc(filter)}" placeholder="Search in English or the local language" autocomplete="off"></div>
 <div id="areaNotes"></div><div class="dialogFoot"><button data-do="walks" class="textlink">${ico('walk',17)} All walks in ${esc(meta.city)}</button></div>`);
 const field=$('contextQuery');
 function drawAreas(){
  const a=areaMatches(field.value);
  $('areaNotes').innerHTML=a.length?a.map((q,j)=>areaNote(q,j===0&&Boolean(field.value.trim()))).join(''):`<p class="railHint">No match in the walk notes. Try a shorter name, or search the ranked list.</p>`
 }
 drawAreas();field.oninput=drawAreas
}
