"""Extract local roads solely for cartography, with short public labels."""
from osmdata import *
import gzip,math
HCLASS={'primary':1,'secondary':2,'tertiary':3,'pedestrian':4,'residential':5,'unclassified':5,'living_street':5,'secondary_link':6,'primary_link':6,'tertiary_link':6,'footway':7}
def extract(arg):
 cities=PAR[arg].split();fn=Path(f'geo/{arg}.osm.pbf')
 print(utc(),arg,cities,flush=True)
 filt=o.filter.TagFilter(*[('highway',h)for h in HCLASS])
 target=o.FileProcessor(str(fn),o.osm.NODE|o.osm.WAY).with_locations('sparse_mem_array').with_filter(o.filter.EntityFilter(o.osm.WAY)).with_filter(filt)
 dest={ci:gzip.open(f'geo/{ci}-local.part','wt',compresslevel=3)for ci in cities};count=Counter()
 for q in target:
  if len(q.nodes)<2 or not q.nodes[0].location.valid():continue
  n=q.nodes[0];x,y=n.lon,n.lat
  where=[c for c in cities if BBOX[c][0]<=x<=BBOX[c][2]and BBOX[c][1]<=y<=BBOX[c][3]]
  if not where:continue
  if q.tags.get('area')=='yes' or q.tags.get('access') in ('no','private') or q.tags.get('indoor') in ('yes','corridor'):continue
  h=HCLASS[q.tags['highway']]
  label=q.tags.get('name:en') or q.tags.get('name') or ''
  if len(label)>42 or ';' in label or len(label)<2:label=''
  if (h<4 or h==7)and not label:continue
  pts=list(lines(q.nodes))
  if len(pts)<2:continue
  r=json.dumps([h,label,pts],separators=(',',':'),ensure_ascii=False)+'\n'
  for c in where:
   dest[c].write(r);count[c]+=1
 for c,f in dest.items():
  f.close();Path(f'geo/{c}-local.part').replace(f'geo/{c}-local.gz')
 print(utc(),arg,count,flush=True)
if __name__=='__main__':
 for arg in sys.argv[1:]:extract(arg)

