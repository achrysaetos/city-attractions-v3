from v2 import *
from tadetail import taparse
BASE=Path('agents/hksg')
def path(c,t):
 return BASE/c/(t+'.json')
def parse(t):
 a=taparse(t)
 for x in a['places']:x.pop('about',None)
 a['canonical']=(t.xpath('//link[@rel="canonical"]/@href')or[None])[0]
 return a
def desired():
 li=[]
 for c in ('hk','sg'):
  d=get_sources(c)
  g,exc,chain=decisions(c)
  for gr in ('main','more'):
   for x in load('checks/'+c+'.'+gr+'.json'):
    if any(p['type']=='t' for p in x['pairs']):continue
    for k in x['evidence']:
     if not d.get(k,{}).get('ta'):continue
     t='t'+str(d[k]['ta'])
     if t in d or path(c,t).exists():continue
     if not t[1:].isdigit():continue
     if gr=='more' and (x['avg']<4.18 or x['score']<4.48):continue
     li.append((gr=='more',-x['score'],c,t,k,x['name']))
 return sorted(li)
def get():
 f=Fetch(24.5)
 tasks=desired()
 print(len(tasks),'tasks',flush=True)
 for i,(_,sc,c,t,k,name)in enumerate(tasks):
  if path(c,t).exists():continue
  z=f.page(path(c,t),'https://www.tripadvisor.com/--d'+t[1:]+'.html',parse)
  print(utc(),i,c,t,k,name[:28],(z.get('title')or '')[:44],flush=True)
  if f.fail:break
def produce(c):
 o=[]
 for p in sorted((BASE/c).glob('t*.json')):
  d=load(p);k=p.stem
  url=d.get('canonical') or d.get('source')
  if '-d'+k[1:]+'-' not in url:continue
  for a in d['places']:
   r=a.get('aggregateRating')
   if not r:continue
   geo=a.get('geo') or {}
   loc=(float(geo['latitude']),float(geo['longitude'])) if geo.get('latitude') and geo.get('longitude') else None
   kind='r' if 'Restaurant_Review-' in url else 's'
   v=int(r.get('reviewCount') or r.get('ratingCount') or 0)
   x=make(c,k,a['name'],float(r['ratingValue']),v,loc,'Tripadvisor',url,d['url'],d['accessed'][:10],[],kind,addr=clean((a.get('address')or{}).get('streetAddress')))
   if x:o.append(x);break
 return o
def write(c):
 a=produce(c)
 print(c,'added',len(a))
 dump(BASE/(c+'.new.json'),a)
def comps(c,mode='hits'):
 d=get_sources(c)
 g,exc,chain=decisions(c)
 rr=choose(c,d);ctx={x['key']:x for x in rr}
 current={x['key']for x in load('checks/'+c+'.main.json')+load('checks/'+c+'.more.json')}
 names=[]
 for k,x in d.items():
  if not x.get('ta'):continue
  t='t'+str(x['ta'])
  if t not in d:continue
  pair=d[t]
  a=g.get(k,k);b=g.get(t,t)
  if a==b:continue
  if a not in current and b not in current and a not in ctx:continue
  if b not in current and a not in current and max([ctx[p]['score']for p in (a,b)if p in ctx]+[.1])<4.43:continue
  dist=distance((x['lat'],x['lon']),(pair['lat'],pair['lon'])) if x.get('lat')and pair.get('lat')else -1
  names.append((a not in current and b not in current,f"{a} {b} | {k} {x['name'][:34]} {x['r']}/{x['v']} {x.get('addr','')[:55]} :: {t} {pair['name'][:38]} {pair['r']}/{pair['v']} {pair.get('addr','')[:62]} | {round(dist)} m {'in EXC'if b in exc else ''}"))
 Path('checks/'+c+'.unlinked.txt').write_text('\n'.join(n[1]for n in sorted(names))+'\n')
 print(c,'unlinked',len(names))
if __name__=='__main__':
 if 'go'in sys.argv:get()
 if 'write'in sys.argv:
  for c in ['sg','hk']:write(c)
 if 'inspect'in sys.argv:
  for c in ['sg','hk']:comps(c)
