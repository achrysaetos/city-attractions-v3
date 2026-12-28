"""Landings and street entry points, including rail exits that lack names in local OSM extracts."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root.parent/'atlas2/packages')]
from common.rule import *
import osmium as o
BBOX={'ty':(138.87,35.42,140,35.93),'ky':(135.54,34.86,135.90,35.33),'os':(135.32,34.56,135.62,34.80),'sh':(120.83,30.62,122.25,31.91),'bj':(115.38,39.41,117.55,41.09),'tw':(121.30,24.84,121.8,25.31),'sg':(103.56,1.14,104.10,1.51),'sz':(113.71,22.38,114.65,22.88),'hk':(113.80,22.12,114.48,22.57)}
src={'sh':'sh','bj':'bj','sz':'sz hk','kn':'os ky','ty':'ty','sg':'sg','tw':'tw'}
def gather(path,cities):
 dep={c:[]for c in cities}
 origins=root.parent/'atlas2/geo'
 f=o.FileProcessor(str(origins/f'{path}.osm.pbf'),o.osm.NODE).with_filter(o.filter.KeyFilter('entrance','railway','barrier','information','public_transport','tourism','amenity','highway','historic','aeroway'))
 for q in f:
  if not q.location.valid():continue
  y,x=round(q.location.lat,7),round(q.location.lon,7)
  incl=[c for c in cities if BBOX[c][0]<=x<=BBOX[c][2] and BBOX[c][1]<=y<=BBOX[c][3]]
  if not incl:continue
  a=q.tags
  no=a.get('ref')or a.get('local_ref')or a.get('exit_to')or a.get('ref:station')or''
  name=a.get('name','')
  en=a.get('name:en','')or a.get('description:en','')
  if a.get('access')in ('no','private')or a.get('entrance')in ('service','no','emergency','home','private'):continue
  if a.get('railway')in('subway_entrance','train_station_entrance','station_entrance')or ('entrance'in a and ('station'in a or 'public_transport'in a or 'subway'in a)):kind='Rail'
  elif a.get('entrance')and (name or en or no or a['entrance']=='main'):kind='Entry'
  elif a.get('historic')in('city_gate','gate') or (a.get('barrier')in('gate','lift_gate','entrance','wicket_gate')and(name or no or en)):kind='Gate'
  elif a.get('tourism')in('information','viewpoint')and(name or en):kind='Info'
  elif a.get('amenity')in('ferry_terminal','ticket_validator','boat_rental') and (name or no or en):kind='Dock'
  elif a.get('highway')in('trailhead','bus_stop') and (name or en):kind='Bus'if a.get('highway')=='bus_stop'else'Trail'
  else:continue
  for c in incl:dep[c].append(['n'+str(q.id),y,x,name,en,kind,no])
 for c,arr in dep.items():
  print(c,Counter(v[5]for v in arr),flush=True)
  write(root/f'checks/{c}.entry.json',arr)
if __name__=='__main__':
 for path in sys.argv[1:] or src:gather(path,src[path].split())
