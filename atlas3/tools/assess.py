"""Independent diagnostics for the five lenses. Never update the selection ledger."""
from data import *
from tools.flip import flips, observed
from statistics import median
def typical(v):
 a=list(v)
 return median(a) if a else None
def source_tests(b):
 c=b.c
 # The sample was defined by source/coverage type, not by whether it would change a decision.
 # Exclude editorial top lists and neighborhood indexes from the detail check.
 allchecks=[]
 stress={v[4]:v for suffix in ("margin","close") for v in tsv(root/f'checks/{c}.{suffix}.tsv')}
 test={b.key(z)for z in set(b.initial)|set(b.included)|set(b.drop)}
 for k in sorted(test|{b.key(z) for z in stress}):
  if k not in b.active:continue
  x=b.active[k];current=k in b.included
  for o in x['obs']:
   tag=o['key'][0]
   if tag not in 'wd':continue
   url=o['url']
   path=root/f"raw/verify/{c}-{o['key']}-check.json"
   available=bool(re.search(r'/place/(?:details|p)/'+re.escape(o['key'][1:])+r'(?:/|$)',url))
   sample=stress.get(o['key'])
   requested=available and (current or bool(sample) or path.exists())
   if not current and not sample and (k not in test or not path.exists()):continue
   data=read(path) if path.is_file() and available else {}
   card=data.get('card')or{}
   match=bool(card)and((o.get('placeid')and o.get('placeid')==card.get('placeId'))or
    (str(card.get('id'))==o['key'][1:]and tag=='w') or (tag=='d'and data.get('url')==url and card.get('name')==o['name']))
   if o.get('placeid')and card.get('placeId')and o['placeid']!=card.get('placeId'):match=False
   basis='List only'if not available else 'Unavailable'if not data else 'Unmatched' if not match else 'Matched'
   closed=card.get('businessStatus')or('Closed' if card.get('permanentlyClosed')else'')
   r=card.get('rating',card.get('r'));v=card.get('numRatings',card.get('v'))
   after=None;change=None
   if match and not (r and v):basis='No figures'
   if match and r and v:
    change=bool(abs(float(r)-o['r'])>1e-7 or int(v)!=o['v'])
    new=evaluate(c,x['g'],[dict(t,v=int(v),r=float(r))if t['key']==o['key']else t for t in x['obs']])
    after=bool(new['band'])
   allchecks.append(dict(c=c,k=k,sid=o['key'],name=b.included.get(k,{}).get('name')or x['name'],source=o['source'],need=requested,active=current,state=basis,verified=match,status=closed,listing=card.get('name'),url=url,date=data.get('accessed','')[:10],r=o['r'],v=o['v'],r2=r,v2=v,change=change,before=bool(x['band']),after=after,flip=after!=None and bool(x['band'])!=after))
   allchecks[-1].update(margin=sample[-1] if sample else '',group=x['g'])
 return allchecks
def cuts(c,cat):
 entries=[]
 for band,(abso,ratio,r,q) in P['bands'][cat].items():
  n0=max(abso,math.ceil(P['scales'][c]*ratio-1e-9))
  m=P['agreement'][cat]if band=='Agreement'else None
  entries.append([names[c],CATS[cat],band,P['scales'][c],n0,r,q,m,100 if m else None,P['floor'][cat]])
 return entries
def by_category(b,meta,rows,g=''):
 pp=[p for p in rows if not g or p['group']==g]
 domain=[x for x in b.arr if (x['g']==g if g else x['g']in CODES)]
 seen=[x for x in domain if x['state'] in ('Review','Below')]
 eligible=[x for x in seen if x['state']=='Review']
 gaps=[x for x in domain if x['state']=='Unlocated' and x['band']]
 below=[x for x in seen if x['state']=='Below']
 checks=[b.checks.get(z['key'],{}) for z in below]
 seeds=[j for j in b.leads if not g or j['g']==g]
 total=Counter(p['grade'] for p in pp)
 changes=[d for d in b.delta if d['selected']and d['new']and(not g or d['g']==g)]
 review_volume=[o['v']for p in seen for o in p['obs']]
 def count(test):return sum(bool(test(p))for p in pp)
 obj=dict(g=g,city=meta['city'],category=CATS.get(g,'All five'),b=meta['b'],located=len(seen),eligible=len(eligible),declined=len(eligible)-len(pp),below=len(below),unlocated=len(domain)-len(seen),qualifiedUnlocated=len(gaps),
  count=len(pp),areas=len(set(p['area']for p in pp)),signature=total['22'],expert=total['21'],general=total['12'],outings=len(set(i for p in pp for i in p['walks'])),onOuting=count(lambda p:p['walks']),features=sum(len(p.get('also',[]))for p in pp),
  withlink=count(lambda p:p['site']),highestSupport=count(riskys),single=count(lambda p:len(p['proof'])==1),sources=sum(len(p['proof'])for p in pp),many=count(lambda p:len(p['proof'])>=3),
  stable=count(lambda p:p['stable']),split=count(lambda p:p['different']),tick=count(lambda p:p['tick']),rounded=count(lambda p:p['rounded']),roundrisk=count(lambda p:p['roundrisk']),smaller=count(lambda p:p['smaller']),tight=count(lambda p:p['tight']),tiny=count(lambda p:p['tiny']),
  medianN=typical(p['reviews']for p in pp),medianQ=round3(typical(p['avg']for p in pp)),newEvidence=len(changes),newKeys=sum(not z['old']for z in changes),passFromExtra=sum(not z['before']for z in changes),
  justRating=sum(bool(s.get('more'))for s in checks),justCount=sum(bool(s.get('higher'))for s in checks),dropOne=sum(bool(s.get('change'))for s in checks),heldByVeto=sum(bool(x['veto']) for x in below),
  leads=len(seeds),unmatched=sum(not t['match']for t in seeds),leadLinks=sum(bool(t['selected'])for t in seeds),
  rankSwing=count(lambda p:abs(p['positions']['20']-p['positions']['70'])>=10),
  leadDelta=typical(abs(p['rank']-p['evidenceRank'])for p in pp),
  path=Counter(p['band']for p in pp),anyPath=Counter(path for p in pp for path in p['bands']),primary=Counter(p['proof'][0]['type']for p in pp),platform=Counter(q['type']for p in pp for q in p['proof']))
 assert obj['eligible']==obj['count']+obj['declined'] and obj['located']==obj['eligible']+obj['below'] and obj['declined']>=0
 return obj
def checks_table(b):
 items=[]
 for g in 'GWMRE':
  rows=[v for v in b.control if v['kind']==g]
  if not rows:continue
  direct=[v for v in rows if v['mode']=='direct']
  s=dict(type=g,guide=rows[0]['source'],total=len(rows),direct=len(direct),picked=sum(v['decision']=='Selected'for v in direct),below=sum(v['decision']=='Below'for v in direct),declined=sum(v['decision']=='Visitor test'for v in direct),gap=sum(v['mode']=='gap'for v in rows),uncertain=sum(v['mode']in('related','possible')for v in rows))
  s.update(other=s['total']-s['direct']-s['gap']-s['uncertain'],noaccess=s['direct']-s['picked']-s['below']-s['declined'])
  items.append(s)
 return items
def local(b,d):
 if b.c!='tw':return {}
 total=[]
 for row in tsv(root/'calibration/local-map.tsv'):
  ident,ix,cohort,mode,code,note,name,addr,r,n,article,time,source,date,lat,lon=row
  key=b.key(soft(code));state=status(b.outcome(key))if key and mode=='direct'else''
  total.append([int(ix),cohort,mode,aliasname('tw',key),state,note,name,addr,r,n,article,time,source,date,lat,lon])
 d.emit('Checks/Taipei-local-guide','Number|Group|Match|Candidate ID|Direct outcome|Decision notes|Listing|Address|Community rating|Count|Index|Access date|Page|Page access|Latitude|Longitude',total)
 sample=[a for a in total if a[1]=='Guide cohort']
 return dict(n=len(sample),direct=sum(a[2]=='direct'for a in sample),selected=sum(a[4]=='Selected'for a in sample),modes=Counter(a[2]for a in sample),results=Counter(a[4]for a in sample if a[2]=='direct'))
def prior(b):
 hits={t['key']for t in b.previous if t['selected']}
 return dict(n=len(b.previous),kept=sum(t['selected']for t in b.previous),sourceIds=len(hits),additions=len(b.included)-len(hits),reasons=Counter(status(t['decision'])for t in b.previous),first=len(b.initial),edits=Counter(r[2]for r in b.edited))
def coverage(b,meta,pp):
 labels=list(bounds(b.c))
 areas=sorted(set(labels)|set(meta['districts']))
 obj=[]
 for a in areas:
  seen=[x for x in b.arr if x['area']==a and x['state']in('Review','Below')]
  published=[x for x in pp if x['area']==a]
  main=next((p for p in published),{})
  obj.append(dict(a=a,n=len(published),seen=len(seen),passed=sum(x['state']=='Review'for x in seen),signature=sum(p['grade']=='22'for p in published),dist=Counter(x['group']for x in published),lead=main.get('name'),rank=main.get('rank')))
 assert len(pp)==sum(e['n']for e in obj)
 return sorted(obj,key=lambda v:(-v['n'],-v['seen'],v['a']))

def sensitivities(d,b,pp):
 c=b.c;city=names[c]
 aid=lambda k:aliasname(c,k)
 shift=[r for x in b.arr for r in flips(c,x)]
 changeKeys=set(q['key']for q in shift)
 d.emit('Checks/Leader-changes','City|Candidate|Name|Selected|Original leader|New leader|Listing changed|Direction|Base count|Trial count|Change percent|Original lead stars|New lead stars|Original combined|Trial combined|Original path|Trial path',
 ([city,aid(r['key']),b.included.get(r['key'],b.active[r['key']])['name'],yn(r['key']in b.included),aid(r['former']),aid(r['now']),aid(r['changed']),r['direction'],r['original'],r['updated'],r['delta'],r['r0'],r['r1'],round6(r['q0']),round6(r['q1']),r['start'],r['finish']]for r in shift))
 actual=observed(c,b.arr)
 direct={(q['c'],q['ref'],q['rAlt'],q['nAlt']):q for q in read(root/'checks/verified-alts.json')}
 def alt(q):
  detail=direct.get((c,q['ref'],q['rAlt'],q['nAlt']),{})
  result=''
  if detail and detail['match']and detail['rDirect']and detail['nDirect']:
   x=b.active[q['key']]
   more=[dict(o,r=detail['rDirect'],v=detail['nDirect'])if o['key']==q['ref']else o for o in x['obs']]
   outcome=bool(evaluate(c,x['g'],more)['band'])
   result='Meets'if outcome else 'Below'
  return [city,aid(q['key']),aid(q['ref']),q['title'],q['altname'],q['r'],q['n'],q['rAlt'],q['nAlt'],q['url'],q['old'],q['new'],yn(q['moved']),detail.get('place'),detail.get('rDirect'),detail.get('nDirect'),result,detail.get('access','')[:10]]
 d.emit('Checks/Other-guide-displays','City|Candidate|Source ID|Main listing|Other guide|Main stars|Main count|Other stars|Other count|Other URL|Main path|Other path|Would reverse|Direct link|Direct stars|Direct count|Direct test|Direct access',(alt(r)for r in actual))
 reruns=source_tests(b)
 target=[q for q in reruns if q['active']and q['need']]
 d.emit('Checks/Directory-rereads','City|Candidate|Listing|Name|In scope for test|Selected now|Source|Directory URL|Recheck|Access date|Name displayed|Status displayed|Main stars|Main count|Other stars|Other count|Initial numerical pass|Other numerical pass|Would reverse',
 ([city,aid(q['k']),aid(q['sid']),q['name'],yn(q['need']),yn(q['active']),q['source'],q['url'],q['state'],q['date'],q['listing'],q['status'],q['r'],q['v'],q['r2'],q['v2'],yn(q['before']),yn(q['after'])if q['after']is not None else '',yn(q['flip'])if q['after']is not None else '']for q in reruns))
 rrkeys={r['k']:dict(stars=r['r2'],n=r['v2'],listing=r['sid'],date=r['date'],url=r['url'])for r in reruns if r['flip']and r['active']}
 stress=tsv(root/f'checks/{c}.margin.tsv')
 margin={t['sid']:t for t in reruns if t['margin']}
 def stressrow(row):
  on,cat,key,name,sid,r,n,url,why=row
  t=margin.get(sid,{})
  initial=[city,aid(key),aid(sid),name,CATS[cat],why,yn(on=='True'),float(r),int(n),url]
  if not t:return initial+[aid(b.key(sid)),status(b.outcome(sid)),'Listing removed or reassigned','','','','','','','','','']
  null=t['after']is None
  return initial+[aid(t['k']),status(b.outcome(t['k'])),t['state'],t['date'],t['listing'],t['status'],t['r2'],t['v2'],CATS.get(t['group'],'Other'),yn(t['before']),''if null else yn(t['after']),''if null else yn(t['flip'])]
 d.emit('Checks/Near-miss-rereads','City|Screened candidate|Listing|Name|Screened category|Trigger|Passed at sampling|Screened stars|Screened count|Recheck URL|Candidate now|Decision now|Recheck|Access date|Name displayed|Status displayed|Other stars|Other count|Category now|Current numerical pass|Other numerical pass|Would reverse',(stressrow(v)for v in stress))
 stress_result=dict(sampled=len(stress),tested=sum(t['after'] is not None for t in margin.values()),flips={r['k']:dict(stars=r['r2'],n=r['v2'],listing=r['sid'],before=r['before'],after=r['after'],date=r['date'],url=r['url'])for r in margin.values() if r['flip']},outcomes=Counter(t['state']for t in margin.values()))
 stress_result.update(up=sum(t['flip']and t['after']==True for t in margin.values()),down=sum(t['flip'] and t['after']==False for t in margin.values()))
 stab=[]
 for p in pp:
  k=p['key']
  rank=p['rank']
  for q in p['proof']:
   other=[t for t in b.active[k]['obs']if t['key']!=q['key']]
   if not other:continue
   t=evaluate(c,p['group'],other)
   stab.append([city,p['uid'],p['name'],rank,aid(q['key']),q['source'],q['rating'],q['reviews'],t['n'],t['r'],round6(t['q']),t['band'],yn(bool(t['band']))])
 d.emit('Checks/Remove-one-platform','City|Atlas ID|Place|Rank|Listing removed|Platform removed|Removed stars|Removed count|Remaining lead count|Remaining lead stars|Remaining combined|New path|Still passes',stab)
 pos_rows=[]
 for p in pp:
  for w in [20,45,70]:
   parts=p['parts'];index=round((90-w)*parts[0]+w*parts[1]+parts[2],8)
   pos_rows.append([city,p['uid'],p['name'],p['rank'],p['evidenceRank'],p['grade'],w,90-w,index,p['positions'][str(w)],p['rank']-p['positions'][str(w)]])
 d.emit('Checks/Ranking-weights','City|Atlas ID|Place|Published rank|Evidence rank|Grade|Volume weight|Rating weight|Index at these weights|City rank at these weights|Places gained',pos_rows)
 return dict(leaderCases=len(changeKeys),leaderSwaps=len(shift),leaderSelected=len(changeKeys&set(b.included)),leaders=sorted(changeKeys),variants=len(actual),variantChanges=sum(q['moved']for q in actual),variantIds=sorted(set(q['key']for q in actual if q['moved'])),direct=len(target),matched=sum(q['state']=='Matched'for q in target),changes=sum(q['change']==True for q in target),reversals=rrkeys,seen=Counter(r['state']for r in target),margin=stress_result,guideOnly=sum(r['active'] and not r['need'] for r in reruns))
def overview(d,b,meta,rows):
 c=b.c;city=meta['city'];aid=lambda k:aliasname(c,k)
 breakdown=coverage(b,meta,rows)
 d.emit('Checks/Districts','City|Region|District|Located|Eligible|Selected|Signature visits|'+ '|'.join(CATS.values())+'|Highest ranked|City rank',
 ([city,meta['region'],z['a'],z['seen'],z['passed'],z['n'],z['signature'],*[z['dist'][g]for g in CODES],z.get('lead'),z.get('rank')]for z in breakdown))
 measures=[by_category(b,meta,rows,g)for g in ['']+list(CODES)]
 fields='city category b located below eligible declined count unlocated qualifiedUnlocated areas signature expert general outings onOuting features withlink highestSupport single sources many stable split tick rounded roundrisk smaller tight tiny medianN medianQ newEvidence newKeys passFromExtra justRating justCount dropOne heldByVeto leads unmatched leadLinks rankSwing leadDelta'.split()
 d.emit('City-and-category-totals','City|Category|City reference|Located|Below thresholds|Passed numbers|Failed visitor test|Selected|Unverified location|Unverified but passed numbers|Districts with a visit|Signature|For enthusiasts|Strong all-round|Outings|Stops in an outing|Features within stops|Visitor page|Strongest support|One platform|Supporting listings|3 or more platforms|Stable to dropping any one|Source spread at least 0.4|Sensitive to one lower tenth|Lead count abbreviated|Fail after count rounding|Sensitive to 20 percent less volume|Sensitive to all ratings minus 0.05|Depends on count below 100|Median lead count|Median combined stars|With extra evidence|No original listings used|Qualifies with extra evidence only|Within one higher tenth|Within 25 percent more volume|A source omission would qualify|Vetoed|Search ideas|Ideas without links|Ideas linked to some selected visit|Rank shifts at least 10|Median editorial rank effect|Standard first|Wide first|Agreement first|Exceptional first|Google leads|Tripadvisor leads|Ctrip leads|Jalan leads|Other leads',
 ([*[z[t]for t in fields],*[z['path'][n]for n in ('Standard','Wide','Agreement','Exceptional')],*[z['primary'][k]for k in 'gtcj'],sum(v for k,v in z['primary'].items()if k not in 'gtcj')]for z in measures))
 d.emit('Checks/Admission-thresholds','City|Category|Route|City reference|Count minimum|Lead star minimum|Combined minimum|Two-platform rating minimum|Count required on each|Category floor for index',
 (r for g in CODES for r in cuts(c,g)))
 gm=checks_table(b)
 d.emit('Checks/Guide-totals','City|Source|Test|Entries|Direct|Direct selected|Direct below|Direct failed visitor test|Direct unresolved or inactive|Related or uncertain|No record|Other',
 ([city,z['guide'],dict(G='City',W='Neighborhoods',M='Bib Gourmand',R='Shopping',E='Activities')[z['type']],z['total'],z['direct'],z['picked'],z['below'],z['declined'],z['noaccess'],z['uncertain'],z['gap'],z['other']]for z in gm))
 d.emit('Features-on-a-visit','City|Atlas ID|Main entry|City rank|Feature|Local name|Separate record if matched|Separate decision|Separate explanation',
 ([city,p['uid'],p['name'],p['rank'],title,native,aid(sub),status(b.outcome(sub))if sub else'',b.reason(sub) if sub else'']for p in rows for sub,title,native in p.get('also',[])))
 d.emit('Checks/Proximity','City|First visit|Second visit|First name|Second name|First category|Second category|Pin separation metres|Name similarity',
 ([city,aid(k1),aid(k2),t1,t2,CATS[g1],CATS[g2],m,sim]for m,sim,k1,k2,g1,g2,t1,t2 in sorted(b.close)))
 stats=sensitivities(d,b,rows)
 infos=[o for x in b.arr for o in x['obs']]
 statuses=Counter(k for _,a,k in b.ex)
 group=Counter(x['state']for x in b.arr)
 q=read(root/f'calibration/{c}.json')
 loc=local(b,d)
 return dict(code=c,name=city,region=meta['region'],native=meta['local'],category=measures[1:],total=measures[0],districts=breakdown,scope=group,previous=prior(b),controls=gm,controlNotes={z['kind']:z.get('sampling','')for z in b.control if z.get('sampling')},local=loc,stats=stats,sourceCount=len(infos)+len(b.ex),sourceUsed=len(infos),discarded=statuses,observations=Counter(o['source']for o in infos),steps=Counter(o['batch']for o in infos),candidates=len(b.arr),calibration=dict(raw=q['raw'],num=q['n'],b=q['B']),dates=Counter(o.get('date')for o in infos),components=sum(len(t.get('also',[]))for t in rows),adjudicated=len(b.reasons))
def report(d,c,prod=False):
 b=Casebook(c,True)
 assert not b.priorChecks and not b.questions,(c,b.priorChecks[:2],b.questions[:2])
 obj=read(root/f'final/{c}.json')
 meta,pp=obj['meta'],obj['rows']
 trial=ranked(c,b.arr,b.keep.values(),'final')
 assert obj==trial,(c,'run review --final')
 if prod:
  required=set('GWRE') | (set('M')if c in ['hk','sg','tw']else set())
  assert required<={q['kind']for q in b.control},(c,required)
 from tools.enrich import add_context
 add_context(c,obj,prod)
 places(d,meta,pp);evidence(d,b,meta,pp)
 summary=overview(d,b,meta,pp)
 print(c,summary['total']['count'],summary['sourceCount'],summary['stats']['seen'],len(summary['stats']['reversals']),flush=True)
 return b,obj,summary
def demo(codes):
 dest=root/'builds/proofs'
 dest.mkdir(exist_ok=True,parents=True)
 with TableSet(dest) as d:
  for c in codes:
   b,obj,summary=report(d,c)
   write(dest/(c+'.stats.json'),summary)
   del b
 print(d.counts)
if __name__=='__main__':demo(sys.argv[1:])

