from osmdata import *
from shapely.geometry import mapping
from shapely.ops import unary_union
def filt():return o.filter.TagFilter(('admin_level','6'))
target=o.FileProcessor('geo/sz.osm.pbf').with_locations('sparse_mem_array').with_areas(filt()).with_filter(o.filter.EntityFilter(o.osm.AREA)).with_filter(filt())
d={}
for a in target:
 name=a.tags.get('name:en','').removesuffix(' District').replace(' and ',' & ')
 if name not in HKAREA.values():continue
 parts=[Polygon(list(lines(ring)),[list(lines(r)) for r in a.inner_rings(ring)]) for ring in a.outer_rings()]
 shape=unary_union(parts).buffer(0).simplify(.000015)
 print(a.orig_id(),name,len(parts),shape.bounds)
 d[name]=mapping(shape)
assert len(d)==18,len(d)
dump('geo/hk-areas.json',d)
