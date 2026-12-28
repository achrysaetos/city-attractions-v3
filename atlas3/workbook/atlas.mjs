import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';
const full=process.argv.includes('--full'),fast=process.argv.includes('--fast');
import { fileURLToPath } from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url)),input=root+(full?'final/':'drafts/'), outputDir=fileURLToPath(new URL('../../outputs/five-category-atlas/',import.meta.url));
const codes='sh ty ky os sz bj tw hk sg'.split(' ');
const read=async n=>JSON.parse(await fs.readFile(n+'.json','utf8'));
const guideReport=await read(root+'builds/proofs/guide-data');
const byKey=new Map(guideReport.places.map(p=>[p.c+'-'+p.k,p]));
const categoryName=guideReport.labels;
function citations(c,ids){
 const publication=guideReport.src[c],seen=new Set();
 const newest=ids.map(id=>({...publication[id],id})).sort((l,r)=>(r.modified||r.published||'').localeCompare(l.modified||l.published||'') || l.id.localeCompare(r.id));
 return newest.filter(row=>{
   assert.ok(row.url&&row.family);
   if(seen.has(row.family))return false;
   seen.add(row.family);return true;
 });
}
const policy=await read(root+'common/policy'),cities=await Promise.all(codes.map(async c=>{let {meta,rows}=await read(input+c);
 if(fast){rows=rows.slice(0,10);meta.size=rows.length;meta.routes=meta.routes.filter(t=>t.ids.every(k=>rows.some(a=>a.key===k)));}
 for(const p of rows){
  const item=byKey.get(p.uid);
  if(full){assert.ok(item?.z&&item.n===p.name&&item.i===p.rank,p.uid)}
  p.matches=item?.h?.length||0;p.families=item?.f?.length||0;p.origins=item?.d||'Kept';
  p.editorial=citations(c,item?.h||[]);
  assert.equal(p.families,p.editorial.length);
 }
 return {c,...meta,rows};
}));
const wb=Workbook.create(),font='Helvetica Neue',dark='#233B50',blue='#336B87',body='#172C3B',header='#F2F2F2',stroke='#91AFBC';
const band='#E1ECF1',muted='#495E6B',faint='#C6D5DE',lit='#EEF5F7',boldGreen='#155C4E',white='#FFFFFF',calc='#101010',foreign='#186045';
const pages=['Guide',...cities.map(b=>b.city),'Outings','Areas','Comparison','Evidence','Rules'];
const map=Object.fromEntries(pages.map(n=>[n,wb.worksheets.add(n)]));
const details={},A=(n)=>(n>=26?A(Math.floor(n/26)-1):'')+String.fromCharCode(65+n%26),log=m=>console.log(new Date().toISOString(),m);
const val=(s,pos,x)=>s.getRange(pos).values=[[x]],fx=(s,pos,f)=>s.getRange(pos).formulas=[[f]];
function title(s,name,heading,widths,limit,freeze=0,print=''){
 const last=A(widths.length),v=s.getRange(`A2:${last}${limit}`);
 v.format.verticalAlignment='center';
 v.format.font={name:font,size:10,color:body};
 v.format.rowHeight=14;
 s.showGridLines=false;
 for(let i=0;i<widths.length;i++)s.getRange(A(i+1)+'2').format.columnWidth=widths[i];
 s.getRange('A2').format.columnWidth=2.83203125;
 val(s,'B2',heading);
 val(s,'B3',name);
 s.getRange('B2').format.font={name:font,bold:true,size:14,color:dark};
 s.getRange('B2').format.horizontalAlignment='left';
 s.getRange('B2').format.rowHeight=23;
 s.getRange('B2:'+last+'2').format.borders={bottom:{style:'thin',color:stroke}};
 s.getRange('B3').format.font={name:font,size:10,color:blue};
 s.getRange('B4').format.rowHeight=6;
 if(freeze){
  s.freezePanes.freezeRows(freeze);
  s.freezePanes.freezeColumns(3);
 }
 details[name]={hyper:[],num:pages.indexOf(name)+1,freeze,last,print,limit,plain:[],header:[]};
}
function pointer(s,n){val(s,'A'+n,'x');s.getRange('A'+n).format.font.color=faint}
function section(s,r,last,label){
 pointer(s,r);
 val(s,'B'+r,label);
 const a=s.getRange(`B${r}:${last}${r}`);
 a.format.fill=band;
 a.format.font={name:font,bold:true,size:10,color:dark};
 a.format.borders={preset:'outside',style:'thin',color:'#B4CAD5'};
}
function head(s,name,r,cols){
 pointer(s,r);let k='B'+r+':'+A(cols.length)+r;
 const a=s.getRange(k);a.values=[cols];
 a.format.fill=header;
 a.format.font={name:font,size:10,bold:true,color:dark};
 a.format.horizontalAlignment='center';
 a.format.verticalAlignment='center';
 a.format.borders={bottom:{style:'thin',color:stroke}};
 details[name].header.push(k)
}
function hyper(name,cell,address){if(address)details[name].hyper.push([cell,address])}
function underline(a){a.format.font.color=blue;a.format.font.underline='single'}
function route(s,name,addr,label,href){val(s,addr,label);hyper(name,addr,href);underline(s.getRange(addr))}
function num(s,range,fmt='#,##0'){
 let a=s.getRange(range);a.setNumberFormat(fmt);a.format.horizontalAlignment='right'
}
function context(s,addr,txt){
 val(s,addr,txt);
 let a=s.getRange(addr);a.format.font={name:font,size:10,color:muted,italic:true}
}
function table(s,addr,n){
 const t=s.tables.add(addr,true,n);t.style='TableStyleLight1';t.showFilterButton=true;t.showTotals=false;t.showBandedColumns=false;
 return t
}
function lineCount(s,w){
 let sum=0;
 for(const c of s||'')sum+=(/[^\u0000-\u0299\u2000-\u206f]/u.test(c)?1.95:/[ilI.,! '’]/.test(c)?.52:/[mwWM@A-Z]/.test(c)?1.27:1);
 return Math.max(1,Math.ceil((sum+1.5)/(w*.91)))
}
function ht(s,r,count){s.getRange('B'+r).format.rowHeight=count>1?count*14+2:14}

const sectionGap=(s,n,last,label)=>{section(s,n,last,label);s.getRange('B'+(n+1)).format.rowHeight=6};
const mark=(n)=>"'"+n+"'!",top=(n)=>"#"+mark(n)+"B2";
const fmt=(r,c,b=false)=>{r.format.font.color=c;if(b)r.format.font.bold=true};
const guide=map.Guide,walk=map.Outings,ev=map.Evidence,rule=map.Rules;
title(guide,'Guide','City Atlas    /    Nine cities in five categories',[24,12,11,12,18,12,18,16,44],42,0,'J');
route(guide,'Guide','E3','Areas',top('Areas'));
route(guide,'Guide','F3','Comparison',top('Comparison'));
context(guide,'G3','Select a city or change the gold cell below.');
guide.tabColor=dark;
const categories=Object.values(policy.category);
head(guide,'Guide',5,['Destination','Places',...categories,'Signature','First in the trial order']);
sectionGap(guide,17,'J','Explore a different balance    /    Only the trial order and trial score respond to the weight');
const params=[
 ['Popularity weight',45,'Choose 0 to 90. More points here give more influence to the review count. Use 45 for the published order.'],
 ['Rating weight',null,'The rest of the 90 points reward a high combined rating, adjusted for sample size.'],
 ['Popularity used',null,null],
 ['Total to allocate',90,'The two weights always add up to this amount. Agreement can add up to 10 more points.'],
 ['Default popularity',45,'Default weight when the input is empty or outside the allowed range.'],
 ['Baseline stars',4,'Smaller samples move further towards this baseline. The combined rating uses all matched platforms.'],
 ['Baseline count',80,'The largest listing count sets the strength of the evidence against the baseline.'],
 ['Upper rating',4.9,'The rating contribution rises from the category floor on Rules to its maximum here.'],
 ['Volume scale',6,'Popularity rises with the base-2 logarithm of one plus reviews divided by the city reference.'],
 ['Agreement points',10,'Each supporting platform contributes half the available points. Two are enough for full credit.'],
 ['Required count',100,'A supporting platform needs at least this many reviews and the supporting star rating on Rules.']
];
for(const [i,[label,x,t]]of params.entries()){
 const r=i+19;val(guide,'B'+r,label);if(x!=null)val(guide,'C'+r,x);if(t)val(guide,'D'+r,t);
 num(guide,'C'+r,[24,26].includes(r)?'0.0_0':'0_0');
}
fx(guide,'C20','=C22-C21');
fx(guide,'C21','=IF(AND(COUNT(C19)=1,C19>=0,C19<=C22),C19,C23)');
fx(guide,'D21','=IF(COUNT(C19)=0,"No weight entered. The published weight applies.",IF(OR(C19<0,C19>C22),"Outside 0 to 90. The published weight applies.","Each city keeps its published ranks. Sort by Trial rank to see the new order."))');
fmt(guide.getRange('C20:C21'),calc);fmt(guide.getRange('D21'),calc);
guide.getRange('C19').format.fill='#FFF0C7';fmt(guide.getRange('C19'),'#144EAC',true);
guide.getRange('C19').dataValidation={rule:{type:'decimal',operator:'between',formula1:0,formula2:90}};
sectionGap(guide,31,'J','Start with a city    /    A place belongs to one category, chosen for what you do there');
const defs=[
 ['Outings','Suggested sequences use only selected places. Confirm entrance times, tickets, transport and reservations.'],
 ['Evidence','Review counts, disagreement, sensitivity and sources. A blank second source means we have one platform.'],
 ['Rules','Numerical tests for each category, plus the trip that would make a visit worthwhile.'],
 ['Signature visits','Distinctive enough to define the city or the craft and worth a focused stop even on a short trip. These come first.'],
 ['Other visits','For enthusiasts and Strong all-round visit share the next group. The trial score orders each group separately.'],
 ['Map links','Select a place name for Amap in mainland China or Google Maps elsewhere. Always confirm the address.'],
 ['Rail distance','Straight-line distance from the map pin. Water, track layouts and entrances can make a station impractical.'],
 ['Source notes','Rail data © OpenStreetMap contributors, ODbL. Review figures are a December 2026 snapshot.'],
 ['Areas','Unranked neighborhoods, markets and streets that lead into selected outings.'],
 ['Comparison','See how many selections appear in guides. The last columns on each city sheet link to sample articles.']
];
for(const [i,[k,t]]of defs.entries()){
 const r=i+33;
 if(i<3||i>=8)route(guide,'Guide','B'+r,k,top(k));else val(guide,'B'+r,k);
 val(guide,'D'+r,t);
}
hyper('Guide','B40','https://www.openstreetmap.org/copyright');underline(guide.getRange('B40'));
const outings=[];
for(const b of cities){
 assert.ok(b.size===b.rows.length&&b.size<=500&&b.size>0);
 for(const o of b.routes){
  const stops=o.ids.map((k,i)=>`${i+1}. ${b.rows.find(a=>a.key===k).name}`).join('    ');
  outings.push([b.city,o.title,stops,o.info]);
 }
}
if(!outings.length&&!full)outings.push([cities[0].city,'Layout test','Sample text','Visit notes.']);
const first=Object.keys(policy.category);
const tableRules={};
title(rule,'Rules','Selection    /    Evidence required for each type of visit',[23,18,16,15,16,17,17,14,53],42,5,'J');
route(rule,'Rules','C3','Guide',top('Guide'));
head(rule,'Rules',5,['Category','Path','Min. count','Multiple','Lead stars','Combined','Support','Floor','What has to be true']);
const purposes={
 A:'A public route offers distinct things to see or do. The walk needs reviews of its own.',
 S:'An original feature, collection, view or practice gives a reason to come in person.',
 F:'Go to this branch for a specific preparation. Compare it with other versions before deciding.',
 R:'The selection, design or craft gives a reason to visit this address even if the product sells elsewhere.',
 E:'A repeatable activity has a practical start and familiar access conditions. The rating belongs to that activity.'
};
for(const [i,k]of first.entries()){
 const r=i*4+6;
 tableRules[k]=r;
 const entries=Object.entries(policy.bands[k]).map(([p,[ct,m,lead,q]],j)=>[policy.category[k],p,ct,m,lead,q,j===0?policy.agreement[k]:null,j===0?policy.floor[k]:null,j===0?purposes[k]:null]);
 rule.getRange(`B${r}:J${r+3}`).values=entries;
 rule.getRange('J'+r).format.wrapText=true;
 ht(rule,r,lineCount(purposes[k],46));
 if(i%2===0)rule.getRange(`B${r}:J${r+3}`).format.fill='#F1F6F8';
 fmt(rule.getRange('B'+r),dark,true);
 rule.getRange(`B${r}:J${r}`).format.borders={top:{style:'thin',color:stroke}};
}
num(rule,'D6:D25','#,##0_0');num(rule,'E6:I25','0.00_0');
sectionGap(rule,27,'J','Read across one path    /    Passing the numbers opens a review of the visit');
const gateNotes=[
 ['Minimum count','The largest listing must meet both the minimum count and the multiple of the city reference. Round the higher hurdle up.'],
 ['Lead stars','The stars must come from that same listing. Counts and ratings for separate branches, venues or products cannot be mixed.'],
 ['Combined','Each platform gets weight equal to the square root of its count. Smaller listings can change the result.'],
 ['Standard','This path sets the usual evidence level. A place only has to meet one complete path.'],
 ['Wide','A very large audience can qualify at a lower star threshold. The combined rating must still clear the stated minimum.'],
 ['Agreement','Two distinct platforms must also meet the category’s support rating with at least 100 reviews each.'],
 ['Exceptional','An unusually strong rating can qualify with fewer reviews. A handful of perfect reviews can never pass.'],
 ['Low-rating veto','With 100 or more reviews, a rating below 3.5 blocks all paths. Below 3.9 also blocks if its count is at least 25% of the largest.'],
 ['Support and floor','These apply across each category’s four paths. Support determines agreement points. The floor starts the rating scale.'],
 ['City reference','The 60th percentile of counts in the initial mapped city pool rounds to the nearest hundred, with bounds of 100 and 1,000.'],
 ['Editorial review','Both distinctiveness and payoff must be at least 1 out of 2. At least one must earn 2. These are editorial judgments.'],
 ['Rank','Within each priority group, ties use the largest count, then the combined rating and then the place ID, in that order.'],
 ['Coverage limit','There is room for up to 500 places per city. There are no targets for any city, area or category.']
];
for(const [i,[lab,txt]]of gateNotes.entries()){val(rule,'B'+(29+i),lab);val(rule,'C'+(29+i),txt);fmt(rule.getRange('B'+(29+i)),dark,true)}

const config=[
 ['Rank',11,'rank'],['Place on map',38,'name'],['Category',19,'category'],['Cat. rank',15,'cr'],['District',22,'area'],['Priority',26,'priority'],['Stars',12,'rating'],['Reviews',15,'reviews'],['Why go',58,'why'],['Visit tip',59,'note'],
 ['Type of visit',28,'tag'],['Local name',33,'native'],['Nearby station',29,'station'],['Gap (m)',14,'distance'],['Trial rank',15,'trialrank'],['Trial score',16,'trial'],['Entry path',18,'band'],['Platforms',15,'n'],['Drop one',16,'stable'],['0.1 risk',14,'tick'],['Spread',13,'different'],
 ['Combined',16,'avg'],['Adjusted',16,'adj'],['Support',14,'m'],['Reference',16,'b'],['Floor',13,'floor'],['Stars needed',19,'minimum'],
 ['First source',32,'src1'],['Other source',32,'src2'],['Stars 2',13,'r2'],['Reviews 2',16,'v2'],['Third source',32,'src3'],['Stars 3',13,'r3'],['Reviews 3',16,'v3'],['Fourth source',32,'src4'],['Stars 4',13,'r4'],['Reviews 4',16,'v4'],
 ['Visitor page',18,'page'],['Address or start',55,'addr'],['Pin note',52,'pinnote'],['Location',16,'pin'],['Atlas ID',21,'uid'],['Tie order',14,'tie'],['Sorting value',24,'sort'],['Walk',15,'walks'],
 ['Families',15,'families'],['Articles',15,'matches'],['Decision',28,'origins'],['Guide link 1',32,'guideA'],['Guide link 2',32,'guideB'],['Access source',38,'accessLabel']
];
const widths=config.map(t=>t[1]),units=config.map(t=>t[0]),fields=config.map(t=>t[2]);
const col=k=>{let i=fields.indexOf(k);assert.ok(i>=0,k);return A(1+i)},last=A(config.length);
const pairs=[['rating','reviews'],['r2','v2'],['r3','v3'],['r4','v4']].map(z=>z.map(col));
const yes=x=>x?'Yes':'No';
const weight='Guide!$C$21',stars='Guide!$C$20',prior='Guide!$C$24',mass='Guide!$C$25',peak='Guide!$C$26',scale='Guide!$C$27',points='Guide!$C$28',enough='Guide!$C$29';
const wd=(s,k,e)=>s.getRange(col(k)+'6:'+col(k)+e);
function grid(b,i){
 const {city:name,rows}=b;
 const s=map[name],e=rows.length+5;
 title(s,name,name+'    /    Places worth the trip',widths,e,5,'K');
 head(s,name,5,units);
 route(s,name,'D3','Guide',top('Guide'));
 route(s,name,'E3','Outings',top('Outings'));
 route(s,name,'F3','Evidence',top('Evidence'));
 context(s,'G3',b.region+'. Select a place for the map.');
 context(s,'J3','Filter Category or Priority to narrow the list.');
 context(s,'K3','Trial rank in P changes with the weight in Guide.');
 context(s,'M3','Rail distances are straight lines from the visit point.');
 context(s,'Q3','Source links start in '+col('src1')+'. Counts marked ≈ are rounded.');
 context(s,'AM3','Check current opening hours and reserve if needed.');
 route(s,name,col('families')+'3','Comparison',top('Comparison'));
 context(s,col('origins')+'3','One link per publishing family, up to two shown.');
 const ties=rows.slice().sort((x,y)=>y.reviews-x.reviews||y.avg-x.avg||(x.key<y.key?-1:1));
 const values=rows.map((p,i)=>{
  assert.ok(p.proof.length>0&&p.proof.length<=4);
  assert.ok(p.rating===p.proof[0].rating&&p.reviews===p.proof[0].reviews);
  const record={...p,stable:p.proof.length===1?'Untested':p.stable?'Holds':'At risk',tick:yes(p.tick.length),different:yes(p.different),
    station:p.station?.[0],distance:p.station?.[1],page:p.site?'Visit info':null,walks:p.walks.length?'Yes':null,tie:ties.indexOf(p)+1,pin:p.pinSource?'Pin source':null};
  record.guideA=p.editorial[0]?.publisher;
  record.guideB=p.editorial[1]?.publisher;
  if(p.access){record.note=p.note+' '+p.access.note;record.accessLabel=p.access.label}
  for(const [j,src]of p.proof.entries()){record['src'+(j+1)]=src.source;record['r'+(j+1)]=src.rating;record['v'+(j+1)]=src.reviews}
  for(const k of ['avg','m','adj','b'])delete record[k];
  return fields.map(k=>record[k]===''?null:record[k]??null);
 });
 s.getRange(`B6:${last}${e}`).values=values;
 table(s,`B5:${last}${e}`,name.replace(/\s/g,'')+'Visits');
 const calcCol=(k,f,other=false)=>{
  const range=wd(s,k,e);
  range.formulas=rows.map((p,i)=>['='+f(i+6,p)]);
  range.format.font.color=other?foreign:calc;
 };
 calcCol('b',()=>'Evidence!$D$'+(6+i),true);
 calcCol('floor',(r,p)=>'Rules!$I$'+tableRules[p.group],true);
 calcCol('minimum',(r,p)=>'Rules!$H$'+tableRules[p.group],true);
 calcCol('n',r=>'COUNT('+pairs.map(([rr,v])=>v+r).join(',')+')');
 calcCol('avg',r=>'('+pairs.map(([rr,v])=>rr+r+'*SQRT('+v+r+')').join('+')+')/('+pairs.map(([rr,v])=>'SQRT('+v+r+')').join('+')+')');
 calcCol('adj',r=>`(W${r}*I${r}+${mass}*${prior})/(I${r}+${mass})`,true);
 calcCol('m',r=>pairs.map(([rr,v])=>`IF(AND(${rr}${r}>=AB${r},${v}${r}>=${enough}),1,0)`).join('+'),true);
 calcCol('trial',r=>`ROUND(${stars}*MAX(0,MIN(1,(X${r}-AA${r})/(${peak}-AA${r})))+${weight}*MIN(1,LOG(1+I${r}/Z${r},2)/${scale})+${points}*MIN(1,Y${r}/2),8)`,true);
 calcCol('sort',r=>`Q${r}+IF(G${r}="Signature visit",101,0)-${col('tie')}${r}/100000000000`);
 calcCol('trialrank',r=>`RANK(${col('sort')}${r},$${col('sort')}$6:$${col('sort')}$${e},0)`);
 let wraps='name area why note tag native station src1 src2 src3 src4 addr pinnote guideA guideB accessLabel origins'.split(' ');
 for(const k of wraps)wd(s,k,e).format.wrapText=true;
 for(const k of 'name src1 src2 src3 src4 page pin guideA guideB accessLabel'.split(' '))underline(wd(s,k,e));
 for(const k of 'stable tick different walks'.split(' '))wd(s,k,e).format.horizontalAlignment='center';
 for(const k of 'rank cr reviews distance trialrank n m b v2 v3 v4 tie families matches'.split(' '))num(s,col(k)+'6:'+col(k)+e,'#,##0_0');
 for(const k of 'rating minimum r2 r3 r4'.split(' '))num(s,col(k)+'6:'+col(k)+e,'0.0_0');
 for(const k of 'floor trial'.split(' '))num(s,col(k)+'6:'+col(k)+e,'0.00_0');
 for(const k of ['adj','avg'])num(s,col(k)+'6:'+col(k)+e,'0.000_0');
 num(s,col('sort')+'6:'+col('sort')+e,'0.00000000000_0');
 fmt(wd(s,'rank',e),dark,true);fmt(wd(s,'priority',e),boldGreen);fmt(wd(s,'note',e),muted);
 s.getRange('B6:'+last+e).format.borders={insideHorizontal:{color:'#D9E6EC',style:'thin'}};
 for(let j=0;j<rows.length;j++){
  const p=rows[j],r=j+6,v=values[j];
  const count=Math.max(...wraps.map(k=>{const z=fields.indexOf(k);return lineCount(v[z],widths[z]-1.2)}));
  ht(s,r,count);
  if(j%2===0)s.getRange(`B${r}:${last}${r}`).format.fill='#F1F6F8';
  s.getRange('P'+r+':Q'+r).format.fill=j%2===0?'#E0EFF4':lit;
  hyper(name,'C'+r,p.map);
  for(const [z,it] of p.editorial.slice(0,2).entries())hyper(name,col(z?'guideB':'guideA')+r,it.url);
  if(p.access)hyper(name,col('accessLabel')+r,p.access.link);
  if(p.site)hyper(name,col('page')+r,p.site);
  if(p.pinSource)hyper(name,col('pin')+r,p.pinSource);
  for(const [h,source] of p.proof.entries()){
   if(source.rounded)s.getRange(pairs[h][1]+r).setNumberFormat('"≈ "#,##0_0');
   hyper(name,col('src'+(h+1))+r,source.url);
  }
  if(p.grade==='22'){fmt(s.getRange('G'+r),boldGreen,true);s.getRange('G'+r).format.fill='#E4F2EA'}
  if(p.different)s.getRange('V'+r).format.fill='#FFE7D1';
  if(p.tick.length)s.getRange('U'+r).format.fill='#FFF0C7';
  if(p.loss.length)s.getRange('T'+r).format.fill='#FFF0C7';
 }
 details[name].checks={scores:rows.map(x=>x.score),ranked:rows.length};
 log(name+' '+rows.length+' places');
}
title(ev,'Evidence','Coverage    /    How sensitive are the selections?',[22,12,15,15,14,14,14,14,15,14,16,15,15,15,15],38,5,'P');
route(ev,'Evidence','C3','Guide',top('Guide'));
route(ev,'Evidence','D3','Rules',top('Rules'));
head(ev,'Evidence',5,['Destination','Places','Reference','Signature','One source','Several','Support ≥2','Holds','At risk','Spread','0.1 risk','Standard','Wide','Agreement','Exceptional']);
for(const [i,b]of cities.entries()){
 const r=6+i,end=b.rows.length+5,n=mark(b.city);
 val(ev,'D'+r,b.b);grid(b,i);
 const span=k=>n+'$'+col(k)+'$6:$'+col(k)+'$'+end;
 const count=(k,w)=>`=COUNTIFS(${span(k)},"${w}")`;
 route(guide,'Guide','B'+r,b.city,top(b.city));
 const a=guide.getRange(`C${r}:J${r}`);
 a.formulas=[[
  `=COUNT(${span('rank')})`,
  ...['D','E','F','G','H'].map(x=>`=COUNTIFS(${span('category')},${x}$5)`),
  count('priority','Signature visit'),
  `=INDEX(${span('name')},MATCH(1,${span('trialrank')},0))`
 ]];
 fmt(a,foreign);fmt(guide.getRange('C'+r),foreign,true);
 if(i%2===0)guide.getRange(`B${r}:J${r}`).format.fill='#F2F7F9';
 guide.getRange('J'+r).format.wrapText=true;
 ht(guide,r,Math.max(...b.rows.map(p=>lineCount(p.name,41))));
 route(ev,'Evidence','B'+r,b.city,top(b.city));
 fx(ev,'C'+r,'=Guide!C'+r);fmt(ev.getRange('C'+r),foreign);
 const w=ev.getRange(`E${r}:P${r}`);
 w.formulas=[['=Guide!I'+r,count('n','1'),count('n','>1'),count('m','>=2'),count('stable','Holds'),count('stable','At risk'),count('different','Yes'),count('tick','Yes'),...Object.keys(policy.bands.A).map(p=>count('band',p))]];
 fmt(w,foreign);if(i%2===0)ev.getRange(`B${r}:P${r}`).format.fill='#F2F7F9';
}
for(const [s,end,keys]of [[guide,'I','CDEFGHI'],[ev,'P','CEFGHIJKLMNOP']]){
 val(s,'B15','All destinations');
 for(const col of keys){fx(s,col+'15',`=SUM(${col}6:${col}14)`);fmt(s.getRange(col+'15'),calc)}
 const total=s.getRange('B15:'+end+'15');total.format.font.bold=true;
 total.format.borders={top:{style:'thin',color:stroke}};total.format.fill=band;num(s,'C6:'+end+'15','#,##0_0');
}
sectionGap(ev,17,'P','What the numbers show    /    The tests use the published evidence and can overlap');
const evidenceNotes=[
 ['Reference','A measure of local review volume. A count of 1,000 reviews is unusual in some cities and common in others. See Rules for the calculation.'],
 ['One source','Only one independent review platform contributes. Google via Wanderlog and Google via Top-Rated.Online count as the same platform.'],
 ['Several','Two or more distinct platforms contribute. A second platform can lower the combined rating or block admission.'],
 ['Support ≥2','Two or more platforms meet the category’s support threshold. Smaller and less favorable samples remain in the combined rating.'],
 ['Holds','The visit qualifies each time we remove one matched platform. One-source places cannot take this test.'],
 ['At risk','At least one removal would cause the visit to miss all four paths or trigger a low-rating veto.'],
 ['Spread','Two published ratings differ by at least 0.4 stars. Reviewers and rating habits can vary from platform to platform.'],
 ['0.1 risk','Lowering just one rating by 0.1 stars can reverse this decision with the review counts fixed. This is a stress test.'],
 ['Entry paths','The last four columns count the first path passed in the order shown on Rules. A place can pass more than one.'],
 ['Sources','A city sheet lists its sources beside each visit. The first link identifies the lead rating and count. The data package gives observation dates and additional pages.'],
 ['Popularity','Review volume is a proxy for attention. Counts may include ratings without comments. A popular transit hub still needs its own reason to visit.'],
 ['Combined','The mean uses the square root of each count as its weight. We keep the largest count as the measure of popularity and never add the counts.'],
 ['Adjusted','To order the visits we bring the combined rating slightly closer to four stars at smaller sample sizes. This adjustment never affects admission.'],
 ['Trial rank','The published order uses 45 points for rating and 45 for volume. The Guide input changes only the balance between those two terms.'],
 ['Sorting value','The score uses eight decimal places. Adding 101 for signature visits keeps them first. The tie order uses a smaller fraction to break exact ties.'],
 ['Cat. rank','Fixed published rank in the category. A trial changes the overall order within the city. The map can also filter the trial order by category.'],
 ['Limits','Small vendors, lightly reviewed streets and hard-to-book workshops can fail despite a distinctive offer. Some strong scores reflect marketing or convenience.'],
 ['Geography','Tokyo includes Tokyo Metropolis. Kyoto, Osaka and Taipei follow city limits. The mainland cities are municipalities or city jurisdictions. Hong Kong and Singapore include islands.'],
 ['Timing','Review dates mark when the sources were accessed. Some pages are cached. A place can close, move or change admissions after a rating was posted.']
];
for(const [i,[lab,txt]]of evidenceNotes.entries()){val(ev,'B'+(19+i),lab);val(ev,'C'+(19+i),txt);fmt(ev.getRange('B'+(19+i)),dark,true)}
const oe=outings.length+5;
title(walk,'Outings','Suggested outings    /    Stops to combine on one visit',[18,36,65,75],oe,5,'E');
route(walk,'Outings','C3','Guide',top('Guide'));context(walk,'D3','Check the route and current access before you set out.');
head(walk,'Outings',5,['Destination','Outing','Suggested sequence','Planning notes']);
walk.getRange('B6:E'+oe).values=outings;
table(walk,'B5:E'+oe,'OutingPlans');
walk.getRange('C6:E'+oe).format.wrapText=true;
fmt(walk.getRange('C6:C'+oe),dark,true);
walk.getRange('B6:E'+oe).format.borders={insideHorizontal:{color:'#D3E0E6',style:'thin'}};
for(const [i,row] of outings.entries()){
 const r=6+i;
 ht(walk,r,Math.max(lineCount(row[2],59),lineCount(row[3],68),lineCount(row[1],33)));
 if(codes.indexOf(cities.find(z=>z.city===row[0]).c)%2===0)walk.getRange('B'+r+':E'+r).format.fill='#F2F7F9';
 hyper('Outings','B'+r,top(row[0]));
}
underline(walk.getRange('B6:B'+oe));

const contexts=[];
for(const b of cities){
 const text=await fs.readFile(root+'context/'+b.c+'.tsv','utf8');
 for(const row of text.trim().split(/\r?\n/)){
  const [key,name,native,titles,note]=row.split('\t');
  const rec=byKey.get(b.c+'-'+key);assert.ok(rec&&!rec.z&&rec.h.length);
  const pub=citations(b.c,rec.h)[0];
  const paths=titles.split('|');
  if(full&&!fast)assert.ok(paths.every(t=>b.routes.find(j=>j.title===t)));
  contexts.push([b.city,name,native,paths.join('  •  '),note,rec.f.length,pub.publisher,pub.url]);
 }
}
const ar=map.Areas,ae=contexts.length+5;
title(ar,'Areas','Area notes    /    More neighborhoods and streets to explore on a walk',[18,31,32,36,64,16,29],ae,5,'H');
route(ar,'Areas','C3','Guide',top('Guide'));
route(ar,'Areas','D3','Outings',top('Outings'));
context(ar,'E3','Unranked. Choose a linked outing to start.');
context(ar,'F3','These notes add context to a route. They do not add a ranked place.');
head(ar,'Areas',5,['Destination','Area or street','Local name','Outings','Where to start','Families','Guide link']);
ar.getRange('B6:H'+ae).values=contexts.map(v=>v.slice(0,7));
table(ar,'B5:H'+ae,'ExtraAreaNotes');
ar.getRange('C6:F'+ae).format.wrapText=true;ar.getRange('H6:H'+ae).format.wrapText=true;
ar.getRange('B6:H'+ae).format.borders={insideHorizontal:{color:'#D3E0E6',style:'thin'}};
num(ar,'G6:G'+ae,'#,##0_0');fmt(ar.getRange('C6:C'+ae),dark,true);
for(const [i,v]of contexts.entries()){
 const r=i+6,plan=outings.findIndex(row=>row[0]===v[0]&&row[1]===v[3].split('  •  ')[0]);
 ht(ar,r,Math.max(...[27,28,31,57,14,26].map((w,j)=>lineCount(String(v[j+1]),w))));
 if(i%2===0)ar.getRange('B'+r+':H'+r).format.fill='#F2F7F9';
 hyper('Areas','B'+r,top(v[0]));hyper('Areas','H'+r,v[7]);
 if(plan>=0)hyper('Areas','E'+r,"#'Outings'!B"+(plan+6));
}
for(const field of ['B','E','H'])underline(ar.getRange(field+'6:'+field+ae));
fx(guide,'C41',`=COUNTA(Areas!C6:C${ae})`);fmt(guide.getRange('C41'),foreign);num(guide,'C41','#,##0_0');

const cmp=map.Comparison;
title(cmp,'Comparison','Guide comparison    /    Where the independent searches meet',[20,13,16,15,16,15,15,14,16,15,16,15,14,14],34,5,'O');
route(cmp,'Comparison','C3','Guide',top('Guide'));
route(cmp,'Comparison','D3','Evidence',top('Evidence'));
context(cmp,'F3','Ratings are required for every selection. A guide mention is optional.');
head(cmp,'Comparison',5,['Destination','Final','Ratings only','Both','At least two','Both %','First pass','New guide','Revisited','Joint','Other check','Removed','Articles','Families']);
for(const [i,b] of cities.entries()){
 const r=i+6,name=b.city,cityrow=guideReport.cities[b.c];
 const colBand=k=>mark(b.city)+'$'+col(k)+'$6:$'+col(k)+'$'+(b.rows.length+5);
 const ad=k=>'=COUNTIFS('+colBand('origins')+',"'+k+'")';
 const initial=guideReport.places.filter(x=>x.c===b.c&&x.b);
 const drop=initial.filter(x=>!x.z).length;
 route(cmp,'Comparison','B'+r,name,top(name));
 fx(cmp,'C'+r,'=Guide!C'+r);
 fx(cmp,'D'+r,'=COUNTIFS('+colBand('families')+',"0")');
 fx(cmp,'E'+r,'=COUNTIFS('+colBand('families')+',">0")');
 fx(cmp,'F'+r,'=COUNTIFS('+colBand('families')+',">=2")');
 fx(cmp,'G'+r,'=IFERROR(E'+r+'/C'+r+',"n.a.")');
 val(cmp,'H'+r,initial.length);
 cmp.getRange('I'+r+':L'+r).formulas=[['Guide discovery','Guide reconsideration','Joint reconsideration','Independent check'].map(ad)];
 cmp.getRange('M'+r+':O'+r).values=[[drop,cityrow.n,Object.keys(cityrow.pub).length]];
 for(const q of ['C'+r+':F'+r,'I'+r+':L'+r])fmt(cmp.getRange(q),foreign);
 if(i%2===0)cmp.getRange('B'+r+':O'+r).format.fill='#F2F7F9';
}
val(cmp,'B15','All destinations');
for(const c of 'CDEFHIJKLMN')fx(cmp,c+'15',`=SUM(${c}6:${c}14)`);
fx(cmp,'G15','=IFERROR(E15/C15,"n.a.")');
cmp.getRange('B15:O15').format.fill=band;fmt(cmp.getRange('B15:O15'),calc,true);
cmp.getRange('B15:O15').format.borders={top:{style:'thin',color:stroke}};
num(cmp,'C6:O15','#,##0_0');num(cmp,'G6:G15','0.0%_0');
sectionGap(cmp,17,'O','Evidence and discovery    /    A guide can help identify a place, confirm it, or challenge an earlier decision');
const notes=[
 ['Ratings only','These final visits meet the review and visitor tests. No direct article match was confirmed in this collection. Other guides might cover them.'],
 ['Both','A selected visit with a direct match in one or more registered guides. The percentage uses all final places in the city as its denominator.'],
 ['At least two','A subset of Both. Two or more publishing families name the visit. Articles can share reporting or discuss different aspects of the same place.'],
 ['First pass','The recorded selection before the separate guide comparison. We kept the original decisions fixed for this calculation.'],
 ['New guide','A guide revealed a place missing from the candidate pool. We then verified a qualifying rating, audience and specific reason to go.'],
 ['Revisited','The guide prompted a second decision on a place already known to the ratings search.'],
 ['Joint','Both the guide search and a separate check prompted a fresh decision on an existing candidate.'],
 ['Other check','Additional review listings, location checks and other research led to these additions. Some also appear in the guides.'],
 ['Removed','A first-pass choice that left the selection after further checks. The four addition columns and this count explain the change since the first pass.'],
 ['Articles','Counted guide and list entries in the city register. A single article can name many places. Background references do not receive a vote.'],
 ['Families','Related editions and publishers are grouped for each city. Families can cover several cities, so their counts have no grand total.'],
 ['Reading the links','Each city sheet gives up to two article links per visit, starting with different publishing families where possible. The full register accompanies the atlas.'],
 ['Guide-only entries','Zero by design. A guide mention cannot replace an acceptable rating and review count for that same visit. See the comparison report for exclusions.'],
 ['What is unknown','The proportion of all worthwhile places found remains unknown. Missing data, aliases, specialist venues and changes of address can affect both searches.']
];
for(const [i,[k,v]]of notes.entries()){val(cmp,'B'+(19+i),k);val(cmp,'C'+(19+i),v);fmt(cmp.getRange('B'+(19+i)),dark,true)}
fx(guide,'C42','=Comparison!N15');fmt(guide.getRange('C42'),foreign);num(guide,'C42','#,##0_0');

fx(guide,'C33',`=COUNTA(Outings!C6:C${oe})`);fmt(guide.getRange('C33'),foreign);num(guide,'C33','#,##0_0');
const score=(p,t)=>+(p.parts[0]*(90-t)+t*p.parts[1]+p.parts[2]).toFixed(8);
function check(t,original=false){
 for(const [i,b]of cities.entries()){
  const expected=b.rows.slice().sort((x,y)=>(x.grade!=='22')-(y.grade!=='22')||score(y,t)-score(x,t)||y.reviews-x.reviews||y.avg-x.avg||(x.key<y.key?-1:1));
  assert.equal(guide.getRange('C21').values[0][0],t,'weight in use');
  const end=5+b.rows.length,r=6+i,n=b.city,cells=map[n];
  const got=cells.getRange('P6:Q'+end).values;
  for(const [j,p]of b.rows.entries()){
   assert.ok(Math.abs(got[j][1]-score(p,t))<.000001,JSON.stringify({n,t,j,got:got[j],expected:score(p,t),head:p.name,inputs:cells.getRange('S'+(6+j)+':AB'+(6+j)).values}));
   assert.equal(got[j][0],1+expected.indexOf(p),JSON.stringify({n,t,j,got:got[j],expected:1+expected.indexOf(p),name:p.name}));
  }
  assert.equal(guide.getRange('J'+r).values[0][0],expected[0].name,n+' first place');
  if(original){
   const vals=cells.getRange('W6:AB'+end).values;
   for(const [j,p]of b.rows.entries()){
    const wanted=[p.avg,p.adj,p.m,p.b,policy.floor[p.group],policy.agreement[p.group]];
    assert.ok(wanted.every((v,z)=>Math.abs(v-vals[j][z])<.000001),JSON.stringify({n,wanted,actual:vals[j],j}));
    assert.ok(Math.abs(p.score-got[j][1])<.000001 && p.rank===got[j][0],n+' published');
   }
   const how=f=>b.rows.filter(f).length;
   const sig=how(p=>p.grade==='22');
   const byBook=cmp.getRange('C'+r+':O'+r).values[0];
   assert.deepEqual(byBook.slice(0,4),[b.size,how(p=>!p.families),how(p=>p.families>0),how(p=>p.families>=2)]);
   if(full&&!fast)assert.equal(byBook[0],byBook.slice(5,10).reduce((a,v)=>a+v,0)-byBook[10],b.city+' comparison');
   assert.deepEqual(guide.getRange('C'+r+':I'+r).values[0],[b.size,...categories.map(k=>how(p=>p.category===k)),sig]);
   assert.deepEqual(ev.getRange('C'+r+':P'+r).values[0],[b.size,b.b,sig,how(x=>x.proof.length===1),how(x=>x.proof.length>1),how(x=>x.m>=2),how(x=>x.stable),how(x=>x.loss.length),how(x=>x.different),how(x=>x.tick.length),...Object.keys(policy.bands.A).map(v=>how(x=>x.band===v))]);
  }
 }
 assert.equal(guide.getRange('C15').values[0][0],cities.reduce((v,b)=>v+b.size,0));
}
log('checking published order');
wb.recalculate();check(45,true);
for(const w of [0,null,70,90,45]){
 val(guide,'C19',w);wb.recalculate();check(w??45,w===45);
 if(w===null)assert.ok(guide.getRange('D21').values[0][0].includes('No weight entered'));
 log('checked '+String(w));
}
for(const [name,range]of [['Guide','B5:J15'],[cities[0].city,'B5:K8'],['Evidence','B5:P15'],['Rules','B5:J9']]){
 const x=await wb.inspect({kind:'table',range:name+'!'+range,include:'values,formulas',tableMaxRows:12,tableMaxCols:10,maxChars:1000});log(x.ndjson);
}
const errors=await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:12},summary:'Saved formulas'});log(errors.ndjson.slice(0,600));
await fs.mkdir('previews',{recursive:true});
for(const name of pages){
 const range=name==='Guide'?'A1:J42':name==='Evidence'?'A1:P38':name==='Outings'?'A1:E'+Math.min(oe,11):name==='Areas'?'A1:H11':name==='Comparison'?'A1:O34':name==='Rules'?'A1:J42':'A1:K11';
 const png=await wb.render({sheetName:name,range,scale:1,format:'png'});
 await fs.writeFile('previews/'+name+'.png',new Uint8Array(await png.arrayBuffer()));
}
log('exporting');
if(full)await fs.mkdir(outputDir,{recursive:true});
const xlsx=await SpreadsheetFile.exportXlsx(wb);
await xlsx.save('draft.xlsx');await fs.writeFile('details.json',JSON.stringify(details));log('done');
