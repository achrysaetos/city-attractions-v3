'use strict';
const $=id=>document.getElementById(id);
const {cities,groups,sources,layers,tests}=JSON.parse($('data').textContent);
const codes=Object.keys(cities),mobile=matchMedia('(max-width:780px)');
const colors={L:'#15605f',A:'#66539a',H:'#9b5023',N:'#397549',X:'#265e91',S:'#a25576',F:'#b64429',C:'#84521f',B:'#7a4075'};
const family={L:'sights',A:'sights',H:'sights',N:'sights',X:'sights',S:'shops',F:'food',C:'food',B:'food'};
const cn={sh:'上海',sz:'深圳',bj:'北京'};
const esc=s=>String(s??'').replace(/[<>&"']/g,c=>({'<':'&lt;','>':'&gt;','&':'&amp;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=x=>Number(x).toLocaleString('en-US'),pad=n=>String(n).padStart(2,'0');
const countText=p=>(p.rounded?'≈':'')+p.shown;
const dist=(a,b)=>Math.hypot((a.lon-b.lon)*Math.cos((a.lat+b.lat)*Math.PI/360),a.lat-b.lat)*111195;
const lengthText=d=>d<25?'<25 m':d>=1000?(d/1000).toFixed(d<10000?1:0)+' km':Math.round(d/10)*10+' m';
const artists={
 search:'<circle cx="10.6" cy="10.6" r="7.25"/><path d="m16.2 16.2 5 5"/>',
 tune:'<path d="M3 7h4m4 0h10M3 17h10m4 0h4"/><circle cx="9" cy="7" r="2.4"/><circle cx="15" cy="17" r="2.4"/>',
 info:'<circle cx="12" cy="12" r="9"/><path d="M11.8 11v5m0-9v.45"/>',
 mark:'<path d="M5.6 3.5a1 1 0 0 1 1-1h10.8a1 1 0 0 1 1 1v17.7l-6.4-4.4-6.4 4.4Z"/>',
 first:'<path d="M10 2c-.8 6-2 8-8 9 6 1 7.2 3.2 8 9 1-5.8 2.2-8 8-9-5.8-1-7-3-8-9Zm8 0v5m-2.5-2.5h5M19 16v5m-2.5-2.5h5"/>',
 star:'<path stroke-width=".8" fill="currentColor" d="m12 1.9 3.08 6.46 7 .92-5.15 4.9 1.3 7-6.23-3.4-6.22 3.4 1.28-7-5.13-4.9 7-.92Z"/>',
 down:'<path d="m6 9 6 6 6-6"/>',
 right:'<path d="m9 5 7 7-7 7"/>',
 next:'<path d="M4 12h16m-7-7 7 7-7 7"/>',
 link:'<path d="M10 5H5a1 1 0 0 0-1 1v13a1 1 0 0 0 1 1h13a1 1 0 0 0 1-1v-5M13 4h7v7M10 14 20 4"/>',
 sort:'<path d="M7 20V4M3 8l4-4 4 4m6-4v16m-4-4 4 4 4-4"/>',
 save:'<path d="M12 3v12m-4-4 4 4 4-4M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3"/>',
 layers:'<path d="m12 3 10 5-10 5L2 8Zm-10 9 10 5 10-5M2 16l10 5 10-5"/>',
 map:'<path d="m2.5 5.5 6-2.5 7 2.5 6-2.5v15.5l-6 2.5-7-2.5-6 2.5ZM8.5 3v15.5m7-13V21"/>',
 list:'<path d="M3 5h1m4 0h13M3 12h1m4 0h13M3 19h1m4 0h13"/>',
 pin:'<path d="M19.5 10c0 4.5-7.5 11.4-7.5 11.4S4.5 14.5 4.5 10a7.5 7.5 0 0 1 15 0Z"/><circle cx="12" cy="10" r="2.6"/>',
 walk:'<circle cx="5" cy="18" r="2.5"/><circle cx="19" cy="6" r="2.5"/><path d="M7.5 18H16a3 3 0 0 0 0-6H8a3 3 0 0 1 0-6h8.5"/>',
 fit:'<path d="M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6"/>',
 target:'<circle cx="12" cy="12" r="7.25"/><circle cx="12" cy="12" r="2" fill="currentColor"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3"/>',
 train:'<rect x="5" y="3" width="14" height="15" rx="3"/><path d="m5.2 21 3-3m10.6 3-3-3M5 10h14M9 14h.2m5.6 0h.2M12 3v7"/>',
 copy:'<rect x="8" y="8" width="12" height="13" rx="2"/><path d="M15 5.5V4a1 1 0 0 0-1-1H5a1.5 1.5 0 0 0-1.5 1.5V15A1.5 1.5 0 0 0 5 16.5h.5"/>',
 check:'<path d="m4 12 5 5L20 6"/>',
 close:'<path d="M5 5l14 14M5 19 19 5"/>'
};
function ico(id,size=18,filled=false){
 return `<svg viewBox="0 0 24 24" width="${size}" height="${size}" aria-hidden="true" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round" fill="${filled?'currentColor':'none'}">${artists[id]}</svg>`;
}
function outbound(name,href,cls='',icon=''){
 return `<a target="_blank" rel="noreferrer noopener" class="${cls}" href="${esc(href)}">${icon}${esc(name)}${ico('link',14)}</a>`;
}
const norm=s=>String(s||'').normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[’'‘-]/g,'').replace(/[^\p{L}\p{N}]+/gu,' ').trim();
const score=(p,w)=>p.adj+w*Math.log2(p.reviews/p.b)+p.confirmation;
const wIndex=w=>Math.round(100*w);
const positionAt=(p,w)=>p.positions[wIndex(w)];
function urlFor(p,amap=false){
 const city=p.city,local=p.native||p.name;
 if(amap&&p.am) return 'https://uri.amap.com/marker?position='+p.am+'&name='+encodeURIComponent(local)+'&coordinate=gaode&callnative=0';
 const term=local.replace(/ · /g,' ')+' '+(cn[city]&&p.native?cn[city]:(city==='tw'?p.area+' ':'')+cities[city].meta.city);
 const byPin=Boolean(p.pinnote)&&!cn[city];
 const paras=new URLSearchParams({api:1,query:byPin?p.lat.toFixed(6)+','+p.lon.toFixed(6):term});
 if(p.placeid&&!byPin)paras.set('query_place_id',p.placeid);
 return 'https://www.google.com/maps/search/?'+paras;
}
const memoryKey='city-atlas.26.12.v2';
let saved=new Set(),canSave=true;
for(const code of codes){
 const source=cities[code];
 source.lookup=new Map();
 for(const p of source.rows){
  p.city=code;p.uid=code+'-'+p.key;
  p.searchable=norm([p.name,p.native,p.alias,p.addr,p.note,p.why,p.reason,p.area,...p.proof.map(o=>o.listing),groups[p.group],p.station?.[0]].join(' '));
  source.lookup.set(p.key,p);
 }
}
function getByUID(uid){
 const [c,k]=uid.split('-');
 return cities[c]?.lookup?.get(k);
}
try{
 const a=JSON.parse(localStorage.getItem(memoryKey)||'[]');
 if(Array.isArray(a))saved=new Set(a.filter(s=>typeof s==='string'&&getByUID(s)));
}catch(e){canSave=false}
const blank=()=>({quick:'all',query:'',group:'',area:'',rating:0,reviews:0,order:'rank',w:.15,near:null,radius:false,extent:false,route:null,test:'',guard:'',onlySaved:false,evidence:''});
let code='sh',atlas=cities.sh,meta=atlas.meta,all=atlas.rows,state=blank(),visible=[],pool=[],selected=null,hovered=null,highlighted=null,panelMode='',tipTimer,toastTimer;
function notifyUser(text){
 const n=$('toast');n.textContent=text;n.classList.add('visible');clearTimeout(toastTimer);
 toastTimer=setTimeout(()=>n.classList.remove('visible'),2400)
}
function setLink(p){
 try{history.replaceState(null,'','#'+code+(p?'/' +p.key:''))}catch(e){}
}
function inScope(p){
 return passesFilters(p);
}
function passesFilters(p,ignoreRadius=false){
 if(state.near&&state.radius&&!ignoreRadius&&dist(p,state.near)>1000)return false;
 if(state.onlySaved&&!saved.has(p.uid))return false;
 if(state.evidence==='broad'&&p.different)return false;
 if(state.evidence==='agree'&&!p.verified)return false;
 if(state.evidence==='check'&&!p.different)return false;
 if(state.evidence==='single'&&p.proof.length!==1)return false;
 if(state.evidence==='multi'&&p.proof.length<2)return false;
 if(state.evidence==='stable'&&!p.stable)return false;
 if(state.test&&p.test!==state.test)return false;
 if(state.guard==='strict'&&p.second)return false;
 if(state.guard==='second'&&!p.second)return false;
 if(state.guard==='tiny'&&!p.small_flip)return false;
 if(state.guard==='sensitive'&&!p.tick.length)return false;
 if(state.guard==='resilient'&&p.tick.length)return false;
 if(state.guard==='certain'&&(!p.stable||p.different||p.second||p.roundrisk||!p.robust||p.tick.length))return false;
 if(state.guard==='near'&&!p.roundrisk)return false;
 if(state.guard==='clear'&&(p.roundrisk||!p.robust))return false;
 if(state.quick==='first'&&!p.pick)return false;
 if(!['first','all'].includes(state.quick)&&family[p.group]!==state.quick)return false;
 if(state.group&&p.group!==state.group||state.area&&p.area!==state.area||state.rating>p.rating||state.reviews>p.reviews)return false;
 if(state.query){
  const terms=norm(state.query).split(' ');
  if(!terms.every(t=>p.searchable.includes(t)||p.searchable.replace(/ /g,'').includes(t)))return false;
 }
 return true;
}
function calculate(){
 if(state.route!=null){
  pool=meta.routes[state.route].ids.map(k=>atlas.lookup.get(k)).filter(Boolean);
  visible=pool.slice();return;
 }
 pool=all.filter(inScope);
 const compare={
  rank:(a,b)=>(a.rank||1e4)-(b.rank||1e4),
  reviews:(a,b)=>b.reviews-a.reviews||b.rating-a.rating,
  rating:(a,b)=>b.rating-a.rating||b.reviews-a.reviews,
  avg:(a,b)=>b.avg-a.avg||b.reviews-a.reviews,
  az:(a,b)=>a.name.localeCompare(b.name,'en'),
  score:(a,b)=>positionAt(a,state.w)-positionAt(b,state.w),
  near:(a,b)=>dist(a,state.near)-dist(b,state.near)
 }[state.order];
 pool.sort((a,b)=>compare(a,b)||b.score-a.score||a.name.localeCompare(b.name,'en'));
 visible=state.extent?pool.filter(inView):pool.slice()
}
function infoLine(p){
 return `<div class="meta" style="--cat:${colors[p.group]}"><i class="dot"></i><span class="cat">${esc(groups[p.group])}</span><span class="sep">·</span>${esc(p.area)}</div>`;
}
function stats(p,details=false){
 const key=p.proof[0].type;
 const title=['w','d'].includes(key)?'Google':sources[key];
 const other=state.order==='score'?'Score '+score(p,state.w).toFixed(2):state.near?esc(lengthText(dist(p,state.near))):'';
 return `<div class="ratings"><b class="rating">${ico('star',15,true)}${p.rating.toFixed(1)}</b><span>${esc(countText(p))} reviews</span><span class="sep">·</span><span class="source">${esc(title)}</span>${p.proof.length>1?`<span class="combined" title="Combined rating across ${p.proof.length} platforms">${p.avg.toFixed(2)} combined</span>`:'<span class="one">One platform</span>'}${p.different&&!details?'<span class="diffFlag" title="At least one listing rates this place below 4.3">Ratings vary</span>':''}${p.second&&!details?'<span class="secondFlag">Second look</span>':''}${state.order==='score'&&score(p,state.w)+1e-12<p.cut?'<span class="diffFlag">Below new cutoff</span>':''}${other&&!details?' <span class="distance">'+other+'</span>':''}</div>`;
}
function bookmark(p){
 const active=saved.has(p.uid);
 return `<button data-do="mark" data-key="${p.uid}" class="save ${active?'on':''}" aria-pressed="${active}" aria-label="${active?'Unsave':'Save'} ${esc(p.name)}" title="${active?'Remove from saved':'Save this place'}">${ico('mark',20,active)}</button>`;
}
function sumRoute(r){
 let v=0;
 for(let i=1;i<r.ids.length;i++)v+=dist(atlas.lookup.get(r.ids[i-1]),atlas.lookup.get(r.ids[i]));
 return esc(lengthText(v))
}
