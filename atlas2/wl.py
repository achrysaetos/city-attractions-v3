from acquire import *
WBASE='https://wanderlog.com'
# Only directly linked public guides for each city.
def wlparse(t):
 d=wander(t)['placesListPage']['data']
 places={b['place']['placeId']:b['place'] for s in d['boardSections'] for b in s['blocks'] if b.get('place',{}).get('placeId')}
 locallinks={el.get('href').split('/')[3]:el.get('href') for el in t.xpath('//a[starts-with(@href,"/list/geoCategory/")]')}
 plinks={a.split('/')[3]:a for a in t.xpath('//a[starts-with(@href,"/place/details/")]/@href')}
 rr=[]
 for a in d['placeMetadata']:
  if not a.get('id') or not a.get('name'):continue
  r=select(a,'id name placeId categories address rating numRatings tripadvisorLocationId tripadvisorRating tripadvisorNumRatings website permanentlyClosed businessStatus')
  r.update(select(places.get(a.get('placeId'),{}),'latitude longitude'))
  r['path']=plinks.get(str(a['id']))
  rr.append(r)
 geo=d.get('geo') or {}
 related=d.get('relatedPagesData') or {}
 cats={z['name']:locallinks[str(z['id'])] for cat in ['categories','searchedCategories'] for z in (related.get(cat) or []) if str(z['id']) in locallinks}
 return dict(geo=geo.get('name'),gid=geo.get('id'),title=d.get('title'),urlmain=d['canonicalUrl'],cats=cats,rows=rr)
EXCLUDE='hotel|hostel|stay|rentals?|school|airport|car hire|deals|hostal|pet friendly accommodation|resorts|public transportation|lodging|b&b|salons|travel agency|apartments|residential|coworking|neighborhoods|suburbs|motels|accommodation|wedding|real estate|hospital|inns$|retirement|pharmacy|body shop|dentist|bed and breakfast|campgrounds|tailors|online'
FIRST='Attractions|Restaurants|Sights|Parks and gardens|Shopping|Cafes|Cheap food|Bars|Museums|Kid-friendly attractions|Popular restaurants|Markets|Malls|Historic buildings|Scenic lookouts|History museums|Art museums|Churches|Public squares|Chinese restaurants|Family restaurants|Japanese restaurants|Bakeries|Street food|Theme parks|Breakfast and brunch|Things to do|Asian food|Buildings|Night markets|Hiking trails|Buddhist temples|Ramen|Sushi|Seafood|Steak|Restaurants with a view|Temples|Beaches|Famous restaurants|Viewpoints|Shrines|Live music venues|Desserts|Places to eat|Landmarks|Botanical gardens|Science & space museums|Local food|Art galleries|Noodle shops|Nightclubs|Spas|Free attractions|Fine dining|Parks|Free museums|Outdoor activities|Bridges|Cultural attractions|Shows|Bookstores|Rooftop bars|Romantic places|Hiking|Castles|Ice cream|Breweries and beer|Places to go out|Flea markets|Sunset|Food courts|Fun restaurants|Arts and culture|Children\'s museums|Fun attractions'.split('|')
def wlkey(place):
 return place.get('placeId') or 'w'+str(place['id'])
def wl_rows(city):
 d={}
 for file in sorted(Path('raw/wl/'+city).glob('*.json')):
  obj=load(file)
  for a in obj['rows']:
   k=wlkey(a)
   r=dict(a,catpage=obj['source'],date=obj['accessed'][:10],fromgeo=obj['geo'],catname=obj.get('title'),page=file.stem)
   if k in d:
    if (d[k].get('numRatings') or 0)>=(r.get('numRatings') or 0):r=d[k]
   d[k]=r
 return list(d.values())
def wl_collect(city,home,limit,fetch,extra=''):
 def ask(path,existing=None):
  pid=re.search('/geoCategory/([0-9]+)',path)[1]
  return fetch.page('raw/wl/'+city+'/'+pid+'.json',urllib.parse.urljoin(WBASE,path),wlparse,existing)
 h=ask(home,'wandsh' if city=='sh' else None)
 if not h or not h.get('geo'):print('wrong home',city);return
 print(utc(),city,h['geo'],h['gid'],len(h['cats']),len(h['rows']),flush=True)
 names=h['cats']
 choose=sorted([(n,url) for n,url in names.items() if not re.search(EXCLUDE,n,re.I) and (extra=='' or re.search(extra,n,re.I))],key=lambda e:FIRST.index(e[0]) if e[0] in FIRST else 200)
 allids=set()
 for i,(name,u) in enumerate(choose[:limit]):
  obj=ask(u)
  if not obj:continue
  if obj['gid']!=h['gid']:print('geo mismatch',city,name,obj['geo']);continue
  a=obj['rows'];allids.update([wlkey(z) for z in a if z.get('rating') and z.get('numRatings')])
  print(utc(),city,i+1,name,len(a),len(allids),flush=True)
WL={'sh':'/list/geoCategory/104396/top-things-to-do-and-attractions-in-shanghai'}
if __name__=='__main__':
 f=Fetch(2.6)
 for job in sys.argv[1:]:
  city,number=job.split(':')
  wl_collect(city,WL[city],int(number),f)
