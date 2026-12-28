from coordinates import *
import json,re,sys
ctr=tuple(map(float,sys.argv[1:3]))
osm=json.load(open('../common/geo/sz-poi.json'))+json.load(open('../checks/sz.entry.json'))
for policy,pt in [('raw',ctr),('gcj2wgs',gcjwgs(*ctr)),('bd2wgs',gcjwgs(*bdgcj(*ctr)))]:
 print(policy,pt)
 entries=sorted([(distance(pt,o[1:3]),o) for o in osm])
 for r,o in [x for x in entries if x[0]<215 and (x[1][5] in ['shop','building','tourism','leisure','station','Rail'] or re.search('大厦|广场|商业|中心|酒店|花园|水疗|水會|桑拿',x[1][3]))][:9]:
  print(round(r),o)
