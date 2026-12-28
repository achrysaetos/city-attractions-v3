"""Read public visitor facts and page references. Keep fields, not text of reviews."""
from pathlib import Path
import sys,random,time,re,datetime,os,urllib.parse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));sys.path.insert(1,'/workspace/atlas2')
from common.rule import *
from urllib.parse import urljoin,urlsplit
from lxml import html
from wl import wlparse
from directory import parse_directory,dir_detail
import httpx
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def links(t,pattern):
 return list(dict.fromkeys((clean(x.text_content())[:90],x.get('href').split('#')[0])for x in t.xpath('//a[@href]') if re.search(pattern,x.get('href'),re.I)and clean(x.text_content()) and not x.get('href').startswith('javascript:')))
def directories(t):
 parsed=parse_directory(t)
 parsed['links']=links(t,'countries|cities|categories|place-type|categories|all/')
 return parsed
def detail(t):
 parsed=dir_detail(t)
 parsed['title']=' '.join(t.xpath('//title/text()'))
 parsed['links']=links(t,'countries/.*/cities/')
 return parsed
def wlarea(t):
 try:r=wlparse(t)
 except Exception:r={}
 r['title']=' '.join(t.xpath('//title/text()'))
 r['places']=links(t,'/place/details/|/list/geoCategory/|/geo/|/neighborhood/')
 return r
class Client:
 def __init__(self,delay=4.5,allow=()):
  self.sites=set(allow)
  self.last=defaultdict(float);self.delay=delay
  self.s=httpx.Client(follow_redirects=True,timeout=28)
  self.blocks=set()
  self.outages=defaultdict(int)
 def get(self,url,path,parser,cache=True):
  path=Path(path)
  if cache and path.exists():return read(path)
  host=urlsplit(url).hostname
  assert url.startswith('https:') and (host in self.sites or host in ['www.top-rated.online','wanderlog.com','www.tripadvisor.com','www.japan.travel','www.gotokyo.org','visitshanghai.com','www.visitsingapore.com','www.discoverhongkong.com','www.taipeitravel.net','www.travel.taipei','www.osaka-info.jp','kyoto.travel','english.beijing.gov.cn','www.sz.gov.cn','www.jalan.net','you.ctrip.com','www.timeout.com','www.travelchinaguide.com','osaka-info.jp','www.tourism.gov.hk','en.japantravel.com','en.wikivoyage.org','www.japan-guide.com','www.nparks.gov.sg','english.shanghai.gov.cn','www.hkpm.org.hk','guide.michelin.com']),url
  if host in self.blocks:return {}
  if self.last[host]>time.monotonic():time.sleep(self.last[host]-time.monotonic())
  self.last[host]=time.monotonic()+self.delay*random.uniform(1,1.3)
  at=now()
  try:
   r=self.s.get(url)
   print(at,host,r.status_code,path.name,len(r.content),flush=True)
   if r.status_code>=500:
    self.outages[host]+=1
    print('Upstream status',clean(r.text)[:120],flush=True)
    if self.outages[host]>=3:self.blocks.add(host)
   elif r.status_code==200:self.outages[host]=0
   if r.status_code in (429,401,403,451):self.blocks.add(host)
   if r.status_code!=200:
    with open('log/unavailable.tsv','a')as f:print(at,r.status_code,url,sep='\t',file=f)
    return{}
   page=r.text
   if host.endswith('.jp') or host.endswith('jalan.net'):
    if re.search(b'charset\\s*=\\s*["\\x27 ]*(?:shift[_-]?jis|cp932|windows-31j)',r.content[:4200],re.I) or host=='www.honen-in.jp' and page.count('\ufffd')>20:
     page=r.content.decode('cp932','replace')
   tree=html.fromstring(page);info=parser(tree)
   if not info:return{}
   v=dict(url=url,source=str(r.url),accessed=at,**info)
   path.parent.mkdir(exist_ok=True,parents=True);write(path,v);return v
  except Exception as e:print(type(e).__name__,str(e)[:130],path.name,flush=True);return {}
def wlurl(c):
 d=Path('../atlas2/raw/wl')/c
 return 'https://wanderlog.com'+next(u for f in d.glob('*.json') for n,u in read(f).get('cats',{}).items() if n=='Neighborhoods')
def first():
 f=Client()
 for c in names:
  if c=='sh':
   obj=f.get('https://www.top-rated.online/countries/Japan/cities/Kyoto/all','raw/links/ky.json',directories)
   print(obj.get('title'),len(obj.get('links',[])),flush=True)
  obj=f.get(wlurl(c),'raw/neighborhood/'+c+'.json',wlarea)
  print(c,obj.get('title','')[:82],len(obj.get('places',[])),len(obj.get('rows',[])),flush=True)
if __name__=='__main__':first()
