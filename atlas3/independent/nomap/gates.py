from pathlib import Path
import sys,re,unicodedata
sys.path.insert(0,'/workspace/atlas2/packages')
import osmium
def within(y,x):
 if 35.70482<y<35.7057 and 139.6484<x<139.6512:return 'koenji'
 if 35.6691<y<35.6715 and 139.702<x<139.7053:return 'harajuku'
 if 35.7107<y<35.7133 and 139.795<x<139.8:return 'asakusa'
 if 35.6255<y<35.6389 and 139.692<x<139.716:return 'meguro'
 return ''
def keep(name,tags):
 if name=='koenji':
  return any(k in tags for k in ['barrier','entrance','level','railway','station','conveying','ticket_validator','access','indoor']) or bool(re.search('改札|出口|ticket|platform|gate',str(tags),re.I))
 s=unicodedata.normalize('NFKC',str(tags));return re.search(r'TW[ビb]|原宿TW|Harajuku TW|1[- ]32[- ]11|浅草1丁目32|神宮前1丁目14|和紙|わたしの|フィルパーク|Phil Park|4[- ]10[- ]3|Watashino|DARUMA JEANS|14[- ]\d+|1-14-\d+',s,re.I)
fc=osmium.FileProcessor('/workspace/atlas2/geo/ty.osm.pbf',osmium.osm.NODE | osmium.osm.WAY).with_locations('sparse_mem_array')
for p in fc:
 if not p.tags:continue
 if p.is_node():
  if not p.location.valid():continue
  y,x=p.lat,p.lon;code='n'
 elif p.is_way():
  if not len(p.nodes) or not p.nodes[0].location.valid():continue
  y,x=p.nodes[0].lat,p.nodes[0].lon;code='w'
 else:continue
 k=within(y,x)
 if not k:continue
 tags=dict(p.tags)
 if keep(k,tags):print(k,code+str(p.id),y,x,tags,sep='\t')
