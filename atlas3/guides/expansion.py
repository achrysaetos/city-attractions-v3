"""Follow public guides and rating displays for Shanghai opportunities after sealing. No page may enter the pre-comparison register."""
from comparison import *
import httpx,time,gzip
from urllib.parse import urljoin,urldefrag,urlsplit
from lxml import html
def digest(u):return hashlib.sha256(u.encode()).hexdigest()[:16]
fdir=home/'future'; fdir.mkdir(exist_ok=True)
def log():return rows('future/received.tsv')
def known():return {k:u for dt,k,u,res,n in log()if res=='200'}
def tree(k):return html.fromstring(gzip.open(fdir/(k+'.gz'),'rb').read().decode('utf8'))
def normtxt(t):return ' '.join(str(t or'').split())
def txt(t):return normtxt(' '.join(t.xpath('.//text()[not(ancestor::script or ancestor::noscript or ancestor::style or ancestor::svg)]')))
def linkrows(k,pattern='.'):
 u=known()[k];a={}
 for l in tree(k).xpath('//a[@href]'):
  v=urljoin(u,urldefrag(l.get('href'))[0]).strip()
  if v.startswith('https://')and re.search(pattern,v,re.I):
   q=txt(l)
   if v not in a or len(a[v])<len(q):a[v]=q[:95]
 return list(a.items())
def crawl(items,hosts=None,wait=9.35,outages=2):
 done=set(u for dt,k,u,res,n in log())
 avoid=set(urlsplit(u).hostname for dt,k,u,res,n in log() if res in {'403','429','401','451'})
 last=defaultdict(float);ng=defaultdict(int)
 with httpx.Client(timeout=23,follow_redirects=False)as c:
  for k,u,*more in items:
   h=urlsplit(u);host=h.hostname
   assert u.startswith('https://') and not h.username and not h.port and host and (hosts is None or host in hosts)
   if u in done or host in avoid:continue
   assert re.match('^[a-zA-Z0-9_.-]{2,48}$',k)and not(fdir/(k+'.gz')).exists()
   time.sleep(max(0,last[host]+wait-time.monotonic()))
   last[host]=time.monotonic()
   n=0;a='';d=stamp()
   try:
    req=c.get(u);res=str(req.status_code)
    if res=='200' and ('html'in req.headers.get('content-type','') or '<html'in req.text[:1500]):
     v=req.text;t=html.fromstring(v)
     a=normtxt(' '.join(t.xpath('//title/text()')))[:86]
     # cache only for local fact-checking
     with gzip.open(fdir/(k+'.gz'),'wt',encoding='utf-8')as r:r.write(v)
     n=len(v);ng[host]=0
    elif res=='200':res='Not HTML'
    elif res in ('403','401','429','451'):avoid.add(host)
    elif res in ('301','302','307','308'):a=req.headers.get('location','')[:110]
    elif res.startswith('5'):ng[host]+=1
   except Exception as e:
    res='error';a=str(e)[:50];ng[host]+=1
   if ng[host]>=outages:avoid.add(host)
   with (fdir/'received.tsv').open('a')as f:print(d,k,u,res,n,sep='\t',file=f)
   done.add(u)
   print(d,k,res,n,a,flush=True)
   time.sleep(1.15)
def show(k,pat='.',lim=10,trim=67,vy=0):
 t=tree(k);s=txt(t);print(k,t.xpath('//title/text()')[:1],len(s),s[vy:vy+170],len(t.xpath('//a[@href]')))
 v=linkrows(k,pat);print('hits',len(v));print('\n'.join(b[:47]+' '+a.split('://')[-1][:trim]for a,b in v[:lim]))
if __name__=='__main__':
 crawl(rows(sys.argv[1]))

