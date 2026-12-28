"""Export rigorously selected locations only. Diagnostic observations stay separate."""
from v2 import *
from official import valid,meta as title_path
from statistics import median
from urllib.parse import urlsplit
BASE=Path('release')
CAP=500
def intensity(x,w,c):return x['adj']+w*math.log2(x['v']/REFDICT[c])+x['confirmation']
def accepted_at(x,w,c):return x['rankable']and intensity(x,w,c)+1e-12>=x['score_floor']
def quality(x):
 if x['verified']:return 'Corroborated'
 if len(x['pairs'])==1:return 'One platform'
 if x['anylow']:return 'Ratings vary'
 return 'Limited comparison'
def one_change(x,c):
 # Only move a rating in the direction that can change admission.
 pairs=x['pairs'];met=x['qualified']
 step=-.1 if met else .1
 changed=[]
 for idx,s in enumerate(pairs):
  altered=round(min(5,max(.1,s['rating']+step)),6)
  mod={**s,'rating':altered,'eligible':s['reviews']>=50 and altered>=4.3}
  case=features(pairs[:idx]+[mod]+pairs[idx+1:],c)
  if case['qualified']!=met:changed.append(s['key'])
 return changed
def vbase(c):
 raw=load(f'checks/{c}.base2.json')
 observations=sorted(x['n']for x in raw)
 middle=median(observations)
 b=max(100,min(1000,round(2*middle/100)*100))
 assert b==REFDICT[c],(c,b,middle)
 return dict(refsize=len(raw),median=middle,b=b)
def outcome(x,keys,why,drop):
 k=x['key']
 if k in keys:return 'Included'
 if not x['qualified']:return 'Below evidence test'
 if k in why:return 'Capacity limit'
 if k in drop:return 'Failed visitor test'
 return 'Pending review'
def approval(c,d,rr,partial=False):
 eligible=[a for a in rr if a['qualified']]
 why=visitor(c);drop=dropped(c)
 ids={x['key']for x in eligible}
 guides=get_guide(c)
 picks=get_picks(c);routes=get_routes(c)
 if not partial:
  assert not ids-why.keys()-drop.keys(),(c,'review pending',ids-why.keys()-drop.keys())
  assert not why.keys()&drop.keys(),(c,'dropped AND selected',why.keys()&drop.keys())
  assert not why.keys()-ids,(c,'failed eligibility',why.keys()-ids)
 selected=[x for x in eligible if x['key']in why][:CAP]
 if partial and not selected:
  selected=[x for x in eligible if x['key']in guides][:CAP]
 keys=[x['key'] for x in selected]
 if not partial:
  assert 0<len(keys)<=500 and len(keys)==len(set(keys))
  assert not set(keys)-guides.keys(),(c,'notes missing',set(keys)-guides.keys())
  assert len(set(picks))==len(picks) and 0<len(picks)<=24 and not set(picks)-set(keys),(c,'first visit',set(picks)-set(keys))
  assert len(routes)==5
  for r in routes:
   assert 2<=len(r['ids'])<=5 and not set(r['ids'])-set(keys)and len(r['ids'])==len(set(r['ids'])),(c,'bad outing',r)
 else:
  picks=[k for k in picks if k in keys]
  routes=[r for r in routes if set(r['ids'])<=set(keys)]
 allowed=set(' '.join(manual(c,'sites')).split())
 if (BASE/(c+'.sites')).exists():allowed.update((BASE/(c+'.sites')).read_text().split())
 links={i.split('|')[0]:i.split('|')[1] for i in manual(c,'urls')}
 if (BASE/(c+'.urls')).exists():links.update({i.split('|')[0]:i.split('|')[1]for i in (BASE/(c+'.urls')).read_text().splitlines() if i and not i.startswith('#')})
 sta=station_records(c);cc=Counter();out=[]
 for i,x in enumerate(selected):
  k=x['key'];cat,name,note,local=guides.get(k,('L',x['name'],'',None))
  local=as_native(x,local,name)
  test,reason=why.get(k,('P',''))
  if not partial:
   assert len(reason)>20 and reason!=note and len(note)>18 and '|' not in reason and x['area'] in bounds(c),(c,k,name,'thin note or bad area',x['area'])
   assert not x.get('closed')and x['v']>=100 and (not x['off'] or (c=='ty'and k=='w79431')), (c,'off',k,name,x['off'])
  cc[cat]+=1
  kind,approx,disp=extra_info(x);proof=x['pairs'];primary=proof[0]
  assert primary['key']==x['primary'] and primary['reviews']==x['v'] and primary['rating']==x['r']
  assert len(set(family(p['key'])for p in proof))==len(proof)
  assert len(proof)<=4
  anchor=x.get('pinref') or next((d[a]['url'] for a in x['evidence'] if d[a]['lat']==x['lat'] and d[a]['lon']==x['lon']),x['url'])
  q=dict(key=k,city=c,rank=i+1,cr=cc[cat],group=cat,category=CATEGORIES[cat],name=name,native=local,area=x['area'],note=note,pick=k in picks,
    why=reason,test=test,reason=TESTS[test],rating=x['r'],reviews=x['v'],rounded=approx,shown=disp,score=x['score'],source=primary['source'],origin=primary['listing'],url=x['url'],date=x['date'],collection=x['listpage'],addr=x.get('addr')or'',
    maps=google_link(c,x,name,local),amap=amap_link(c,x,name,local),lat=x['lat'],lon=x['lon'],station=closest(sta,x),anchor=anchor,pinnote=x.get('pin_note',''),sources=proof,placeid=x.get('placeid')or'',
    avg=x['avg'],adj=x['adj'],bonus=x['bonus'],confirmation=x['confirmation'],b=REFDICT[c],different=x['anylow'],verified=x['verified'],support=x['support'],second=x['second'],broad=x['broad'],level=quality(x),minavg=x['avg_floor'],cut=x['score_floor'],margin=x['score']-x['score_floor'])
  site=valid(x.get('website')) if k in allowed else None
  if site and title_path(site).exists():
   record=load(title_path(site))
   if record.get('status')=='200' and record.get('title'):q['site']=site
  if k in links and valid(links[k]):q['site']=links[k]
  q['robust']=all(accepted_at(x,w,c)for w in (.1,.2))
  q['small_dissent']=x['verified'] and x['anylow']
  q['small_flip']=q['small_dissent'] and x['score']-CONFIRM+1e-12<x['score_floor']
  q['roundrisk']=bool(q['margin']<.05-1e-10 or q['avg']-q['minavg']<.05-1e-10)
  reduced=[features(proof[:j]+proof[j+1:],c)['qualified'] for j in range(len(proof))]if len(proof)>1 else []
  q['loss']=len(reduced)-sum(reduced)
  q['stable']=bool(reduced and all(reduced))
  q['tick']=one_change(x,c)
  out.append(q)
 keyset=set(keys);pool={}
 positions={k:[]for k in keys}
 keep=[]
 for wi in range(41):
  w=wi/100
  ranks=sorted(selected,key=lambda x:(-intensity(x,w,c),*sortkey(x)[1:]))
  keep.append(sum(accepted_at(x,w,c)for x in selected))
  for i,x in enumerate(ranks,1):positions[x['key']].append(i)
 assert all(positions[x['key']][15]==x['rank']for x in out) and keep[15]==len(keys)
 prior=load(f'data/{c}_final.json')
 g,exc,chain=decisions(c)
 prev={g.get(x['key'],x['key']) for x in prior if x['rank'] and (c!='tw' or any(a.covers(Point(x['lon'],x['lat']))for a in bounds('tw').values()))}
 pool=dict(positions=positions,keep=keep)
 sens={str(wi):dict(keep=keep[wi],qual=sum(accepted_at(a,wi/100,c) for a in rr))for wi in [0,10,15,20,30,40]}
 metrics=dict(code=c,city=CITIES[c],local=NATIVE[c],region=REGIONS[c],labels=AREAS[c],center=CENTER[c],areas=len(set(x['area']for x in out)),total=sum(len(x['pairs'])for x in rr),pool=len(rr),minR=min([v['rating'] for v in out]or[0]),minV=min([v['reviews']for v in out]or[0]),floor=100,rounded=sum(v['rounded']for v in out),routes=routes,picks=picks,bySource=Counter(x['source']for x in out),byCat=cc,sens=sens,extra=0,
  size=len(out),eligible=len(eligible),tests=Counter(q['test']for q in out),levels=Counter(q['level']for q in out),
  seen=sum(len(q['sources'])for q in out),near=sum(q['roundrisk'] for q in out),second=sum(q['second']for q in out),vary=sum(q['different']for q in out),verified=sum(q['verified']for q in out),single=sum(len(x['sources'])==1 for x in out),multi=sum(len(x['sources'])>1 for x in out),stable=sum(q['stable']for q in out),sites=sum(bool(q.get('site'))for q in out),carried=len(prev&keyset),prior=len(prev),new=len(keyset-prev),**vbase(c))
 dates=[p['date']for x in out for p in x['sources']]
 metrics.update(firstDate=min(dates or ['']),lastDate=max(dates or ['']))
 metrics.update(strict=sum(x['avg']>=4.25-1e-12 and x['score']>=4.7-1e-12 for x in selected),impact=sum(1 for x in rr if x['severe'] and any(z['rating']>=4.3 and z['reviews']>=100 for z in x['pairs'])),nearOut=sum(x['rankable'] and x['score']<x['score_floor']-1e-12 and x['score']>=x['score_floor']-.1-1e-12 for x in rr),barely=sum(x['score']<x['score_floor']+.05-1e-12 for x in selected))
 metrics['changeCut']=[sum(x['rankable'] and x['score']+1e-12>=x['score_floor']+diff for x in rr) for diff in (-.1,0,.1)]
 metrics['heldHigher']=sum(x['score']+1e-12>=x['score_floor']+.1 for x in selected)
 metrics['fullPass']=sum(features([p],c)['qualified']for x in rr for p in x['pairs'])
 metrics['strictFull']=sum(x['qualified']and not x['second'] for x in rr)
 metrics['withOpinion']=sum(1 for x in rr if any(features([p],c)['qualified'] for p in x['pairs']) and not x['qualified'])
 metrics['withoutSolo']=sum(1 for x in selected if all(not features([p],c)['qualified']for p in x['pairs']))
 metrics['capLoss']=len(why.keys()&ids-keyset)
 metrics['visitorLoss']=len(ids-why.keys())
 metrics['fixedB']=sum(x['rankable']and x['score']+.15*math.log2(REFDICT[c]/1000)+1e-12>=x['score_floor']for x in rr)
 metrics['weightedChange']=sum(1 for x in selected if x['score']-x['confirmation']+1e-12<x['score_floor'])
 metrics['tiny']=sum(q['small_dissent']for q in out)
 metrics['tickDown']=sum(bool(q['tick'])for q in out)
 metrics['tinyFlip']=sum(q['small_flip']for q in out)
 return out,metrics,pool
def generate(c,partial=False):
 d=get_sources(c);trace={};rr=choose(c,d,trace)
 out,m,p=approval(c,d,rr,partial)
 print(c,m['total'],m['pool'],m['eligible'],'→',m['size'],'second',m['second'],'confirm',m['verified'],'single',m['single'],'new',m['new'],'sites',m['sites'],m['byCat'],flush=True)
 for tag,val in [('final',out),('meta',m),('pool',p)]:dump(BASE/f'{c}_{tag}.json',val)
 return out,m,p
if __name__=='__main__':
 for c in [v for v in sys.argv[1:]if not v.startswith('-')] or CITIES:
  generate(c,'--preview'in sys.argv)
