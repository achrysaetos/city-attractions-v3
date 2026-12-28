import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
process.chdir(path.dirname(fileURLToPath(import.meta.url)));
const args=process.argv.slice(2),master=['sh','ty','ky','os','sz','bj','tw','hk','sg'],codes=args.length?args:master;
const out=args.length?'checks/kit':'kit';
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
const score=(r,v,k=.2)=>(r*v+400)/(v+100)+k*Math.log2(v);
const sourceFields=p=>p?[p.source,p.rating.toFixed(1),p.reviews,yn(p.rounded),p.url]:['','','','',''];
const raw=c=>read('data/'+c+'_final.json'),meta=c=>read('data/'+c+'_meta.json');
const data=Object.fromEntries(codes.map(c=>[c,raw(c)])),stats=Object.fromEntries(codes.map(c=>[c,meta(c)]));
const places=codes.flatMap(c=>data[c]);
const ranked=places.filter(p=>p.rank),extras=places.filter(p=>!p.rank);
const cities=c=>stats[c].city,fileCity=c=>cities(c).replaceAll(' ','-');
const osmurl=s=>'https://www.openstreetmap.org/'+({n:'node',w:'way',r:'relation'}[s[0]])+'/'+s.slice(1);
const headers=['Atlas ID','Destination','Rank','Name','Local name','Area','Category','Category rank','Stars','Reviews','Rounded count','Source count text','Score','First visit','Visit note','Address','Nearby rail station','Straight line to rail (m)','Map','Rating source','Source link','Visitor information','Qualifying sources','Larger listing below 4.3','Latitude','Longitude','Google Maps','Amap','Pin source','Pin note','Station source','Date collected','Source 2','Stars 2','Reviews 2','Rounded 2','Link 2','Source 3','Stars 3','Reviews 3','Rounded 3','Link 3'];
const row=p=>[tid(p),cities(p.city),p.rank||'',p.name,p.native,p.area,p.category,p.cr||'',p.rating.toFixed(1),p.reviews,yn(p.rounded),p.shown,p.score.toFixed(7),yn(p.pick),p.note,p.addr,p.station?.[0],p.station?.[1],p.amap||p.maps,p.source,p.url,p.site,p.support,yn(p.different),p.lat,p.lon,p.maps,p.amap,p.anchor,p.pinnote,p.station?osmurl(p.station[2]):'',p.date,...sourceFields(p.sources[1]),...sourceFields(p.sources[2])];
assert.equal(new Set(places.map(tid)).size,places.length);
const outlines=[],methods=[],steps=[],proof=[],sheets=[],counts=[],rail=[],pts=[],tag=[],roll=[];
const swatch={L:'15605f',A:'66539a',H:'9b5023',N:'397549',X:'265e91',S:'a25576',F:'b64429',C:'84521f',B:'7a4075'};
const markers=Object.entries(swatch).map(([k,t])=>'<Style id="cat'+k+'"><IconStyle><color>ff'+t.slice(4)+t.slice(2,4)+t.slice(0,2)+'</color><scale>0.85</scale></IconStyle><LabelStyle><scale>0.8</scale></LabelStyle></Style>').join('\n');
const mapDesc=p=>{
 const v=p.rank?'#'+p.rank+' in '+cities(p.city):'Additional selection';
 return '<b>'+html(v)+' · '+html(p.area)+'</b><br/>'+html(p.category)+'<br/>'+(p.native?html(p.native)+'<br/>':'')+p.rating.toFixed(1)+' ★ · '+(p.rounded?'≈':'')+html(p.shown)+' reviews<br/>'+html(p.source)+(p.different?'<br/><b>A larger listing rates this place below 4.3.</b>':'')+'<p>'+html(p.note)+'</p>'+(p.addr?html(p.addr)+'<br/>':'')+(p.pinnote?html(p.pinnote)+'<br/>':'')+(p.station?html(p.station[0])+' · '+p.station[1]+' m in a straight line<br/>':'')+'<br/><a href="'+html(p.url)+'">Rating source</a> · <a href="'+html(p.amap||p.maps)+'">Map</a>'+(p.site?' · <a href="'+html(p.site)+'">Venue</a>':'')+'<p>Map references © OpenStreetMap contributors</p>';
};
const mapPin=p=>'<Placemark id="'+tid(p)+'"><name>'+xml((p.rank?'#'+p.rank+'  ':'')+p.name)+'</name><description>'+xml(mapDesc(p))+'</description><styleUrl>#cat'+p.group+'</styleUrl><Point><coordinates>'+p.lon+','+p.lat+',0</coordinates></Point></Placemark>';
const folder=(name,r,enabled=true)=>r.length?'<Folder><name>'+xml(name)+'</name><visibility>'+(enabled?1:0)+'</visibility>\n'+r.map(mapPin).join('\n')+'\n</Folder>\n':'';
const kml=c=>{
 const r=data[c],title='City Atlas · '+cities(c);
 const ks=Array.from(new Set(r.filter(p=>p.rank).map(p=>p.category))).sort();
 return '<?xml version="1.0" encoding="UTF-8"?>\n<kml xmlns="http://www.opengis.net/kml/2.2"><Document><name>'+xml(title)+'</name><description>26 December 2026. The number before the name gives the overall rank. Marker positions are approximate. Includes data © OpenStreetMap contributors under ODbL 1.0.</description>\n'+markers+'\n'+ks.map(k=>folder(k,r.filter(p=>p.rank&&p.category===k))).join('')+folder('Additional selections',r.filter(p=>!p.rank),false)+'</Document></kml>';
};
const yesURL=u=>{const x=new URL(u);assert.equal(x.protocol,'https:',u);assert(!x.username&&!x.password);return u};
const dist=(p,q)=>Math.round(111195*Math.hypot(p.lat-q.lat,(p.lon-q.lon)*Math.cos((p.lat+q.lat)*Math.PI/360)));
for(const c of codes){
 const r=data[c],m=stats[c],top=r.slice(0,300),lookup=new Map(r.map(p=>[p.key,p]));
 const file=fileCity(c),area=cities(c);
 assert.equal(top.length,300);
 assert.equal(m.extra,r.length-300);
 assert.equal(r.filter(p=>p.pick).length,24);
 assert.equal(m.routes.length,5);
 const cnt={},seen=new Set();
 for(const [i,p] of r.entries()){
  assert.equal(p.rank,(i<300?i+1:0));
  assert(p.lat>1&&p.lat<43&&p.lon>100&&p.lon<145,p.name);
  assert.equal(p.city,c);
  assert.equal(p.sources[0].url,p.url);
  assert(p.name&&p.note&&p.area);assert(p.sources.length<=3);
  assert(p.sources[0].eligible);
  assert.equal(p.rating,p.sources[0].rating);
  assert.equal(p.reviews,p.sources[0].reviews);
  assert(Math.abs(score(p.rating,p.reviews)-p.score)<1e-8);
  assert.equal(p.support,p.sources.filter(x=>x.eligible).length);
  assert.equal(p.different,p.sources.some(x=>x.reviews>p.reviews&&x.rating<4.3));
  assert(!seen.has(p.url),'Duplicate primary link '+c+' '+p.name+' '+p.url);
  seen.add(p.url);
  if(p.rank){
   if(i)assert(top[i-1].score>=p.score-1e-8);
   cnt[p.group]=(cnt[p.group]||0)+1;
   assert.equal(p.cr,cnt[p.group]);
  }
  for(const link of [p.url,p.amap,p.maps,p.anchor,p.site].filter(Boolean))yesURL(link);
  for(const [j,s] of p.sources.entries()){
   assert(s.list&&s.url&&s.listing);
   assert.equal(s.eligible,(s.reviews>=300&&s.rating>=4.3)||(s.reviews>=50&&s.rating>=4.4));
   assert(!s.eligible||s.reviews<=p.reviews);
   proof.push([tid(p),area,p.rank||'',p.name,j?'Comparison':'Primary',s.source,s.listing,s.rating.toFixed(1),s.reviews,s.shown,yn(s.rounded),yn(s.eligible),s.date,yesURL(s.url),yesURL(s.list),s.modified||'']);
  }
  methods.push([tid(p),area,p.rank||'',p.name,p.rating.toFixed(1),p.reviews,yn(p.rounded),((p.rating*p.reviews+400)/(p.reviews+100)).toFixed(8),(.2*Math.log2(p.reviews)).toFixed(8),p.score.toFixed(8),score(p.rating,p.reviews,.15).toFixed(8),score(p.rating,p.reviews,.25).toFixed(8),p.source,p.support,yn(p.different),p.url]);
  pts.push({type:'Feature',id:tid(p),geometry:{type:'Point',coordinates:[p.lon,p.lat]},properties:{atlas_id:tid(p),destination:area,name:p.name,local_name:p.native||null,category:p.category,area:p.area,rank:p.rank||null,category_rank:p.cr||null,rating:p.rating,review_count:p.reviews,count_rounded:p.rounded,score:p.score,first_visit:p.pick,note:p.note,source:p.source,source_url:p.url,venue_url:p.site||null,address:p.addr||null,nearest_rail:p.station?.[0]||null,rail_m:p.station?.[1]??null,pin_source:p.anchor,pin_note:p.pinnote||null,map:p.amap||p.maps,matched_qualifying:p.support,larger_below_4_3:p.different,accessed:p.date,'marker-color':'#'+swatch[p.group]}});
 }
 const totals=[area,m.region,m.total,m.pool,top.length,m.areas,m.extra,new Set(r.map(p=>p.area)).size,Math.min(...top.map(p=>p.rating)),Math.min(...top.map(p=>p.reviews)),m.rounded,top.filter(p=>p.support>1).length,top.filter(p=>p.different).length,top.filter(p=>p.site).length,top.filter(p=>p.station).length,...['Ctrip','Tripadvisor','Google via Wanderlog','Google via Top-Rated.Online'].map(k=>m.bySource[k]||0),top[299].score.toFixed(6),...[.1,.15,.25,.3].map(k=>m.sens[k])];
 outlines.push(totals);
 for(const [i,v] of m.routes.entries()){
  const stops=v.ids.map(k=>lookup.get(k));
  assert(stops.length>=2&&stops.every(Boolean)&&new Set(v.ids).size===stops.length);
  for(const [j,p] of stops.entries())steps.push([tid(p),area,i+1,v.title,j+1,p.rank||'',p.name,p.native,p.area,p.category,j?dist(stops[j-1],p):'',p.amap||p.maps,v.info]);
 }
 const stations=read('geo/'+c+'-stations.json');
 for(const [lat,lon,en,key,native] of stations)rail.push([area,key,en,native,lat,lon,osmurl(key)]);
 for(const [lab,lat,lon,size] of read('tiles/'+c+'.labels'))tag.push([area,lab,lat,lon,size]);
 for(const [lat,lon,deg,len,priority,label] of read('tiles/'+c+'.roads'))roll.push([area,label,lat,lon,deg,len,priority]);
 say('Map reference/Layers/'+file+'.bin',fs.readFileSync('tiles/'+c+'.bin'));
 const cats=Array.from(new Set(top.map(p=>p.category))).sort();
 for(const cat of cats)counts.push([area,cat,top.filter(x=>x.category===cat).length,r.filter(x=>!x.rank&&x.category===cat).length]);
 say('Maps/'+file+'.kml',kml(c));
 csv('Rankings/'+file+'.csv',headers,top.map(row));
 console.log(area,top.length,m.extra,'lowest ranked',top.at(-1).name);
}
csv('All ranked places.csv',headers,ranked.map(row));
csv('First visit.csv',headers,ranked.filter(p=>p.pick).map(row));
csv('Additional places.csv',headers,extras.map(row));
csv('Outings.csv',['Atlas ID','Destination','Outing number','Outing','Stop','Rank','Name','Local name','Area','Category','Direct distance from previous pin (m)','Map','Outing notes'],steps);
csv('Evidence/Source pairs.csv',['Atlas ID','Destination','Rank','Name','Role','Platform and provider','Listing name','Stars','Reviews','Displayed count','Rounded count','Meets threshold','Date checked','Place or reference page','Discovery page','Directory page modified'],proof);
csv('Evidence/Scores.csv',['Atlas ID','Destination','Rank','Name','Stars','Reviews','Rounded count','Adjusted rating','Popularity bonus','Score','Score at 0.15','Score at 0.25','Source','Qualifying sources','Larger listing below 4.3','Source page'],methods);
csv('Evidence/Summary.csv',['Destination','Scope','Source listings screened','Candidates after filters','Ranked','Areas in 300','Additional','Areas with additions','Minimum stars in 300','Minimum reviews in 300','Rounded counts','At least two qualifying sources','Larger listing below 4.3','Visitor information links','Near a rail station','Ctrip','Tripadvisor','Google via Wanderlog','Google via Top-Rated.Online','Score at rank 300','Retained at 0.10','Retained at 0.15','Retained at 0.25','Retained at 0.30'],outlines);
csv('Evidence/By category.csv',['Destination','Category','Ranked','Additional'],counts);
const pool=codes.flatMap(c=>read('data/'+c+'_pool.json').table);
assert(pool.length===codes.reduce((s,c)=>s+stats[c].pool,0));
csv('Evidence/Candidate scores.csv',['Candidate ID','Destination','Selection','Source title','Stars','Reviews','Displayed count','Rounded count','Score at 0.20','Position at 0.20','Position at 0.15','Position at 0.25','Position at 0.10','Position at 0.30','Rating source','Source link','Date checked'],pool);
csv('Map reference/Stations.csv',['Destination','OSM ID','Label','Local name','Latitude','Longitude','Source'],rail);
csv('Map reference/Area labels.csv',['Destination','Area','Latitude','Longitude','Label weight'],tag);
csv('Map reference/Street labels.csv',['Destination','Name','Latitude','Longitude','Angle in degrees','Span in m','Drawing priority'],roll);
say('Maps/Places.geojson',JSON.stringify({type:'FeatureCollection',attribution:'Includes locations from OpenStreetMap contributors under ODbL 1.0. See Map reference for credits.',features:pts}));
const text=(name,items)=>say(name,'\uFEFF'+items.join('\r\n')+'\r\n');
const n=v=>v.toLocaleString('en-US');
const sum=key=>ranked.filter(x=>x[key]).length;
const summary=[
 'CITY ATLAS    /    26 DECEMBER 2026','',
 n(ranked.length)+' ranked places   ·   '+extras.length+' additional picks   ·   '+n(codes.length*5)+' outings','',
 'GET STARTED','',
 'Open First-Visits.pdf for a phone-friendly introduction. Tap a destination to see',
 'a map of the outings and links to the 24 first-visit picks. The links to ratings,',
 'visitor websites and navigation apps need a connection.','',
 'Open City-Atlas.html in a browser. The map, rankings and visit notes work offline.',
 'For a shorter list choose First visit. For a sequence of nearby stops choose Outings.',
 'Select any place for its review source, map, nearby rail station and more details.',
 'Use the sort menu to choose Near a station. Enter a local or English station name',
 'and select a result to order your filtered list by straight-line distance. The',
 'dashed circle marks an approximate 1 km radius. Use Nearby for a similar view',
 'centred on any place. Choose Rank within 1 km for the highest-ranked places in',
 'that circle. Confirm actual routes with a current transit map.',
 'A search with matches outside the top 300 offers to show them separately.',
 'Expand a score to see the matched sources and how the position changes with the',
 'weight given to review count. Use Filters to adjust it. Links need a connection.',
 'Saved places stay in your browser when local storage is available. Export a CSV to',
 'keep a backup. Use Import CSV in Saved to bring a list onto another device. It reads',
 'only the first column of an Atlas export and checks each Atlas ID against this edition.',
 '',
 'Open City-Atlas.xlsx in a spreadsheet app for the nine destination tables, additional',
 'places and outings. Use the Guide sheet for links and the popularity control. The',
 'published ranks stay fixed when you change the weight or sort a table.','',
 'THE LISTS','',
 'All ranked places.csv   One row per ranked place, in destination and rank order.',
 'Rankings                The same 300 places per destination, in individual CSV files.',
 'First visit.csv         The 24 editorial picks per destination, in rank order.',
 'Additional places.csv   Qualifying places outside the published 300. No rank assigned.',
 'Outings.csv             Ordered stops and outing descriptions. Distances are direct.',
 'Maps                    KML by destination and one GeoJSON collection of every pin.',
 'Evidence                Sources, scores, counts by category and sensitivity checks.',
 'Map reference           Attribution, station locations and offline map layers.',
 'Method.txt              Selection rules, score, geographic limits and column guide.',
 '',
 'Evidence/Candidate scores.csv includes all '+n(pool.length)+' inputs to the rankings. Filter by',
 'destination and sort a position column from low to high to test another weighting.',
 'Entries marked Research only are provided to reproduce the calculation. Only the',
 'ranked list and additional selections received a full editorial review.',
 '',
 'Map imports use longitude and latitude in WGS84. For mainland China, use the Amap',
 'links for local navigation. For an import tool that asks for columns, choose Latitude',
 'and Longitude for location and Name as the label. Import one destination at a time.',
 'For CSV files choose UTF-8 with a comma delimiter. Atlas ID joins records across files.',
 'An apostrophe before an initial plus sign keeps a name as text in spreadsheet apps.',
 '',
 'COVERAGE','',
 ...codes.map(c=>{let m=stats[c];return cities(c).padEnd(13)+' 300 ranked   '+String(m.extra).padStart(2)+' additional    '+n(m.pool).padStart(6)+' candidates    '+m.areas+' '+m.labels}),
 '',
 'The scores combine public star ratings and review counts. Venue age, local platform',
 'use and visitor mix affect both. This is a researched snapshot, with no guarantee of',
 'complete coverage. Verify opening, booking and access details with each operator.',
 'Review counts can include ratings without written comments.',
 '',
 n(sum('rounded'))+' primary counts in the rankings were displayed in abbreviated form.',
 n(ranked.filter(x=>x.support>1).length)+' ranked places had matching evidence on at least two qualifying platforms.',
 n(sum('different'))+' had a larger matched listing below 4.3. See the flag and both linked sources.',
 n(sum('site'))+' ranked places have an additional website link for planning.',
 'Map data includes © OpenStreetMap contributors. See Map reference for credits.'
];
text('Read me.txt',summary);
console.log('ALL',ranked.length,extras.length,proof.length,steps.length,rail.length);

const example=ranked.find(p=>p.key==='c75611')||ranked[0];
const explanation=`CITY ATLAS    /    METHOD
Prepared from listings checked on 26 December 2026

A place can rate highly with only a handful of visitors. An old landmark can attract
huge review volume despite a middling score. This list sets a floor on both measures
and then uses the same score in all nine destinations.

1   Scope and coverage

Shanghai was the pilot. Its candidate list was expanded in successive passes, then
rescored using the common rule. The same procedure was applied to the other places.
All nine published rankings use the final settings.

The search covered public attraction and restaurant pages, local guide categories,
neighbourhood and city directories, and links to nearby venues. Larger destinations
also drew on separate ward or city searches. Entries were matched using place IDs,
exact and translated names, street addresses, coordinates and linked listing IDs.
Close calls were reviewed for branch, venue and building identity. Visits to the
same complex can sometimes have separate listings, especially if separately ticketed.

Geographic scope for each list

${codes.map(c=>'  '+cities(c).padEnd(13)+' '+stats[c].region).join('\n')}

Tokyo includes western municipalities, but Tokyo Disney Resort in Chiba falls outside
the boundary. The Osaka and Kyoto lists cover the cities. Taiwan is one overall list,
so high-volume urban centres have an advantage. Use the separate regional selections
and the Area filter to explore the rest of Taiwan. No Tokyo ward or Taiwan county
was given a quota in the 300.

The focus is on visitor destinations such as sights, activities, places to eat and
drink, and shops. The screening removed known permanent closures, routine services,
lodging as such, ordinary transport stops, most generic fast-food branches, tour
offices and duplicate entrances. A museum in a hotel, a station of architectural
interest or a class at a fixed studio can qualify in its own right. Branches offering
substantially the same experience were grouped, keeping the highest-scoring example.
The review totals of those branches were kept separate. Boundaries between a place
and an experience, or between similar branches, involve judgment.

2   Evidence and eligibility

Every published place has at least one single listing with both values together.
The minimum is either

  • 4.4 out of 5 and 50 ratings
  • 4.3 out of 5 and 300 ratings

These are inclusive thresholds. A place at 4.2 misses the cut even with 50,000
reviews. A place at 5.0 with 49 reviews also misses it. The additional selections
use the same eligibility rule. There is no target share by district, category or
review platform within any ranked list.

The sources are Ctrip, Tripadvisor and Google Maps figures displayed by Wanderlog
or Top-Rated.Online. The two Google directories count as one source. A repeated
Google place ID was normally resolved in favour of the more precise listing.
For cross-platform matches, the eligible pair with the largest count supplies
both rating and count. Equal counts prefer Ctrip, then the source record key.
Reviews across platforms are never summed. A platform may report ratings without
written text in its total. Counts measure accumulated attention on a platform.
They cannot establish actual visitor numbers, current foot traffic or local appeal.

Evidence/Source pairs.csv gives the matched observations used for each place. The
first is the scoring pair. Other rows are comparisons, including some below the
threshold. A link may point to a guide or nearby-place card. On Ctrip, use the
local name to locate a card in the related places section. In a few cases a listing
and its discovery page showed different values. The stored pair came from a single
observation, preferring the matched detail page when it supplied both values.
“Date checked” is the collection date. Some figures were cached earlier. Where
available, the final column records when Top-Rated.Online last modified its page.
The page date does not establish when the underlying Google rating was updated.
Live values, redirects, translations, listing names and web access may change.

The flag “Larger listing below 4.3” identifies a comparison with more reviews than
the selected pair and a rating under 4.3. The map can hide flagged places. Its
two-source filter also requires at least two independently qualifying platforms.
A blank comparison column means no further pair was matched for this snapshot.
Evidence is incomplete, and even two platforms may have overlapping reviewers.

Top-Rated.Online sometimes displays abbreviated counts. A display of 34.9K means
34,900 for scoring purposes, with rounding flagged in the files and an ≈ symbol
in the atlas. The extra digits in calculated scores are for reproducing the order.
Tiny gaps between places are not strong evidence of a real difference in quality.

3   Recreate a score

Let R be the rating on a five-point scale and N the paired count.

  Adjusted rating = (R × N + 400) / (N + 100)
  Popularity bonus = 0.20 × log₂(N)
  Score = adjusted rating + popularity bonus

The adjustment is equivalent to starting with 100 ratings of 4.0. It shrinks small
samples toward 4.0. A doubling adds 0.20 to the popularity bonus while the rating
adjustment changes slightly with sample size. The resulting score can exceed five.

For example, ${example.name} in ${cities(example.city)} has ${example.rating.toFixed(1)} stars on ${n(example.reviews)} ratings.
Its adjusted rating is ${score(example.rating,example.reviews,0).toFixed(4)} and its bonus is ${(.2*Math.log2(example.reviews)).toFixed(4)}. The score is ${example.score.toFixed(4)}.

Within a destination, sort by the unrounded score descending, then count descending,
rating descending, the underlying source name ignoring case, and the internal record
key. Category ranks follow the same order within each category. The top 300 are
published with ranks. First-visit selections, groupings for outings and short notes
are editorial choices. They add no points.

4   Interpreting the checks

Evidence/Summary.csv counts the distinct input records screened before applying
the selection criteria. The candidate count follows matching, location, known closure,
threshold and similar-branch decisions. It includes places outside the published 300.
The “Retained” columns show how many of the original 300 would still qualify for the
top 300 if the popularity weight changed while keeping that candidate pool fixed.
They measure sensitivity to the chosen weight. They do not measure search completeness.
The workbook recalculates scores for the places it contains. The atlas reorders
those same places. Expand any score to see how a place would fare against the
full candidate pool at different weights. The Filters slider tests 41 settings
from 0 to 0.40. The published numbers always refer to the original ranking.

Evidence/Candidate scores.csv contains the entire pool behind the cutoff, with
the original source title, paired inputs, source link and positions under five
weights. Candidate ID matches Atlas ID for published places. Position 301 is
the first place outside the top 300 for that weight.
For example, to inspect which alternatives enter when rating matters more,
select a destination, filter Position at 0.20 to values greater than 300, and
filter Position at 0.15 to values of 300 or less. To try your own setting, calculate
(Stars × Reviews + 400) ÷ (Reviews + 100) + weight × log₂(Reviews) for each row.
Sort by that value and use the tie rules in section 3, with Source title and
Candidate ID as the last two keys. Retain the numeric values in Reviews when
an abbreviated count appears in Displayed count.

The positions in that file are for checking the calculation. The “Research only”
rows received fewer identity and access checks than the published places.
Titles can appear in local scripts. Some entries may be outdated, represent the
same place under a different title or fall outside the intended visitor categories.
The atlas and guide include only the separately reviewed selections.

Counts by source describe only the primary scoring observations. The two directory
columns both represent Google figures. Selection, exposure and rating habits vary by
platform. Mainland lists lean more heavily on Ctrip. Scores are designed for comparing
places within a destination. Review solicitation, age, tourist traffic and differences
between categories can all shape the observed order. No review-level fraud detection
was attempted. Missing, unlocated, unverified or newly opened venues may be absent.

5   Using the files

Atlas ID is the join key for this edition. An empty rank marks an extra. First visit
indicates an editorial pick. A local name is provided when supported with reasonable
confidence. Titles, translations and descriptions are for navigation. Use the source
listing or exact pin if the display name differs from signage. A website link may lead
to a venue, its parent organization, a visitor guide or ticket information.

Addresses come from public listings and can mix languages or use older locality
names. Areas use approximate boundaries. A few Japanese locations close to ward
borders use their listed address. On the water or a boundary, the closest shore
or district can stand in for the site.
A pin for a street, mountain, large park or island represents one point. It may be
some distance from an entrance. Source corrections use other mapped observations,
OpenStreetMap or the Geospatial Information Authority of Japan. Mainland coordinates
were converted where needed from BD-09 or GCJ-02 for the offline WGS84 map. The
Amap link uses the local GCJ-02 coordinate system.

The nearest listed rail station is an orientation aid within about 1.6 km, rounded
to 10 m. The sample of stations is incomplete. Track layouts, rivers, gated areas,
stairs and opening hours can make another station more practical. All distances
are straight lines. Outing notes assume ordinary access and make no time guarantee.

Always verify opening dates, renovations, booking windows, age restrictions and
dietary or accessibility needs directly before a visit. An inclusion reports a
public rating and review count. It carries no certification of food preparation,
safety, ethical practices or suitability for a particular visitor.
`;
text('Method.txt',explanation.trim().split('\n'));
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
extract, the Hong Kong district geometry, and the subset of pin positions with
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
  Taiwan                     Taiwan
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

  Taiwan            g0v, twgeojson
  https://github.com/g0v/twgeojson

  Singapore         Urban Redevelopment Authority, Master Plan 2019
  Subzone Boundary (No Sea), data.gov.sg. Adapted to show planning areas.
  https://data.gov.sg/datasets/d_8594ae9ff96d0c708bc2af633048edfb/view
  Contains information licensed under the Singapore Open Data Licence
  https://data.gov.sg/open-data-licence

  Selected address pins in Japan use information from the Geospatial
  Information Authority of Japan, edited for this atlas.
  https://www.gsi.go.jp/ENGLISH/

Using these files

For an ordinary map import, use Maps/*.kml or Maps/Places.geojson. A KML file
puts the ranked places in category folders, with additional selections separate.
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
