from geography import *
from ctmore import *
from ta import *
from wl import *
from unidecode import unidecode
from rapidfuzz import fuzz
import unicodedata
from collections import Counter,defaultdict
def score(r,v,k=.1,m=100,c=4):
 return (v*r+m*c)/(v+m)+k*math.log2(v)
def norm(s):
 return re.sub(r'[^a-z0-9]','',unidecode(unicodedata.normalize('NFKC',s or '').lower()))
def clean(s):return re.sub(r'\s+',' ',(s or '').strip())
def label(s):
 return re.sub(r'^(the |restaurant |shanghai |beijing |shenzhen |hong kong |tokyo |taipei |osaka |kyoto |singapore )','',clean(unidecode(s)).lower()).strip()
def make(city,key,name,stars,vol,loc,source,url,page,date,cat,domain,**params):
 if not stars or not vol or not name:return
 if not url:return
 area=None;outside=None;lat=lon=None
 if loc and loc[0] and loc[1]:
  lat,lon=map(lambda z:round(z,6),loc)
  area,outside=which_area(city,lat,lon)
 score0=score(stars,vol)
 result=dict(city=city,key=key,name=clean(name),r=float(stars),v=int(vol),lat=lat,lon=lon,source=source,url=url,listpage=page,date=date,cat=cat,kind=domain,area=area,off=outside,base=round(score0,6))
 result.update(params)
 return result
def web_records(city):
 allr=[]
 for mode in 'sr':
  cities=['tw','tpe','tch','kh','tnan','ntp'] if city=='tw' else [city]
  for x in (v for g in cities for v in ta_rows(g,mode)):
   loc=x.get('latitude'),x.get('longitude')
   if city in CN and loc[0] and loc[1]:loc=gcjwgs(*loc)
   a=make(city,'t'+str(x['id']),x['name'],x['rating'],x['numRatings'],loc,'Tripadvisor',x['url'],x['catpage'],x['date'],x.get('categories') or [],mode,addr=clean(x.get('address')))
   if a:
    file=Path(f"raw/ta/{city}/place/{a['key']}.json")
    if file.exists() and not a.get('addr'):
     a['addr']=next((z['address']['streetAddress'] for z in load(file)['places'] if z.get('address',{}).get('streetAddress') and norm(z.get('name'))==norm(a['name'])), '')
    allr.append(a)
 from enrich import code_group
 pool=[row for group in code_group(city) for row in wl_rows(group)]
 for x in pool:
  loc=x.get('latitude'),x.get('longitude')
  if city in CN and loc[0] and loc[1]:loc=gcjwgs(*loc)
  link=WBASE+x['path'] if x.get('path') else x['catpage']
  cats=x.get('categories') or []
  a=make(city,'w'+str(x['id']),x['name'],x.get('rating'),x.get('numRatings'),loc,'Google · Wanderlog',link,x['catpage'],x['date'],cats,'w',addr=clean(x.get('address')),status=x.get('businessStatus'),closed=x.get('permanentlyClosed') or 'CLOSED' in (x.get('businessStatus') or ''),placeid=x.get('placeId'),ta=x.get('tripadvisorLocationId'),website=x.get('website'),via=x.get('fromgeo'))
  if a:allr.append(a)
 return allr
def supplement2(city,k):
 if k!='s' or city=='sh':return []
 known={x['poiId'] for x in ct_rows(city,k)}
 out=[]
 for f in sorted(Path('raw/ct/'+city+'/also').glob('*.json')):
  obj=load(f);d=obj.get('record',{})
  if not d.get('poiId') or d.get('poiId') in known:continue
  out.append(dict(d,date=obj['accessed'][:10],kind='s',page=1001,detailUrl=obj['source'],catpage=obj['source']))
 return out
def ct_records(city):
 allr=[]
 from dishes import extra_dishes
 for k in ['s','r']:
  for x in ct_rows(city,k)+supplementary(city,k)+supplement2(city,k)+(extra_dishes(city) if k=='r' else []):
   if not x.get('commentCount'):continue
   if x.get('districtId') and str(x['districtId'])!=re.search('[0-9]+',CT[city])[0]:continue
   pid=x['poiId'];p=ct_dfile(city,pid)
   detail=load(p) if p.exists() else {}
   d=detail.get('record',{})
   match=d.get('poiId')==pid
   if not match:d={}
   if x.get('page')==1001:d=x;match=True;detail={'accessed':x['date']}
   local=clean(d.get('name') or d.get('poiName') or x.get('name') or x.get('poiName'))
   en=clean(d.get('ename') or d.get('poiEName') or x.get('poiEName'))
   avp=d.get('averagePrice') or x.get('averagePrice')
   pos=x.get('ggCoordinate')
   if pos:loc=gcjwgs(pos['latitude'],pos['longitude'])
   elif x.get('coordinate') and x['coordinate'].get('coordinateType')=='BD09':
    q=x['coordinate'];loc=gcjwgs(*bdgcj(q['latitude'],q['longitude']))
   elif d.get('gaodeCoord',{}).get('lat') and d.get('gaodeCoord',{}).get('lon'):
    q=d['gaodeCoord'];loc=gcjwgs(q['lat'],q['lon'])
   elif d.get('baiduCoord',{}).get('lat'):
    q=d['baiduCoord'];loc=gcjwgs(*bdgcj(q['lat'],q['lon']))
   else:loc=None
   tags=d.get('cuisines') or x.get('tagName') or x.get('tagNameList') or x.get('themeTags') or []
   use=bool(match and d.get('commentCount') and d.get('commentScore'))
   pair=d if use else x
   date=detail['accessed'][:10] if use else x['date']
   openinfo=clean(d.get('openTime') or d.get('latelyOpenTime') or x.get('openTime'))
   flag=re.search(r'已停[业止]|暂停营业|已关闭|已闭店|暂停开放|已搬迁|永久停|暂未开放|永久关闭|暂时关闭|暂停对外开放|已下架|暂不开放|暂停营运|停止营业|歇业',openinfo)
   a=make(city,'c'+str(pid),en or local,pair.get('commentScore'),pair['commentCount'],loc,'Ctrip',ct_source(city,k,x),x['catpage'],date,tags,k,addr=clean(d.get('address') or x.get('address')),native=local,price=avp,foods=(d.get('foods') or x.get('foods') or [])[:4],desc=x.get('shortFeatures') or [],status=openinfo[:110],closed=bool(flag) and d.get('openStatusType') not in [0,1],checked=use or 'ggCoordinate' in x,ctpage=x['page'])
   if a:allr.append(a)
 return allr
def all_rows(city):
 rows=(ct_records(city) if city in CN else [])+web_records(city)
 if city in CN:
  from nearby import collectshops
  rows+=collectshops(city)
  if Path("edits/"+city+".signals").exists():
   from signals import notes
   rows+=notes(city)
  if Path("raw/top/"+city+"/poi").exists():
   from enrich import dir_plus
   used={a['placeid'] for a in rows if a.get('placeid') and a.get('lat')}
   for a in dir_plus(city):
    if a.get('placeid') in used:continue
    rows.append(a)
    if a.get('placeid'):used.add(a['placeid'])
 if city not in CN:
  from enrich import dir_plus
  rows+=dir_plus(city)
  if city=='tw' and Path('edits/tw.counties').exists():
   from county_locations import twextra
   rows+=list(twextra())
  if Path('edits/'+city+'.ctactive').exists():
   from ctaway import data as foreign_sites
   rows+=foreign_sites(city)
  # A single Google Maps listing can occur in several guide pages or public directories. Retain one observation with the best precision.
  index={}
  for x in rows:
   k=x.get('placeid') or x['key']
   if k in index:
    old=index[k]
    def qual(a):return (int(a.get('closed') or False),int(bool(a.get('lat'))),int(a['key'].startswith('w')),a['date'],a['v'])
    if qual(old)>qual(x):continue
   index[k]=x
  rows=list(index.values())
 d={}
 for x in rows:
  old=d.get(x['key'])
  if old and old.get('lat') and not x.get('lat'):continue
  d[x['key']]=x
 return d
def brief(x):
 return f"{x['key']} {x['r']:.1f}/{x['v']} {x.get('native') or x['name']} {x.get('area') or ''}"
def cmp(a,b):
 dist=distance((a['lat'],a['lon']),(b['lat'],b['lon'])) if a['lat'] and b['lat'] else 100000
 if a.get('ta') and b['key']=='t'+str(a['ta']) or b.get('ta') and a['key']=='t'+str(b.get('ta')):
  return dist,102.
 if a.get('placeid') and a['placeid']==b.get('placeid'):return dist,101.
 n1=norm(a.get('name'));n2=norm(b.get('name'));m1=norm(label(a['name']));m2=norm(label(b['name']))
 sim=max(fuzz.ratio(n1,n2),fuzz.ratio(m1,m2),fuzz.token_set_ratio(label(a['name']),label(b['name']))*.92)
 return dist,sim
def eligible(x,r=4.4,v=100):
 return x['r']>=r and x['v']>=v and not x.get('closed') and (x.get('off') or 0)<700
def preview(city):
 d=all_rows(city)
 print(city,'all',len(d),Counter(a['source'] for a in d.values()))
 for k in 'ctw':
  qq=[x for x in d.values() if x['key'][0]==k and eligible(x)]
  print(k,len(qq),'no locations',len([x for x in qq if not x['lat']]),'closedflag',len([x for x in d.values() if x.get('closed') and x['key'][0]==k]))
  for m in ['s','r'] if k!='w' else ['w']:
   items=sorted([x for x in qq if x['kind']==m],key=lambda x:-x['base'])
   Path(f'checks/{city}.{k}{m}').write_text('\n'.join(f"{i+1} {x['key'][1:]} {x['r']:.1f}/{x['v']} {x.get('native') or x['name']} {'/'.join(x['cat'])[:25] if k!='c' else ''}" for i,x in enumerate(items)))
 dump('data/'+city+'_raw.json',d)
if __name__=='__main__':
 for c in sys.argv[1:]:preview(c)
