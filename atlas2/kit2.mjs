import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
process.chdir(path.dirname(fileURLToPath(import.meta.url)));
const args=process.argv.slice(2),master=['sh','ty','ky','os','sz','bj','tw','hk','sg'],codes=args.length?args:master;
const out=args.length?'checks/kit2':'kit2';
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const say=(p,t)=>{const f=path.join(out,p);fs.mkdirSync(path.dirname(f),{recursive:true});fs.writeFileSync(f,t)};
const csv=(p,headers,rows)=>{
 const width=headers.length;
 const quote=v=>{
  let t=String(v??'').replace(/[\r\n]+/g,' ');
  if(typeof v==='string'&&/^\s*[+=@-]/.test(t))t="'"+t;
  return '"'+t.replaceAll('"','""')+'"';
 };
 for(const r of rows)assert.equal(r.length,width,p+': '+r[0]);
 say(p,'\uFEFF'+[headers,...rows].map(r=>r.map(quote).join(',')).join('\r\n')+'\r\n');
};
const yn=v=>v?'Yes':'No',tid=p=>p.city+'-'+p.key;
const xml=t=>String(t??'').replace(/[<>&'"]/g,a=>({'<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;','&':'&amp;'}[a]));
const html=t=>xml(t).replaceAll('&apos;','&#39;');
const provider={w:'Google via Wanderlog',d:'Google via Top-Rated.Online',c:'Ctrip',t:'Tripadvisor',j:'Jalan'};
const score=(p,w=.15)=>p.adj+w*Math.log2(p.reviews/p.b)+p.confirmation;
const data=Object.fromEntries(codes.map(c=>[c,read('release/'+c+'_final.json')]));
const stats=Object.fromEntries(codes.map(c=>[c,read('release/'+c+'_meta.json')]));
const places=codes.flatMap(c=>data[c]);
const cities=c=>stats[c].city,fileCity=c=>cities(c).replaceAll(' ','-');
const osmurl=s=>'https://www.openstreetmap.org/'+({n:'node',w:'way',r:'relation'}[s[0]])+'/'+s.slice(1);
const head=['Atlas ID','Destination','Rank','Name','Local name','Area','Category','Category rank','Reason to go','Why it stands out','Visit tip','First visit','Largest listing stars','Reviews','Rounded count','Displayed count','Combined rating','Score','Evidence','Comparison count','Rating below 4.3','Second look','Near threshold','Pass without any one source','Map','Visitor information','Address','Nearby station','Straight line m','Google Maps','Amap','Latitude','Longitude','Pin reference','Pin note','Station reference','Leading platform','Source link','Accessed'];
for(let i=2;i<=4;i++)head.push('Platform '+i,'Stars '+i,'Review count '+i,'Rounded '+i,'Source link '+i);
head.push('Vulnerable to one 0.1 drop','Strongest support');
const stable=p=>p.sources.length>1?yn(p.stable):'One platform';
const strongest=p=>p.stable&&!p.different&&!p.second&&!p.roundrisk&&p.robust&&!p.tick.length;
const rec=p=>[tid(p),cities(p.city),p.rank,p.name,p.native,p.area,p.category,p.cr,p.reason,p.why,p.note,yn(p.pick),p.rating.toFixed(1),p.reviews,yn(p.rounded),p.shown,p.avg.toFixed(6),p.score.toFixed(8),p.level,p.sources.length-1,yn(p.different),yn(p.second),yn(p.roundrisk),stable(p),p.amap||p.maps,p.site,p.addr,p.station?.[0],p.station?.[1],p.maps,p.amap,p.lat,p.lon,p.anchor,p.pinnote,p.station?osmurl(p.station[2]):'',p.source,p.url,p.date,...[1,2,3].flatMap(i=>{const q=p.sources[i];return q?[q.source,q.rating.toFixed(1),q.reviews,yn(q.rounded),q.url]:['','','','','']}),yn(p.tick.length>0),yn(strongest(p))];
assert.equal(new Set(places.map(tid)).size,places.length);
const summary=[],methods=[],steps=[],proof=[],counts=[],rail=[],pts=[],tag=[],roll=[],sens=[],depend=[],calib=[];
const swatch={L:'15605f',A:'66539a',H:'9b5023',N:'397549',X:'265e91',S:'a25576',F:'b64429',C:'84521f',B:'7a4075'};
const markers=Object.entries(swatch).map(([k,t])=>'<Style id="cat'+k+'"><IconStyle><color>ff'+t.slice(4)+t.slice(2,4)+t.slice(0,2)+'</color><scale>0.85</scale></IconStyle><LabelStyle><scale>0.8</scale></LabelStyle></Style>').join('\n');
const mapDesc=p=>{
 const v='#'+p.rank+' in '+cities(p.city);
 return '<b>'+html(v)+' · '+html(p.area)+'</b><br/>'+html(p.category)+'<br/>'+(p.native?html(p.native)+'<br/>':'')+p.rating.toFixed(1)+' ★ · '+(p.rounded?'≈':'')+html(p.shown)+' reviews<br/>'+html(p.source)+(p.different?'<br/><b>A rating below 4.3 appears in the evidence.</b>':'')+'<br/>Combined '+p.avg.toFixed(2)+' · '+p.sources.length+' platform'+(p.sources.length>1?'s':'')+'<p><b>'+html(p.why)+'</b></p><p>'+html(p.note)+'</p>'+(p.addr?html(p.addr)+'<br/>':'')+(p.pinnote?html(p.pinnote)+'<br/>':'')+(p.station?html(p.station[0])+' · '+p.station[1]+' m in a straight line<br/>':'')+'<br/><a href="'+html(p.url)+'">Rating source</a> · <a href="'+html(p.amap||p.maps)+'">Map</a>'+(p.site?' · <a href="'+html(p.site)+'">Visitor information</a>':'')+'<p>Map references © OpenStreetMap contributors</p>';
};
const mapPin=p=>'<Placemark id="'+tid(p)+'"><name>'+xml((p.rank?'#'+p.rank+'  ':'')+p.name)+'</name><description>'+xml(mapDesc(p))+'</description><styleUrl>#cat'+p.group+'</styleUrl><Point><coordinates>'+p.lon+','+p.lat+',0</coordinates></Point></Placemark>';
const folder=(name,r,enabled=true)=>r.length?'<Folder><name>'+xml(name)+'</name><visibility>'+(enabled?1:0)+'</visibility>\n'+r.map(mapPin).join('\n')+'\n</Folder>\n':'';
const kml=c=>{
 const r=data[c],title='City Atlas · '+cities(c);
 const ks=Array.from(new Set(r.filter(p=>p.rank).map(p=>p.category))).sort();
 return '<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>'+xml(title)+'</name><description>December 2026. The number before the name gives the overall rank. Marker positions are approximate. Includes data © OpenStreetMap contributors under ODbL 1.0.</description>\n'+markers+'\n'+ks.map(k=>folder(k,r.filter(p=>p.rank&&p.category===k))).join('')+'</Document></kml>';
};
const yesURL=u=>{const x=new URL(u);assert.equal(x.protocol,'https:',u);assert(!x.username&&!x.password);return u};
const dist=(p,q)=>Math.round(111195*Math.hypot(p.lat-q.lat,(p.lon-q.lon)*Math.cos((p.lat+q.lat)*Math.PI/360)));
const screenH=['Candidate ID','Destination','Name','Local name','Area','Outcome','Reason','Published rank','Earlier rank by ID','Leading source ID','Leading stars','Largest count','Combined','Adjusted','Reference','Volume term','Agreement','Score','Minimum combined','Minimum score','Two substantial ratings','Used second look','All rating conditions passed','Cleared evidence test','Status','Any rating under 4.3','Lower rating veto','Any platform passes alone','Test failures','One rating change','Listing IDs that flip the decision'];
const obsH=['Candidate ID','Destination','Source ID','Platform and provider','Source title','Stars','Reviews','As displayed','Rounded','Accessed','Source page','Discovery page','Directory update'];
const omitH=['Source ID','Destination','Cluster ID','Source title','Guide name if known','Area','Outcome','Reason','Earlier rank by ID','Platform and provider','Stars','Reviews','As displayed','Rounded','Accessed','Source page'];
const owners=[];
const matched=[],pairCities=[];
const sms=[];
for(const c of codes){
 const r=data[c],m=stats[c],lookup=new Map(r.map(p=>[p.key,p]));
 const file=fileCity(c),area=cities(c);
 const {meta:a,places:ledger,excluded,old,calibration}=read('release/'+c+'.dossier.json');
 assert(r.length>0&&r.length<=500&&r.length===m.size&&m.size===a.size);
 assert.equal(m.total,a.total);assert.equal(m.pool,ledger.length);assert.equal(m.eligible,a.eligible);assert.equal(r.filter(p=>p.pick).length,m.picks.length);assert.equal(m.routes.length,5);
 const cnt={},seen=new Set(),positions=read('release/'+c+'_pool.json').positions;
 for(const [i,p] of r.entries()){
  assert.equal(p.rank,i+1);
  assert(p.lat>1&&p.lat<43&&p.lon>100&&p.lon<145,p.name);
  assert.equal(p.city,c);
  assert.equal(p.sources[0].url,p.url);assert(p.name&&p.why&&p.note&&p.area);
  assert(p.sources.length<=4);assert.equal(p.rating,p.sources[0].rating);
  assert.equal(p.reviews,p.sources[0].reviews);assert(p.sources.every(x=>x.reviews<=p.reviews));
  assert(Math.abs(score(p)-p.score)<1e-8 && p.score>=p.cut-1e-12);
  assert.equal(p.support,p.sources.filter(x=>x.eligible).length);
  assert.equal(p.different,p.sources.some(x=>x.rating<4.3));
  if(i)assert(r[i-1].score>=p.score-1e-8);
  cnt[p.group]=(cnt[p.group]||0)+1;assert.equal(p.cr,cnt[p.group]);
  for(const link of [p.url,p.amap,p.maps,p.anchor,p.site].filter(Boolean))yesURL(link);
  for(const [j,s] of p.sources.entries()){
   assert(s.list&&s.url&&s.listing);
   assert.equal(s.eligible,(s.reviews>=50&&s.rating>=4.3));
   assert(!seen.has(s.key),'Repeated source '+s.key);seen.add(s.key);
   proof.push([tid(p),area,p.rank,p.name,j?'Comparison':'Largest count',s.key,s.source,s.listing,s.rating.toFixed(1),s.reviews,s.shown,yn(s.rounded),yn(s.eligible),s.date,yesURL(s.url),yesURL(s.list),s.modified||'']);
  }
  methods.push([tid(p),area,p.rank,p.name,p.avg,p.adj,p.reviews,p.b,p.bonus,p.confirmation,p.score,p.minavg,p.cut,p.margin,yn(p.second),yn(p.roundrisk),stable(p),p.sources.length>1?p.loss:'',yn(p.small_dissent),yn(p.small_flip),p.tick.join(' '),...([.10,.15,.20].flatMap(w=>[score(p,w),positions[p.key][Math.round(w*100)],yn(score(p,w)>=p.cut-1e-12)]))]);
  pts.push({type:'Feature',id:tid(p),geometry:{type:'Point',coordinates:[p.lon,p.lat]},properties:{atlas_id:tid(p),destination:area,name:p.name,local_name:p.native||null,category:p.category,area:p.area,rank:p.rank,category_rank:p.cr,rating:p.rating,review_count:p.reviews,count_rounded:p.rounded,combined_rating:p.avg,score:p.score,first_visit:p.pick,reason:p.reason,why:p.why,note:p.note,platforms:p.sources.length,source:p.source,source_link:p.url,info:p.site||null,map:p.amap||p.maps,address:p.addr,nearby_station:p.station?.[0]||null,station_straight_m:p.station?.[1]||null,pin_note:p.pinnote,geo_source:p.anchor,second_look:p.second,lower_rating:p.different}});
 }
 summary.push([area,m.region,m.pool,m.total,m.eligible,m.visitorLoss,m.capLoss,m.size,m.areas,m.picks.length,m.seen,m.multi,m.verified,m.single,m.vary,m.second,m.near,m.stable,a.certain,m.tinyFlip,m.sites,m.prior,m.carried,m.new,m.refsize,m.median,m.b,m.firstDate,m.lastDate,m.tickDown,a.tickUp]);
 for(const [n,count]of calibration)calib.push([area,n,count]);
 for(const [k,arr]of Object.entries(a.loss))depend.push([area,k==='g'?'Google':provider[k],...arr,m.size-arr[1]]);
 for(const wi of [0,10,15,20,30,40])sens.push([area,'Volume weight',wi/100,m.sens[wi].qual,m.sens[wi].keep]);
 for(const [j,diff]of [-.1,0,.1].entries())sens.push([area,'Shift both score thresholds',diff,m.changeCut[j],diff>0?m.heldHigher:m.size]);
 sens.push([area,'Standard cut for every place',4.70,m.strictFull,m.strict]);
 sens.push([area,'Common reference count',1000,m.fixedB,r.filter(p=>score({...p,b:1000})>=p.cut-1e-12).length]);
 for(const [i,v]of m.routes.entries()){
  const stops=v.ids.map(k=>lookup.get(k));
  assert(stops.length>=2&&stops.every(Boolean)&&new Set(v.ids).size===stops.length);
  for(const [j,p]of stops.entries())steps.push([tid(p),area,i+1,v.title,j+1,p.rank,p.name,p.native,p.area,p.category,j?dist(stops[j-1],p):'',p.amap||p.maps,v.info,p.why,p.note]);
 }
 for(const [lat,lon,en,key,native] of read('geo/'+c+'-stations.json'))rail.push([area,key,en,native,lat,lon,osmurl(key)]);
 for(const [lab,lat,lon,size]of read('tiles/'+c+'.labels'))tag.push([area,lab,lat,lon,size]);
 for(const [lat,lon,deg,len,priority,label]of read('tiles/'+c+'.roads'))roll.push([area,label,lat,lon,deg,len,priority]);
 say('Map reference/Layers/'+file+'.bin',fs.readFileSync('tiles/'+c+'.bin'));
 for(const cat of [...new Set(r.map(p=>p.category))].sort())counts.push([area,cat,r.filter(x=>x.category===cat).length]);
 say('Maps/'+file+'.kml',kml(c));
 csv('Rankings/'+file+'.csv',head,r.map(rec));
 ledger.sort((a,b)=>a.k<b.k?-1:1);
 const paired=ledger.filter(q=>q.obs.length>1);
 let before=0,after=0,lost=0,gained=0,wanted=0;
 for(const q of paired){
  const h=q.obs[0];
  assert.equal(h.key,q.primary);assert.equal(h.r,q.r);assert.equal(h.n,q.v);
  const original=(h.r*h.n+400)/(h.n+100)+.15*Math.log2(h.n/q.base);
  const solo=h.r>=4.3&&h.n>=100&&original+1e-12>=4.7,enters=q.met&&!solo;
  before+=Number(solo);after+=Number(q.met);lost+=Number(solo&&!q.met);
  gained+=Number(enters);wanted+=Number(enters&&!!q.rank);
  matched.push([c+'-'+q.k,area,q.n,h.key,h.src,h.r,h.n,original,yn(solo),q.obs.length,q.t,yn(q.met),enters?'Gained a pass':solo&&!q.met?'Lost a pass':'Unchanged',q.s,q.rank||'',q.obs.map(i=>i.key).join(' ')]);
 }
 assert.equal(after,before+gained-lost);
 pairCities.push([area,paired.length,before,lost,gained,after,wanted]);
 const audit='Audit/'+file+'/';
 if(fs.existsSync('release/'+c+'.owner'))for(const record of fs.readFileSync('release/'+c+'.owner','utf8').trim().split('\n')){
  const [w,k,t,url,oper,target]=record.split('|');
  const e=ledger.find(x=>x.obs.some(o=>o.key===t&&o.src==='Tripadvisor via Wanderlog'));
  if(!e)continue;
  assert(target.includes('-d'+t.slice(1)+'-'));
  owners.push([area,c+'-'+e.k,e.n,t,w,yesURL(url),yesURL(oper),yesURL(target)]);
 }
 csv(audit+'Screening.csv',screenH,ledger.map(x=>[c+'-'+x.k,area,x.n,x.l,x.area,x.s,x.reason,x.rank||'',x.old||'',x.primary,x.r,x.v,x.c,x.adj,x.base,x.inc,x.plus,x.t,x.cf,x.sf,yn(x.broad),yn(x.second),yn(x.numeric),yn(x.met),x.compare,yn(x.low),yn(x.severe),yn(x.solo),x.flags.join(' / '),x.met?'Down 0.1':'Up 0.1',x.tick.join(' ')]));
 csv(audit+'Observations.csv',obsH,ledger.flatMap(x=>x.obs.map(p=>[c+'-'+x.k,area,p.key,p.src,p.origin,p.r,p.n,p.shown,yn(p.round),p.date,p.url,p.page,p.updated])));
 csv(audit+'Outside screen.csv',omitH,[...excluded,...old].sort((a,b)=>a.k<b.k?-1:1).map(x=>[x.k,area,c+'-'+x.cluster,x.n,x.name,x.area,x.s,x.reason,x.old||'',provider[x.k[0]],x.r,x.v,x.shown,yn(x.rounded),x.date,x.url]));
 console.log(area,r.length,'selected',m.eligible,'eligible',ledger.length,'evaluated',excluded.length,'unscored',old.length,'retired IDs');
}
csv('All ranked places.csv',head,places.map(rec));
csv('First visit.csv',head,places.filter(p=>p.pick).map(rec));
csv('Outings.csv',['Atlas ID','Destination','Outing number','Outing','Stop','Rank','Name','Local name','Area','Category','Direct distance from prior pin m','Map','Outing note','Why it stands out','Visit tip'],steps);
csv('Evidence/Source pairs.csv',['Atlas ID','Destination','Rank','Name','Role','Source ID','Platform and provider','Listing name','Stars','Reviews','Displayed count','Rounded','Supports agreement','Accessed','Place or reference page','Discovery page','Directory page modified'],proof);
csv('Evidence/Scores.csv',['Atlas ID','Destination','Rank','Name','Combined','Adjusted','Reviews','Reference','Volume term','Agreement','Score','Combined cutoff','Score cutoff','Score margin','Second look','Near threshold','Pass without any one platform','Removals changing result','Small dissent','Would fail if small dissent cancelled credit','Source IDs that lose a pass after a 0.1 drop',...['0.10','0.15','0.20'].flatMap(k=>['Score at '+k,'Rank at '+k,'Pass at '+k])],methods);
csv('Evidence/Summary.csv',['Destination','Scope','Places screened','Matched observations','Evidence pass','Visitor test declines','Capacity loss','Published','Areas','First visit','Published observations','Two or more platforms','Corroborated','One platform','Any rating under 4.3','Second look','Near a threshold','Pass without any one platform','Strongest support','Small dissent changes result','Visitor links','Earlier in-scope IDs','Retained IDs','New IDs','Calibration size','Calibration median','Reference','First snapshot','Last snapshot','Published vulnerable to one 0.1 drop','Below cut within one 0.1 increase'],summary);
csv('Evidence/Confirmed links.csv',['Destination','Candidate ID','Name','Tripadvisor ID','Wanderlog ID','Rating displayed on','Operator reference','Review page linked by operator'],owners);
const challenge=read('release/challenge.json'),keys=Object.keys(challenge.legend);
const cases=[],traces=[];
for(const c of codes){
 const b=challenge.cities[c];
 assert.equal(b.city,cities(c));
 for(const q of b.items){
  const id=c+'-'+String(q.num).padStart(2,'0');
  const intro=[id,b.city,q.prompt,challenge.legend[q.status][0]];
  cases.push([...intro,q.note||challenge.legend[q.status][1],q.matches.map(t=>t.name).join(' | '),q.matches.map(t=>t.ref).join(' | '),q.matches.map(t=>t.rank?'#'+t.rank:t.state).join(' | ')]);
  for(const a of q.matches)for(const [source,r,n,url,rounded]of a.rating)traces.push([...intro,a.ref,a.name,a.state,a.rank||'',source,r,n,yn(rounded),url])
 }
}
csv('Evidence/Discovery checks.csv',['Check','Destination','Question','Result','Explanation','Matched or related records','Record IDs','Record outcomes'],cases);
csv('Evidence/Discovery sources.csv',['Check','Destination','Question','Result','Record ID','Matched or related record','Decision','Selected rank','Platform and provider','Stars','Review count','Rounded','Source link'],traces);
csv('Evidence/Discovery totals.csv',['Destination','Checks',...keys.map(k=>challenge.legend[k][0])],codes.map(c=>[cities(c),challenge.cities[c].items.length,...keys.map(k=>challenge.cities[c].count[k]||0)]));
csv('Evidence/By category.csv',['Destination','Category','Ranked'],counts);
csv('Evidence/Matched platforms.csv',['Candidate ID','Destination','Name','Source ID','Lead platform','Leading stars','Largest count','Score alone','Pass alone','Platforms','Score together','Pass together','Change','Decision','Published rank','Listing IDs'],matched);
csv('Evidence/Comparison totals.csv',['Destination','Matched candidates','Pass alone','Lost a pass','Gained a pass','Pass together','Gained and selected'],pairCities);
csv('Evidence/Calibration.csv',['Destination','Largest count','Number of places'],calib);
csv('Evidence/Dependence.csv',['Destination','Platform removed','Selected with platform','No longer eligible','Still eligible across selection'],depend);
csv('Evidence/Sensitivity.csv',['Destination','Parameter','Setting','Eligible across screen','Retained among published'],sens);
csv('Map reference/Stations.csv',['Destination','OSM ID','Label','Local name','Latitude','Longitude','Source'],rail);
csv('Map reference/Area labels.csv',['Destination','Area','Latitude','Longitude','Label weight'],tag);
csv('Map reference/Street labels.csv',['Destination','Name','Latitude','Longitude','Angle in degrees','Span in m','Drawing priority'],roll);
say('Maps/Places.geojson',JSON.stringify({type:'FeatureCollection',attribution:'Includes locations from OpenStreetMap contributors under ODbL 1.0',features:pts}));
const text=(name,items)=>say(name,'\uFEFF'+items.join('\r\n')+'\r\n');
const n=v=>v.toLocaleString('en-US');
const sum=key=>codes.reduce((a,c)=>a+stats[c][key],0);
const intro=`CITY ATLAS     /     DECEMBER 2026

${n(places.length)} places across ${codes.length} destinations     ·     ${places.filter(p=>p.pick).length} first visits     ·     ${steps.length?codes.length*5:0} mapped outings

Begin with City-Atlas.html. Open the downloaded file in a browser with
JavaScript enabled. It works offline except for external links. Each card
explains a reason to go. Open it for visit notes, map links and evidence.
Search also covers source names, streets, nearby stations and food.

The First visit filter and First-Visits.pdf give a shorter introduction.
Numbers on the cards are city ranks. Outings use stop order. Every stop is
drawn from the same set of approved places. A first visit is an editorial
choice, so the introductory selection does not always start at rank 1.

${codes.map(c=>cities(c).padEnd(14)+String(stats[c].size).padStart(4)+' places    '+String(stats[c].picks.length).padStart(2)+' first visits    '+stats[c].region).join('\n')}

PLANNING

  City-Atlas.xlsx            City sheets with links and addresses in column AO
  All ranked places.csv      Approved stops in city rank order
  Rankings/                  One UTF-8 CSV per city
  First visit.csv            Introductory selections only
  Outings.csv                Order, directions and links for five outings per city
  Maps/                      A KML per city and one GeoJSON collection
  Map reference/             Basemap layers, labels, credits and format

In the HTML guide, save places with the bookmark. Export your list from
Saved to move it between devices. Local storage varies with file location
and browser. Import reads the Atlas ID in column one and skips unknown IDs.
A previous export can recover IDs retained in this edition. Installed apps
and local network restrictions can affect external map and source links.

AUDITING

  Selection-review.pdf       Seven pages on the method, choices and risks
  Ranking-audit.html         Search decisions and test the evidence cutoffs
  Method.txt                 Definitions, reasoning and limits
  Evidence/                  Source pairs, calculations, scenarios and summaries
  Evidence/Matched platforms.csv   What extra ratings changed
  Evidence/Discovery checks.csv    Questions about likely omissions
  Evidence/Decision examples.csv   Cases from the interactive audit
  Evidence/Hong Kong premises.csv  Address checks for selected venues
  Evidence/Rounded counts.csv      Sensitivity to abbreviated review counts
  Evidence/Before scoring.csv      Listing checks by reason for exclusion
  Evidence/Closure review.csv      Review of 63 strong closure flags
  Evidence/Reopenings.csv          Corrections to temporary closures
  Evidence/Access checks.csv       Operating notices for selected cases
  Evidence/Additional pin checks.csv     Independent address references
  Evidence/Japan dining.csv        Tabelog context for matched branches
  Audit/                     Full decision records, separated from travel lists

Each audit folder has three files. Screening.csv has one row per scored identity.
Observations.csv contains the linked ratings that produced its numbers. Outside
screen.csv covers earlier exclusions and redundant observations. Use Candidate ID
or Cluster ID within the same city to connect records. The diagnostic files have
no role as a reserve list. A missing name can mean that no listing was available
in the collected sources. A low score or a rejection does not establish poor quality.

The Hong Kong address check uses the Food and Environmental Hygiene
Department’s public registers and one canteen operator. Some licences
identify only the host hotel. A match helps distinguish branches. It
cannot confirm current opening, assure quality or affect the score.

The optional Verify.py script checks the published data against the rating
inputs and recalculates straight distances for the outings and nearby
stations. Run it in the extracted folder with python3 Verify.py.
No network, credentials or external packages are needed.
SHA256SUMS.txt lists the fingerprints of the other files in the archive.

Credits and the encoding of the offline layers are in Map reference.
Map and rail data © OpenStreetMap contributors, ODbL 1.0.`;
text('Read me.txt',intro.trim().split('\n'));
const example=places.find(p=>p.key==='c75611')||places[0];
const method=`CITY ATLAS     /     METHOD AND LIMITS

Why these places

This is a collection for a visitor with limited time and no single interest
specified. The regret test asks whether skipping a particular physical stop
would lose an experience that is hard to replace on the same trip. A very
popular but routine transaction competes for time with the rest of the city.
Two different errors matter. A false positive can waste a detour. A false
negative can conceal a place that would have made the trip.

The choices below are judgment calls. The rating, count and formulas are
inspectable. The detour test is an editorial assessment made by AI.
There is no universal ranking implied by two observed numbers alone.

1    Collect candidate identities

Use city, category, district, neighbouring-place and individual venue pages.
The pool includes sights, museums, heritage, nature, experiences, independent
retail, food, cafés and bars. Look beyond citywide rankings with local-language
records and secondary lists. Seek conflicting ratings as well as confirmation.
Use accessible operator and visitor pages to check access and identify changes.

The rating evidence comes from the following public sources.

  Ctrip                     https://you.ctrip.com/
  Tripadvisor                https://www.tripadvisor.com/
  Google via Wanderlog      https://wanderlog.com/
  Google via Top-Rated      https://www.top-rated.online/
  Jalan, Japan              https://www.jalan.net/

Each observation pairs a published five-point rating with the count from
the same listing and snapshot. A Ctrip pair may be on an adjacent listing
card on its discovery page. Some source pages change, redirect, require
local access or show different results later. Access date means the date
of capture. It cannot establish when an aggregator last refreshed every
field. Directory dates are supplied where available. Abbreviations like
1.7K are expanded as 1,700 with a rounding flag. Calculations treat that
as a point estimate. Counts can represent ratings or written reviews as
reported by the provider. They cannot establish unique visits or attendance.

A directory sometimes pairs Google data with a Tripadvisor ID from a
different branch or even another business. We do not count that second
rating from the link alone. Where a venue's own page identifies the same
review ID for that establishment, we may use the directory's published
rating and count as “Tripadvisor via Wanderlog”. See Confirmed links.csv
for each such match. These are separate reviewer pools but share a
directory, so matching and data freshness can still affect both. Ticket
fulfilment reviews and ratings for a guide or tour are not assigned to
the venue being visited.

The four platforms above define the scoring pool. Other directories,
restaurant guides and local portals can help verify hours, identities,
venues and menus. A different rating calculation can change the meaning
of a number on a five-point scale. After selection we compared each of
the first five restaurants or cafés in the rankings for Tokyo, Kyoto and
Osaka with the same branch on Tabelog. Its formula weights reviewers by
category expertise. The number of reviewers shown is not the formula’s
sample weight. As an example, Tabelog showed 3.48 with 334 reviewers for
Onigiri Gorichan. We show its figures separately in the audit. Places
with extra address checks appear separately in the Sample column of
Japan dining.csv. Neither Tabelog nor iFoodie affects any numerical score.

  https://tabelog.com/osaka/A2701/A270101/27135093/
  https://tabelog.com/en/help/score

2    Reconcile locations and scope

Use local spellings, IDs, directories, branch addresses, distances and
individual review. Keep the largest matched count from each platform per
place. The two Google directories represent one platform. If the same Google
place ID appears twice, prefer the precise, located listing over a rounded
directory copy. Never combine the star rating of one listing with another’s
count. The largest count is the popularity measure N. Counts across platforms
are never added to estimate visitors. Distinct audiences can still overlap.

Work within the regions listed in the Summary file. Taipei uses the 12
districts of Taipei City. Kyoto and Osaka use city limits. Tokyo uses the
metropolis in the sampled area. Hong Kong covers the SAR. Shanghai, Shenzhen
and Beijing use municipal areas. Singapore includes outlying islands.
Administrative map outlines are approximate. A small edge tolerance is
allowed during identity matching for coastline and coordinate conversion
errors. Published pins are checked against the area polygons.

Omit lodging as such, transit-only stops, private services, generic operators,
unlocatable listings and unresolved closure or access signals. Where the
operator documents an actual reopening of the same venue at the same
address, score the original review record again. A move, successor or
new tenant never inherits the earlier rating. Reopenings.csv identifies
the corrections, including the operator notices. A site in
a hotel can qualify independently. A temporarily closed component may be
flagged in the note if the larger attraction remains visitable. An island,
walk or historic area can use a practical entry point. Its rating still
describes the whole named listing. A market rating never transfers to a
single stall. A branch never inherits the volume of the entire brand.

As an additional check, we applied the single-listing numerical test to
the exclusions. None of the 6,431 records without a usable pin cleared it
alone. A match to another platform could still change the result. Of the
63 strong listings with closure flags, the directory marked 46 permanent
and 17 temporary. Documented reopenings at the same address restored two
to the ranking. The other 61 remain outside. A flag can be stale, and an
unverified reopening is still possible. See Before scoring.csv, Closure
review.csv and Access checks.csv for the decisions and their limits.

Treat branches as interchangeable where they offer much the same visit.
Within those groups prefer a numerical qualifier, then the highest score.
A documented historic original, such as the Akihabara shop where the cooks
adapted a Kyushu broth for Tokyo, can be an individual candidate. It still
needs reviews tied to its own address and passes the same visitor test.
Keep two parts of a complex only when the experiences,
listings and reasons to make the visit stand independently. Matching is
imperfect. Moved premises, duplicate attractions and broad district pages
are recurring risks.

3    Test for broad and favourable evidence

For each platform i let r be its rating and n its count. The leading listing
has the greatest n. At an exact tie prefer Ctrip, then the smaller source
identifier in lexical order. Its stars and reviews are shown together on the
card. Compute C by summing r × sqrt(n) across platforms, then dividing by
the sum of sqrt(n). This gives a larger audience more influence but allows
a smaller dissenting source to matter.

Require all of the following.

  • The largest listing rates at least 4.2.
  • At least one listing has both 4.3 or more and 100 or more reviews.
  • No listing with 100 or more reviews falls below 3.5.
  • No listing below 4.0 has both 100 or more reviews and at least N/4.
  • C reaches 4.25 and score S reaches 4.70, subject to the rule below.

If two platforms each show at least 4.2 from at least 100 reviews, the
last two cuts are C ≥ 4.20 and S ≥ 4.60. The smaller margin counters a
specific false negative where two sizeable audiences agree on a strong
place just below the standard cutoff. All other tests still apply.
“Second look” marks only stops that actually needed the smaller margin.

4    Calculate the score

    A = (C × N + 400) ÷ (N + 100)
    V = 0.15 × log₂(N ÷ B)
    G = 0.15 if at least two sources meet 4.3 with 50+ reviews
        and no source with 50+ reviews rates below 4.3. Otherwise 0.
    S = A + V + G

A shrinks the combined rating toward 4.0 by the equivalent of 100 reviews.
This deliberately conservative rule does not estimate statistical confidence.
Using the largest count once limits double counting. V values a doubling of
audience at 0.15 point. It can be negative below the reference. G rewards
independent platform agreement by the same amount. Cross-posts and platform
bias still exist. A five-review source can influence C and the warning label.
It cannot earn or cancel G. The small-dissent sensitivity flag identifies
places that would fail if even a tiny comparison cancelled G.

B is twice the median largest review count in an earlier fixed pool of
geocoded, deduplicated observations with positive counts, rounded to the
nearest hundred, ties to even, bounded to 100–1,000. We used a frozen
calibration pool to prevent subsequent discoveries moving existing cutoffs.
For Taipei, only the earlier Taipei City subset informs B. The frequency
table in Evidence/Calibration.csv reproduces the median. This local reference
adjusts for differences in listing depth. Within a city it shifts every score
equally. It changes admission, never the relative order. It can be affected
by category mix, collection depth and small-sample markets. Comparisons
across destinations at B = 1,000 are in Evidence/Sensitivity.csv.

Worked example     ${example.name}, ${cities(example.city)}
${example.sources.map(q=>'    '+q.source+'     '+q.rating.toFixed(1)+' from '+q.shown).join('\n')}
    C = ${example.avg.toFixed(5)}      N = ${n(example.reviews)}      B = ${example.b}
    S = ${example.adj.toFixed(5)} + ${example.bonus.toFixed(5)} + ${example.confirmation.toFixed(2)} = ${example.score.toFixed(5)}

The score can exceed five. Thresholds and order use unrounded values,
allowing 1e-12 for arithmetic noise. Exact ties break by greater N, higher
leading stars, the case-folded leading source title and finally the stable ID.

5    Ask whether the particular stop earns the detour

Every numerical qualifier is screened. A specific reason to go is required.
The guide records the primary reason under one of three tests.

  Sense of place    A site, collection, streetscape or landscape whose
                    location is essential to the experience.
  Local tradition   A dish, craft, ritual, institution or cultural setting
                    distinctively tied to this destination.
  Rare experience   An unusual performance, encounter, structure or
                    activity worth a deliberate trip even if it is not local.

The visit also needs a workable location and an experience that adds to
the rest of the guide. A chain, buffet or similar park can have excellent
reviews but still be substitutable. A historic flagship can qualify. One
well-supported outlet can represent a local food tradition, even if several
branches make the same dish. Its reviews must belong to that exact outlet.
A generic experience available in several cities needs a compelling reason
to make this particular trip.
A themed play area or one sight already included in a larger visit can be
redundant. These judgments affect inclusion only. No bonus for being famous,
no quotas by neighbourhood or type, and no adjustment to make a city longer.
Order the surviving stops by S, with a ceiling of 500 in each destination.
All first visits, routes and map files use that same selection. The guide
never promotes a known favourite past a failed numeric test.

6    Interpret the error checks

A single platform could be stale, unusually enthusiastic or affected by
incentivised reviews. One platform means exactly that. Corroborated means
the agreement bonus applies. “Any rating under 4.3” is independent, so a
small dissent can coexist with corroboration. “Near threshold” means less
than 0.05 above the applicable combined or score cutoff. It does not cover
every possible rounding error, the largest-rating condition or count limits.

The one-rating stress test moves exactly one source rating at a time by
0.1, within the five-star scale. For a pass it moves down, for a failure it
moves up. It recomputes every numerical rule including bonus, veto and
floors. Screening.csv lists precisely the source IDs where this changes
the decision. A blank means none. Review counts are fixed. The exercise
shows dependence on a small change. It does not predict any rating change.

Some directories shorten counts to thousands. In Rounded counts.csv we
tested adding and subtracting 50 reviews from each of 872 abbreviated
counts, holding all stars and other counts fixed. Thirteen numerical
decisions change. None of the 52 published stops with such a count would
drop out. For the 116 records shown without a decimal, such as 1K, we
also tried a deliberately wide change of 500 reviews in either direction.
Thirty-one numerical decisions move under that test. Two of the six
published places with whole-thousand displays could fall short at the
lower extreme, Diyafa in Tokyo and Absurdities in Singapore. These are
stress tests. Neither the platform's rounding convention nor the actual
unrounded count can be inferred from a shortened label.

Removing one source at a time recalculates N, C, G, all evidence thresholds
and S for each multi-source stop. It holds the identity and local reference
fixed. A one-source stop has no independent leave-one-out test. Removing a
whole platform in Evidence/Dependence.csv also loses its one-source stops.
“Strongest support” requires every single-platform removal to leave a pass,
every rating at least 4.3, no second look, room of at least 0.05 above both
applicable cuts, a pass at the 0.10 and 0.20 volume weights and a pass\nafter any single 0.1-star drop.

The sensitivity tables change one assumption at a time. Counts across the
screen keep identity and branch grouping fixed. A new numerical pass still
requires a visitor decision. Variant ranks always refer to the published
set, including cases that miss the changed threshold. The HTML guide shows
which would fall short. A separate audit shows what the test screened out.

For candidates with at least two platforms, we repeated the test using
only the listing with the largest review count. The same N and B apply.
The single listing receives no agreement bonus and has no second-look
allowance. Compare that result with the full numerical decision, ignoring
whether it passed the visitor test. See Matched platforms.csv for each
place and Comparison totals.csv for each city. Some initially plausible
stops lose a pass when evidence conflicts. Others gain a pass. Only those
gains that also survived the trip test are selected. The two outcomes
show how often the method reverses itself. Actual error rates are unknown. Multi-source
candidates can differ systematically from places with only one listing.

7    Search for likely omissions

Reviewers revisited ${cases.length} questions about particular sights, districts, foods,
crafts, venues and activities. They included conspicuous absences and local
specialities, as well as familiar anchors. A second set of eyes challenged
the visitor decisions across cities, including highly ranked venues.
The reviewers are AI agents. These questions were selected with knowledge
of the research. They illustrate possible errors and cannot estimate the share
of missed visits. Multiple questions can involve the same listed place.
A match is counted at the level of a question, never as an extra stop.

${keys.map(k=>'  '+challenge.legend[k][0].padEnd(21)+challenge.legend[k][1]).join('\n')}

Discovery checks.csv connects every question to its result. See Discovery
totals.csv by city and Discovery sources.csv for matching review evidence.
For unscored listings use the source ID with Outside screen.csv. Links for
related places can illustrate a gap without measuring the activity itself.
Use the audit in a browser to explore examples and inspect individual records.

No complete registry of great places exists. No false positive or negative
rate can be estimated from these observations alone. A shorter list can
reflect thin public coverage, especially Shenzhen, as well as strict cuts.
Local apps, new openings, seasonal sites, independent stalls, venues with
sparse translated listings and places split across several names are the
most likely omissions. The result also favours long-established attractions
that attract reviews. Platforms differ in their typical scores. Ratings are
treated on their published scale without asserting cultural equivalence.

Reported closures, maintenance dates and admission arrangements can change.
Check operators and official visitor notices, especially for timed entry,
religious events, temporary exhibitions, wildlife areas and island transport.
External links and map app availability vary by region.`;
text('Method.txt',method.trim().split('\n'));
say('Verify.py',fs.readFileSync('independent.py'));
const credits=`CITY ATLAS    /    MAP REFERENCE

The map is for orientation. All point data and geometry are approximate.
The simplified basemap and station data are supplied here separately from
the independent place ratings, editorial notes and map applications.

OpenStreetMap

© OpenStreetMap contributors
https://www.openstreetmap.org/copyright
Open Database License 1.0
https://opendatacommons.org/licenses/odbl/1-0/

The supplied OpenStreetMap-derived data are available under ODbL 1.0.
They include the land, water, park, river, rail and road layers, the station
extract, the Hong Kong and Taipei district geometry, and the subset of pin positions with
an OpenStreetMap reference. The pin source fields link to those features.
Map data was extracted, cropped, filtered, simplified and locally labelled for
this atlas. Some short roads and very small islands are omitted. Shorelines are
closed schematically at the edge of a map. Stations use a selection of rail
classes and names, with some local labels romanized or shortened.

Source extracts retrieved on 26 December 2026 from Geofabrik
https://download.geofabrik.de/asia.html

  Shanghai and Beijing       China regional extracts
  Shenzhen and Hong Kong     Guangdong
  Tokyo                      Kanto
  Osaka and Kyoto            Kansai
  Taipei City                Taipei region of the Taiwan extract
  Singapore                  Malaysia, Singapore and Brunei

Area references

Separate sources were used to assign area names and to draw approximate outlines.
The outlines are for finding places. They carry no statement about legal borders.

  Mainland China    DataV, Alibaba Cloud
  https://datav.aliyun.com/portal/school/atlas/area_selector

  Hong Kong         OpenStreetMap contributors, ODbL 1.0
  https://www.openstreetmap.org/copyright

  Tokyo             dataofjapan, land
  https://github.com/dataofjapan/land

  Kyoto and Osaka   JapanCityGeoJson, niiyz
  https://github.com/niiyz/JapanCityGeoJson

  Taipei City       OpenStreetMap contributors, ODbL 1.0
  https://www.openstreetmap.org/relation/1293250

  Singapore         Urban Redevelopment Authority, Master Plan 2019
  Subzone Boundary (No Sea), data.gov.sg. Adapted to show planning areas.
  https://data.gov.sg/datasets/d_8594ae9ff96d0c708bc2af633048edfb/view
  Contains information licensed under the Singapore Open Data Licence
  https://data.gov.sg/open-data-licence

  Selected address pins in Japan use information from the Geospatial
  Information Authority of Japan, edited for this atlas.
  https://www.gsi.go.jp/ENGLISH/

Singapore's station list was also checked against the LTA rail map and
opening announcements, including the December 26 Downtown Line extension.
https://www.lta.gov.sg/content/ltagov/en/getting_around/public_transport/rail_network.html
https://www.lta.gov.sg/content/ltagov/en/upcoming_projects/rail_expansion/circle_line_6.html
https://www.lta.gov.sg/content/ltagov/en/getting_around/public_transport/rail_network/downtown_line.html
https://www.lta.gov.sg/content/ltagov/en/getting_around/public_transport/rail_network/thomson_east_coast_line.html

Stations are approximate map references. Some services may be suspended, distant
from an accessible entrance or across a barrier. A nearby station may be missing.
Confirm services before leaving. A missing station field can also mean that the
obvious straight-line reference would be misleading on foot.

Using these files

For an ordinary map import, use Maps/*.kml or Maps/Places.geojson. A KML file
puts the ranked places in category folders.
The GeoJSON is a point collection for all destinations. Longitude comes first.

Layers/*.bin reproduces the compressed vector data embedded in City-Atlas.html.
The area, street and station labels are in separate CSV files. Station links retain
their OpenStreetMap object IDs. Label weight is a relative drawing priority.
Street labels describe selected straight sections, with text angles measured
clockwise from horizontal. Smaller streets appear only near selected places.
The layer order is fixed.

  land  park  water  river  rail  major  main  mid  small  district  street

Each layer begins with an unsigned count of shapes. Each shape starts with its
unsigned count of paths. Each path starts with its unsigned count of points,
then pairs of signed longitude and latitude increments. Start the accumulators
at zero for every path. Add the increments before dividing both coordinates by
50,000 for WGS84 degrees. A polygon shape has an exterior ring followed by its
holes, with implicit closing segments. Other shapes are polylines. The district
layer contains administrative outlines. The HTML file includes the decoder.

Unsigned values use little-endian groups of seven bits. Bit 7 means another byte
follows. A signed value uses ZigZag encoding. If u is even the value is u / 2.
If u is odd the value is -(u + 1) / 2.
`;
text('Map reference/Credits and format.txt',credits.trim().split('\n'));

