import sys
sys.dont_write_bytecode=True
from read import *
sys.path.insert(0,str(root.parent/'atlas2'/'packages'))
import osmium as o
for f,cs in {'sh':['sh'],'bj':['bj'],'sg':['sg'],'sz':['sz','hk'],'ty':['ty'],'kn':['os'],'tw':['tw']}.items():
 if len(sys.argv)>1 and not set(sys.argv[1:])&set(cs):continue
 ns=[]
 for x in o.FileProcessor(str(root.parent/f'atlas2/geo/{f}.osm.pbf'),o.osm.NODE).with_filter(o.filter.TagFilter(('railway','subway_entrance'),('public_transport','entrance'))):
  if x.location.valid():ns.append(dict(lat=x.lat,lon=x.lon,ref=x.tags.get('ref','')or x.tags.get('name','-'),id=x.id))
 for c in cs:
  rows,r=loads(c)
  for k,a in rows.items():
   m=re.search(r'(?i)\bexits? ([A-Z0-9]\d?\w?)\b',a['note'])
   if not m or m[1].islower():continue
   opts=sorted((dist(a,x),x['ref'],x['id'])for x in ns if abs(x['lat']-a['lat'])<.012 and abs(x['lon']-a['lon'])<.014)
   taken=[(d[0],d[1],r,id)for d,r,id in opts if r==m[1]][:1]
   print(c,k,a['name'],m[0],taken,'nearest',','.join(r+' '+str(d[0])+d[1] for d,r,id in opts[:6]),flush=True)
