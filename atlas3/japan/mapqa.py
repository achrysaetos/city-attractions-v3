"""Detect likely off-address venues without correcting a single coordinate automatically."""
from dossiers import *
from difflib import SequenceMatcher
from public import paths
def run(c,review=False,scope='all'):
 q=load(c)
 if review: data=[(i,r,r['alt']) for i,r in q.items() if r['state']=='Review']
 else:
  elig={v[0]:v for v in rows(c+'.picks.tsv')};data=[(i,r,r['alt']+elig[r['key']][3:5])for i,r in q.items() if r['key'] in elig]
 codes_by_key={r['key']:i for i,r,n in data}
 osms=defaultdict(list)
 for a in poilist(c):
  lat,lon=a[1:3];osms[int(lat*180),int(lon*130)].append(a)
 th=90 if review else 40
 out=[]
 for i,r,names in data:
  g=r['g'];lat,lon=r['lat'],r['lon'];matches=[];links=[];ab=aliases(names)
  zone=[x for x in ab if 3<=len(x)<=21]
  la=int(lat*180);lo=int(lon*130);best=0
  ais=sorted(ab,key=len,reverse=True)
  for di in range(-1,2):
   for dj in range(-1,2):
    for a in osms[la+di,lo+dj]:
     osl=[flat(a[3]), flat(a[4])];osl=[w for w in osl if len(w)>=3]
     if not osl:continue
     d=dist(lat,lon,a[1],a[2])
     if d>560:continue
     score=0
     for t in osl:
      if t in ab:score=1;break
      for x in zone:
       if(t in x or x in t) and min(len(t),len(x))>=3:score=max(score,.7+.28*min(len(t),len(x))/max(len(t),len(x)))
     if score>=.79:matches.append([d,score,a])
  near=sorted(matches)
  if near:
   d,s,a=near[0]
   if scope=='all' or d>th:out.append((d,f"{i} {g} {s:.2f} {d}m {r['name'][:30]} / {a[0]} {a[3][:22]} {a[4][:26]}"))
  elif scope=='miss':out.append((-1,f"{i} {g} {r['name'][:32]}"))
 for d,l in sorted(out,reverse=True):print(l)
 if not review:
  for k,v in elig.items():
   if v[8]!='-':
    m,p=paths(v[8]); valid=m.exists() and p.exists() and json.loads(m.read_text()).get('status')==200
    if not valid:print('link',codes_by_key[k],v[8][:120])
if __name__=='__main__':run(sys.argv[1],sys.argv[2]=='review',sys.argv[3])
