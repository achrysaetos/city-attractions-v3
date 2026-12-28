from dossiers import *
from difflib import SequenceMatcher as Diff
def matcharea(c):
 q=load(c); places=defaultdict(list); done=set()
 for i,r in q.items():
  if not r['lat']: continue
  x=int(r['lat']*1250);y=int(r['lon']*1000)
  for a in range(x-1,x+2):
   for b in range(y-1,y+2):
    for t in places[a,b]:
     s=q[t]
     if not (r['state']=='Review' or s['state']=='Review'):continue
     d=dist(r['lat'],r['lon'],s['lat'],s['lon'])
     if d>145:continue
     best=max(Diff(None,reduced(l),reduced(v)).ratio()for l in r['alt']for v in s['alt'])
     if best>(.36 if d<=14 else .46 if d<=36 else .60 if d<=70 else .74)or d<=4 or (r.get('web')and r['web']==s['web']):
      print(f"{d}m {best:.2f} {t} {s['name'][:31]} | {i} {r['name'][:31]}")
  places[x,y].append(i)
if __name__=='__main__':matcharea(sys.argv[1])
