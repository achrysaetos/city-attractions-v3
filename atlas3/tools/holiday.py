"""Import only repeatable, place-specific programs. Booking scores apply to the stated programs, including their variants."""
import sys
from siteedit import *
from model import evaluate,which_area
BASE=ROOT/'local_evidence'
CODES={'Klook':'kl','KKday':'kk','GetYourGuide':'gy'}
def inspect(c,filename='new.tsv',admit=None):
 p=BASE/filename
 docs={};lookup=defaultdict(list)
 with p.open(encoding='utf-8-sig') as f:
  for x in csv.DictReader(f,delimiter='\t'):
   if not x.get('visit') or x.get('city',c)!=c:continue
   v=x['visit'];ident=x['source_id'];pl=CODES[x['source']];k=pl+ident
   if x.get('use')=='diagnostic':continue
   if admit is not None and v not in admit: continue
   assert k not in docs and x['group']=='E',(k,v)
   sp=BASE/x['snapshot']
   if not sp.exists():sp=p.parent/x['snapshot']
   snap=rx(sp)
   assert x['url']==snap['url'] and x['date']==snap['date'][:10], (x['url'],x['date'],snap['url'],snap['date'])
   ratings=[q['rating'] for q in snap.get('structured',snap.get('schema',[])) if str(q.get('sku'))==ident and q.get('rating')]
   assert len(ratings)==1,(k,ratings)
   q=ratings[0];r=float(x['r']);n=int(x['v'])
   assert int(q.get('reviewCount',q.get('ratingCount')))==n and int(q['bestRating'])==5 and int(q.get('worstRating',1))==1,q
   assert float(q['ratingValue'])==r or (pl=='gy' and round(float(q['ratingValue']),1)==r),(k,q,r)
   y,x0=float(x['lat']),float(x['lon'])
   ward,m=which_area(c,y,x0)
   assert ward and not m and x['pin_url'].startswith('https://'),(k,ward,m)
   docs[k]=dict(key=k,joint=v,kind='v',name=x['name'],native=x['native'],cat=['Tour operator' if pl=='gy' else 'Bookable activity'],r=r,v=n,addr=x['addr'],lat=y,lon=x0,url=x['url'],date=x['date'],source=x['source'],platform=pl,listpage=x['url'],website='',offering=x['source_name'],scope=x['source_scope'])
   lookup[v].append((k,x))
 for v,parts in lookup.items():
  assert any(k==v for k,x in parts),v
  assert len({docs[k]['platform']for k,x in parts})==len(parts),v
  assert len({(docs[k]['lat'],docs[k]['lon'],d['pin_url']) for k,d in parts})==1,v
  q=evaluate(c,'E',[docs[k]for k,x in parts])
  print(v,docs[v]['name'],*(f"{k} {docs[k]['r']}/{docs[k]['v']}"for k,x in parts),round(q['q'],4),q['band'] or q['reason'])
  if parts[0][1].get('q_for_same_activity'):assert abs(q['q']-float(parts[0][1]['q_for_same_activity']))<0.00001,v
 if admit is not None:assert set(admit)==set(lookup),set(admit)^set(lookup)
 return docs,lookup
def apply(a,admit,filename='new.tsv',notes=None,joins=None):
 if a.c!='sh':assert (ROOT/'books'/a.c/'ledger/frozen').exists(),'Keep the guide corpus separate'
 docs,lookup=inspect(a.c,filename,admit)
 for k,o in docs.items():
  if joins and o['joint'] in joins:
   v=joins[o['joint']]
   assert a.d[v]['g']=='E' and a.d[v]['key']==v
   assert all(q['platform']!=o['platform'] or q['key']==k for q in a.d[v]['obs'])
   assert loc(a.pins[v],(o['lat'],o['lon']))<=150
   o['joint']=v
  if k in a.d:
   old=next(x for x in a.d[k]['obs']if x['key']==k)
   assert old['url']==o['url'] and old['r']==o['r'] and old['v']==o['v'],k
 for v,parts in lookup.items():
  k,x=parts[0]
  if joins and v in joins:
   target=joins[v]
   a.discovery([['E',y['name'],y['url'],y['date'],y['source_scope'].strip().rstrip('.')+'. '+y['comparison'].strip(),target] for k,y in parts])
   continue
  note=(notes or {}).get(v,'The map marks '+x['pin_label']+'. Check the booking for the exact entrance or meeting point.')
  a.put('types',[v,'E'])
  a.put('pins',[v,x['lat'],x['lon'],x['pin_url'],note])
  a.pins[v]=(float(x['lat']),float(x['lon']))
  a.discovery([['E',y['name'],y['url'],y['date'],y['source_scope'].strip().rstrip('.')+'. '+y['caveat'].strip(),v] for k,y in parts])
 a.append(list(docs.values()))
 return {v:l[0][1]for v,l in lookup.items()}
if __name__=='__main__':
 inspect(*sys.argv[1:])
