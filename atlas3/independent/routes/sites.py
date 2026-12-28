"""Filter OSM landmarks and access roads from preserved local extracts."""
import sys
sys.dont_write_bytecode=True
from read import *
sys.path.insert(0,str(root.parent/'atlas2'/'packages'))
import osmium as o
def run(src,qs,keys):
 spots=[]
 for q in qs:
  c,k,rad,rx=q.split(':',3);a=loads(c)[0][k]
  spots.append((k,a,float(rad),re.compile(rx,re.I)))
 for z in o.FileProcessor(str(root.parent/f'atlas2/geo/{src}.osm.pbf'),o.osm.NODE|o.osm.WAY).with_locations('sparse_mem_array').with_filter(o.filter.KeyFilter(*keys)):
  if z.is_node():a=z
  elif len(z.nodes):a=z.nodes[0]
  else:continue
  if not a.location.valid():continue
  for k,orig,r,pattern in spots:
   if abs(a.lat-orig['lat'])>r/111180 or abs(a.lon-orig['lon'])>r/87500:continue
   d=dist(orig,dict(lat=a.lat,lon=a.lon))
   if d[0]>r:continue
   tags={k:v for k,v in z.tags if k in {'name','name:en','name:zh','entrance','ref','tourism','access','bridge','highway','railway','barrier','tunnel','natural','foot','opening_hours','leisure','direction','oneway','oneway:foot','aerialway'}}
   if not pattern.search(str(tags)):continue
   print(k,('n' if z.is_node()else 'w')+str(z.id),round(a.lat,6),round(a.lon,6),d,repr(tags),flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[3:],sys.argv[2].split(','))
