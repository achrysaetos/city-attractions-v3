"""Keep only public place facts, references and counters, no review text."""
from util import *
import httpx, datetime, pathlib, random
from pathlib import Path
def utc(): return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def iso():return utc()[:10]
def load(path):
 with open(path) as f: return json.load(f)
def dump(path, data):
 p=Path(path)
 p.parent.mkdir(exist_ok=True,parents=True)
 p.with_suffix('.part').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
 p.with_suffix('.part').replace(p)
class Fetch:
 def __init__(self, delay=1.25):
  self.delay=delay
  self.next=0
  self.n=0
  self.client=httpx.Client(timeout=35,follow_redirects=True)
  self.fail=0
 def page(self,path,url,parser,existing=None,redo=False):
  path=Path(path)
  if path.exists() and not redo: return load(path)
  for attempt in range(3):
   try:
    date=utc()
    if existing:
     body=Path('debug/'+existing).read_bytes().decode();final=url
    else:
     if self.next>time.monotonic():time.sleep(self.next-time.monotonic())
     self.n+=1
     self.next=time.monotonic()+self.delay*random.uniform(1,1.2)
     date=utc()
     r=self.client.get(url)
     if r.status_code==429:
      try:pause=int(r.headers.get('retry-after',90))
      except:pause=90
      self.next=time.monotonic()+max(90,pause)
     if r.status_code in [403,429,401,432,451,404,410,400]:
      print('skip',r.status_code,url,flush=True)
      if r.status_code not in [404,410]: self.fail+=1
      break
     r.raise_for_status()
     body=r.text;final=str(r.url)
    t=html.fromstring(body)
    data=parser(t)
    if data is None: raise ValueError("No listings")
    obj=dict(url=url,source=final,accessed=date,**data)
    dump(path,obj)
    self.fail=0
    return obj
   except (httpx.HTTPError,ValueError,IndexError,KeyError,TypeError,AssertionError) as e:
    print('problem',path,repr(str(e)[:155]),flush=True)
    if not isinstance(e,httpx.HTTPError) or existing:self.fail+=1;break
    self.next=time.monotonic()+10*(attempt+1)
  if self.fail>=5:raise RuntimeError("Consecutive unavailable pages")
  return {}
def select(x,keys):return {k:x[k] for k in keys.split() if k in x}
def ct_list(t):
 p=nextjs(t)['initialState']
 if 'listInitData' in p:
  d=p['listInitData']
  x=[select(a['card'],'poiId businessId districtId districtName poiName poiType commentCount commentScore distanceStr zoneName tagNameList detailUrl isFree shortFeatures coordinate heatScore isAdvertisement displayField isCircuml openStatus') for a in d.get('attractionList',[]) if 'card' in a]
  for a in x:
   if a.get('detailUrl'):a['detailUrl']=a['detailUrl'].split('?')[0]
  return dict(district=d.get('districtName'),total=d.get('totalCount'),rows=x)
 if 'listPageData' in p:
  d=p['listPageData']
  x=[{**select(a,'poiId address name commentCount commentScore averagePrice'),'foods':[b['name'] for b in a.get('foods',[]) if b.get('name')][:6]} for a in d.get('restaurants',[])]
  return dict(district=p.get('districtName'),total=d.get('total'),rows=x)
 raise ValueError(str(list(p))[:110])
def ct_detail(t):
 p=nextjs(t)['initialState']
 if 'poiDetail' in p:
  d=p['poiDetail']
  if not d.get('poiId'):return dict(record={})
  z=select(d,'businessId poiId poiType poiName poiEName districtName districtEName commentScore commentCount address openStatus isOpen closed isClosed')
  z.update(select(d.get('openInfo') or {},'openStatusType openTime latelyOpenTime playSpendTime openStatus status'))
  return dict(record=z)
 if 'restaurantDetail' in p:
  d=p['restaurantDetail'] or {}
  z=select(d,'poiId name ename commentScore commentCount address averagePrice openTime baiduCoord gaodeCoord googleCoord cityId isClosed closed businessStatus')
  z['cuisines']=[a['name'] for a in d.get('cuisines',[]) if a.get('name')]
  z['foods']=d.get('foods',[])[:7]
  return dict(record=z)
 raise ValueError(str(list(p))[:110])
CTPATH='https://you.ctrip.com/'
CT={'sh':'shanghai2','sz':'shenzhen26','bj':'beijing1'}
def ct_source(city,mode,x):
 if mode=='s': return x.get('detailUrl','')
 return CTPATH+'yougourmet/restdetail/'+CT[city]+'/'+str(x['poiId'])+'.html'
def ct_collect(city,mode,limit,start=1,fetch=None):
 fetch=fetch or Fetch(1.65)
 district=CT[city]
 url=CTPATH+('sight/' if mode=='s' else 'yougourmet/restaurantlist/')+district
 files={('s',1):'ctrip',('s',2):'ct2',('s',30):'cats13',('r',1):'crest',('r',2):'crest2',('r',3):'crest3'}
 same=0
 seen=set()
 for i in range(start,limit+1):
  suffix='' if i==1 else ('/s0-p' if mode=='s' or (i==3 and city=='sh') else '/p')+str(i)
  src=url+suffix+'.html'
  obj=fetch.page(f'raw/ct/{city}/{mode}{i:03}.json',src,ct_list,files.get((mode,i)) if city=='sh' else None)
  if not obj:continue
  x=obj['rows'];ids={a.get('poiId') for a in x}
  if not ids-seen: same+=1
  else:same=0
  seen|=ids
  if i%10==0 or i<=3 or same:
   print(utc(),city,mode,i,obj['district'],len(x),len(seen),sum((a.get('commentCount') or 0)>=150 for a in x),str([a.get('name',a.get('poiName','')) for a in x[:2]]),flush=True)
  if same>2:break
def ct_rows(city,mode):
 d={}
 for file in sorted(Path(f'raw/ct/{city}').glob(mode+'[0-9]*.json')):
  obj=load(file)
  for a in obj['rows']:
   if a.get('poiId') and a['poiId'] not in d:
    d[a['poiId']]=dict(a,kind=mode,catpage=obj['source'],date=obj['accessed'][:10],page=int(file.stem[1:]))
 return list(d.values())
def ct_dfile(city,id):return Path(f'raw/ct/{city}/poi/{id}.json')
def ct_fetch_detail(city,rows,fetch):
 for i,x in enumerate(rows):
  mode=x['kind'];src=ct_source(city,mode,x);pid=x['poiId']
  if not src: continue
  extra={75611:'at',340902:'crestD2'}.get(pid) if city=='sh' else None
  result=fetch.page(ct_dfile(city,pid),src,ct_detail,extra)
  if result.get('record',{}).get('poiId')!=pid:print('detail mismatch',pid,result.get('record',{}).get('poiId'),src,flush=True)
  if i%25==0: print(utc(),city,i,len(rows),fetch.n,flush=True)
def ct_base(city,mode):
 return [a for a in ct_rows(city,mode) if (a.get('commentScore') or 0)>=4.1 and (a.get('commentCount') or 0)>=40 and (mode=='r' or a.get('districtId')==int(re.search('[0-9]+',CT[city])[0]))]
def rawscore(x,m=90,k=.10,c=4.2):
 v=x.get('commentCount') or 0
 return ((x.get('commentScore') or 0)*v+m*c)/(v+m)+k*math.log2(v or 1)
if __name__=='__main__':
 f=Fetch(1.65)
 for job in sys.argv[1:]:
  city,mode,n=job.split(':')
  if mode in ['s','r']:ct_collect(city,mode,int(n),fetch=f)
  elif mode[0]=='d':
   pool=ct_base(city,mode[1])
   ct_fetch_detail(city,sorted(pool,key=rawscore,reverse=True)[:int(n)],f)
