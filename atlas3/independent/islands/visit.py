from html.parser import HTMLParser
from urllib.parse import urlsplit,urljoin
from urllib.request import urlopen,Request,build_opener,HTTPRedirectHandler
from urllib.error import URLError,HTTPError
from pathlib import Path
import hashlib,json,datetime,time,re,sys,os,gzip,html
HOME=Path(__file__).resolve().parent/'pages'
HOME.mkdir(exist_ok=True)
def fn(url):
 return HOME/(urlsplit(url).hostname+'-'+hashlib.sha256(url.encode()).hexdigest()[:16]+'.json')
def host(url):return urlsplit(url).hostname.lower()
def audit(url):
 if urlsplit(url).scheme not in ['https','http']: raise ValueError(url)
 name=host(url)
 if re.search(r'(wanderlog|top-rated\.online|tripadvisor|ctrip|trip\.com|michelin|instagram|facebook|\.google\.|tripadvisor|klook|kkday|viator|agoda|expedia|booking\.com|reddit)',name):raise ValueError('host not used '+name)
 if (HOME/(name+'.blocked')).exists():raise ValueError('host refused '+name)
class Guard(HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,hdr,newurl):
  audit(newurl)
  return super().redirect_request(req,fp,code,msg,hdr,newurl)
class Extract(HTMLParser):
 def __init__(self):
  super().__init__();self.tags=[];self.text=[];self.links=[];self.link=None;self.title=[];self.meta=[];self.images=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if tag in ('style','script','noscript','svg','title'):self.tags.append(tag)
  if tag=='a' and d.get('href'):self.link=[d['href'],[d.get('title')or '']]
  if tag=='meta' and d.get('content') and d.get('name',d.get('property',''))in ('description','og:description','og:url','og:title'):self.meta.append(d['content'])
  if tag=='img' and d.get('src'):
   self.images.append([d['src'],d.get('alt')or d.get('title')or ''])
   if self.link:self.link[1].append(d.get('alt')or '')
 def handle_endtag(self,tag):
  if self.tags and self.tags[-1]==tag:self.tags.pop()
  if tag=='a' and self.link:
   self.links.append([self.link[0],' '.join(self.link[1]).strip()]);self.link=None
 def handle_data(self,s):
  s=' '.join(s.split())
  if not s:return
  if self.tags:
   if self.tags[-1]=='title':self.title.append(s)
   return
  self.text.append(s)
  if self.link:self.link[1].append(s)
def fetch(url):
 f=fn(url)
 if f.exists():return json.loads(f.read_text())
 audit(url)
 now=datetime.datetime.now(datetime.timezone.utc)
 d=dict(url=url,at=now.isoformat(),code=-1,body='',links=[],title='',images=[],final=url)
 try:
  req=Request(url,headers={'User-Agent':'IndependentVisitorGuide/1.0 (public visitor information check)','Accept':'text/html,application/xhtml+xml,application/pdf'})
  with build_opener(Guard()).open(req,timeout=22) as res:
   d['code']=res.status;d['final']=res.geturl()
   data=res.read(5_000_000)
   if data[:2]==b'\x1f\x8b':data=gzip.decompress(data)
   cs=res.headers.get_content_charset()or 'utf-8'
   if data[:4]==b'%PDF':d['title']='PDF';f.with_suffix('.pdf').write_bytes(data)
   else:
    s=data.decode(cs,'replace')
    if s.count('\ufffd')>20 and b'big5'in data[:3000].lower():s=data.decode('big5','replace')
    p=Extract();p.feed(s)
    d.update(body='\n'.join(p.text),links=[[urljoin(d['final'],u),n]for u,n in p.links],title=' '.join(p.title),meta=p.meta,images=[[urljoin(d['final'],u),n] for u,n in p.images])
    if re.search(r'Access Denied|Just a moment|verify you are human|Robot Check|Forbidden',d['title'],re.I):
     (HOME/(host(url)+'.blocked')).write_text(d['title'])
 except HTTPError as e:
  d['code']=e.code;d['title']=str(e.reason)
  if e.code in (401,403,429,451): (HOME/(host(e.geturl())+'.blocked')).write_text(str(e.code))
 except Exception as e:
  d['title']=str(e)
  if 'Temporary failure in name resolution'in str(e)or 'Operation not permitted'in str(e):raise
 f.write_text(json.dumps(d,ensure_ascii=False))
 return d
def batch(urls):
 for u in dict.fromkeys(urls):
  if u in ('','-'):continue
  try:
   pre=fn(u).exists()
   if not pre: time.sleep(10.0)
   d=fetch(u);print(d['code'],len(d['body']),u,d['title'][:90],flush=True)
  except ValueError as e:print(str(e))
def show(url,mode='body',rx='',size=1700,context=0):
 d=json.loads(fn(url).read_text());print(d['code'],d['final'],d['title'])
 if mode=='body':s='\n'.join(d.get('meta',[]))+'\n'+d['body']
 else:s='\n'.join((' '.join(x)if isinstance(x,list)else x)for x in d.get(mode,[]))
 if rx:
  lines=s.splitlines()
  starts=[i for i,r in enumerate(lines)if re.search(rx,r,re.I)]
  ids=sorted(set(j for i in starts for j in range(max(0,i-context),min(len(lines),i+context+1))))
  s='\n'.join(lines[j]for j in ids)
 print(s[:size])
if __name__=='__main__':batch(sys.argv[1:])
