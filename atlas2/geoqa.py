from mapper import *
def land_check(c,pts):
 if c in ('ky','bj'):return
 raw=[json.loads(s)[1] for s in open(f'geo/{c}-map.txt') if s.startswith('["coast",')]
 b=lmask(c,raw);geom=unary_union([p if p.is_valid else p.buffer(0) for p in b]);shapely.prepare(geom)
 for a in pts:
  p=Point(a['lon'],a['lat'])
  if not geom.intersects(p):
   print(c,brief(a)[:90],round(geom.distance(p)*111195),a['off'])
def edge(c,pts):
 for a in pts:
  if a.get('off'):print(c,brief(a)[:86],a['off'],'area off',a['addr'][:44])
if __name__=='__main__':
 for c in sys.argv[1:]:
  pts=candidates(c,all_rows(c))[:330]
  land_check(c,pts);edge(c,pts)
