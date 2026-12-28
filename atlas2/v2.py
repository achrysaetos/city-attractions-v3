"""Build all pairs, apply visitor identity choices and classify. No row target."""
from finish import *
import statistics
from urllib.parse import urlsplit
FOLDERS={'sh':'china','bj':'china','sz':'china','ty':'japan','os':'japan','ky':'japan','tw':'taipei','hk':'hksg','sg':'hksg'}
SOURCE={'c':'Ctrip','w':'Google via Wanderlog','d':'Google via Top-Rated.Online','t':'Tripadvisor','j':'Jalan'}
SOURCES.update(SOURCE)
SOURCES['u']='Tripadvisor via Wanderlog'
REGIONS['tw']='Taipei City'
AREAS['tw']='districts'
CENTER['tw']=[25.049,121.543,11.8]
REFDICT={'sh':100,'ty':700,'ky':400,'os':400,'sz':100,'bj':100,'tw':1000,'hk':500,'sg':1000}
W=.15
BENCH=4.70
CONFIRM=.15
TESTS={"P":"Sense of place","L":"Local tradition","D":"Rare experience"}
def family(k):return 'g' if k[0]in'dw' else k[0]
def get_sources(c):
 data=all_rows(c)
 for name in [f'agents/{FOLDERS[c]}/{c}.new.json',f'release/{c}.added.json']:
  if not Path(name).exists():continue
  additional=load(name)
  if isinstance(additional,dict):additional=additional.values()
  for x in additional:
   k=x['key']
   assert k[0]in SOURCE and x['url'] and x['v']>0 and 0<x['r']<=5 and x.get('name') and x.get('date'),k
   if x.get('lat') and x.get('lon'):
    x['area'],x['off']=which_area(c,x['lat'],x['lon'])
   else:x.update(lat=None,lon=None,off=None,area=None)
   x.setdefault('listpage',x['url'])
   x['source']=SOURCE[k[0]]
   x.setdefault('kind',k[0]);x.setdefault('cat',[])
   data[k]=x
 # Reinstatement requires a dated post-closure operator record for this address.
 for note in manual(c,'reopened'):
  k,u1,u2,detail=note.split('|')
  assert data[k]['closed']and all(urlsplit(u).scheme=='https'for u in(u1,u2))
  data[k]['closed']=False
  data[k]['reopened']=[u1,u2,detail]
 # Normalize platform IDs across supplemental sources, keeping the preferred observation.
 bins=defaultdict(list)
 for k,x in data.items():
  if x.get('placeid') and family(k)=='g':bins[x['placeid']].append(k)
 if any(len(r)>1 for r in bins.values()):
  g=decisions(c)[0];guides={a.split('|')[0]for a in manual(c,'guide')}
  def pref(k):
   x=data[k];return (int(k in guides),int(k in g),int(bool(x['lat'])),int(k[0]=='w'),x['date'],x['v'])
  for keys in bins.values():
   if len(keys)<2:continue
   best=max(keys,key=pref)
   for k in keys:
    if k!=best:data.pop(k)
 return data
def get_pairs(obs):
 out=[]
 for x in obs:
  t,ab,disp=extra_info(x)
  if t=='t'and x.get('ownerProof'):t='u'
  out.append(dict(key=x['key'],listing=x['name'],type=t,source=SOURCES[t],rating=x['r'],reviews=x['v'],shown=disp,rounded=ab,url=x['url'],list=x['listpage'],date=x['date'],eligible=(x['r']>=4.3 and x['v']>=50),modified=x.get('updated','') if t=='d' else ''))
 return out
def features(pairs,c,w=W):
 lead=pairs[0];n=lead['reviews']
 weight=sum(math.sqrt(z['reviews'])for z in pairs)
 consensus=sum(math.sqrt(z['reviews'])*z['rating']for z in pairs)/weight
 adj=(consensus*n+400)/(n+100)
 bonus=w*math.log2(n/REFDICT[c])

 low=[s for s in pairs if s['rating']<4.3 and s['reviews']>=50]
 serious=[s for s in low if s['reviews']>=100 and (s['rating']<3.5 or (s['rating']<4.0 and 4*s['reviews']>=n))]
 support=sum(z['eligible']for z in pairs)
 conflict=bool(low and any(s['eligible'] for s in pairs))
 anylow=any(s['rating']<4.3 for s in pairs)
 # The same sample size is required to confer or cancel the agreement bonus.
 # Even a one-review comparison stays in the combined rating and warning flag.
 verified=support>=2 and not low
 confirmation=CONFIRM if verified else 0.0
 score=adj+bonus+confirmation
 broad=sum(s['rating']>=4.2 and s['reviews']>=100 for s in pairs)>=2
 avg_floor=4.20 if broad else 4.25
 score_floor=4.60 if broad else BENCH
 issues=[]
 if n<100:issues.append('Fewer than 100 reviews')
 if lead['rating']<4.2:issues.append('Largest listing below 4.2')
 if not any(s['rating']>=4.3 and s['reviews']>=100 for s in pairs):issues.append('No 4.3+ listing with 100 reviews')
 if consensus+1e-12<avg_floor:issues.append('Combined rating below %.2f'%avg_floor)
 if serious:issues.append('Substantial lower rating')
 passed=not issues
 if score+1e-12<score_floor:issues.append('Score below %.2f'%score_floor)
 return dict(score=score,avg=consensus,adj=adj,bonus=bonus,rankable=passed,reasons=issues,support=support,lower=bool(low),anylow=anylow,conflict=conflict,severe=bool(serious),mixed=conflict or anylow and len(pairs)>1,qualified=not issues,verified=verified,confirmation=confirmation,broad=broad,avg_floor=avg_floor,score_floor=score_floor,second=not issues and (score+1e-12<BENCH or consensus+1e-12<4.25))
def sortkey(x):
 return (-x['score'],-x['v'],-x['r'],x['name'].casefold(),x['key'])
def choose(c,d,trace=None):
 g,exc,chain=decisions(c)
 obsby=defaultdict(list)
 def log(k,a):
  if trace is not None:trace[k]=a
 for x in d.values():
  k=x['key'];root=g.get(k,k)
  if x.get('closed'):log(k,'closed signal');continue
  if x.get('off') and x['off']>(0 if c=='tw'else 700):log(k,'outside');continue
  if root in exc:log(k,exc[root]);continue
  obsby[root].append(x)
 pins={s.split('|')[0]:s.split('|')[1:]for s in manual(c,'pin')}
 wards={s.split()[0]:s.split(' ',1)[1]for s in manual(c,'ward')}
 anchors={k:line.split()[0]for line in manual(c,'anchor') for k in line.split()[1:]}
 addr={l.split('|')[0]:l.split('|')[1] for l in manual(c,'address')}
 out=[]
 for root,obs in obsby.items():
  obs=sorted(obs,key=lambda x:(-x['v'],0 if x['key'][0]=='c'else 1,x['key']))
  by={}
  for z in obs:by.setdefault(family(z['key']),z)
  entries=list(by.values())
  x=entries[0].copy()
  x['primary']=x['key'];x['key']=root
  x['evidence']=[o['key']for o in entries]
  if len(obs)>1:
   loc=next((o for o in sorted(obs,key=lambda a:('cwdtjz' if c in CN else 'wdctjz').find(a['key'][0])) if o.get('lat')),x)
   for j in ('area','lat','lon','off'):x[j]=loc[j]
   if loc.get('addr'):x['addr']=loc['addr']
   for j in ('native','placeid','price','foods','website'):
    if not x.get(j):x[j]=next((o[j] for o in obs if o.get(j)),None)
  if root in anchors:
   p=d.get(anchors[root])
   if p and p.get('lat'):
    x['lat']=p['lat'];x['lon']=p['lon'];x['area']=p['area'];x['pinref']=p['url'];x['off']=p['off']
  if root in pins:
   a,b,*rest=pins[root];x['lat']=float(a);x['lon']=float(b);x['area'],x['off']=which_area(c,x['lat'],x['lon'])
   x['pinref']=rest[0];x['pin_note']=rest[1]if len(rest)>1 else ''
  if root in addr:
   x.update(addr=addr[root],placeid=None)
  if not x.get('lat') or not x.get('lon'):
   for z in obs:log(z['key'],'unlocated')
   continue
  if root in wards:x['area']=wards[root]
  if c=='tw'and not any(a.covers(Point(x['lon'],x['lat']))for a in bounds('tw').values()):
   for z in obs:log(z['key'],'outside')
   continue
  x['pairs']=get_pairs(entries)
  x.update(features(x['pairs'],c))
  out.append(x)
  for z in obs:log(z['key'],root)
 used=set();keep=[]
 for x in sorted(out,key=lambda x:(not x['qualified'],*sortkey(x))):
  key=chain.get(x['key'],x['key'])
  if key in used:
   for a in x['evidence']:log(a,'repeat branch')
   continue
  used.add(key);keep.append(x)
 return sorted(keep,key=sortkey)
def visitor(c):
 values={}
 for line in manual(c,'why'):
  k,ch,why=line.split('|',2)
  assert ch in TESTS,(c,k,ch)
  assert k not in values,(c,k,'duplicate .why')
  values[k]=(ch,why)
 return values
def dropped(c):return {k:row.split('|')[-1]for row in manual(c,'drop')for k in row.split('|')[0].split()}
def work(c,d=None):
 d=d or get_sources(c)
 rr=choose(c,d)
 g,exc,chain=decisions(c)
 prior=load(f'data/{c}_final.json');old={g.get(q['key'],q['key']) for q in prior}
 guide=get_guide(c)
 rolls=set(get_picks(c))
 for r in get_routes(c):rolls.update(r['ids'])
 extra=set(' '.join(manual(c,'extra')).split())|rolls
 omit=set(' '.join(manual(c,'omit')).split())
 focus={x['key'] for x in rr if x['qualified']}
 ref={x['key']for x in rr if x['key']not in focus and (x['key'] in extra or x['key'] in old or any(p['rating']>=4.8 and p['reviews']>=1000 for p in x['pairs']) or x['v']>=5000 and x['r']>=4.2)}
 why=visitor(c)
 selected=focus&why.keys()
 print(c,'raw',len(d),'pool',len(rr),'shortlist',len(focus),'approved',len(selected),'missing note',selected-guide.keys(),'missing routes/picks among eligible',rolls-focus,'ineligible why',why.keys()-focus)
 print(c,'unclassified',len(focus-why.keys()-dropped(c).keys()),'unapproved picks/routes',len(rolls-selected))
 for label,ks in [('main',focus),('more',ref),('selected',selected)]:
  li=[x for x in rr if x['key'] in ks]
  dump('checks/'+c+'.'+label+'.json',li)
  pairs=[]
  for i,x in enumerate(li,1):
   pairs.append(' | '.join([str(i),x['key'],x['name'],x.get('native')or'',x['area'],x['key']in guide and 'ok' or 'NEEDS NOTE',', '.join(x['reasons']),'/'.join((p['type']+f"{p['rating']:.1f}×{p['reviews']}")for p in x['pairs']),str(x.get('cat')or'')[:70],(x.get('addr')or'')[:88]]))
  Path('checks/'+c+'.'+label+'.txt').write_text('\n'.join(pairs)+'\n')
  print(c,label,len(li),'need notes',len(ks-guide.keys()),'low',sum(x['anylow']for x in li),'multi',sum(x['verified']for x in li))
 return rr
if __name__=='__main__':
 for c in sys.argv[1:] or CITIES:work(c)

