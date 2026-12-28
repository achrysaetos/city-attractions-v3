"""Prepare the destination map from current visits and public OpenStreetMap geometry.
Reads raw vector layers in atlas2/geo without changing them. Same ODbL attribution as the source data.
"""
from model import root,read,write
from mapper import *
def prepare(c):
 print('start',c,utc(),flush=True)
 d=mapread(c)
 if c=='ty' and (root/'raw/offshore/shapes.json').exists():
  for k,lines in read(root/'raw/offshore/shapes.json').items():d[k].extend(lines)
 land=lmask(c,d.get('coast'))
 if c=='tw':
  view=box(120.8,24.46,122.2,25.5)
  land=[p for item in land if item.intersects(view)for p in shapely.get_parts((item if item.is_valid else item.buffer(0)).intersection(view)) if p.geom_type=='Polygon']
 if land:
  b=[p if p.is_valid else p.buffer(0) for p in land]
  geom=unary_union(b);print(c,'area',round(geom.area*11000),geom.bounds)
 else:geom=None
 doc=read(root/f'final/{c}.json')
 pts=doc['rows']
 xy=[(a['lon'],a['lat']) for a in pts]
 areas=[Point(x,y).buffer(0.023,resolution=5) for x,y in xy]
 for lat,lon in [MAJOR[c]]:areas.append(Point(lon,lat).buffer(.064,resolution=9))
 near=unary_union(areas)
 shapely.prepare(near)
 if geom:
  missed=[(p['key'],p['name']) for p in pts if not geom.intersects(Point(p['lon'],p['lat']))]
  print(c,'outside land',len(missed),len(pts),missed[:10],flush=True)
  write(root/f'qa/{c}.offland.json',missed)
 shapes={}
 shapes['land']=polyproc(land,near,c,'land')
 mul=load('geo/'+c+'-mul.json')
 for k in ['water','park']:
  extra=[Polygon(v,hs) for layer,v,hs,n,nn,_ in mul if layer==k and not (c=='sh' and '中华鲟' in n) and (c!='tw' or any(121.30<=x<=121.80 and 24.84<=y<=25.31 for x,y in v))]
  pieces=[Polygon(p) for p in d[k] if len(p)>3]+extra
  shapes[k]=polyproc(land_park(pieces,geom) if k=='park' else pieces,near,c,k)
 for k in ['river','rail','major','main','mid','small']:
  shapes[k]=roadproc(d[k],near,c,k)
 from closeby import prep
 shapes['street'],street_labels=prep(c)
 # District boundaries and labels are supplied separately from OpenStreetMap.
 shapes['district']=[]
 labels=[]
 for name,o in bounds(c).items():
  if c!='ty'and not o.intersects(box(*BBOX[c])):continue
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
 (root/'tiles').mkdir(exist_ok=True)
 (root/f'tiles/{c}.bin').write_bytes(data)
 write(root/f'tiles/{c}.labels',labels)
 write(root/f'tiles/{c}.roads',street_labels)
 write(root/f'tiles/{c}.stats',shape_counts)
if __name__=='__main__':
 for c in sys.argv[1:]:
  try:prepare(c)
  except Exception as e:
   raise

