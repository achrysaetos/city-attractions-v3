from pathlib import Path
f=Path('ui/views.js')
s=f.read_text().replace("less:'Passes with 20% fewer reviews'","less:'Passes with 20% fewer reviews',variant:'A second reading changes the result',date:'Check specific dates'")
s=s.replace('function showDetails(p){',"""function visitAlerts(p){
 const items=[];
 const r=p.alternative;
 if(r){
  const used=p.proof.find(x=>x.key===r.listing);
  if(used)items.push(`<b>Borderline rating.</b> The ${outbound('guide entry',used.listpage)} shows ${used.rating.toFixed(1)} from ${esc(countText(used))}. The ${outbound('place page',r.url)} checked on ${esc(r.date)} shows ${Number(r.stars).toFixed(1)} from ${fmt(r.n)}. Using this reading instead would put the visit below the bar.`)
 }
 if(p.access){
  items.push(`<b>Check dates.</b> ${esc(p.access.note)} ${outbound('Calendar or notice',p.access.link)}`)
 }else{
  const seen=new Set();
  for(const q of p.proof){
   const status=q.statusnote||q.reopen?.[2],url=q.verified||q.reopen?.[1];
   if(!status||seen.has(status)||!/^https?:\\/\\//.test(url||''))continue;
   seen.add(status);
   items.push(`<b>Access check.</b> ${esc(status)} ${outbound('See source',url)}`);
  }
 }
 return items.map(s=>`<div class="caution">${s}</div>`).join('')
}
function showDetails(p){""")
s=s.replace('${infoLine(p)}${stats(p)}','${infoLine(p)}${stats(p)}${p.access?`<div class="when">${esc(p.access.label)}</div>`:\'\'}${p.alternative?\'<div class="when">Borderline rating</div>\':\'\'}')
s=s.replace('${infoLine(p)}${stats(p,true)}','${infoLine(p)}${stats(p,true)}${visitAlerts(p)}')
s=s.replace("outbound('Source',proof.url)","outbound('Source',proof.key.startsWith('p')?proof.listpage:proof.url)")
s=s.replace("outbound('Index',q.listpage)","outbound('Rating page',q.listpage)")
s=s.replace("const title=esc(p.name);","const title=esc(p.name);")
s=s.replace('The audit shows the exact formulas and rejected candidates.', 'The companion audit gives the formulas and reasons for exclusions.')
s=s.replace('<h3>What can still be missing</h3>',"""<h3>Checking the evidence</h3>
 <p>Some directories show different review figures for the same Google listing on the list and place pages. An amber warning identifies cases where using the second reading would change admission. The two readings never count as independent sources.</p>
 <p>Check dates marks selected calendar-dependent visits, including announced reopenings. It is a prompt to verify dates. The atlas cannot confirm live availability or cover every closure.</p>
 <h3>What can still be missing</h3>""")
f.write_text(s)

