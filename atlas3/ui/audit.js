'use strict';
const $=k=>document.getElementById(k),data=JSON.parse($('DATA').textContent),{cities,cats,sources,policy,rows}=data;
const esc=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'",'&#39;');
const fmt=x=>Number(x).toLocaleString('en-US'), norm=s=>s.normalize('NFKD').toLowerCase().replace(/[\u0300-\u036f]/g,'').replace(/[^\p{L}\p{N}]/gu,'');
const states=['Ranked','Passed ratings, declined','Below review thresholds','Visit point unverified','Outside the scope','Guide name only'];
const modes={
 all:['All records',x=>true,'Includes names outside the five categories, unresolved pins and selected examples from guides with no firm rating match.'],
 selected:['Ranked places',x=>x[3]===0,'All ranked visits pass the numerical requirements and the editorial visitor test.'],
 notable:['Frequently mentioned omissions',x=>x[3]!==0&&x[11]>=2,'Examples outside the selection with at least two publisher families in the guide comparison. A name can refer to a wider area or a feature within a ranked visit.'],
 repeats:['Repeated names, declined',x=>x[3]===1&&data.repeats[x[0]],'A related guide name appeared across at least three publishing families. Each candidate passed the numerical test. Open a result to see a related visit or an alternative.'],
 visitor:['Good numbers, declined',x=>x[3]===1,'These candidates passed a numerical path. The review found a stronger alternative, unresolved concern or too little reason to make a separate trip.'],
 low:['Below review thresholds',x=>x[3]===2,'These listings missed at least one requirement on every path or triggered the veto. They did not receive a uniform editorial review.'],
 close:['Close to passing',x=>x[3]===2&&!!(x[10]&48),'A 0.1-star increase on a single platform or 25% more reviews across all listings would trigger visitor review. These are tests of sensitivity. Neither change has been observed.'],
 dissent:['One omitted source changes the result',x=>x[3]===2&&!!(x[10]&64),'With one platform left out, the numbers would qualify. All matched, admissible platforms were used in the final decision.'],
 unresolved:['Unverified visit point',x=>x[3]===3,'These records lack a confirmed public visit point for the listed unit. They include some operator profiles, remote sites and suppliers with a separate, more precise program listing.'],
 pin:['Good numbers, pin unclear',x=>x[3]===3&&!!(x[10]&128),'The rating test passed, but the record lacked a verified visitor location. A supplier rating cannot stand in for a particular trip.'],
 scope:['Outside the scope',x=>x[3]===4,'Includes ordinary services and listings outside the defined destination types. This is a sample of what the discovery process encountered.'],
 unmatched:['Guide name only',x=>x[3]===5,'Selected guide leads without a comparable direct rating match. These examples have no rating verdict and do not contribute to the screened-record count.'],
 fragile:['Sensitive picks',x=>x[3]===0&&!!(x[10]&1),'If a single contributing listing fell by 0.1 stars, these visits could miss the cut. Current recorded figures meet the requirements.'],
 spread:['Picks with disagreement',x=>x[3]===0&&!!(x[10]&4),'The highest and lowest recorded ratings for the same visit differ by 0.4 stars or more. Check the size of both audiences.'],
 lone:['One platform only',x=>x[3]===0&&x[8].length===1,'Only one review platform supplied a usable comparison for this specific visit. Guides may also describe it.'],
 strong:['Strongest evidence',x=>!!(x[10]&1024),'At least two supporting platforms, a spread below 0.4 stars and a pass after each separate test of a missing platform or 0.1-star decrease.'],
 revised:['Added after the first list',x=>x[3]===0&&x[14]!=='Kept','The decision note identifies the prompt for another look. Each addition then had to meet the same review and visitor criteria.'],
 removed:['Removed from the first list',x=>x[14]==='Removed','These appeared on the fixed first list. New evidence, a corrected identity or a stronger alternative changed the decision.']
};
const sortlabels={match:'Best match',guides:'Guide families',volume:'Lead reviews',rating:'Lead stars',rank:'City and rank',name:'Name'};
const options=(k,obj)=>$(k).innerHTML=Object.entries(obj).map(([a,b])=>`<option value="${a}">${esc(b)}</option>`).join('');
options('city',{'*':'All cities',...cities});options('type',{'*':'All categories',...cats});
options('mode',Object.fromEntries(Object.entries(modes).map(([a,b])=>[a,b[0]])));options('order',sortlabels);
const lookup=new Map(rows.map((x,i)=>[x[0],i])),codes=Object.keys(cities),index=[];
const nobs=x=>x[8][0]?.[2]||0,rating=x=>x[8][0]?.[1]||0;
const rankOrd=(a,b)=>codes.indexOf(a[0].slice(0,2))-codes.indexOf(b[0].slice(0,2))||(a[4]||9999)-(b[4]||9999);
const sorters={match:(a,b)=>a[3]-b[3]||b[11]-a[11]||nobs(b)-nobs(a),guides:(a,b)=>b[11]-a[11]||nobs(b)-nobs(a),volume:(a,b)=>nobs(b)-nobs(a),rating:(a,b)=>rating(b)-rating(a)||nobs(b)-nobs(a),rank:rankOrd,name:(a,b)=>a[1].localeCompare(b[1],'en')};
const status=x=>x[3]===0?'Ranked '+fmt(x[4])+' · '+x[13]:states[x[3]];
let page=0,active=[],delay=0;
const size=10;
function score(x,q){
 const a=index[lookup.get(x[0])]||=[norm(x[0]),norm(x[1]),...x[6].map(norm),norm(x[5]),norm(cities[x[0].slice(0,2)])];
 if(a.includes(q))return 4;
 if(a.slice(1,-2).some(t=>t.startsWith(q)))return 3;
 if(a.slice(1,-2).some(t=>t.includes(q)))return 2;
 if(a.some(t=>t.includes(q)))return 1;
 return 0
}
function notes(x){
 const lines=[],f=x[10],sel=x[3]===0;
 if(sel||x[3]===1){
  if(f&1)lines.push('A 0.1-star drop on one listing can reverse the rating test.');
  if(f&8)lines.push('With 20% fewer reviews the numbers would fall short.');
  if(x[8].length>1)lines.push(f&2?'Omitting a single platform can reverse the rating result.':'The numbers hold up after removing any one platform.');
  else lines.push('Only one platform is represented.');
 }
 if(x[3]===2){
  if(f&16)lines.push('A 0.1-star rise on one listing could clear the numerical test.');
  if(f&32)lines.push('Increasing all counts by 25% would clear the numerical test.');
  if(f&64)lines.push('Dropping a conflicting platform would clear the numerical test.');
 }
 if(f&4)lines.push('The highest and lowest ratings differ by at least 0.4 stars.');
 if(x[3]===3&&(f&128))lines.push('The rating alone would qualify for visitor review.');
 if(f&256)lines.push('A substantial low rating blocks admission.');
 return lines.join(' ')
}
function card(x,i){
 const [id,name,g,st,rank,ward,aliases,reason,obs,paths,flag,guide,detail,priority,origin,q]=x;
 const title=aliases.find(x=>x!==name&&/[\u3040-\u30ff\u3400-\u9fff]/.test(x));
 const loc=[cities[id.slice(0,2)],ward,cats[g]].filter(Boolean).join(' · ');
 const p=obs[0];
 const compare=p?[p[1].toFixed(1)+' ★', (p[4]?'≈ ':'')+fmt(p[2])+' reviews',q!==null&&obs.length>1?q.toFixed(3)+' combined':''].filter(Boolean).join(' · '):'No direct rating recorded';
 const list=obs.map(([s,r,v,h,a,d,k])=>{
  const anchor=h?`<a href="${esc(h)}" target="_blank" rel="noopener noreferrer">${esc(sources[s])} ↗</a>`:esc(sources[s]);
  return `<div class="platform"><span>${anchor}<br><small class="detail-id">${esc(k)} · ${Number(d.slice(-2))} Dec 2026</small></span><b>${r.toFixed(1)} ★ · ${a?'≈ ':''}${fmt(v)}</b></div>`;
 }).join('');
 const others=aliases.filter(a=>a!==title&&a!==name).slice(0,8),diag=notes(x);
 const other=data.alternatives[id];
 const instead=other?'<p><b>'+esc(other[1])+'</b> &nbsp;<button type="button" class="link" data-alt="'+esc(other[0])+'">'+esc(rows[lookup.get(other[0])][1])+'</button></p>':'';
 const basis=paths?`<p><b>Numerical paths</b> &nbsp;${esc(paths.split(' | ').join(' · '))}</p>`:'';
 const families=guide>0?fmt(guide)+(guide===1?' guide family':' guide families'):(st===0?'No direct guide match':'');
 return `<details class="record" id="r-${i}"><summary><div><span class="sub">${esc(loc)}</span><h4>${esc(name)}</h4>${title?'<span class="sub">'+esc(title)+'</span>':''}</div>
  <div class="what ${st===0?'good':''}"><b>${esc(status(x))}</b><span class="sub">${esc(compare)}</span><span class="sub">${families}</span></div>
  <div class="reason">${esc(reason||detail||'No comparable direct listing was established.')}</div><span class="plus" aria-hidden="true"></span></summary>
  <div class="expand"><div><h5>${obs.length?'Source readings':'Guide comparison'}</h5>${list||'<p>Look for this name ID in Name-groups.csv and Mentions.csv to see how the guides described it.</p>'}
  <p class="detail-id">${esc(id)}${others.length?' · '+others.map(esc).join(' · '):''}</p></div>
  <div><h5>${esc(origin&&origin!=='Kept'?origin:st===0?'Why it qualified':'Decision notes')}</h5>${detail&&reason?'<p>'+esc(detail)+'</p>':''}${instead}${basis}${diag?'<p>'+esc(diag)+'</p>':''}
  ${g!=='X'?'<p class="quiet">City reference '+fmt(policy.scales[id.slice(0,2)])+' · '+esc(cats[g])+'</p>':''}
  <div class="tools">${g!=='X'?'<button type="button" data-criteria>View thresholds</button>':''}<button type="button" data-peer="${esc(id)}">Compare in this category</button></div></div></div></details>`;
}
function pager(n){
 if(n<2)return '';
 return `<button type="button" data-step="-1" ${page<=0?'disabled':''} aria-label="Previous results">← Prev</button><span>${fmt(page+1)} / ${fmt(n)}</span><button type="button" data-step="1" ${page>=n-1?'disabled':''} aria-label="Next results">Next →</button>`
}
function render(){
 const first=page*size,t=active.length,n=Math.ceil(t/size),view=active.slice(first,first+size);
 $('pages').innerHTML=$('pagefoot').innerHTML=pager(n);
 $('count').innerHTML=`<b>${fmt(t)} ${t===1?'result':'results'}</b> ${t>size?'<span> · Showing '+fmt(first+1)+'–'+fmt(first+view.length)+'</span>':''}`;
 $('scope').textContent=modes[$('mode').value][2];
 $('results').innerHTML=view.map((x,i)=>card(x,i)).join('')||'<p id="empty">No record matched this combination. Clear the filters or try a local name or shorter spelling.</p>';
 if(t===1)$('r-0').open=true;
}
function apply(){
 clearTimeout(delay);page=0;
 const c=$('city').value,g=$('type').value,m=$('mode').value,ord=$('order').value,q=norm($('term').value);
 const pred=modes[m][1],ranks=new Map(),exact=$('term').value.trim(),only=lookup.has(exact);
 document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===m));
 active=rows.filter(x=>{
  if((c!=='*'&&!x[0].startsWith(c+'-'))||(g!=='*'&&x[2]!==g)||!pred(x))return false;
  if(!q)return true;
  if(only)return x[0]===exact;
  const v=score(x,q);
  if(!v)return false;
  ranks.set(x[0],v);return true
 });
 const sort=sorters[ord];
 active.sort((a,b)=>(q&&ord==='match'?ranks.get(b[0])-ranks.get(a[0]):0)||sort(a,b)||rankOrd(a,b)||a[0].localeCompare(b[0]));
 render();
}
function focusList(){document.querySelector('.hitsline').scrollIntoView({block:'start'})}
function set(c='*',g='*',m='all',q='',ord='match'){
 $('city').value=c;$('type').value=g;$('mode').value=m;$('term').value=q;$('order').value=ord;apply()
}
$('filters').addEventListener('submit',e=>{e.preventDefault();apply();focusList()});
$('filters').addEventListener('reset',e=>{e.preventDefault();set();$('term').focus()});
$('filters').addEventListener('change',e=>{if(e.target.id!=='term')apply()});
$('term').addEventListener('input',()=>{clearTimeout(delay);delay=setTimeout(apply,125)});
$('back').onclick=()=>$('filters').scrollIntoView();
document.addEventListener('click',e=>{
 const b=e.target.closest('button');if(!b)return;const d=b.dataset;
 if(d.mode){$('mode').value=$('mode').value===d.mode?'all':d.mode;$('order').value=d.mode==='notable'?'guides':'match';apply();return}
 if(d.step){page+=Number(d.step);render();focusList();return}
 if(d.alt){set('*','*','all',d.alt);focusList();return}
 if(d.k){set('*','*','all',d.k);focusList();return}
 if(d.peer){const x=rows[lookup.get(d.peer)];set(d.peer.slice(0,2),x[2],'selected','','rank');$('filters').scrollIntoView();return}
 if(d.c||d.g){set(d.c||'*',d.g||'*','selected','','rank');$('filters').scrollIntoView();return}
 if(d.check){set('*','*',d.check,'',d.check==='notable'||d.check==='repeats'?'guides':'match');$('filters').scrollIntoView();return}
 if(d.criteria!==undefined){$('cutoffs').open=true;$('cutoffs').scrollIntoView()}
});
const theNav=[...document.querySelectorAll('nav a')];
function locate(){const a=theNav.filter(t=>$(t.hash.slice(1)).getBoundingClientRect().top<=120).pop()||theNav[0];theNav.forEach(t=>t.classList.toggle('active',t===a))}
let frame=0;window.addEventListener('scroll',()=>{if(!frame)frame=requestAnimationFrame(()=>{frame=0;locate()})},{passive:true});
const printstate=[];
window.addEventListener('beforeprint',()=>{document.querySelectorAll('section:not(#lookup) details').forEach(el=>{if(!el.open&&!el.querySelector('pre')){el.open=true;printstate.push(el)}})});
window.addEventListener('afterprint',()=>{for(const el of printstate)el.open=false;printstate.length=0});
set('*','*','all','','match');locate();
