from v2 import *
from enrich import code_group
def see(c):
 d=get_sources(c)
 g,exc,chain=decisions(c)
 rr=choose(c,d)
 hits={y:x for x in rr for y in x['evidence']}
 pub=visitor(c);seen=set()
 todo=[]
 for gr in code_group(c):
  for v in wl_rows(gr):
   k='w'+str(v['id']);t='t'+str(v.get('tripadvisorLocationId')or '')
   if len(t)<2 or k in seen or k not in hits:continue
   seen.add(k)
   if not v.get('tripadvisorNumRatings') or not v.get('tripadvisorRating'):continue
   x=hits[k];root=x['key']
   if any(y['type']=='t'for y in x['pairs']):continue
   n=int(v['tripadvisorNumRatings']);r=float(v['tripadvisorRating'])
   q=features(sorted(x['pairs']+[dict(rating=r,reviews=n,eligible=r>=4.3 and n>=50)],key=lambda y:-y['reviews']),c)
   if x['qualified']==q['qualified'] and root not in pub:continue
   if x['qualified'] and root not in pub:continue
   ref=d.get(t,{}).get('name','?')
   todo.append((1 if root in pub and q['qualified']else 2 if root in pub else 3,-n,f"{c} {root} {k} {d[k]['name'][:32]} {x['r']}/{x['v']} + {t} {r}/{n} → {x['score']:.3f}…{q['score']:.3f} {ref[:30]}"))
 for j,n,t in sorted(todo):
  print(['','hold','LOSS','GAIN'][j],t)
for c in sys.argv[1:] or CITIES:see(c)
