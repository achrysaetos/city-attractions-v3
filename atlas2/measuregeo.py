from osmdata import *
from collections import defaultdict
from shapely.ops import polygonize,linemerge,unary_union
import numpy as np
def mapread(c):
 layers=defaultdict(list)
 with open('geo/'+c+'-map.txt') as file:
  for s in file:
   z,p=json.loads(s)
   if c=='tw' and z!='coast' and not any(121.30<=u<=121.80 and 24.84<=v<=25.31 for u,v in [p[0],p[-1],p[len(p)//2]]):continue
   layers[z].append(p)
 return layers
if __name__=='__main__':
 for c in sys.argv[1:]:
  r=mapread(c)
  print(c,{k:sum(map(len,v))//1000 for k,v in r.items()})
  if not Path('geo/'+c+'-mul.json').exists():continue
  a=load('geo/'+c+'-mul.json')
  for l in ['water','park']:
   print(l,[(round(k,1),z[:16],w[:20]) for k,z,w in sorted([(Polygon(v).area*10800,n,q) for typ,v,_,n,q,_ in a if typ==l],reverse=True)[:7]])
  if r.get('coast'):
   coast=linemerge(r['coast'],directed=True)
   parts=list(shapely.get_parts(coast))
   openlist=[g for g in sorted(parts,key=lambda x:-x.length) if not g.is_closed]
   print(len(parts),len(openlist),'open',[(round(o.length,2),*(tuple(round(x,3) for x in q) for q in (o.coords[0],o.coords[-1]))) for o in openlist[:4]])
