"""Real intersections of named roads as camera targets for city walks. No street routing claims."""
from entrances import src,BBOX,o,root,write,sys
def build(path):
 cities=src[path].split();g={c:{} for c in cities}
 f=o.FileProcessor(str(root.parent/f'atlas2/geo/{path}.osm.pbf'),o.osm.NODE|o.osm.WAY).with_locations('sparse_mem_array').with_filter(o.filter.KeyFilter('highway')).with_filter(o.filter.KeyFilter('name'))
 for obj in f:
  if not obj.is_way() or not len(obj.nodes):continue
  a=obj.tags
  if a.get('access')in('no','private')or a.get('highway')in('motorway','motorway_link','trunk_link','trunk','raceway','proposed','construction'):continue
  start=obj.nodes[0]
  if not start.location.valid():continue
  x,y=start.lon,start.lat
  incl=[c for c in cities if BBOX[c][0]<=x<=BBOX[c][2]and BBOX[c][1]<=y<=BBOX[c][3]]
  if not incl:continue
  name=a.get('name')or''
  en=a.get('name:en','')or a.get('name:zh-Latn','')
  if not name:continue
  for c in incl:
   cache=g[c]
   for n in obj.nodes:
    if not n.location.valid():continue
    if n.ref not in cache:cache[n.ref]=[round(n.lat,7),round(n.lon,7),{name:en}]
    else:cache[n.ref][2].setdefault(name,en)
 for c,cache in g.items():
  val=[['n'+str(k),y,x,' / '.join(t),' / '.join(v for u,v in t.items() if v!=u and v),'Junction','']for k,(y,x,t)in cache.items()if len(t)>1]
  print(c,len(val),flush=True);write(root/f'checks/{c}.cross.json',val)
if __name__=='__main__':
 for path in (sys.argv[1:]or src):build(path)
