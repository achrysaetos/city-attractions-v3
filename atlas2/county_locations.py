from county import *
def detail(t):
 d=wander(t)['placePage']['data']
 a=d['placeMetadata']
 urls=t.xpath('//link[@rel="canonical"]/@href')
 r=select(a,'id name placeId categories address rating numRatings tripadvisorLocationId website permanentlyClosed businessStatus')
 r.update(select(d,'latitude longitude'))
 if not r.get('latitude') and type(d.get('mapsPlace'))==dict:r.update(select(d['mapsPlace'],'latitude longitude'))
 return dict(row=r,canonical=urls[0] if urls else '',shape=list(d.keys()))
def collect():
 f=Fetch(3.3)
 for k,(url,a) in fresh().items():
  if not ('Taiwan' in (a.get('address') or '') or '台灣' in (a.get('address') or '') or '臺灣' in (a.get('address') or '')) or a['numRatings']<1050 or k in ('w260690','w451497','w898556'):continue
  slug=re.sub('-+','-',re.sub(r'[^\w]|_','-',a['name'].lower())).strip('-')
  slug=urllib.parse.quote(slug)
  page=WBASE+'/place/details/'+k[1:]+'/'+slug
  o=f.page('raw/planplace/'+k+'.json',page,detail)
  if not o:continue
  s=o['row'];match=s['id']==a['id']
  print(k,match,s['name'][:38],s.get('rating'),s.get('numRatings'),s.get('latitude'),o['canonical'][-47:],flush=True)
def twextra():
 # Take Google facts only when the dedicated listing confirms its own ID.
 pages=[load(x)for x in Path('raw/planex').glob('*.json')]
 for p in sorted(Path('raw/planplace').glob('*.json')):
  obj=load(p);a=obj['row']
  if a.get('id')!=int(p.stem[1:]) or not a.get('rating') or not a.get('numRatings'):continue
  if not 'Taiwan' in (a.get('address') or ''):continue
  source=obj['canonical'] or obj['source']
  if not source.startswith(WBASE+'/place/details/'+p.stem[1:]+'/'):source=obj['source']
  source=urllib.parse.quote(urllib.parse.unquote(source),safe=':/-_.~')
  match=[y['source']for y in pages if any(b['id']==a['id'] for b in y['rows'])]
  if not match:continue
  yield make('tw',p.stem,a['name'],a['rating'],a['numRatings'],(a.get('latitude'),a.get('longitude')),'Google · Wanderlog',source,match[0],obj['accessed'][:10],a.get('categories') or [],'w',addr=clean(a.get('address')),status=a.get('businessStatus'),closed=a.get('permanentlyClosed') or 'CLOSED' in (a.get('businessStatus') or ''),placeid=a.get('placeId'),ta=a.get('tripadvisorLocationId'),website=a.get('website'))
if __name__=='__main__':collect()
