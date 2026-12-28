from v2 import *
import osmium as o
def study(f):
 qs={'bj':{'lot':(39.89094,116.309248,.0059)},'sz':{'sai':(22.381154,114.275833,.0027),'wetpark':(22.46997,114.0058,.00505),'yangtai':(22.6714,113.983,.0034)}}[f]
 rows=defaultdict(list)
 tags={'entrance','barrier','tourism','public_transport','man_made','highway','natural','railway','leisure','building','amenity','name'}
 target=o.FileProcessor(f'geo/{f}.osm.pbf',o.osm.NODE|o.osm.WAY).with_locations('sparse_mem_array').with_filter(o.filter.KeyFilter(*tags))
 for q in target:
  node=q.is_node()
  if node:
   if not q.location.valid():continue
   x,y=q.location.lon,q.location.lat
  else:
   if not len(q.nodes)or not q.nodes[0].location.valid():continue
   x,y=q.nodes[0].lon,q.nodes[0].lat
  for key,(lat,lon,extent)in qs.items():
   if abs(lat-y)>extent or abs(lon-x)>extent*1.3:continue
   t=dict(q.tags)
   if not any(k in tags for k in t):continue
   coords=[(round(y,7),round(x,7))]if node else[(round(u.lat,7),round(u.lon,7)) for u in q.nodes if u.location.valid()]
   rows[key].append([('n'if node else 'w')+str(q.id),coords,t])
 for k,v in rows.items():dump('checks/'+k+'.entries.json',v)
 print(f,{k:len(v)for k,v in rows.items()},flush=True)
if __name__=='__main__':
 for c in sys.argv[1:] or ['bj','sz']:study(c)
