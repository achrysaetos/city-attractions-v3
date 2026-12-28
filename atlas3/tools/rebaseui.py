from pathlib import Path
old=Path('../atlas2/app')
def source(n):return(old/n).read_text()
def output(n,s):Path('ui',n).write_text(s)
def snippet(a,k,v):return a[a.index(k):a.index(v,a.index(k))]
a=source('core.js')
d=a[:a.index('const score=')]
d=d.replace('cities,groups,sources,layers,tests','cities,groups,sources,layers,policy,grades,descriptions')
d=d.replace(snippet(d,'const colors','const cn'),"const colors={A:'#087368',S:'#3f5a9c',F:'#b34528',R:'#875d18',E:'#844390'};\n")
d=d.replace('const artists={',"""const artists={
 all:'<rect x="3" y="3" width="7" height="7" rx="1.3"/><rect x="14" y="3" width="7" height="7" rx="1.3"/><rect x="3" y="14" width="7" height="7" rx="1.3"/><rect x="14" y="14" width="7" height="7" rx="1.3"/>',
 A:'<path d="M3 6.5 9 4l6 2.5 6-2.5v14l-6 2.5-6-2.5-6 2.5ZM9 4v14m6-11.5v14"/>',
 S:'<path d="M2 9 12 3l10 6H2Zm2 9h16M2 21h20M6 9v9m4-9v9m4-9v9m4-9v9"/>',
 F:'<path d="M4 3v5c0 4 6 4 6 0V3m-3 0v18M19 3v18m0-18c-3.2 1-5 4.8-5 10h5"/>',
 R:'<path d="M4 7h16l1 14H3L4 7Zm5 3V6c0-5 6-5 6 0v4"/>',
 E:'<path d="M3 5h18v5a2 2 0 0 0 0 4v5H3v-5a2 2 0 0 0 0-4V5Zm12 0v2m0 4v2m0 4v2M9 10h1v4H9z"/>',""")
d+="""
const customScore=(p,w)=>Number(((90-w)*p.parts[0]+w*p.parts[1]+p.parts[2]).toFixed(8));
const compareAt=(a,b,w)=>(b.grade==='22')-(a.grade==='22')||customScore(b,w)-customScore(a,w)||b.reviews-a.reviews||b.avg-a.avg||a.key.localeCompare(b.key,'en');
const positionAt=(p,w)=>p.positions[String(w)]||[...all].sort((a,b)=>compareAt(a,b,w)).indexOf(p)+1;
function urlFor(p,amap=false){return amap?p.map:p.google}
const memoryKey='city-atlas.26.12.v3';\n"""
d+=snippet(a,'let saved=new','function passesFilters').replace('w:.15','w:45').replace("test:'',guard","test:'',band:'',guard")
d=d.replace('p.alias,p.addr,p.note,p.why,p.reason,p.area','...p.aliases,p.addr,p.tag,p.note,p.why,p.priority,p.area,...p.walks.map(i=>source.meta.routes[i].title)')
d+=snippet(a,'function passesFilters'," if(state.evidence==='broad'")
d+="""
 if(state.evidence==='agree'&&p.m<2)return false;
 if(state.evidence==='check'&&!p.different)return false;
 if(state.evidence==='single'&&p.proof.length!==1)return false;
 if(state.evidence==='multi'&&p.proof.length<2)return false;
 if(state.evidence==='stable'&&!p.stable)return false;
 if(state.test&&p.grade!==state.test)return false;
 if(state.band&&!p.bands.includes(state.band))return false;
 if(state.guard==='sensitive'&&!p.tick.length)return false;
 if(state.guard==='resilient'&&p.tick.length)return false;
 if(state.guard==='certain'&&(!p.stable||p.different||p.tick.length||p.m<2))return false;
 if(state.guard==='less'&&p.smaller)return false;
 if(state.guard==='close'&&!p.tight)return false;
 if(state.quick==='first'&&p.grade!=='22')return false;
 if(!['first','all'].includes(state.quick)&&p.group!==state.quick)return false;
"""
d+=snippet(a,' if(state.group&&p.group','function infoLine(').replace('positionAt(a,state.w)-positionAt(b,state.w)','compareAt(a,b,state.w)')
d+="""
function infoLine(p){
 return `<div class="meta" style="--cat:${colors[p.group]}"><span class="cat">${ico(p.group,14)} ${esc(groups[p.group])}</span><span class="sep">·</span><span>${esc(p.tag)}</span><span class="sep">·</span>${esc(p.area)}</div>`;
}
function stats(p,details=false){
 const key=p.proof[0].type;
 const title=sources[key]||p.proof[0].source;
 const other=state.order==='score'?'Trial #'+positionAt(p,state.w):state.near?esc(lengthText(dist(p,state.near))):'';
 return `<div class="ratings"><b class="rating">${ico('star',15,true)}${p.rating.toFixed(1)}</b><span>${esc(countText(p))} reviews</span><span class="sep">·</span><span class="source">${esc(title)}</span>${p.proof.length>1?`<span class="combined" title="Combined rating across ${p.proof.length} platforms">${p.avg.toFixed(2)} combined</span>`:'<span class="one">One platform</span>'}${p.different&&!details?'<span class="diffFlag" title="Platform ratings differ by at least 0.4 stars">Ratings vary</span>':''}${other&&!details?' <span class="distance">'+other+'</span>':''}</div>`;
}
"""
d+=a[a.index('function bookmark('):]
output('core.js',d)
a=source('actions.js').replace('state.w=.15','state.w=45').replace("$('weight').value='.15'","$('weight').value='45'")
a=a.replace("case 'category':{","case 'category':{").replace("state=blank();state.group=k;","state=blank();state.quick=k;")
a=a.replace("case 'saveRoute':","case 'goto':{const p=atlas.lookup.get(k);if(p)select(p,true,true);break}\n  case 'saveRoute':")
a=a.replace("state.quick=k;state.route=null;state.group='';state.onlySaved=false;","if(k==='first')state=blank();state.quick=k;state.route=null;state.group='';")
a=a.replace("else if(state.area||state.query)fit();","else if(state.area||state.query||state.onlySaved)fit();")
output('actions.js',a)
out=source('base.html').replace('Nine destinations','Nine cities, five ways to explore').replace('Search names, areas or food','Search a place, dish or district').replace('City Atlas</div>','City Atlas</div>')
output('base.html',out)

a=source('views.js')
d="""const lens={agree:'Two qualifying platforms',multi:'Two or more platforms',stable:'Passes if any one platform is omitted',single:'Only one platform',check:'Difference of at least 0.4 stars'};
const guards={certain:'Strongest support',resilient:'Passes after a 0.1-star drop',sensitive:'Sensitive to a 0.1-star drop',close:'Within 0.05 of a rating cutoff',less:'Passes with 20% fewer reviews'};
"""
d+=snippet(a,'function setHeader',' const data=').replace("+'Outings'", "+'Walks'")
d+="""
 const data=[['all','All'],...Object.entries(groups)];
 $('quick').innerHTML=data.map(([k,v])=>{
  const selected=k===state.quick&&state.route==null;
  const n=k==='all'?all.length:(meta.distribution[k]||0);
  return `<button style="--tone:${colors[k]||'#143e3b'}" class="chip ${selected?'on':''}" data-do="quick" data-key="${k}" aria-pressed="${selected}" aria-label="${esc(v)} · ${n} places"> <span class="chipLine">${ico(k,16)}<span>${n}</span></span><span class="cap">${esc(v)}</span></button>`
 }).join('');
"""
d+=snippet(a,' const applied=[];',"}else if(state.order==='score'){").replace("if(state.test)applied.push(['test',tests[state.test]]);","if(state.test)applied.push(['test',grades[state.test]]);\n if(state.band)applied.push(['band',state.band]);\n if(state.quick==='first')applied.push(['quick','Signature visits']);").replace("'Balance +'+state.w.toFixed(2)","'Review volume '+state.w+' / 90'").replace("const onRoute=state.route!=null;","const onRoute=state.route!=null;")
d+="""
 }else if(state.order==='score'){
  special=`<div class="banner">Your balance gives ${90-state.w} points to ratings and ${state.w} to volume. The large numbers show the published city rank. The priority groups stay in place.</div>`
 }else if(state.quick==='first'){
  special=`<div class="banner">Signature visits have the highest marks for both distinctiveness and payoff. Numbers show city rank.</div>`
 }
"""
d+=snippet(a," $('special').innerHTML=",' const proof=p.proof')
d+="""
 const proof=p.proof[0],hasAmap=p.map!==p.google;
 const words='No. '+pad(p.rank)+' in '+meta.city;
 const chosen=state.order==='score'?state.w:45;
 const trials=[...new Set([20,45,70,chosen])].sort((a,b)=>a-b);
 const comparison=trials.map(w=>`<div class="wCase ${w===chosen?'current':''}"><span>${90-w} / ${w}</span><b>#${fmt(positionAt(p,w))}</b></div>`).join('');
 const low=[...p.proof].sort((a,b)=>a.rating-b.rating)[0];
 const caution=p.different?`<div class="caution"><b>Ratings vary.</b> The lowest is ${low.rating.toFixed(1)} from ${esc(countText(low))} ${low.reviews===1?'review':'reviews'} on ${outbound(low.source,low.url)}.</div>`:'';
"""
d+=snippet(a,' const moreInfo=p.site',' <details class="more">').replace('p.reason','p.priority').replace('<p class="abstract">${esc(p.note)}</p>', '<p class="abstract">${esc(p.note)}</p>')
d+="""
 ${p.walks.length?`<div class="via">${p.walks.map(i=>`<button class="textlink" data-do="route" data-key="${i}">${ico('walk',15)} ${esc(meta.routes[i].title)} ${ico('right',15)}</button>`).join('')}</div>`:''}
 <details class="more"><summary>Evidence · ${p.proof.length} ${p.proof.length===1?'platform':'platforms'} · #${p.cr} in ${esc(groups[p.group])}</summary>
 ${p.proof.map(q=>`<div class="listed"><div class="srow">${outbound(q.source,q.url)}<b>${q.rating.toFixed(1)} ★ · ${esc(countText(q))}</b></div><div>${esc(q.listing)} · ${esc(q.date)}${q.modified?' · Page updated '+esc(q.modified):''}${q.listpage!==q.url?' · '+outbound('Index',q.listpage):''}</div></div>`).join('')}
 <p>${p.proof.some(q=>q.rounded)?'≈ marks an abbreviated count. ':''}${p.proof.length===1?'Only one platform was available.':p.stable?'Passes even if any one platform is removed.':'Would fall below the threshold without '+esc(p.proof.filter(q=>p.loss.includes(q.key)).map(q=>q.source).join(' or '))+'.'}</p>
 <p><b>Qualifying ${p.bands.length>1?'paths':'path'}</b> · ${p.bands.join(' · ')}</p>
 <p>${esc(descriptions[p.group])}</p>
 <div class="scoreMath"><div>Combined rating <b>${p.avg.toFixed(3)}</b></div><div>Adjusted for sample size <b>${p.adj.toFixed(3)}</b></div><div>Rating <b>${(45*p.parts[0]).toFixed(1)} / 45</b></div><div>Review volume <b>${(45*p.parts[1]).toFixed(1)} / 45</b></div><div>Supporting platforms <b>${p.parts[2]} / 10</b></div><div>Evidence index <b>${p.score.toFixed(2)} / 100</b></div></div>
 <p>${p.tick.length?'Would miss the cut after a 0.1-star drop on '+esc(p.proof.filter(a=>p.tick.includes(a.key)).map(a=>a.source).join(' or '))+'.':'Passes if any one rating drops by 0.1 star.'} ${p.roundrisk?'Rounding in the review count could change the decision. ':''}<button class="textlink" data-do="method">How the test works</button></p>
 <div class="checkWeight"><b>Rank as rating and volume weights change</b>
 <div class="wCases">${comparison}</div>
 Rating points / volume points. The order changes within each priority group. <button data-do="balance" class="textlink">Adjust balance</button></div>
 <p>${p.lat.toFixed(5)}, ${p.lon.toFixed(5)} · ${p.pinSource?outbound('Pin source',p.pinSource):'Approximate pin'}${hasAmap?' · '+outbound('Google Maps',urlFor(p)):''}</p>
 </details>`;
 modal.hidden=false;modal.scrollTop=0;
}
"""
d+=snippet(a,'function dialogView','function showMethod')
output('views.js',d)
d+="""
function showMethod(){
 const ref=meta.b;
 const tables=Object.entries(groups).map(([k,n])=>{
  const cuts=Object.entries(policy.bands[k]).map(([id,[minimum,factor,leader,combined]])=>`<tr><td>${id}</td><td>${fmt(Math.max(minimum,Math.ceil(factor*ref-1e-9)))}</td><td>${leader.toFixed(1)}</td><td>${combined.toFixed(2)}</td></tr>`).join('');
  return `<details class="threshold" ${k===state.quick?'open':''}><summary style="color:${colors[k]}">${esc(n)} · ${meta.distribution[k]||0}</summary><p>${esc(descriptions[k])}</p><table><thead><tr><th>Path</th><th>Reviews</th><th>Lead ★</th><th>Combined</th></tr></thead><tbody>${cuts}</tbody></table><p class="small">Agreement needs two platforms at ${policy.agreement[k].toFixed(1)} or better with 100 or more reviews each.</p></details>`
 }).join('');
 dialogView('method','How a place earns a spot',`<div class="copy">
 <p>Each visit has to be popular, well reviewed and worth making time for. We count it once, by the main reason to go. Every city has a ceiling of 500. No city or category has a minimum.</p>
 <h3>The five tests in ${esc(meta.city)}</h3>
 <p>The largest review count and its matching rating lead. Combined stars give each platform a weight equal to the square root of its review count. Multiple directories carrying one platform count once. Counts stay separate.</p>
 <p>Expand a category for its minimums. Passing any row meets the numerical test. The review minimums reflect a reference of ${fmt(ref)} reviews for ${esc(meta.city)}, set before selection.</p>
 ${tables}
 <p>A rating below 3.5 with 100 or more reviews blocks admission. So does a rating below 3.9 with at least 100 reviews and at least a quarter of the leading count.</p>
 <h3>Worth a detour?</h3><p>Distinctiveness and payoff each earn 0, 1 or 2. A place needs a 2 on one measure and at least a 1 on the other. Signature visits score 2 on both and come first. A rare experience with a narrower audience and an excellent all-round stop with alternatives share the next group.</p>
 <p><button class="textlink" data-do="quick" data-key="first">${ico('first',15)} Show signature visits</button></p>
 <h3>How order works</h3>
 <p>Within each group, up to 45 points come from ratings adjusted towards 4.0 with 80 prior reviews. Up to 45 come from review volume on a logarithmic scale. A qualifying platform adds 5 points, up to 10. The audit shows the exact formulas and rejected candidates.</p>
 <p>Use Filters to change the balance, explore sensitive cases or require corroboration. Place numbers keep the published rank. Reviews describe a captured audience. They do not measure visits directly.</p>
 <h3>What can still be missing</h3>
 <p>Unrated neighborhoods, small shops, individual stalls, new venues and workshops with scattered reviews are easy to miss. Crowded landmarks, heavily promoted activities and outlets that benefit from a famous parent can look stronger than they are.</p>
 <p>Public listings were checked in December 2026. Branches, schedules and access can change. Check before departure. Your lists stay in this browser. Export a CSV for safekeeping.</p>
 </div><div class="dialogFoot"><button class="textlink" data-do="credits">Sources and credits</button><button class="primary" data-do="filters">Filters ${ico('right',15)}</button></div>`);
}
"""
d+=snippet(a,'function showCredits','function showFilters').replace("Outings in ","Walks in ").replace("Explore first-visit picks","Explore signature visits").replace('outing selections','walks').replace('Choose a destination','Choose a city').replace('Use Source on any place to inspect its listing.','Use Source on any place to inspect the leading listing.').replace("outbound('Ctrip','https://you.ctrip.com/')}", "outbound('Ctrip','https://you.ctrip.com/')} · ${outbound('Trip.com','https://www.trip.com/')}")
q=snippet(a,'function showFilters',' <p class="small"><b>Strongest support')
q=q.replace('0,4.3,4.4','0,4.1,4.2,4.3,4.4')
q=q.replace('for="fArea">Area','for="fArea">District or municipality').replace('All areas','All districts').replace('],state.group)',"],state.quick in groups?state.quick:'')")
q=q.replace('Reason to go','Priority').replace('All reasons','All priorities').replace('entries(tests)','entries(grades)').replace('p.test===k','p.grade===k').replace('],state.test)',"],state.quick==='first'?'22':state.test)").replace(".filter(([k])=>k!=='tiny'||meta.tinyFlip)",'')
q=q.replace(' <div class="field wide"><label for="fEvidence">',""" <div class="field wide"><label for="fBand">Numerical path</label><select id="fBand">${options([['','Any qualifying path'],...Object.keys(policy.bands.A).map(k=>[k,k+'  ·  '+countOf(p=>p.bands.includes(k))])],state.band)}</select></div>
 <div class="field wide"><label for="fEvidence">""")
d+=q
d+="""
 <p class="small"><b>Strongest support</b> requires two qualifying platforms within a 0.4-star spread and a pass after removing any one platform or lowering one rating by 0.1 star. <button type="button" data-do="method" class="textlink">Full method</button></p>
 <label class="check"><input type="checkbox" id="fSaved" ${state.onlySaved?'checked':''}>Only saved places in ${esc(meta.city)}</label>
 <div class="field"><div class="rowFlex"><label for="weight">Rating / volume points</label><output for="weight" id="wvalue"></output></div>
 <input id="weight" type="range" min="0" max="90" step="5" value="${state.w}">
 <div class="rowFlex small"><span>Favor ratings</span><button type="button" data-do="normalWeight" class="textlink">Default 45 / 45</button><span>Favor volume</span></div></div>
 <p id="weightImpact" class="small" aria-live="polite"></p>
 <div class="dialogFoot"><button class="textlink" type="button" data-do="reset">Clear all</button><button type="submit" class="primary">Show results</button></div></form>`);
 $('weight').oninput=()=>{
  const w=Number($('weight').value);$('wvalue').textContent=(90-w)+' / '+w;
  const n=[...all].sort((a,b)=>compareAt(a,b,w)).slice(0,20).filter(p=>p.rank<=20).length;
  $('weightImpact').textContent=w===45?'Published weights. The remaining 10 points reflect support across platforms.':n+' of the published top 20 stay in the top 20. Only order changes within the two priority groups.';
 };
 $('weight').oninput();
 if(custom){$('weight').focus();$('weight').scrollIntoView({block:'center'})}
 $('settings').onsubmit=e=>{
  e.preventDefault();
  const w=Number($('weight').value);
  if(w!==state.w||state.order==='score'||custom){state.order=w===45?'rank':'score';if(!state.radius)state.near=null}
  state.w=w;state.route=null;
  state.area=$('fArea').value;state.quick=$('fGroup').value||'all';state.group='';state.rating=Number($('fRating').value);state.reviews=Number($('fReviews').value);
  state.evidence=$('fEvidence').value;state.onlySaved=$('fSaved').checked;state.test=$('fTest').value;state.guard=$('fGuard').value;state.band=$('fBand').value;
  dismiss();repaint(!state.extent&&!state.near);if(!state.extent)refocusNearby()
 }
}
"""
d+=snippet(a,'let toImport','function exportCSV').replace('[cdtw]','[a-z]').replace('[a-z]\\\\d+','[a-z][A-Za-z0-9_]+')
d+="""
function exportCSV(rows){
 if(!rows.length){notifyUser('No results to download');return}
 const h=['Atlas ID','City','City rank','Category rank','Category','Specialty','Priority','Name','Local name','District','Why go','Visit tip','Leading stars','Reviews','Approximate count','Combined stars','Numerical paths','Evidence index','Address','Latitude','Longitude','Map','Visitor information','Nearby rail','Straight-line metres','Reviewing platform','Evidence link','All rating sources','Outing'];
 const data=[h,...rows.map(p=>[p.uid,p.cityname,p.rank,p.cr,p.category,p.tag,p.priority,p.name,p.native,p.area,p.why,p.note,p.rating.toFixed(1),p.reviews,p.rounded?'Yes':'No',p.avg.toFixed(6),p.bands.join(' / '),p.score.toFixed(5),p.addr,p.lat,p.lon,p.map,p.site,p.station?.[0],p.station?.[1],p.proof[0].source,p.proof[0].url,p.proof.map(q=>q.source+' '+q.rating+' ('+countText(q)+') '+q.url).join(' | '),p.walks.map(i=>cities[p.city].meta.routes[i].title).join(' / ')])];
"""
d+=a[a.index(' const field=x=>'):]
output('views.js',d)
