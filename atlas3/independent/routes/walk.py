"""Local plausibility check only. Nearby network length and sample paths are approximate, not recommendations. Does not model access times, fares, directions at gates, crossings inside buildings or vertical transfers."""
import math,sys,heapq,itertools,collections
sys.dont_write_bytecode=True
from read import *
sys.path.insert(0,str(root.parent/'atlas2'/'packages'))
import osmium as o
from scipy.spatial import cKDTree
def audit(src, cities):
 data={c:loads(c) for c in cities}
 rows={c+k:x for c in cities for k,x in data[c][0].items() if x.get('walks')}
 coord=lambda x:(x['lat'],x['lon'])
 samples=[coord(x) for x in rows.values()]
 scale=111180*math.cos(math.radians(sum(x for x,y in samples)/len(samples)))
 tt=lambda lat,lon: (lat*111180,lon*scale)
 grid=lambda xy: (int(xy[0]//450),int(xy[1]//450))
 wanted={(i+di,j+dj) for i,j in [grid(tt(*x)) for x in samples] for di in range(-4,5) for dj in range(-4,5)}
 paths=collections.defaultdict(list)
 pts={}
 road=o.FileProcessor(str(root.parent/f'atlas2/geo/{src}.osm.pbf'),o.osm.NODE|o.osm.WAY).with_locations('sparse_mem_array').with_filter(o.filter.EntityFilter(o.osm.WAY)).with_filter(o.filter.KeyFilter('highway'))
 for w in road:
  if not len(w.nodes) or not w.nodes[0].location.valid() or grid(tt(w.nodes[0].lat,w.nodes[0].lon)) not in wanted:continue
  t=w.tags
  h=t.get('highway')
  if h in {'construction','motorway','motorway_link','raceway','proposed','busway','elevator','bus_guideway'}:continue
  if t.get('foot') in {'no','private'}:continue
  if re.search('封閉|封闭|施工便道|閉鎖|通行止|立入禁止|closed|work(s)? access',t.get('name',''),re.I):continue
  if (t.get('access') in {'no','private'} or h in {'trunk','trunk_link','cycleway'}) and t.get('foot') not in ('yes','designated','permissive'):continue
  nm=t.get('name:en') or t.get('name') or ''
  if t.get('bridge') or t.get('tunnel') or h=='steps':nm+='/'+('bridge' if t.get('bridge') else 'tunnel' if t.get('tunnel') else 'steps')
  direction=t.get("oneway:foot") or (t.get("oneway") if h in {"footway","path","steps","pedestrian"} else "")
  a=None
  for p in w.nodes:
   if not p.location.valid():a=None;continue
   b=p.ref
   xy=tt(p.lat,p.lon)
   pts[b]=xy
   if a is not None:
    d=math.dist(pts[a],xy)
    if direction!="-1":paths[a].append((d,b,nm))
    if direction not in ("yes","true","1"):paths[b].append((d,a,nm))
   a=b
 nodes=list(paths);tree=cKDTree([pts[a] for a in nodes])
 def near(x):
  ds,ix=tree.query(tt(*coord(x)),k=15)
  return {nodes[i]:float(d) for d,i in zip(ds,ix) if d<ds[0]+30}
 def estimate(a,b):
  initial,final=near(a),near(b)
  visited=set(); hist={}
  queue=[];best=float('inf');at=None
  for i,d in initial.items():
   heapq.heappush(queue,(d*1.6,i,None,''))
  while queue:
   d,i,prev,nm=heapq.heappop(queue)
   if d>=best or d>7000:break
   if i in visited:continue
   visited.add(i);hist[i]=(prev,nm)
   if i in final and d+1.6*final[i]<best:
    best=d+1.6*final[i];at=i
   for extra,j,n in paths[i]:
    if j not in visited:heapq.heappush(queue,(d+extra,j,i,n))
  route=[];last=at
  while at:
   first=at; at,nm=hist[at]
   if nm and (not route or route[-1]!=nm):route.append(nm)
  if last:best-=.6*(initial[first]+final[last])
  return best,(round(min(initial.values())),round(min(final.values()))),list(reversed(route))
 for c in cities:
  places,routes=data[c]
  for i,r in enumerate(routes,1):
   label=c+str(i)
   if '-s' in sys.argv and label not in sys.argv:continue
   costs=[];alerts=[]
   for ka,kb in itertools.pairwise(r['ids']):
    a,b=places[ka],places[kb]
    d=dist(a,b)[0]
    best,offset,via=estimate(a,b)
    costs.append(best)
    if (best>max(d*1.55,d+270)) or best>1400 or max(offset)>100 or '-v' in sys.argv:
     alerts.append(f'  {a["name"]} → {b["name"]} direct {d} network {best:.0f} snaps {offset} via '+ ' '.join(via))
   if alerts:
    print(label,r['title'],r['length'],f'~{sum(costs):.0f}',*alerts,sep=' | ',flush=True)
if __name__=='__main__':
 sources={'sh':['sh'],'bj':['bj'],'sg':['sg'],'sz':['sz','hk'],'kn':['os','ky'],'tw':['tw'],'ka':['ty']}
 for s,cs in sources.items():
  if len(sys.argv)==1 or s in sys.argv or any(c in sys.argv for c in cs):audit(s,cs)
