const lens={agree:'Corroborated',multi:'Multiple platforms',stable:'Passes without any one platform',broad:'All ratings 4.3+',single:'One platform',check:'At least one rating below 4.3'};
const guards={strict:'Standard cut only',second:'Second look only',certain:'Strongest support',near:'Near a threshold',clear:'Clear of close calls',sensitive:'Sensitive to 0.1 star',resilient:'Survives a 0.1-star drop',tiny:'Small sample matters'};
function setHeader(){
 $('citytabs').innerHTML=codes.map(k=>`<button data-do="city" data-key="${k}" class="${k===code?'on':''}" ${k===code?'aria-current="page"':''}>${esc(cities[k].meta.city)}</button>`).join('');
 $('cityPicker').innerHTML=esc(meta.city)+ico('down',15);
 $('hCity').textContent=meta.city;$('native').textContent=meta.local===meta.city?'':meta.local;
 $('native').setAttribute('lang',['ty','ky','os'].includes(code)?'ja':code==='tw'||code==='hk'?'zh-Hant':'zh');
 $('context').innerHTML=`<span>${all.filter(p=>p.rank).length} places</span><span>${meta.areas} ${esc(meta.labels)}</span><span class="contextDate">Dec 2026</span>`;
 $('aboutButton').innerHTML=ico('info',19)+'<span class="word">Method</span>';
 $('walkButton').innerHTML=ico('walk',17)+'Outings';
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
 const data=[['all','All'],['first','First visit'],['sights','Sights'],['food','Food & drink'],['shops','Shops']].filter(([k])=>k==='all'||k==='first'||all.some(p=>family[p.group]===k));
 $('quick').innerHTML=data.map(([k,v])=>`<button class="chip ${k===state.quick&&state.route==null&&!state.onlySaved?'on':''} ${k==='first'?'first':''}" data-do="quick" data-key="${k}" aria-pressed="${k===state.quick&&state.route==null&&!state.onlySaved}">${k==='first'?ico('first',14):''}${esc(v)}</button>`).join('');
 const applied=[];
 if(state.area)applied.push(['area',state.area]);
 if(state.group)applied.push(['group',groups[state.group]]);
 if(state.rating)applied.push(['rating','★ '+state.rating.toFixed(1)+'+']);
 if(state.reviews)applied.push(['reviews',fmt(state.reviews)+'+ reviews']);
 if(state.evidence)applied.push(['evidence',lens[state.evidence]]);
 if(state.test)applied.push(['test',tests[state.test]]);
 if(state.guard)applied.push(['guard',guards[state.guard]]);
 if(state.onlySaved)applied.push(['onlySaved','Saved here']);
 const count=applied.length;
 if(state.extent)applied.push(['extent','Map area']);
 if(state.near)applied.push(['near',(state.radius?'1 km from ':'From ')+state.near.name]);
 if(state.order==='score')applied.push(['order','Balance +'+state.w.toFixed(2)]);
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
 <button type="button" class="opener" data-do="select" data-key="${p.key}" aria-label="${esc((p.rank?'Rank '+p.rank+', ':'')+p.name+', '+p.area+', '+groups[p.group]+', '+p.rating.toFixed(1)+' stars, '+countText(p)+' reviews. '+p.why)}"></button>
 <span class="num ${p.rank<=10?'topnum':''}">${onRoute?pad(index+1):num}</span>
 <div class="body"><h3>${esc(p.name)}</h3>
 ${p.native?`<p class="local">${esc(p.native)}</p>`:''}
 ${infoLine(p)}${stats(p)}
 <p class="abstract">${esc(p.why)}</p></div>${bookmark(p)}</li>`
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
 }else if(state.order==='score'){
  special=`<div class="banner">At +${state.w.toFixed(2)} per doubling of reviews, <b>${meta.keep[wIndex(state.w)]} of ${meta.size}</b> clear the score cutoff. Numbers keep the published rank. The order changes within this selection.</div>`
 }else if(state.quick==='first'){
  special=`<div class="banner">A selection of ${all.filter(p=>p.pick).length} places for a first visit. Numbers show their overall ranks.</div>`
 }
 $('special').innerHTML=special;
 $('items').innerHTML=visible.map(placeCard).join('');
 if(resetScroll)$('scroll').scrollTop=0;
 $('listfoot').innerHTML=visible.length?
 `<p>${r?'End of outing':'End of list'} · ${visible.length} ${visible.length===1?'place':'places'}. ${visible.some(p=>p.rounded)?'≈ marks a rounded count.':''}</p><button class="textlink" data-do="top">Back to top</button>`:
 `<div class="empty">${ico('search',26)}<h3>No matching places</h3><p>Clear filters or widen the map area to see more results.</p><button class="secondary" data-do="reset">Show all places</button></div>`;
 updateMobileButton()
}
function showDetails(p){
 const proof=p.proof[0],hasAmap=Boolean(p.am);
 const words='No. '+pad(p.rank)+' in '+meta.city;
 const chosen=state.order==='score'?state.w:.15;
 const trialWeights=[...new Set([.10,.15,.20,chosen])].sort((a,b)=>a-b);
 const comparison=trialWeights.map(w=>`<div class="wCase ${w===chosen?'current':''}"><span>+${w.toFixed(2)}</span><b>#${fmt(positionAt(p,w))}</b>${score(p,w)+1e-12<p.cut?'<small>Below cut</small>':''}</div>`).join('');
 const lower=p.proof.filter(q=>q.rating<4.3).sort((a,b)=>a.rating-b.rating)[0];
 const warnings=[];
 if(lower)warnings.push(`${outbound(sources[lower.type],lower.url)} reports ${lower.rating.toFixed(1)} from ${esc(countText(lower))} review${lower.reviews===1?'':'s'}.${p.small_dissent?' This small sample affects the combined rating. It has fewer than 50 reviews, so the agreement bonus stands.':''}`);
 if(p.second)warnings.push('This place gets a second look because two platforms each show 4.2 or better with at least 100 reviews.');
 if(p.small_flip)warnings.push('Without the agreement bonus this place would miss the cut.');
 const caution=warnings.length?`<div class="caution"><b>${p.second?'Second look':'Ratings vary'}</b> · ${warnings.join(' ')}</div>`:'';
 const moreInfo=p.site?`<div class="fact">${ico('link',15)}<div>${outbound('Visitor information',p.site)}</div></div>`:'';
 const nearby=p.station?`<div class="fact">${ico('train',16)}<div><a target="_blank" rel="noopener" href="https://www.openstreetmap.org/${p.station[2].startsWith('n')?'node':'way'}/${p.station[2].slice(1)}">${esc(p.station[0])}</a> · ${esc(lengthText(p.station[1]))} in a straight line</div></div>`:'';
 const note=p.pinnote?`<p class="small">${esc(p.pinnote)}</p>`:'';
 const addr=esc(p.addr||p.area+', '+meta.city);
 const title=esc(p.name);
 const modal=$('details');
 modal.innerHTML=`<div class="detailtop"><span class="eyebrow">${esc(words)}</span>
 <div class="detailButtons"><button data-do="viewPoint" class="viewPoint" title="Switch view">${ico(document.body.classList.contains("showmap")?"list":"map",15)}${document.body.classList.contains("showmap")?"List":"Map"}</button>${bookmark(p)}<button data-do="close" aria-label="Close place" class="ghost iconOnly">${ico('close',19)}</button></div></div>
 <h2 id="placeHeading" tabindex="-1">${title}</h2>
 ${p.native?'<p class="local">'+esc(p.native)+'</p>':''}
 ${infoLine(p)}${stats(p,true)}
 <div class="detour"><b>${esc(p.reason)}</b>${esc(p.why)}</div>
 <p class="abstract">${esc(p.note)}</p>${caution}
 <div class="facts"><div class="fact">${ico('pin',16)}<div>${addr}${note}</div><button class="ghost" style="padding:1px" data-do="copy" title="Copy name and address" aria-label="Copy name and address">${ico('copy',15)}</button></div>${nearby}${moreInfo}</div>
 <div class="act">${outbound(hasAmap?'Amap':'Google Maps',urlFor(p,hasAmap),'primary',ico('map',16))}${outbound('Source',proof.url)}<button data-do="near">${ico('target',16)}Nearby</button></div>
 <details class="more"><summary>${p.proof.length} ${p.proof.length===1?'source':'sources'} · Score ${p.score.toFixed(3)} · #${p.cr} in ${esc(groups[p.group])}</summary>
 ${p.proof.map(q=>`<div class="listed"><div class="srow">${outbound(sources[q.type],q.url)}<b>${q.rating.toFixed(1)} ★ · ${esc(countText(q))}</b></div><div>${esc(q.listing)} · ${esc(q.date)}${q.modified?' · Page updated '+esc(q.modified):''}</div></div>`).join('')}
 <p>${p.rounded?'≈ indicates a rounded review count. ':''}${p.proof.some(q=>q.type==='u')?'The operator links the same Tripadvisor ID. The displayed count and rating come from Wanderlog. ':''}${p.proof.some(q=>q.type==='c')?'Ctrip figures may come from a nearby recommendation on the linked page. ':''}${p.proof.length===1?'Only one platform is available for this place.':p.stable?'It clears the evidence test even if any one platform is removed.':'In '+p.loss+' of '+p.proof.length+' checks, omitting one platform changes the decision.'}</p>
 ${p.tabelog?`<p><b>Also checked</b> · ${outbound('Tabelog',p.tabelog[0])} shows ${p.tabelog[1].toFixed(2)} with ${fmt(p.tabelog[2])} reviewers. Its ${outbound('reviewer weights','https://tabelog.com/en/help/score')} differ, so this figure stays separate from the ranking.</p>`:''}
 <div class="scoreMath"><div>Combined rating <b>${p.avg.toFixed(3)}</b></div><div>Adjusted for sample size <b>${p.adj.toFixed(3)}</b></div><div>Review volume vs ${fmt(p.b)} <b>${p.bonus>=0?'+':''}${p.bonus.toFixed(3)}</b></div><div>Agreement <b>+${p.confirmation.toFixed(2)}</b></div><div>Score · needs ${p.cut.toFixed(2)} <b>${p.score.toFixed(3)}</b></div></div>
 <p>${p.tick.length?'A drop of 0.1 star on any of these listings would remove the place at the default weight — '+esc(p.proof.filter(a=>p.tick.includes(a.key)).map(a=>sources[a.type]).join(', '))+'.':'Still clears the test if any one rating drops by 0.1 star.'}</p>
 <p>${p.roundrisk?'Within 0.05 of the combined rating or score cutoff. ':''}<button class="textlink" data-do="method">How the test works</button></p>
 <div class="checkWeight"><b>Position among ${fmt(meta.size)} selections</b>
 <div class="wCases">${comparison}</div>
 Highlighted weight per doubling of reviews. ${chosen===.15?'':'Your adjusted score is '+score(p,chosen).toFixed(3)+'. '}<button data-do="balance" class="textlink">Adjust weight</button></div>
 <p>${p.lat.toFixed(5)}, ${p.lon.toFixed(5)} · ${p.osm||p.pinSource?outbound('Pin source',p.osm||p.pinSource):'Approximate pin'}${hasAmap?' · '+outbound('Google Maps',urlFor(p)):''}</p>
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
 const t=all.filter(x=>x.stable&&!x.different&&!x.second&&!x.roundrisk&&x.robust&&!x.tick.length).length;
 dialogView('method','How a place earns a spot',`<div class="copy">
 <p class="intro">Would you regret missing it? Each stop needs a large, satisfied audience and a specific reason to go out of your way.</p>
 <div class="pipeline"><div><b>${fmt(meta.pool)}</b>places screened</div><div><b>${fmt(meta.eligible)}</b>passed the numbers</div><div><b>${fmt(meta.size)}</b>selected</div></div>
 <p>${esc(meta.region)} · ${fmt(meta.total)} platform listings contributed to the numeric screen. No minimum list length. One ceiling of 500 per city covers every map, outing and first-visit choice.</p>
 <h3>What makes a detour count?</h3>
 <p>A place must reveal something specific to its setting, keep a local tradition alive or offer a rare experience. Look for the reason on every card. Routine services, hotels, copycat activities and redundant branches lose out. One complex can have distinct visits with their own reasons and reviews.</p>
 <h3>The evidence test</h3>
 <p>Read the star and count together. They belong to the largest matched listing. Review counts measure online attention. They can include repeat visitors, older experiences and promotions.</p>
 <p>The largest listing must rate at least 4.2 out of 5. One platform must have both 4.3+ and 100+ reviews. A rating below 3.5 from 100+ reviews stops a place. So does a rating below 4.0 from 100+ reviews when that count is at least a quarter of the largest.</p>
 <p>The combined rating weights each platform by the square root of its review count. The standard cut is <b>4.25 combined and a 4.70 score</b>. When two platforms each reach 4.2 with 100+ reviews, the cut becomes 4.20 and 4.60. <b>Second look</b> marks the ${meta.second} stops here that need those margins. All the other rules still apply.</p>
 <details><summary>Calculate the score</summary>
 <p>Let C be the combined rating and N the largest count. Add the following three terms. The result is a sorting score and can exceed five.</p>
 <p><b>1.</b> (C × N + 400) ÷ (N + 100). This pulls smaller samples toward 4.0 using the weight of 100 reviews.</p>
 <p><b>2.</b> 0.15 × log₂(N ÷ ${fmt(meta.b)}). Each doubling adds 0.15. The reference count is twice the median of a frozen local sample of ${fmt(meta.refsize)} places, rounded to hundreds and limited to 100–1,000. It shifts the cut to reflect source coverage. Compare ranks within each city.</p>
 <p><b>3.</b> Add 0.15 if two platforms reach 4.3 and all platforms with 50+ reviews agree. Only listings with 50+ reviews can earn or cancel this bonus. Smaller listings still affect C.</p>
 <p>Use each platform once per stop and keep its largest listing. Google figures via both directories count as one platform. Ties use review count, leading rating, original listing name and record ID. Sorting uses full precision.</p>
 <p>At weights 0.10 and 0.20, ${meta.sens['10'].keep} and ${meta.sens['20'].keep} selections still pass here. You can reorder the published places without adding unreviewed ones.</p>
 </details>
 <h3>Where mistakes can creep in</h3>
 <p>High-volume chains, ratings for a different branch, old praise for a changed venue or a broad tourism district can mislead. A new opening, a quiet temple or a place popular on an unavailable local app may never appear. ${code==='sz'?'Shenzhen has especially sparse review coverage. ':''}The candidate pool reflects accessible public listings, with uneven coverage by area, language and category.</p>
 <table><tbody><tr><td>One platform only</td><td>${meta.single}</td></tr><tr><td>At least one rating below 4.3</td><td>${meta.vary}</td></tr><tr><td>Within 0.05 of a score or combined rating cut</td><td>${meta.near}</td></tr><tr><td>Passes after removing any one platform</td><td>${meta.stable}</td></tr><tr><td>Would fail after one 0.1-star drop</td><td>${meta.tickDown}</td></tr><tr><td>Strongest support</td><td>${t}</td></tr></tbody></table>
 <p>These counts overlap. “Strongest support” also requires every rating to reach 4.3, the standard cut, a 0.05 cushion above the applicable cuts and a pass at both sensitivity weights and a pass after any one rating falls by 0.1. It is a conservative filter for this selection.</p>
 <p>First visits and outings are editorial subsets. Bookmarks live in this browser and may disappear if the file moves. Use Saved to export them. Pins and station distances are approximate. Check opening and access before travelling.</p>
 <p>Collected ${esc(meta.firstDate)}${meta.lastDate!==meta.firstDate?' to '+esc(meta.lastDate):''}. Directory counts marked ≈ are rounded. Source pages change independently of this snapshot.</p>
 </div><div class="dialogFoot"><button class="textlink" data-do="credits">Sources and credits</button><button class="primary" data-do="filters">Filter the evidence</button></div>`)
}
function showCredits(){
 dialogView('credits','Sources and credits',`<div class="copy"><h3>Place listings</h3>
 <p>${outbound('Ctrip','https://you.ctrip.com/')} · ${outbound('Tripadvisor','https://www.tripadvisor.com/')} · ${outbound('Jalan','https://www.jalan.net/')} · Google Maps figures via ${outbound('Wanderlog','https://wanderlog.com/')} and ${outbound('Top-Rated.Online','https://www.top-rated.online/')}.</p>
 <p>Use Source on any place to inspect its listing. The data files include the discovery pages. Notes, translations, categories and outing selections are editorial.</p>
 <h3>Offline map</h3>
 <p>Map data © ${outbound('OpenStreetMap contributors','https://www.openstreetmap.org/copyright')}, used under ${outbound('ODbL 1.0','https://opendatacommons.org/licenses/odbl/1-0/')}. December 2026 extracts from ${outbound('Geofabrik','https://download.geofabrik.de/asia.html')}. The simplified OpenStreetMap layers and station data embedded in this atlas are available under the same license.</p>
 <p>Roads, rail, parks and water are simplified for orientation. Selected areas and labels are approximate. Stations may have more convenient alternatives or limited service. Routes shown as dotted lines connect pins directly.</p>
 <h3>Administrative reference data</h3>
 <p>${outbound('DataV','https://datav.aliyun.com/portal/school/atlas/area_selector')} for mainland districts, OpenStreetMap for Hong Kong districts, ${outbound('dataofjapan','https://github.com/dataofjapan/land')} for Tokyo, ${outbound('JapanCityGeoJson','https://github.com/niiyz/JapanCityGeoJson')} for Kyoto and Osaka, ${outbound('OpenStreetMap','https://www.openstreetmap.org/relation/1293250')} for Taipei City and its twelve districts and Singapore’s Urban Redevelopment Authority, ${outbound('Master Plan 2019 Subzone Boundary','https://data.gov.sg/datasets/d_8594ae9ff96d0c708bc2af633048edfb/view')}, under the ${outbound('Singapore Open Data Licence','https://data.gov.sg/open-data-licence')}.</p>
 <p>Selected Japanese addresses use the ${outbound('Geospatial Information Authority of Japan','https://www.gsi.go.jp/ENGLISH/')}. Some mainland pins are converted from local map coordinates for display and may differ slightly from an entrance.</p>
 <h3>Type</h3><p>Newsreader and DM Sans are included under the SIL Open Font License.</p>${$('licenseFonts').innerHTML}</div>`)
}
function showWalks(){
 dialogView('walks','Outings in '+meta.city,`<div class="copy"><p>Start with a group of nearby stops. Distances add up straight lines between pins. Check access and opening hours before deciding on the order.</p></div>
 ${meta.routes.map((r,i)=>`<button class="choice" data-do="route" data-key="${i}"><span class="choiceicon">${pad(i+1)}</span><span><span class="choicetitle">${esc(r.title)}</span><span class="sub">${r.ids.length} stops · ${sumRoute(r)} · ${esc(atlas.lookup.get(r.ids[0]).area)}</span></span><span class="push">${ico('right',17)}</span></button>`).join('')}
 <div class="dialogFoot"><button class="textlink" data-do="quick" data-key="first">${ico('first',17)} Explore first-visit picks</button></div>`)
}
function showCities(){
 dialogView('destinations','Choose a destination',codes.map((c,i)=>`<button class="choice" data-do="city" data-key="${c}"><span class="tag">${pad(i+1)}</span><b>${cities[c].meta.city}</b> <em>${cities[c].meta.local===cities[c].meta.city?'':cities[c].meta.local}</em><span class="push">${ico(c===code?'check':'right',17)}</span></button>`).join(''))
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
 const ra=[0,4.3,4.4,4.5,4.6,4.7,4.8,4.9,5].map(x=>[x,x?x.toFixed(1)+' and up':'Any rating']);
 const re=[0,100,300,500,1000,2000,5000,10000,20000,50000].filter(x=>!x||x>Math.min(...all.map(a=>a.reviews))&&x<=Math.max(...all.map(a=>a.reviews))).map(v=>[v,v?fmt(v)+' or more':'Any count']);
 dialogView('filters','Refine the list',`<form class="settings" id="settings"><div class="filtergrid">
 <div class="field wide"><label for="fArea">Area</label><select id="fArea">${options([['','All areas'],...districts.map(v=>[v,districtLabel(v)])],state.area)}</select></div>
 <div class="field wide"><label for="fGroup">Category</label><select id="fGroup">${options([['','All categories'],...Object.entries(groups).filter(([k])=>all.some(p=>p.group===k)).map(([k,t])=>[k,t+'  ·  '+countOf(p=>p.group===k)])],state.group)}</select></div>
 <div class="field"><label for="fRating">Leading rating</label><select id="fRating">${options(ra,state.rating)}</select></div>
 <div class="field"><label for="fReviews">Reviews</label><select id="fReviews">${options(re,state.reviews)}</select></div>
 <div class="field wide"><label for="fTest">Reason to go</label><select id="fTest">${options([['','All reasons'],...Object.entries(tests).map(([k,n])=>[k,n+'  ·  '+countOf(p=>p.test===k)])],state.test)}</select></div>
 <div class="field wide"><label for="fEvidence">Source comparisons</label><select id="fEvidence">${options([['','All platforms'],...Object.entries(lens)],state.evidence)}</select></div>
 <div class="field wide"><label for="fGuard">Confidence and sensitivity</label><select id="fGuard">${options([['','All selections'],...Object.entries(guards).filter(([k])=>k!=='tiny'||meta.tinyFlip)],state.guard)}</select></div>
 </div>
 <p class="small"><b>Strongest support</b> keeps places with all ratings at 4.3+, room above the cuts, no need for the second look and a pass after any one source is removed or any one rating falls by 0.1. <button type="button" data-do="method" class="textlink">Full method</button></p>
 <label class="check"><input type="checkbox" id="fSaved" ${state.onlySaved?'checked':''}>Only saved places in ${esc(meta.city)}</label>
 <div class="field"><div class="rowFlex"><label for="weight">Popularity bonus per review doubling</label><output for="weight" id="wvalue">+${state.w.toFixed(2)}</output></div>
 <input id="weight" type="range" min="0" max="0.4" step=".01" value="${state.w}">
 <div class="rowFlex small"><span>Favor ratings</span><button type="button" data-do="normalWeight" class="textlink">Default +0.15</button><span>Favor popularity</span></div></div>
 <p id="weightImpact" class="small" aria-live="polite"></p>
 <div class="dialogFoot"><button class="textlink" type="button" data-do="reset">Clear all</button><button type="submit" class="primary">Show results</button></div></form>`);
 $('weight').oninput=()=>{
  const w=Number($('weight').value);
  $('wvalue').textContent='+'+w.toFixed(2);
  $('weightImpact').textContent=w===.15?'Published weight. Move the slider to reorder this selection.':meta.keep[wIndex(w)]+' of '+meta.size+' selections still clear the cut. All stay visible, with their original rank number.';
 };
 $('weight').oninput();
 if(custom){$('weight').focus();$('weight').scrollIntoView({block:'center'})}
 $('settings').onsubmit=e=>{
  e.preventDefault();
  const w=Number($('weight').value);
  if(w!==state.w||state.order==='score'||custom){state.order=w===.15?'rank':'score';if(!state.radius)state.near=null}
  state.w=w;state.route=null;
  state.area=$('fArea').value;state.group=$('fGroup').value;state.rating=Number($('fRating').value);state.reviews=Number($('fReviews').value);
  state.evidence=$('fEvidence').value;state.onlySaved=$('fSaved').checked;state.test=$('fTest').value;state.guard=$('fGuard').value;
  if(state.group&&state.quick!=='first')state.quick='all';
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
  const id=/^"?([a-z]{2}-[cdtw]\d+)"?(?:[,;\t]|$)/.exec(line)?.[1];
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
  </div><ul id="savedList">${items.map(p=>`<li><button data-do="goSaved" data-key="${p.uid}"><b>${esc(p.name)}</b><span class="small">${esc(cities[p.city].meta.city)} · ${esc(p.area)} · ${p.rating.toFixed(1)} ★</span></button><button class="ghost" data-do="unsave" data-key="${p.uid}" aria-label="Remove ${esc(p.name)}">${ico('close',17)}</button></li>`).join('')}</ul>`
 }
 const importBox='<div class="importBox"><button class="textlink" data-do="importSaved">'+ico('mark',16)+' Import CSV</button><span class="small">Add places from an Atlas export. Files stay on this device.</span></div>';
 dialogView('saved','Saved places',(message?'<p class="banner" role="status">'+esc(message)+'</p>':'')+importBox+list)
}
function exportCSV(rows){
 if(!rows.length){notifyUser('No results to export');return}
 const data=[['Destination','Rank','Name','Local name','Category','Area','Stars','Reviews','Approximate count','Score','Visit note','Address','Nearby rail station','Straight line (m)','Latitude','Longitude','Map','Rating source','Source link','Visitor information','Sources at 4.3 and 50 reviews','Any source below 4.3','Pin note','First visit','Snapshot ranking weight','Custom score','Custom weight']];
 for(const p of rows)data.push([cities[p.city].meta.city,p.rank||'',p.name,p.native,groups[p.group],p.area,p.rating.toFixed(1),p.reviews,p.rounded?'Yes':'No',p.score.toFixed(5),p.note,p.addr,p.station?.[0],p.station?.[1],p.lat,p.lon,urlFor(p,Boolean(p.am)),sources[p.proof[0].type],p.proof[0].url,p.site,p.support,p.different?'Yes':'No',p.pinnote,p.pick?'Yes':'No','0.15',state.order==='score'?score(p,state.w).toFixed(5):'',state.order==='score'?state.w.toFixed(2):'']);
 data[0].unshift('Atlas ID');
 data[0].push('Google Maps','Outing stop','Distance from selected point (m)','Distance origin','Directory page modified');
 for(const n of [2,3,4])data[0].push('Source '+n,'Stars '+n,'Reviews '+n,'Approximate count '+n,'Link '+n);
 data[0].push('City selections','Position at 0.10','Position at 0.15','Position at 0.20','Position at custom weight','Why go','Test','Combined rating','Agreement credit','Benchmark','Evidence','Second look','Removable source test','Near threshold','Small dissent changes result','At 0.10 and 0.20','Combined cut','Score cut','Custom pass','Sources as of','Sources where a 0.1 drop would lose eligibility','Strongest support','Tabelog score (context only)','Tabelog reviewers','Tabelog listing');
 rows.forEach((p,i)=>{
  const row=data[i+1];
  row.unshift(p.uid);
  row.push(urlFor(p),state.route!=null&&panelMode!=='saved'?i+1:'',state.near&&p.city===code?Math.round(dist(p,state.near)):'',state.near&&p.city===code?state.near.name+(state.near.isRail?' station':''):'',p.proof.find(s=>s.modified)?.modified||'');
  for(const q of [p.proof[1],p.proof[2],p.proof[3]])row.push(...(q?[sources[q.type],q.rating.toFixed(1),q.reviews,q.rounded?'Yes':'No',q.url]:['','','','','']));
  row.push(cities[p.city].meta.size,positionAt(p,.1),positionAt(p,.15),positionAt(p,.2),state.order==='score'?positionAt(p,state.w):'',p.why,p.reason,p.avg.toFixed(6),p.confirmation,p.b,p.level,p.second?'Yes':'No',p.proof.length===1?'One source':p.stable?'Pass':'Depends on a source',p.roundrisk?'Yes':'No',p.small_flip?'Yes':'No',p.robust?'Pass':'Sensitive',p.minavg,p.cut,state.order==='score'?(score(p,state.w)+1e-12>=p.cut?'Pass':'Below cut'):'',p.proof.map(q=>q.date).join(' / '),p.proof.filter(q=>p.tick.includes(q.key)).map(q=>sources[q.type]).join(' / '),p.stable&&!p.different&&!p.second&&!p.roundrisk&&p.robust&&!p.tick.length?'Yes':'No',p.tabelog?.[1].toFixed(2)??'',p.tabelog?.[2]??'',p.tabelog?.[0]??'');
 });
 const field=x=>{let s=String(x??'').replace(/[\r\n]+/g,' ');if(/^\s*[=\-+@]/.test(s))s="'"+s;return '"'+s.replace(/"/g,'""')+'"'};
 const blob=new Blob(['\ufeff',data.map(r=>r.map(field).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
 const a=document.createElement('a');
 a.href=URL.createObjectURL(blob);
 a.download='City-Atlas-'+(panelMode==='saved'?'Saved':meta.city.replaceAll(' ','-'))+'.csv';
 document.body.append(a);a.click();a.remove();
 setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}

