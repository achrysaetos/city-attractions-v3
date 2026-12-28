"""Check publicly advertised venue links for confirmation of a third-party listing ID."""
from v2 import *
from official import valid,meta, socket,ipaddress,urljoin
from html import unescape
from urllib.parse import unquote
from urllib.parse import urlsplit
import httpx
def tasks():
 lines=Path('logs/wtarisk').read_text().splitlines()
 known=set();res=[]
 for c in CITIES:
  d=get_sources(c)
  for l in lines:
   if l.split()[1]!=c:continue
   state,cc,root,k,*_=l.split()
   t=re.search(' [+] (t[0-9]+)',l)[1]
   if t in d or not d.get(k) or k in known:continue
   known.add(k)
   x=d[k];url=valid(x.get('website'))
   if url and 'facebook.' not in url and 'instagram.'not in url:
    res.append(dict(c=c,k=k,t=t,name=x['name'],state=state,url=url))
 return sorted(res,key=lambda a:('LOSS GAIN hold'.split().index(a['state']),a['c'],a['k']))
def scanurl(url,check,n=0):
 if not url or n>4:return {'status':'redirect'}
 host=urlsplit(url).hostname
 if not all(ipaddress.ip_address(q[4][0]).is_global for q in socket.getaddrinfo(host,443,proto=socket.IPPROTO_TCP)):return {'status':'nonpublic'}
 with httpx.stream("GET",url,follow_redirects=False,timeout=10,headers={'Accept':'text/html,application/xhtml+xml'})as r:
  o=dict(status=r.status_code,page=url,time=utc())
  if r.status_code in (301,302,303,307,308) and 'location'in r.headers:return scanurl(valid(urljoin(url,r.headers['location'])),check,n+1)
  if r.status_code!=200 or 'html'not in r.headers.get('Content-Type',''):return o
  b=bytearray()
  for piece in r.iter_bytes(chunk_size=65536):
   b.extend(piece)
   if len(b)>=2300000:break
  z=unquote(unescape(bytes(b).decode('utf8','ignore')).replace('\\/','/'))
  o['title']=clean(' '.join(re.findall('<title[^>]*>(.+?)</title>',z,re.I)))[:90]
  o['ta']=[m[0][:235] for m in re.finditer(r'https?://[a-z.]*tripadvisor[.][a-z.]+/[^\\\s"<>\']{1,300}',z,re.I)][:12]
  o['id']=any(re.search(r'(?:d|detail=|locationId=)'+check[1:]+r'(?!\d)',i,re.I) for i in o['ta'])
  o['mentioned']=check[1:]in z and 'tripadvisor'in z.lower()
  o['alerts']=[clean(z[max(0,m.start()-40):m.end()+50]) for m in re.finditer(r'permanently closed|closed until|permanent closure|移転のお知らせ|休館のお知らせ|閉店のお知らせ',z,re.I)][:2]
  return o
def get():
 now=tasks(); out=Path('checks/officialproof');out.mkdir(exist_ok=True)
 seen=set();errors=0
 for a in now:
  url=a['url'];loc=out/(a['k']+'.json')
  if loc.exists():continue
  if url in seen:continue
  seen.add(url)
  p=meta(url)
  res=load(p) if p.exists()else{}
  if res.get('status') in ('403','429','401','503','451','404','410','502'):continue
  if 'go' in sys.argv:
   if any(q in url for q in ('police.gov.sg','nea.gov.sg','cheung-hing-kee.shop','yakiniku-hiro.com')):continue
   try:proof=scanurl(url,a['t'])
   except Exception as ex:proof={'status':type(ex).__name__}
   a.update(proof)
   dump(loc,a)
   print(utc(),a['c'],a['k'],a['t'],a['name'][:19],a['status'],a.get('mentioned'),str(a.get('ta'))[:83],str(a.get('alerts'))[:80],flush=True)
   if a['status']==503:
    errors+=1
    if errors>=4:break
   else:errors=0
   time.sleep(1.75)
  else:print(a['c'],a['k'],a['t'],a['name'][:45],url[:108],res.get('status'),flush=True)
 print(len(now))
if __name__=='__main__':get()
