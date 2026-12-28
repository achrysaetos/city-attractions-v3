from geography import *
from acquire import dump,utc
import osmium as o
import json
from collections import Counter
import time
from shapely import Point,Polygon,LineString
BBOX={'ty':(138.87,35.42,140.00,35.93),'ky':(135.54,34.86,135.90,35.33),'os':(135.32,34.56,135.62,34.80),'sh':(120.83,30.62,122.25,31.91),'bj':(115.38,39.41,117.55,41.09),'tw':(121.30,24.84,121.8,25.31),'sg':(103.56,1.14,104.10,1.51),'sz':(113.71,22.38,114.65,22.88),'hk':(113.80,22.12,114.48,22.57)}
PAR={'sh':'sh','bj':'bj','sz':'sz hk','kn':'os ky','ty':'ty','sg':'sg','tw':'tw','ka':'ty','ms':'sg','hk':'hk'}
def lines(paths):
 for a in paths:
  if a.location.valid():yield (round(a.lon,6),round(a.lat,6))
def run(c,only=None):
 fn=Path(f'geo/{c}.osm.pbf')
 cities=only or PAR[c].split()
 print(utc(),fn,cities,flush=True)
 # Store consistent point facts, rail, major roads, water and parks. Simplification follows separately.
 poi={ci:[] for ci in cities};maps={ci:open(f'geo/{ci}-map.part','w') for ci in cities};count={ci:Counter() for ci in cities}
 tagkeys=['natural','waterway','leisure','amenity','tourism','historic','railway','shop','public_transport','place','landuse','attraction','building','office']
 mapkeys=['natural','waterway','leisure','landuse','railway','highway']
 target=o.FileProcessor(str(fn),o.osm.NODE|o.osm.WAY).with_locations('sparse_mem_array').with_filter(o.filter.KeyFilter(*set(tagkeys+mapkeys)))
 for q in target:
  node=q.is_node()
  if node:
   if not q.location.valid() or not q.tags.get('name'):continue
   x,y=q.location.lon,q.location.lat
  else:
   if not len(q.nodes):continue
   n=q.nodes[0]
   if not n.location.valid():continue
   x,y=n.lon,n.lat
  targets=[ci for ci in cities if BBOX[ci][0]<=x<=BBOX[ci][2] and BBOX[ci][1]<=y<=BBOX[ci][3]]
  if not targets:continue
  t=q.tags
  h=t.get('highway');rail=t.get('railway');nat=t.get('natural')
  name=t.get('name');leisure=t.get('leisure');land=t.get('landuse');wat=t.get('waterway')
  layer=None
  if not node:
   if h in ('motorway','trunk','primary','secondary','tertiary'): layer={'trunk':'major','motorway':'major','primary':'main','secondary':'mid','tertiary':'small'}[h]
   elif rail in ('rail','subway','light_rail','monorail','tram') and not t.get('service'):layer='rail'
   elif nat=='coastline':layer='coast'
   elif nat=='water' or wat=='riverbank' or land in ('reservoir','basin'):layer='water'
   elif wat in ['river','canal']:layer='river'
   elif leisure in ['park','garden','golf_course','nature_reserve','recreation_ground'] or land in ('forest','grass','recreation_ground','meadow') or nat in ('wood','grassland'):layer='park'
  feat=None
  if name:
   if rail in ('station','halt') or t.get('public_transport')=='station' and rail:feat=('station',rail)
   elif t.get('place') in ('suburb','neighbourhood','quarter','town','city','village','island','city_block','locality','islet','hamlet','borough'):feat=('place',t.get('place'))
   elif not h and not rail and t.get('amenity') not in ('parking','toilets','atm','bank','vending_machine','fuel','taxi','bicycle_parking','recycling','bicycle_rental','parking_space','post_box','post_office','clinic','hospital','charging_station','telephone','kindergarten','doctors','bus_station','car_rental','dentist','police','pharmacy','school','fire_station'):
    for k in ['tourism','historic','attraction','leisure','amenity','shop','natural','landuse','building','office']:
     if t.get(k):feat=(k,t.get(k));break
  if not feat and not layer:continue
  if not node:
   ll=list(lines(q.nodes))
   if len(ll)<2:continue
   if layer:
    if layer in ('water','park') and ll[0]!=ll[-1]:layer=None
    if layer:
     dat=json.dumps([layer,ll],separators=(',',':'))+'\n'
     for ci in targets:maps[ci].write(dat);count[ci][layer]+=1
  if feat:
   if not node:
    xy=ll[:-1] if ll[0]==ll[-1] else ll
    x=sum(v[0] for v in xy)/len(xy);y=sum(v[1] for v in xy)/len(xy)
   item=[('n' if node else 'w')+str(q.id),round(y,6),round(x,6),name,t.get('name:en') or t.get('name:ja-Latn') or '',feat[0],feat[1]]
   if feat[0]=='station':item+= [t.get('station') or t.get('train') or '',t.get('operator:en') or t.get('network:en') or t.get('network') or '',t.get('ref') or '']
   for ci in targets:poi[ci].append(item)
 for ci in cities:
  maps[ci].close()
  dump(f'geo/{ci}-poi.json',poi[ci])
  Path(f'geo/{ci}-map.part').replace(f'geo/{ci}-map.txt')
  print(utc(),ci,len(poi[ci]),count[ci],flush=True)
if __name__=='__main__':
 for code in sys.argv[1:]:
  try:run(code)
  except Exception as e:
   import traceback;traceback.print_exc()
