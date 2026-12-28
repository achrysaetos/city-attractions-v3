from library import *
sys.path.insert(0,'/workspace/atlas2/packages')
import osmium
def kept(tags):
 return any(t in str(tags) for t in ['左轉有書','慕哲','豆花森','聖比德','林茂森','阜杭','京盛宇','GOTTO','雞家莊','新東陽','台北魚市','臺北魚市','台北漁市','林華泰','王德傳','合記書局','唐山書店','林合發','陳記腸蚵','萬華旗艦店','青鳥書店','胡椒餅','明月堂','堂本麵包','黑橋牌','陳三鼎','四四南村','台北大稻埕','豐味果品','明山茶','南街得意','小日子商号','小日子商號','萬華林建發','天仁茗茶','北投市場','永康牛肉麵','雙城街夜市','青草巷','青草街','牯嶺街','溫羅汀'])
fc=osmium.FileProcessor('/workspace/atlas2/geo/tw.osm.pbf',osmium.osm.NODE|osmium.osm.WAY).with_filter(osmium.filter.KeyFilter('shop','tourism','amenity','street_market','marketplace'))
for p in fc:
 if p.is_node() and not (24.954<p.lat<25.21 and 121.44<p.lon<121.67):continue
 name=p.tags.get('name','')
 if not name or not kept(name):continue
 tags={k:v for k,v in p.tags if k in ['name','website','contact:website','shop','phone','contact:phone','opening_hours','check_date','survey:date','source:date','addr:housenumber','addr:street','addr:floor']}
 print(('n' if p.is_node()else 'w')+str(p.id),tags,sep='\t')
