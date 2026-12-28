"""Export schematic vector layers from dated OSM extracts. All coordinates WGS84.
Place records and ratings are held separately. Base map layers ODbL 1.0.
"""
from measuregeo import *
from rank import *
import gzip,struct,base64
from shapely import box
from shapely.ops import orient
from shapely.geometry.polygon import orient
LAY=['land','park','water','river','rail','major','main','mid','small','district','street']
def land_park(polygons,land):
 if land is None:
  yield from polygons
  return
 shapely.prepare(land)
 for p in polygons:
  if land.contains(p):yield p;continue
  if not land.intersects(p):continue
  if not p.is_valid:p=p.buffer(0)
  if p.is_empty:continue
  x,y,u,v=p.bounds
  onshore=shapely.clip_by_rect(land,x-.0002,y-.0002,u+.0002,v+.0002)
  if not onshore.is_valid:onshore=onshore.buffer(0)
  cut=shapely.get_parts(p.intersection(onshore))
  for z in cut:
   if z.geom_type=='Polygon':yield z
def lmask(c,raw):
 if c in ('bj','ky'):return []
 if c in ('hk','sz'):
  other='hk' if c=='sz' else 'sz'
  source={str(x):x for x in raw}
  for s in open(f'geo/{other}-map.txt'):
   if s.startswith('["coast",'):
    layer,o=json.loads(s);source[str(o)]=o
  raw=list(source.values())
 coast=linemerge(raw,directed=True)
 out=[]
 for a in sorted(shapely.get_parts(coast),key=lambda o:-o.length):
  pts=list(a.coords)
  if not a.is_closed:
   if c=='sh':
    if a.length>3:
     pts.extend([(120.57,31.86),(120.0,32.15),(120.,30.1),(121.08,30.42)])
    elif a.length>1.7: # Chongming
     pts.extend([(121.52,31.76),(121.455,31.799)])
    elif a.length>0.3:
     pts.extend([(121.62,32.3),(120.9,32.3),(120.5,32.16),(120.99,31.75)])
    else:continue
   elif c in ('hk','sz'):
    if a.length>4:pts.extend([(115.1,22.94),(115.2,23.25),(113.38,23.25),(113.44,22.9)])
    elif a.length>.45: print('coast extra',c,a.length,a.bounds,flush=True);continue
    else:continue
   elif c=='os':
    if a.length>.5:pts.extend([(135.4,34.035),(136.1,34.0),(136.1,35.1),(134.9,35.1),(134.9,34.72)])
    else:continue
   elif c=='ty':
    if a.length>1:pts.extend([(140.2,35.66),(140.3,36.33),(138.1,36.34),(138.1,35.02),(139.6,35.0)])
    elif a.length>.2:pts.extend([(139.87,35.1),(140.39,35.1),(140.44,35.55)])
    else:continue
   elif c=='sg':
    if a.length>.4:pts.extend([(104.31,1.86),(103.14,1.86),(103.14,1.38)])
    elif a.length>.1:pts.extend([(104.23,1.37),(104.29,1.71),(104.1,1.74)])
    else:continue
   elif c=='tw' and a.length>.1:pass
   else:continue
  if len(pts)<3:continue
  p=Polygon(pts)
  if p.area>0.0000009:out.append(p)
 return out
def encint(b,n):
 while n>=128:
  b.append((n|128)&255)
  n=n>>7
 b.append(n)
def encsigned(b,n):encint(b,(n<<1) if n>=0 else ((-n<<1)-1))
def encode(shapes):
 b=bytearray()
 for k in LAY:
  ls=shapes[k]
  encint(b,len(ls))
  for paths in ls:
   encint(b,len(paths))
   for coords in paths:
    encint(b,len(coords))
    lastx=lasty=0
    for x,y in coords:
     a=round(x*50000);z=round(y*50000)
     encsigned(b,a-lastx);encsigned(b,z-lasty);lastx=a;lasty=z
 return b
def points(geom,tol):
 h=geom.simplify(tol,preserve_topology=False)
 return list(h.coords)
def polyproc(data,near,c,k):
 ls=[]
 for p in data:
  if not p.area>0:continue
  area=p.area*10000000000
  if area<950 and k!='land':continue
  close=bool(shapely.intersects(near,p))
  if k=='land':near_tol=0.000063;far_tol=0.00029 if c!='tw' else .0007
  else:
   near_tol=0.000091
   far_tol=.00032 if c not in ['bj'] else .00064
   cut=50000 if k=='water' else 78000
   if not close and area<cut:continue
  tol=near_tol if close else far_tol
  if k!='land' and area>32000000:tol=max(tol,.00016 if close else far_tol*1.45)
  h=p.simplify(tol,preserve_topology=False)
  for piece in shapely.get_parts(h):
   if piece.is_empty or piece.geom_type!='Polygon':continue
   ls.append([list(piece.exterior.coords)[:-1]]+[list(o.coords)[:-1] for o in piece.interiors if Polygon(o).area>tol*tol*5])
 return ls
def roadproc(data,near,c,k):
 obj=linemerge(data)
 ls=[]
 for g in shapely.get_parts(obj):
  if g.length<0.00037:continue
  close=bool(shapely.intersects(near,g))
  if not close:
   if k in ['small','mid'] and c not in ['os','ky']:continue
   if k=='small' or k=='river' and g.length<.043:continue
   if g.length<.0017:continue
  if close:tol=.000078 if k not in ['small','river'] else .000108
  else:tol=.00034 if c not in ['bj','ty'] else .00059
  if k=='small' and g.length<.00061:continue
  line=points(g,tol)
  if len(line)>1:ls.append([line])
 return ls
def prepare(c):
 print('start',c,utc(),flush=True)
 d=mapread(c)
 land=lmask(c,d.get('coast'))
 if c=='tw':
  view=box(120.8,24.46,122.2,25.5)
  land=[p for item in land if item.intersects(view)for p in shapely.get_parts((item if item.is_valid else item.buffer(0)).intersection(view)) if p.geom_type=='Polygon']
 if land:
  b=[p if p.is_valid else p.buffer(0) for p in land]
  geom=unary_union(b);print(c,'area',round(geom.area*11000),geom.bounds)
 else:geom=None
 if Path(f'release/{c}_final.json').exists():
  pts=load('release/'+c+'_final.json')
 else:
  raise RuntimeError('Build the selected places first')
 xy=[(a['lon'],a['lat']) for a in pts]
 areas=[Point(x,y).buffer(0.023,resolution=5) for x,y in xy]
 for lat,lon in [MAJOR[c]]:areas.append(Point(lon,lat).buffer(.064,resolution=9))
 near=unary_union(areas)
 shapely.prepare(near)
 if geom:print(c,'outside land',[(a.get('key'),str(a.get('name'))[:12]) for a in pts if not geom.buffer(0).contains(Point(a['lon'],a['lat']))][:9] if False else sum(1 for x,y in xy if not geom.intersects(Point(x,y))),len(pts))
 shapes={}
 shapes['land']=polyproc(land,near,c,'land')
 mul=load('geo/'+c+'-mul.json')
 for k in ['water','park']:
  extra=[Polygon(v,hs) for layer,v,hs,n,nn,_ in mul if layer==k and not (c=='sh' and '中华鲟' in n) and (c!='tw' or any(121.30<=x<=121.80 and 24.84<=y<=25.31 for x,y in v))]
  pieces=[Polygon(p) for p in d[k] if len(p)>3]+extra
  shapes[k]=polyproc(land_park(pieces,geom) if k=='park' else pieces,near,c,k)
 for k in ['river','rail','major','main','mid','small']:
  shapes[k]=roadproc(d[k],near,c,k)
 from localprep import prep
 shapes['street'],street_labels=prep(c)
 # District boundaries and labels are supplied separately from OpenStreetMap.
 shapes['district']=[]
 labels=[]
 for name,o in bounds(c).items():
  if not o.intersects(box(*BBOX[c])):continue
  q=max((z for z in shapely.get_parts(o) if z.geom_type=='Polygon'),key=lambda a:a.area)
  rep=q.centroid
  if not q.contains(rep):rep=q.representative_point()
  labels.append([name,round(rep.y,5),round(rep.x,5),round(q.area*11000,1)])
  for z in shapely.get_parts(o):
   if z.geom_type=='Polygon' and z.area>.0001:
    line=points(z.exterior,.00019)
    if len(line)>2:shapes['district'].append([line])
 shape_counts=[(k,len(shapes[k]),sum(len(p) for v in shapes[k] for p in v)) for k in LAY]
 data=encode(shapes)
 gz=gzip.compress(data,compresslevel=9,mtime=0)
 print(utc(),c,len(data),len(gz),sum(x[-1] for x in shape_counts),shape_counts,flush=True)
 Path('tiles').mkdir(exist_ok=True)
 Path('tiles/'+c+'.bin').write_bytes(data)
 dump('tiles/'+c+'.labels',labels)
 dump('tiles/'+c+'.roads',street_labels)
 dump('tiles/'+c+'.stats',shape_counts)
if __name__=='__main__':
 for c in sys.argv[1:]:
  try:prepare(c)
  except Exception as e:
   raise
