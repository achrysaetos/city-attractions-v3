from osmdata import *
c='sz'
for q in o.FileProcessor('geo/sz.osm.pbf',o.osm.NODE|o.osm.WAY).with_locations('sparse_mem_array').with_filter(o.filter.KeyFilter('place','leisure','area','landuse','highway')):
 if q.is_node() or not len(q.nodes):continue
 n=q.nodes[0]
 if not n.location.valid() or not(abs(n.location.lat-22.721)<.003 and abs(n.location.lon-114.244)<.003): continue
 xy=list(lines(q.nodes))
 if 'name' in q.tags or q.tags.get('place') or q.tags.get('area')=='yes' or q.tags.get('leisure'):
  print(q.id,round(sum(x[1] for x in xy)/len(xy),5),round(sum(x[0] for x in xy)/len(xy),5),str(q.tags)[:87])
