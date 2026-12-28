const lens={agree:'Two qualifying platforms',multi:'Two or more platforms',stable:'Passes if any one platform is omitted',single:'Only one platform',check:'Difference of at least 0.4 stars'};
const guards={certain:'Strongest support',resilient:'Passes after a 0.1-star drop',sensitive:'Sensitive to a 0.1-star drop',close:'Within 0.05 of a rating cutoff',less:'Passes with 20% fewer reviews',variant:'A second reading changes the result',date:'Check specific dates'};
function setHeader(){
 $('citytabs').innerHTML=codes.map(k=>`<button data-do="city" data-key="${k}" class="${k===code?'on':''}" ${k===code?'aria-current="page"':''}>${esc(cities[k].meta.city)}</button>`).join('');
 $('cityPicker').innerHTML=esc(meta.city)+ico('down',15);
 $('hCity').textContent=meta.city;$('native').textContent=meta.local===meta.city?'':meta.local;
 $('native').setAttribute('lang',['ty','ky','os'].includes(code)?'ja':code==='tw'||code==='hk'?'zh-Hant':'zh');
 $('context').innerHTML=`<span>${all.filter(p=>p.rank).length} places</span><span>${meta.areas} ${esc(meta.labels)}</span><span class="contextDate">Dec 2026</span>`;
 $('aboutButton').innerHTML=ico('info',19)+'<span class="word">Method</span>';
 $('walkButton').innerHTML=ico('walk',17)+'Walks';
 $('walkButton').hidden=!meta.routes.length;
 $('glass').innerHTML=ico('search',18);
 $('sortIcon').innerHTML=ico('sort',15);
 $('export').innerHTML=ico('save',17);
 $('legend').innerHTML=ico('layers',16)+'Map key';
 document.querySelector('[data-do="fit"]').innerHTML=ico('fit',19);
 document.querySelector('[data-do="homeMap"]').innerHTML=ico('target',20);
 document.title=meta.city+' · City Atlas';
 syncSaved()
}
function syncSaved(){
 $('savedTop').innerHTML=ico('mark',17,saved.size>0)+'<span class="word">Saved</span><b>'+saved.size+'</b>';
 $('savedTop').setAttribute('aria-label','Saved places, '+saved.size);
}
function quickControls(){

 const data=[['all','All'],...Object.entries(groups)];
 $('quick').innerHTML=data.map(([k,v])=>{
  const selected=k===state.quick&&state.route==null;
  const n=k==='all'?all.length:(meta.distribution[k]||0);
  return `<button style="--tone:${colors[k]||'#143e3b'}" class="chip ${selected?'on':''}" data-do="quick" data-key="${k}" aria-pressed="${selected}" aria-label="${esc(v)} · ${n} places"> <span class="chipLine">${ico(k,16)}<span>${n}</span></span><span class="cap">${esc(v)}</span></button>`
 }).join('');
 const applied=[];
 if(state.area)applied.push(['area',state.area]);
 if(state.group)applied.push(['group',groups[state.group]]);
 if(state.rating)applied.push(['rating','★ '+state.rating.toFixed(1)+'+']);
 if(state.reviews)applied.push(['reviews',fmt(state.reviews)+'+ reviews']);
 if(state.evidence)applied.push(['evidence',lens[state.evidence]]);
 if(state.test)applied.push(['test',grades[state.test]]);
 if(state.band)applied.push(['band',state.band]);
 if(state.quick==='first')applied.push(['quick','Signature visits']);
 if(state.guide)applied.push(['guide',guideChoices[state.guide]]);
 if(state.reach)applied.push(['reach',reachChoices[state.reach]+(state.reach==='near'?'':' of '+meta.origin.name)]);
 if(state.guard)applied.push(['guard',guards[state.guard]]);
 if(state.onlySaved)applied.push(['onlySaved','Saved here']);
 const count=applied.length;
 if(state.extent)applied.push(['extent','Map area']);
 if(state.near)applied.push(['near',(state.radius?'1 km from ':'From ')+state.near.name]);
 if(state.order==='score')applied.push(['order','Review volume '+state.w+' / 90']);
 $('applied').hidden=applied.length===0;
 $('applied').innerHTML=applied.map(([k,t])=>`<button data-do="remove" data-key="${k}">${esc(t)} ${ico('close',12)}</button>`).join('')+'<button class="clear" data-do="reset">Clear all</button>';
 $('filterButton').innerHTML=ico('tune',17)+`<span class="hideTiny">Filters</span>${count?' ('+count+')':''}`;
 $('filterButton').classList.toggle('active',Boolean(count));
 $('search').value=state.query;
 $('clearSearch').hidden=!state.query;$('viewOnly').checked=state.extent;
 $('viewOnlyLabel').hidden=state.route!=null;
 const sort=$('sorting');
 const current=sort.querySelector('[value=near]');
 current.disabled=current.hidden=!state.near;
 sort.value=state.order;
 $('sortMatch').textContent=sort.selectedOptions[0]?.textContent||'Sort';
 sort.parentElement.hidden=state.route!=null;
 updateMobileButton();
}
function updateMobileButton(){
 $('switchView').innerHTML=document.body.classList.contains('showmap')?ico('list',17)+'List · '+visible.length:ico('map',17)+'Map · '+visible.length
}
function placeCard(p,index){
 const num=p.rank?pad(p.rank):'•';
 const onRoute=state.route!=null;
 return `<li class="place${selected===p?' active':''}" data-id="${p.key}" id="row-${p.key}">
 <button type="button" class="opener" data-do="select" data-key="${p.key}" aria-label="${esc((p.rank?'Rank '+p.rank+', ':'')+p.name+', '+p.area+', '+groups[p.group]+', '+printedStars(p.rating)+' stars, '+countText(p)+' reviews. '+p.why)}"></button>
 <span class="num ${p.rank<=10?'topnum':''}">${onRoute?pad(index+1):num}</span>
 <div class="body"><h3>${esc(p.name)}</h3>
 ${p.native?`<p class="local">${esc(p.native)}</p>`:''}
 ${infoLine(p)}${stats(p)}${p.access?`<div class="when">${esc(p.access.label)}</div>`:''}${p.alternative?'<div class="when">Borderline rating</div>':''}
 <p class="abstract">${esc(p.why)}</p>${guideLine(p)}</div>${bookmark(p)}</li>`
}
function showList(resetScroll=true){
 quickControls();
 $('summary').textContent=state.route!=null?visible.length+' stops in order':visible.length+' '+(visible.length===1?'place':'places')+(state.extent?' in view':state.order==='near'?' by distance':'');
 const r=meta.routes[state.route];
 let special='';
 if(r){
  special=`<div class="banner"><h3>${esc(r.title)}</h3><p>${esc(r.info)}</p><p class="small">${sumRoute(r)} between pins in order. Actual travel will be longer.</p><div class="flex"><button class="textlink" data-do="saveRoute">${ico('mark',15)} Save all stops</button><button data-do="reset">All places ${ico('close',14)}</button></div></div>`
 }else if(state.near){
  const n=pool.filter(p=>dist(p,state.near)<=1000).length;
  const localAction=state.radius?'All distances':n?'Rank within 1 km · '+n:'';
  special=`<div class="banner nearNote">Straight-line distances from <b>${esc(state.near.name)}${state.near.isRail?' station':''}</b>. The dashed circle shows a 1 km radius.<div class="flex">${localAction?`<button class="textlink" data-do="distanceLimit">${localAction}</button>`:''}<button class="textlink" data-do="findStation">${state.near.isRail?'Change station':'Choose a station'}</button></div></div>`
 
 }else if(state.order==='index'){
  special=`<div class="banner">Sorted by review evidence alone, out of 100. The large number on each card keeps its published city rank.</div>`
 }else if(state.order==='score'){
  special=`<div class="banner">Your balance gives ${90-state.w} points to ratings and ${state.w} to volume. The large numbers show the published city rank. The priority groups stay in place.</div>`
 }else if(state.quick==='first'){
  special=`<div class="banner">Signature visits have the highest marks for both distinctiveness and payoff. Numbers show city rank.</div>`
 }
 $('special').innerHTML=special+(r?'':contextLink(true)+searchLink());
 $('items').innerHTML=visible.map(placeCard).join('');
 if(resetScroll)$('scroll').scrollTop=0;
 $('listfoot').innerHTML=visible.length?
 `<p>${r?'End of outing':'End of list'} · ${visible.length} ${visible.length===1?'place':'places'}. ${visible.some(p=>p.rounded)?'≈ marks a rounded count.':''}</p><button class="textlink" data-do="top">Back to top</button>`:
 `<div class="empty">${ico('search',26)}<h3>No matching places</h3><p>Clear filters or widen the map area to see more results.</p><button class="secondary" data-do="reset">Show all places</button></div>`;
 updateMobileButton()
}
function visitAlerts(p){
 const items=[];
 const r=p.alternative;
 if(r){
  const used=p.proof.find(x=>x.key===r.listing);
  if(used)items.push(`<b>Borderline rating.</b> The ${outbound('guide entry',used.listpage)} shows ${printedStars(used.rating)} from ${esc(countText(used))}. The ${outbound('place page',r.url)} checked on ${esc(r.date)} shows ${printedStars(Number(r.stars))} from ${fmt(r.n)}. Using this reading instead would put the visit below the bar.`)
 }
 if(p.access){
  items.push(`<b>${esc(p.access.label)}.</b> ${esc(p.access.note)} ${outbound('Access details',p.access.link)}`)
 }else{
  const seen=new Set();
  for(const q of p.proof){
   const status=q.statusnote||q.reopen?.[2],url=q.verified||q.reopen?.[1];
   if(!status||seen.has(status)||!/^https?:\/\//.test(url||''))continue;
   seen.add(status);
   items.push(`<b>Access check.</b> ${esc(status)} ${outbound('See source',url)}`);
  }
 }
 return items.map(s=>`<div class="caution">${s}</div>`).join('')
}
function showDetails(p){

 const proof=p.proof[0],hasAmap=p.map!==p.google;
 const words='No. '+pad(p.rank)+' in '+meta.city;
 const chosen=state.order==='score'?state.w:45;
 const trials=[...new Set([20,45,70,chosen])].sort((a,b)=>a-b);
 const comparison=trials.map(w=>`<div class="wCase ${w===chosen?'current':''}"><span>${90-w} / ${w}</span><b>#${fmt(positionAt(p,w))}</b></div>`).join('');
 const low=[...p.proof].sort((a,b)=>a.rating-b.rating)[0];
 const caution=p.different?`<div class="caution"><b>Ratings vary.</b> The lowest is ${printedStars(low.rating)} from ${esc(countText(low))} ${low.reviews===1?'review':'reviews'} on ${outbound(low.source,low.url)}.</div>`:'';
 const moreInfo=p.site?`<div class="fact">${ico('link',15)}<div>${outbound('Visitor information',p.site)}</div></div>`:'';
 const nearby=p.station?`<div class="fact">${ico('train',16)}<div><a target="_blank" rel="noopener" href="https://www.openstreetmap.org/${p.station[2].startsWith('n')?'node':'way'}/${p.station[2].slice(1)}">${esc(p.station[0])}</a> · ${esc(lengthText(p.station[1]))} in a straight line</div></div>`:'';
 const arrival=p.start?`<div class="fact">${ico('map',16)}<div><b>${esc(p.start.what)}</b> · ${outbound(p.start.label,p.start.map)} <span class="small">(${outbound('OSM',p.start.source)})</span></div></div>`:'';
 const note=p.pinnote?`<p class="small">${esc(p.pinnote)}</p>`:'';
 const addr=esc(p.addr||p.area+', '+meta.city);
 const title=esc(p.name);
 const modal=$('details');
 modal.innerHTML=`<div class="detailtop"><span class="eyebrow">${esc(words)}</span>
 <div class="detailButtons"><button data-do="viewPoint" class="viewPoint" title="Switch view">${ico(document.body.classList.contains("showmap")?"list":"map",15)}${document.body.classList.contains("showmap")?"List":"Map"}</button>${bookmark(p)}<button data-do="close" aria-label="Close place" class="ghost iconOnly">${ico('close',19)}</button></div></div>
 <h2 id="placeHeading" tabindex="-1">${title}</h2>
 ${p.native?'<p class="local">'+esc(p.native)+'</p>':''}
 ${infoLine(p)}${stats(p,true)}${visitAlerts(p)}
 <div class="detour"><b>${esc(p.priority)}</b>${esc(p.why)}</div>
 <p class="abstract">${esc(p.note)}</p>
 ${activityPanel(p)}
 ${p.also?.length?`<div class="onthis"><b>${p.group==='A'?'Along this walk':'Part of this visit'}</b>${p.also.map(x=>`<div>${esc(x[1])}${x[2]?' · '+esc(x[2]):''}</div>`).join('')}</div>`:''}${caution}
 <div class="facts"><div class="fact">${ico('pin',16)}<div>${addr}${note}</div><button class="ghost" style="padding:1px" data-do="copy" title="Copy name and address" aria-label="Copy name and address">${ico('copy',15)}</button></div>${arrival}${nearby}${whereFrom(p)}${moreInfo}</div>
 <div class="act">${outbound(hasAmap?'Amap':'Google Maps',urlFor(p,hasAmap),'primary',ico('map',16))}${outbound('Source',proof.key.startsWith('p')?proof.listpage:proof.url)}<button data-do="near">${ico('target',16)}Nearby</button></div>

 ${p.walks.length?`<div class="via">${p.walks.map(i=>`<button class="textlink" data-do="route" data-key="${i}">${ico('walk',15)} ${esc(meta.routes[i].title)} ${ico('right',15)}</button>`).join('')}</div>`:''}
 ${guideDetail(p)}
 <details class="more"><summary>Evidence · ${p.proof.length} ${p.proof.length===1?'platform':'platforms'} · #${p.cr} in ${esc(groups[p.group])}</summary>
 ${p.proof.map(q=>`<div class="listed"><div class="srow">${outbound(q.source,q.url)}<b>${printedStars(q.rating)} ★ · ${esc(countText(q))}</b></div><div>${esc(q.listing)} · ${esc(q.date)}${q.modified?' · Page updated '+esc(q.modified):''}${q.listpage!==q.url?' · '+outbound('Rating page',q.listpage):''}</div></div>`).join('')}
 <p>${p.proof.some(q=>q.rounded)?'≈ marks an abbreviated count. ':''}${p.proof.length===1?'Only one platform was available.':p.stable?'Passes even if any one platform is removed.':'Would fall below the threshold without '+esc(p.proof.filter(q=>p.loss.includes(q.key)).map(q=>q.source).join(' or '))+'.'}</p>
 <p><b>Qualifying ${p.bands.length>1?'paths':'path'}</b> · ${p.bands.join(' · ')}</p>
 <p>${esc(descriptions[p.group])}${p.also?.length?' Features named in the visit notes do not contribute any ratings of their own.':''}</p>
 <div class="scoreMath"><div>Combined rating <b>${p.avg.toFixed(3)}</b></div><div>Adjusted for sample size <b>${p.adj.toFixed(3)}</b></div><div>Rating <b>${(45*p.parts[0]).toFixed(1)} / 45</b></div><div>Review volume <b>${(45*p.parts[1]).toFixed(1)} / 45</b></div><div>Supporting platforms <b>${p.parts[2]} / 10</b></div><div>Evidence index <b>${p.score.toFixed(2)} / 100</b></div></div>
 <p>${p.tick.length?'Would miss the cut after a 0.1-star drop on '+esc(p.proof.filter(a=>p.tick.includes(a.key)).map(a=>a.source).join(' or '))+'.':'Passes if any one rating drops by 0.1 star.'} ${p.roundrisk?'Rounding in the review count could change the decision. ':''}<button class="textlink" data-do="method">How the test works</button></p>
 <p>Using the review evidence alone, this visit ranks #${fmt(p.evidenceRank)} in ${esc(meta.city)}. The published order gives signature visits priority.</p>
 <div class="checkWeight"><b>Rank as rating and volume weights change</b>
 <div class="wCases">${comparison}</div>
 Rating points / volume points. The order changes within each priority group. <button data-do="balance" class="textlink">Adjust balance</button></div>
 <p>${p.lat.toFixed(5)}, ${p.lon.toFixed(5)} · ${p.pinSource?outbound('Pin source',p.pinSource):'Approximate pin'}${hasAmap?' · '+outbound('Google Maps',urlFor(p)):''}</p>
 </details>`;
 modal.hidden=false;modal.scrollTop=0;
}
function dialogView(kind,title,html){
 panelMode=kind;
 $('panelTitle').textContent=title;
 $('panelBody').innerHTML=html;
 const d=$('panel');if(!d.open)d.showModal();
 d.scrollTop=0
}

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
 ${guideMethod()}
 <h3>How order works</h3>
 <p>Within each group, up to 45 points come from ratings adjusted towards 4.0 with 80 prior reviews. Up to 45 come from review volume on a logarithmic scale. A qualifying platform adds 5 points, up to 10. The companion audit gives the formulas and reasons for exclusions.</p>
 <p>Sort by Evidence index to see the review figures alone without giving signature visits priority. Filters let you change the balance, explore sensitive cases or require corroboration. Place numbers keep the published rank.</p>
 <p>Review counts measure activity on each platform. They may include star ratings without written comments. They cannot tell us how many people visited. A high figure from a single platform deserves an extra check.</p>
 <h3>Checking the evidence</h3>
 <p>Some directories show different review figures for the same Google listing on the list and place pages. An amber warning identifies cases where using the second reading would change admission. The two readings never count as independent sources.</p>
 <p>Check dates marks selected calendar-dependent visits, including announced reopenings. It is a prompt to verify dates. The atlas cannot confirm live availability or cover every closure.</p>
 <h3>What can still be missing</h3>
 <p>Unrated neighborhoods, small shops, individual stalls, new venues and workshops with scattered reviews are easy to miss. Crowded landmarks, heavily promoted activities and outlets that benefit from a famous parent can look stronger than they are.</p>
 <p>Public listings were checked in December 2026. Branches, schedules and access can change. Check before departure. Your lists stay in this browser. Export a CSV for safekeeping.</p>
 </div><div class="dialogFoot"><button class="textlink" data-do="credits">Sources and credits</button><button class="primary" data-do="filters">Filters ${ico('right',15)}</button></div>`);
}
function showCredits(){
 dialogView('credits','Sources and credits',`<div class="copy"><h3>Place listings</h3>
 <p>${outbound('Ctrip','https://you.ctrip.com/')} · ${outbound('Trip.com','https://www.trip.com/')} · ${outbound('Tripadvisor','https://www.tripadvisor.com/')} · ${outbound('Jalan','https://www.jalan.net/')} · Google Maps figures via ${outbound('Wanderlog','https://wanderlog.com/')} and ${outbound('Top-Rated.Online','https://www.top-rated.online/')}.</p>
 <p>Use Source on any place to inspect the leading listing. A named activity on ${outbound('Viator','https://www.viator.com/')} counts in the same review family as Tripadvisor. A program’s score applies only to that activity. Notes, translations, categories and walks are editorial.</p>
 <p>Selected activity reviews also come from ${outbound('Klook','https://www.klook.com/')}, ${outbound('KKday','https://www.kkday.com/')} and ${outbound('GetYourGuide','https://www.getyourguide.com/')}. Feedback on ordinary admission vouchers is excluded. Google review panels in TheSmartLocal are identified where used.</p>
 <p>Search recognises alternative Chinese scripts and approximate readings generated with OpenCC, pypinyin and pykakasi. These may miss local pronunciations.</p>
 <h3>Offline map</h3>
 <p>Map data © ${outbound('OpenStreetMap contributors','https://www.openstreetmap.org/copyright')}, used under ${outbound('ODbL 1.0','https://opendatacommons.org/licenses/odbl/1-0/')}. December 2026 extracts from ${outbound('Geofabrik','https://download.geofabrik.de/asia.html')}. The simplified OpenStreetMap layers and station data embedded in this atlas are available under the same license.</p>
 <p>Roads, rail, parks and water are simplified for orientation. Selected areas and labels are approximate. Stations may have more convenient alternatives or limited service. Routes shown as dotted lines connect pins directly.</p>
 <h3>Administrative reference data</h3>
 <p>${outbound('DataV','https://datav.aliyun.com/portal/school/atlas/area_selector')} for mainland districts, OpenStreetMap for Hong Kong districts, ${outbound('dataofjapan','https://github.com/dataofjapan/land')} for Tokyo, ${outbound('JapanCityGeoJson','https://github.com/niiyz/JapanCityGeoJson')} for Kyoto and Osaka, ${outbound('OpenStreetMap','https://www.openstreetmap.org/relation/1293250')} for Taipei City and its twelve districts and Singapore’s Urban Redevelopment Authority, ${outbound('Master Plan 2019 Subzone Boundary','https://data.gov.sg/datasets/d_8594ae9ff96d0c708bc2af633048edfb/view')}, under the ${outbound('Singapore Open Data Licence','https://data.gov.sg/open-data-licence')}.</p>
 <p>Selected Japanese addresses use the ${outbound('Geospatial Information Authority of Japan','https://www.gsi.go.jp/ENGLISH/')}. Some mainland pins are converted from local map coordinates for display and may differ slightly from an entrance.</p>
 <h3>Type</h3><p>Newsreader and DM Sans are included under the SIL Open Font License.</p>${$('licenseFonts').innerHTML}</div>`)
}
function showWalks(){
 dialogView('walks','Walks in '+meta.city,`<div class="copy"><p>Start with a group of nearby stops. Distances add up straight lines between pins. Check access and opening hours before deciding on the order.</p></div>${contextLink()}
 ${meta.routes.map((r,i)=>`<button class="choice" data-do="route" data-key="${i}"><span class="choiceicon">${pad(i+1)}</span><span><span class="choicetitle">${esc(r.title)}</span><span class="sub">${r.ids.length} stops · ${sumRoute(r)} · ${esc(atlas.lookup.get(r.ids[0]).area)}</span></span><span class="push">${ico('right',17)}</span></button>`).join('')}
 <div class="dialogFoot"><button class="textlink" data-do="quick" data-key="first">${ico('first',17)} Explore signature visits</button></div>`)
}
function showCities(){
 dialogView('destinations','Choose a city',codes.map((c,i)=>`<button class="choice" data-do="city" data-key="${c}"><span class="tag">${pad(i+1)}</span><b>${cities[c].meta.city}</b> <em>${cities[c].meta.local===cities[c].meta.city?'':cities[c].meta.local}</em><span class="push">${ico(c===code?'check':'right',17)}</span></button>`).join(''))
}
function showLegend(){
 dialogView('legend','Reading the map',`<div class="copy"><p>Numbers in dark circles show how many places are grouped together. Tap to zoom in. A gold ring marks a saved place. Route numbers show the suggested order.</p><p>Select a category to see only those places.</p></div>
 ${Object.entries(groups).map(([k,n])=>`<button data-do="category" data-key="${k}" class="choice" style="padding:10px 2px"><span style="display:inline-block;width:11px;height:11px;border-radius:12px;background:${colors[k]}"></span>${esc(n)}<span class="tag push">${all.filter(p=>p.rank&&p.group===k).length}</span></button>`).join('')}
 <div class="dialogFoot"><button class="textlink" data-do="credits">Read map credits</button><button class="secondary" data-do="reset">All places</button></div>`)
}

function options(a,current){return a.map(([k,v])=>`<option value="${esc(k)}"${String(k)===String(current)?' selected':''}>${esc(v)}</option>`).join('')}
function showFilters(custom=false){
 const countOf=fn=>all.filter(p=>p.rank&&fn(p)).length;
 const districtLabel=a=>a+'  ·  '+countOf(p=>p.area===a);
 const districts=Array.from(new Set(all.map(p=>p.area))).sort((a,b)=>a.localeCompare(b));
 const regions=['Tokyo’s 23 wards','Tama region','Tokyo islands'].filter(z=>all.some(p=>partOfCity(p)===z)).map(z=>[z,z+'  ·  '+countOf(p=>partOfCity(p)===z)]);
 const ra=[0,4.1,4.2,4.3,4.4,4.5,4.6,4.7,4.8,4.9,5].map(x=>[x,x?x.toFixed(1)+' and up':'Any rating']);
 const re=[0,100,300,500,1000,2000,5000,10000,20000,50000].filter(x=>!x||x>Math.min(...all.map(a=>a.reviews))&&x<=Math.max(...all.map(a=>a.reviews))).map(v=>[v,v?fmt(v)+' or more':'Any count']);
 dialogView('filters','Refine the list',`<form class="settings" id="settings"><div class="filtergrid">
 <div class="field wide"><label for="fArea">${regions.length?'Region, ward or municipality':'District or municipality'}</label><select id="fArea">${options([['','All districts'],...regions,...districts.map(v=>[v,districtLabel(v)])],state.area)}</select></div>
 <div class="field wide"><label for="fGroup">Category</label><select id="fGroup">${options([['','All categories'],...Object.entries(groups).filter(([k])=>all.some(p=>p.group===k)).map(([k,t])=>[k,t+'  ·  '+countOf(p=>p.group===k)])],state.quick in groups?state.quick:'')}</select></div>
 ${extraFields()}
 <div class="field"><label for="fRating">Leading rating</label><select id="fRating">${options(ra,state.rating)}</select></div>
 <div class="field"><label for="fReviews">Reviews</label><select id="fReviews">${options(re,state.reviews)}</select></div>
 <div class="field wide"><label for="fTest">Priority</label><select id="fTest">${options([['','All priorities'],...Object.entries(grades).map(([k,n])=>[k,n+'  ·  '+countOf(p=>p.grade===k)])],state.quick==='first'?'22':state.test)}</select></div>
 <div class="field wide"><label for="fBand">Numerical path</label><select id="fBand">${options([['','Any qualifying path'],...Object.keys(policy.bands.A).map(k=>[k,k+'  ·  '+countOf(p=>p.bands.includes(k))])],state.band)}</select></div>
 <div class="field wide"><label for="fEvidence">Source comparisons</label><select id="fEvidence">${options([['','All platforms'],...Object.entries(lens)],state.evidence)}</select></div>
 <div class="field wide"><label for="fGuard">Confidence and sensitivity</label><select id="fGuard">${options([['','All selections'],...Object.entries(guards)],state.guard)}</select></div>
 </div>

 <p class="small"><b>Strongest support</b> requires two qualifying platforms within a 0.4-star spread and a pass after removing any one platform or lowering one rating by 0.1 star. <button type="button" data-do="method" class="textlink">Full method</button></p>
 <label class="check"><input type="checkbox" id="fSaved" ${state.onlySaved?'checked':''}>Only saved places in ${esc(meta.city)}</label>
 <div class="field"><div class="rowFlex"><label for="weight">Rating / volume points</label><output for="weight" id="wvalue"></output></div>
 <input id="weight" type="range" min="0" max="90" step="5" value="${state.w}">
 <div class="rowFlex small"><span>Favor ratings</span><button type="button" data-do="normalWeight" class="textlink">Default 45 / 45</button><span>Favor volume</span></div></div>
 <p id="weightImpact" class="small" aria-live="polite"></p>
 <div class="dialogFoot"><button class="textlink" type="button" data-do="reset">Clear all</button><button id="applyCount" aria-live="polite" type="submit" class="primary">Show results</button></div></form>`);
 $('weight').oninput=()=>{
  const w=Number($('weight').value);$('wvalue').textContent=(90-w)+' / '+w;
  const n=[...all].sort((a,b)=>compareAt(a,b,w)).slice(0,20).filter(p=>p.rank<=20).length;
  $('weightImpact').textContent=w===45?'Published weights. The remaining 10 points reflect support across platforms.':n+' of the published top 20 stay in the top 20. Only order changes within the two priority groups.';
 };
 $('weight').oninput();
 if(custom){$('weight').focus();$('weight').scrollIntoView({block:'center'})}
 const initial={...state};
 function settingsDraft(state={...initial}){
  const w=Number($('weight').value);
  if(w!==state.w||state.order==='score'||custom){state.order=w===45?'rank':'score';if(!state.radius)state.near=null}
  state.w=w;state.route=null;
  state.area=$('fArea').value;state.quick=$('fGroup').value||'all';state.group='';state.rating=Number($('fRating').value);state.reviews=Number($('fReviews').value);
  state.guide=$('fGuide')?.value||'';state.reach=$('fReach')?.value||'';
  state.evidence=$('fEvidence').value;state.onlySaved=$('fSaved').checked;state.test=$('fTest').value;state.guard=$('fGuard').value;state.band=$('fBand').value;
  return state
 }
 function tally(){
  const draft=settingsDraft(),n=all.filter(p=>matchesSelection(p,draft)&&(!draft.extent||inView(p))).length;
  $('applyCount').textContent='Show '+fmt(n)+(n===1?' place':' places')
 }
 $('settings').addEventListener('change',tally);
 tally();
 $('settings').onsubmit=e=>{
  e.preventDefault();state=settingsDraft();
  dismiss();repaint(!state.extent&&!state.near);if(!state.extent)refocusNearby()
 }
}
let toImport=[];
async function readList(e){
 const file=e.target.files[0];
 if(!file)return;
 e.target.value='';
 toImport=[];
 if(file.size>12*1024*1024){showSaved('Choose an Atlas CSV file smaller than 12 MB.');return}
 let text;
 try{text=await file.text()}catch(err){showSaved('This file could not be read. Choose a CSV exported from City Atlas.');return}
 if(panelMode!=='saved')return;
 const lines=text.replace(/^\uFEFF/,'').trim().split(/\r\n?|\n/);
 if(!/^"?Atlas ID"?(?:[,;\t]|$)/i.test(lines.shift()||'')){
  showSaved('Choose a City Atlas CSV with the Atlas ID column first.');return
 }
 const found=new Map();
 let known=0,unknown=0;
 for(const line of lines){
  if(!line.trim())continue;
  const id=/^"?([a-z]{2}-[a-z][a-zA-Z0-9_]+)"?(?:[,;\t]|$)/.exec(line)?.[1];
  const p=id&&getByUID(id);
  if(!p){unknown++;continue}
  if(found.has(id))continue;
  if(saved.has(id))known++;
  found.set(id,p);
 }
 toImport=Array.from(found.values()).filter(p=>!saved.has(p.uid));
 if(!toImport.length){
  showSaved(known?'All recognized places in that file are already saved.':'No recognized place IDs in that file.');return
 }
 const n=toImport.length;
 const summary=codes.map(c=>[cities[c].meta.city,toImport.filter(p=>p.city===c).length]).filter(x=>x[1]).map(([city,count])=>'<tr><td>'+esc(city)+'</td><td>'+count+'</td></tr>').join('');
 const label='Add '+fmt(n)+' '+(n===1?'place':'places');
 dialogView('addSaved','Import bookmarks','<div class="copy"><p>These places will join your saved list. Existing bookmarks stay in place.</p><table><thead><tr><th>Destination</th><th>New places</th></tr></thead><tbody>'+summary+'</tbody></table><p class="small">'+fmt(known)+' already saved · '+fmt(unknown)+' unrecognized rows skipped</p></div><div class="dialogFoot"><button class="textlink" data-do="saved">Back</button><button class="primary" data-do="confirmImport">'+label+'</button></div>')
}
function showSaved(message=''){
 const items=Array.from(saved).map(getByUID).filter(Boolean);
 const local=items.filter(p=>p.city===code);
 let list=`<div class="empty">${ico('mark',32)}<h3>No places saved yet</h3><p>Use the bookmark beside any place to put it here. Download your saved places to take the list with you.</p><button class="secondary" data-do="dismiss">Back to the atlas</button></div>`;
 if(items.length){
  list=`<p class="small">${items.length} saved in this browser. ${canSave?'Local storage can vary for downloaded HTML files.':'Local storage is unavailable here.'} Export a copy to keep your list.</p><div class="act">
  <button class="primary" data-do="saveCSV">${ico('save',16)} Export all</button>
  ${local.length?`<button data-do="savedHere">${ico('map',16)}${esc(meta.city)} · ${local.length}</button>`:''}
  </div><ul id="savedList">${items.map(p=>`<li><button data-do="goSaved" data-key="${p.uid}"><b>${esc(p.name)}</b><span class="small">${esc(cities[p.city].meta.city)} · ${esc(p.area)} · ${printedStars(p.rating)} ★</span></button><button class="ghost" data-do="unsave" data-key="${p.uid}" aria-label="Remove ${esc(p.name)}">${ico('close',17)}</button></li>`).join('')}</ul>`
 }
 const importBox='<div class="importBox"><button class="textlink" data-do="importSaved">'+ico('mark',16)+' Import CSV</button><span class="small">Add places from an Atlas export. Files stay on this device.</span></div>';
 dialogView('saved','Saved places',(message?'<p class="banner" role="status">'+esc(message)+'</p>':'')+importBox+list)
}

function exportCSV(rows){
 if(!rows.length){notifyUser('No results to download');return}
 const h=['Atlas ID','City','City rank','Category rank','Category','Specialty','Priority','Name','Local name','District','Why go','Visit tip','Leading stars','Reviews','Approximate count','Combined stars','Numerical paths','Evidence index','Address','Latitude','Longitude','Map','Visitor information','Nearby rail','Straight-line metres','Reviewing platform','Evidence link','All rating sources','Outing','Approach','Start','Start map','Calendar note','Notice link','Reference station','Distance to reference in metres','Matched guides','Publisher groups','Selection history','Reason for change','Guide links'];
 const data=[h,...rows.map(p=>[p.uid,p.cityname,p.rank,p.cr,p.category,p.tag,p.priority,p.name,p.native,p.area,p.why,p.note,printedStars(p.rating),p.reviews,p.rounded?'Yes':'No',p.avg.toFixed(6),p.bands.join(' / '),p.score.toFixed(5),p.addr,p.lat,p.lon,p.map,p.site,p.station?.[0],p.station?.[1],p.proof[0].source,p.proof[0].url,p.proof.map(q=>q.source+' '+q.rating+' ('+countText(q)+') '+q.url).join(' | '),p.walks.map(i=>cities[p.city].meta.routes[i].title).join(' / '),p.start?.what,p.start?.label,p.start?.map,p.access?.note,p.access?.link,...guideCSV(p)])];
 const field=x=>{let s=String(x??'').replace(/[\r\n]+/g,' ');if(/^\s*[=\-+@]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"'};
 const blob=new Blob(['\ufeff',data.map(r=>r.map(field).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
 const a=document.createElement('a');
 a.href=URL.createObjectURL(blob);
 a.download='City-Atlas-'+(panelMode==='saved'?'Saved':meta.city.replaceAll(' ','-'))+'.csv';
 document.body.append(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}

