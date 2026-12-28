from pathlib import Path
def update(file,steps):
 p=Path('app/'+file);s=p.read_text()
 for old,new in steps:
  assert old in s,old
  s=s.replace(old,new,1)
 p.write_text(s)
update('core.js',[
("const paras=new URLSearchParams({api:1,query:term});\n if(p.placeid)","const byPin=Boolean(p.pinnote)&&!cn[city];\n const paras=new URLSearchParams({api:1,query:byPin?p.lat.toFixed(6)+','+p.lon.toFixed(6):term});\n if(p.placeid&&!byPin)"),
("p.name,p.native,p.addr","p.name,p.native,p.alias,p.addr"),
("extent:false,route:null,extra:false,onlySaved:false","extent:false,route:null,extra:false,onlySaved:false,evidence:''"),
("if(state.onlySaved&&!saved.has(p.uid))return false;","""if(state.onlySaved&&!saved.has(p.uid))return false;
 if(state.evidence==='broad'&&p.different)return false;
 if(state.evidence==='agree'&&(p.support<2||p.different))return false;
 if(state.evidence==='check'&&!p.different)return false;"""),
("${esc(title)}</span>${other","${esc(title)}</span>${p.different&&!details?'<span class=\"diffFlag\" title=\"A larger listing rates this place below 4.3\">Ratings differ</span>':''}${other")
])
update('views.js',[
("""if(state.extra)applied.push(['extra','Regional picks included']);""","""if(state.extra)applied.push(['extra',code==='tw'?'Regional picks included':'Extra picks included']);
 if(state.evidence)applied.push(['evidence',({broad:'No lower score on a larger listing',agree:'Two qualifying sources',check:'Ratings differ'})[state.evidence]]);"""),
("""const words=p.rank?'No. '+pad(p.rank)+' in '+meta.city:'Regional selection';""","""const words=p.rank?'No. '+pad(p.rank)+' in '+meta.city:(code==='tw'?'Regional selection':'Additional selection');
 const lower=p.different&&p.proof.slice(1).find(q=>q.reviews>p.reviews&&q.rating<4.3);
 const caution=lower?`<div class="caution"><b>Ratings differ.</b> ${outbound(sources[lower.type],lower.url)} shows ${lower.rating.toFixed(1)} from ${esc(countText(lower))} reviews. This larger listing falls below the threshold.</div>`:'';
 const moreInfo=p.site?`<div class="fact">${ico('link',15)}<div>${outbound('Venue website',p.site)}</div></div>`:'';"""),
('''${infoLine(p)}${stats(p,true)}
 <p''','''${infoLine(p)}${stats(p,true)}${caution}
 <p'''),
('''</button></div>${nearby}</div>''','''</button></div>${nearby}${moreInfo}</div>'''),
("""p.proof[0].type==='c'&&p.group==='S'?'Some Ctrip ratings appear under nearby shopping (附近购物). ':''""","""p.proof[0].type==='c'?'The Ctrip figure can appear among nearby recommendations on the linked page. ':''"""),
("p.osm?outbound('Pin source',p.osm):'Approximate pin'","p.osm||p.pinSource?outbound('Pin source',p.osm||p.pinSource):'Approximate pin'"),
("""Review counts across platforms are never added together.</p>""","""Review counts across platforms are never added together. The first source in a place’s score details supplies both numbers.</p>
 <p><b>Ratings differ</b> marks a place with a larger matched listing below 4.3. Filters can hide those places or require two qualifying sources. Places with one source have no independent comparison. Only matched listings available in the snapshot are compared.</p>"""),
('''These are places to visit, shop, eat or experience. The lists omit hotels as accommodation, ordinary transport stops, general services, tour operators and known closures.''','''The lists focus on places to visit, shop, eat or experience. Screening removes accommodation, ordinary transport stops, general services, tour operators and known permanent closures. Some sites operate seasonally.'''),
('''A review is not a verified visit. Averages''','''Review counts do not measure foot traffic or unique visitors. Some ticket sites feature nearby venues in the same listing. Averages'''),
("""Use First visit for a handpicked selection, and Outings for suggested sequences. Those choices and the visit notes do not change rank.""","""Use First visit for 24 handpicked places and Outings for suggested sequences. ${meta.extra?'In Filters you can include '+meta.extra+' additional places outside the ranked 300. They meet the same eligibility criteria. ':''}The selections and visit notes do not affect rank."""),
("""Accessed in December 2026. The files work offline. External map and source links require internet access.""","""Collected on 26 December 2026. Source pages may reflect earlier dates. Browse offline or go online to check maps, schedules and ratings. Some sites require a local app or account."""),
("""for mainland and Hong Kong districts,""","""for mainland districts, OpenStreetMap for Hong Kong districts,"""),
("""<h3>Type</h3>""","""<p>Selected Japanese addresses use the ${outbound('Geospatial Information Authority of Japan','https://www.gsi.go.jp/ENGLISH/')}. Some mainland pins are converted from local map coordinates for display and may differ slightly from an entrance.</p>
 <h3>Type</h3>"""),
(""" const districts=Array.from""",""" const countOf=fn=>all.filter(p=>p.rank&&fn(p)).length;
 const districtLabel=a=>a+'  ·  '+(countOf(p=>p.area===a)||'extras');
 const districts=Array.from"""),
("""x>meta.minV&&x<=""","""x>Math.min(...all.map(a=>a.reviews))&&x<="""),
("""...districts.map(v=>[v,v])""","""...districts.map(v=>[v,districtLabel(v)])"""),
("""...Object.entries(groups).filter(([k])=>all.some(p=>p.group===k))""","""...Object.entries(groups).filter(([k])=>all.some(p=>p.group===k)).map(([k,t])=>[k,t+'  ·  '+(countOf(p=>p.group===k)||'extras')])"""),
(""" </div>
 <label class="check"><input type="checkbox" id="fSaved" """,""" <div class="field wide"><label for="fEvidence">Source comparisons</label><select id="fEvidence">${options([['','All qualifying listings'],['broad','Hide larger listings below 4.3'],['agree','Two qualifying sources and no larger low rating'],['check','Ratings differ on a larger listing']],state.evidence)}</select></div>
 </div>
 <label class="check"><input type="checkbox" id="fSaved" """),
("""Include ${meta.extra} extra regional picks outside the ranking""","""Include ${meta.extra} ${code==='tw'?'regional':'extra'} picks outside the ranking"""),
("""state.onlySaved=$('fSaved').checked;state.extra=""","""state.evidence=$('fEvidence').value;state.onlySaved=$('fSaved').checked;state.extra="""),
("""'Rating source','Source link']""","""'Rating source','Source link','Venue website','Qualifying sources','Larger listing below 4.3','Pin note','First visit','Snapshot ranking weight','Custom score','Custom weight']"""),
("""sources[p.proof[0].type],p.proof[0].url]);""","""sources[p.proof[0].type],p.proof[0].url,p.site,p.support,p.different?'Yes':'No',p.pinnote,p.pick?'Yes':'No','0.20',state.order==='score'?score(p,state.w).toFixed(5):'',state.order==='score'?state.w.toFixed(2):'']);""")
])
update('actions.js',[
("""  state.order='score';showFilters();return;""","""  showFilters(true);return;"""),
("""$('panel').addEventListener('close',()=>{if(!$('panel').open)panelMode=''});""","""$('panel').addEventListener('close',()=>{if(!$('panel').open){panelMode='';$('sorting').value=state.order}});""")
])
update('views.js',[
("function showFilters(){","function showFilters(custom=false){"),
("""if(w!==state.w||state.order==='score')""","""if(w!==state.w||state.order==='score'||custom)"""),
(""" $('settings').onsubmit=e=>{""",""" if(custom){$('weight').focus();$('weight').scrollIntoView({block:'center'})}
 $('settings').onsubmit=e=>{""")
])
