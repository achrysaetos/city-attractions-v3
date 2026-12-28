"""Select the local street grid around stops and produce sparse, angled labels."""
import sys
sys.path.insert(0,'packages')
from math import cos,radians,ceil,atan2,degrees,hypot
from collections import defaultdict
import shapely, json, gzip, re, time
from pathlib import Path
from shapely.ops import linemerge
def reduce_name(label):
 label=' '.join(label.strip().split()).replace('臺灣大道','台灣大道')
 for k,v in [('Street','St'),('Road','Rd'),('Avenue','Ave'),('Section','Sec'),('Junction','Jct'),('Gardens','Gdns'),('Square','Sq'),('Boulevard','Blvd'),('Drive','Dr'),('Lane','Ln'),('Highway','Hwy'),('Center','Ctr'),('Expressway','Expy')]:
  label=re.sub(r'\b'+k+r'\b\.?',v,label)
 return label
def prep(c):
 from common.rule import root
 pack=json.load(open(root/f'final/{c}.json')); rows=pack['rows'];meta=pack['meta']
 byid={a['key']:a for a in rows}
 # Short corridors on either side of each outing, plus close-up views of the other pins.
 cells=set();frac=220
 def neighborhood(lon,lat,b):
  x=round(lon*frac); y=round(lat*frac)
  for i in range(-b,b+1):
   for j in range(-b,b+1):cells.add((x+i,y+j))
 for p in rows:neighborhood(p['lon'],p['lat'],1)
 for r in meta['routes']:
  stops=[byid[k] for k in r['ids']]
  for a,b in zip(stops,stops[1:]):
   n=min(25,int(ceil(hypot(b['lat']-a['lat'],b['lon']-a['lon'])*220)))
   for j in range(n+1):
    t=j/max(n,1)
    neighborhood(a['lon']*(1-t)+b['lon']*t,a['lat']*(1-t)+b['lat']*t,3)
 lines=[];named=defaultdict(list)
 def local():
  with gzip.open(f'geo/{c}-local.gz','rt')as fp:
   for s in fp:yield json.loads(s)
  if c=='ty'and (root/'raw/offshore/roads.json').exists():yield from json.load(open(root/'raw/offshore/roads.json'))
 for h,name,pts in local():
  if not any((round(x*frac),round(y*frac)) in cells for x,y in (pts[0],pts[-1],pts[len(pts)//2])):continue
  if h>3:lines.append(pts)
  if name and h<6:named[(min(h,4),name)].append(pts)
 curves=linemerge(lines)
 parts=shapely.get_parts(curves)
 parts=shapely.simplify(parts[shapely.length(parts)>.00014],.000055,preserve_topology=False)
 roads=[[list(p.coords)] for p in parts if len(p.coords)>1 and p.length>.00014]
 # Choose a straight stroke long enough for the label, even in a curved neighbourhood.
 labels=[];factor=111195*cos(radians(meta['center'][0]));named_count=len(named)
 for (h,full),opts in named.items():
  merged=linemerge(opts)
  if merged.length<(.0016 if h<4 else .00265):continue
  name=reduce_name(full)
  if len(name)>28:continue
  pieces=shapely.get_parts(merged)
  allstrokes=[]
  for a in shapely.simplify(pieces[shapely.length(pieces)>.001],.000135,preserve_topology=False):
   pts=a.coords
   for (u,v),(x,y) in zip(pts,pts[1:]):
    dx=(x-u)*factor;dy=(y-v)*111195
    size=hypot(dx,dy)
    if size< (95 if h<4 else 142):continue
    degreesAngle=round((degrees(atan2(-dy,dx))+90)%180-90)
    n=max(1,round(size/650))
    for i in range(n):
     p=(i+.5)/n;allstrokes.append((size,u*(1-p)+x*p,v*(1-p)+y*p,degreesAngle))
  seen=[]
  for size,x,y,angle in sorted(allstrokes,reverse=True):
   if any(hypot((x-i)*factor,(y-j)*111195)<474 for i,j in seen):continue
   seen.append((x,y))
   labels.append([round(y,5),round(x,5),angle,round(size),h,name])
 labels.sort(key=lambda o:(o[4],-o[3],o[5],o[0]))
 print(c,'local',len(lines),len(roads),'labels',len(labels),'names',named_count,flush=True)
 return roads,labels
if __name__=='__main__':
 for c in sys.argv[1:]:
  roads,labels=prep(c)
  print(labels[:4],flush=True)


