from library import *
sys.path.insert(0,'/workspace/atlas2/packages')
import osmium
fc=osmium.FileProcessor('/workspace/atlas2/geo/sg.osm.pbf',osmium.osm.NODE | osmium.osm.WAY).with_locations('sparse_mem_array').with_filter(osmium.filter.KeyFilter('shop','tourism','amenity','name','addr:housenumber','building','addr:postcode'))
for p in fc:
 if p.is_node():
  if not p.location.valid():continue
  y,x=p.lat,p.lon;code='n'
 elif p.is_way():
  if not len(p.nodes) or not p.nodes[0].location.valid():continue
  y,x=p.nodes[0].lat,p.nodes[0].lon;code='w'
 else:continue
 kw=p.tags.get('name','')+' '+p.tags.get('name:en','')+' '+p.tags.get('addr:street','')+' '+p.tags.get('addr:postcode','')
 if not re.search(r'Brass Lion|Brasslion|Malayan Council|Dunlop Street|Emerald Hill Road|Abiraame|Malabar Gold|Alley Bar|Alleybar|119933|JUwei|聚味老南洋|Alexandra Terrace|Asylum Coffee|Ammakase|The Notes|Wang Lai Bakery|Joo Chiat Kim Choo',kw,re.I):continue
 tags={k:v for k,v in p.tags if k in ['name','name:en','website','contact:website','shop','opening_hours','check_date','survey:date','source:date','addr:housenumber','addr:street','addr:floor','addr:postcode']}
 print(code+str(p.id),y,x,tags,sep='\t')
