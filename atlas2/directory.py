from acquire import *
from wl import wl_rows
from urllib.parse import quote_plus
from glob import glob
import base64
HR='https://www.top-rated.online/countries/'
CNAME={'ty':'Japan','os':'Japan','ky':'Japan','sg':'Singapore','hk':'Hong Kong','tw':'Taiwan'}
PLISTS={'ty':('Shinjuku Shibuya Chiyoda Taito Minato Chuo Koto Toshima Sumida Bunkyo Setagaya Shinagawa Meguro Nakano Ota Edogawa Suginami Katsushika Nerima Arakawa Kita Adachi Itabashi Mitaka Musashino Tachikawa Chofu Hachioji Machida Tama Tokyo'.split()),'os':['Osaka'],'ky':['Kyoto'],'sg':['Singapore'],'hk':['Hong Kong'],'tw':['Taipei','New Taipei','Taichung','Kaohsiung','Tainan','Taoyuan','Hsinchu','Keelung','Hualien City','Chiayi','Taitung City','Changhua','Yilan City']}
def tonum(s):
 q=re.search(r'([0-9.,]+)\s*([KMB])?',s,re.I)
 return round(float(q[1].replace(',',''))*{'K':1000,'M':1e6,'B':1e9,None:1}[q[2]])
def parse_directory(t):
 result=[]
 title=' '.join(t.xpath('//title/text()'))
 for el in t.xpath('//article[@data-place-card]'):
  data=[z.strip() for z in el.xpath('.//text()') if z.strip()]
  link=el.xpath('.//h3/a/@href')
  if not link or '/place/p/' not in link[0]: continue
  name=el.xpath('.//h3/a')[0].text_content().strip()
  try:idx=next(i for i,q in enumerate(data) if re.search(r'[(][\d,\.]+[KM]? reviews?[)]',q))
  except StopIteration:continue
  if idx<2:continue
  try:
   rating=float(data[idx-1])
   v=tonum(data[idx])
   cats=data[data.index(name)+1]
  except (ValueError,IndexError):continue
  im=' '.join(el.xpath('.//img/@src'))
  pid=re.search('/places/([-_a-zA-Z0-9]+)/',im)
  result.append(dict(name=name,category=cats if cats!=data[idx-1] else '',r=rating,v=v,printed=data[idx].replace('(','').split(' ')[0],url=link[0],id=int(re.search('/place/p/([0-9]+)',link[0])[1]),placeId=pid[1] if pid else None))
 return dict(title=title,rows=result,next=next((a.get('href') for a in t.xpath('//a[contains(.,"Next page")]') if a.get('href')),None))
def dir_detail(t):
 raw=None
 for s in t.xpath('//script[@type="application/ld+json"]'):
  try:h=json.loads(s.text)
  except:continue
  if isinstance(h,dict) and 'geo' in h:
   raw=h;break
 if not raw:return dict(record={},unavailable=True)
 g=raw['geo']; hm=raw.get('hasMap') or ''
 r=dict(name=raw.get('name'),latitude=g.get('latitude'),longitude=g.get('longitude'),placeId=hm.split('place_id:')[-1].split('&')[0] if 'place_id:' in hm else None,website=raw.get('url'),kind=raw.get('@type'))
 txt=' '.join(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg or ancestor::noscript)]')).split())[:2300]
 mat=re.search(r'(\d[.]\d\d)\s*[(]([\d,.]+[KM]?) reviews?[)]',txt)
 if mat:r.update(r=float(mat[1]),v=tonum(mat[2]),printed=mat[2])
 a=re.search(r'\bAddress (.+?) (?:Website|Phone|Call|Share|Working Hours|Google Maps|Directions|Open in|Hours)',txt)
 ad=raw.get('address',{})
 r['address']=a[1] if a and len(a[1])<220 else ', '.join(str(x) for x in [ad.get('streetAddress'),ad.get('addressLocality'),ad.get('addressCountry')] if x)
 r['closed']=bool(re.search('permanently closed|temporarily closed|this place is closed|removed from google maps',txt[:1400],re.I))
 r['updated']=next(iter(t.xpath('//time[@itemprop="dateModified"]/@content')),'')[:10]
 return dict(record=r)
def keydir(c,loc,sort,p):
 return 'raw/top/'+c+'/'+re.sub('[^a-z0-9_-]','_',loc.lower())+'_'+sort+'_'+str(p).zfill(3)+'.json'
def directory_list(c,loc,pages=1,sort='r',f=None,slug=None):
 nation=CNAME[c];url=HR+quote_plus(nation)
 if slug:url=slug
 else:
  if loc!='country':url+='/cities/'+quote_plus(loc)
  url+='/all'+{'r':'','b':'/our-rank','g':'/top-rated'}[sort]
 exist={'tyShinjuku':'tpsz','tyTokyo':'topty'}
 for p in range(1,pages+1):
  req=url if p==1 else url+'/'+str(p)
  path=keydir(c,loc,sort,p)
  obj=f.page(path,req,parse_directory,exist.get(c+loc) if p==1 and sort=='r' else None)
  if not obj or not obj['rows']:
   print('not avail',c,loc,sort,p,req,flush=True);break
  rows=obj['rows']
  print(utc(),c,loc,sort,p,len(rows),str([(x['name'][:13],x['printed']) for x in rows[:2]]),rows[-1]['v'],sum(x['r']>=4.4 and not x['category'].endswith('otel') for x in rows),flush=True)
  if len(rows)<50:break
  if p==1 and not obj['next']:break
  if sort=='r' and rows[-1]['v']<900:break
def dir_rows(c):
 out={}
 for filename in sorted(glob('raw/top/'+c+'/*.json')):
  obj=load(filename)
  for x in obj['rows']:
   out[x['id']]=dict(x,catpage=obj['source'],date=obj['accessed'][:10],filename=Path(filename).stem)
 return list(out.values())
if __name__=='__main__':
 f=Fetch(10.1)
 for job in sys.argv[1:]:
  c,who,sort,n=job.split(':')
  places=PLISTS[c] if who=='*' else who.split(',')
  for w in places: directory_list(c,w,int(n),sort,f)
