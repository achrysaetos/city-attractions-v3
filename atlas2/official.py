from rank import *
from urllib.parse import urlsplit,urlunsplit,parse_qsl,urlencode,urljoin
import httpx,socket,ipaddress,lxml.html,hashlib,time,re
from pathlib import Path
FO=Path("raw/site")
FO.mkdir(exist_ok=True)
exclude_hosts=r'(?:^|\.)(?:tabelog\.com|hotpepper\.jp|top-rated\.online|gnavi\.co\.jp|gorp\.jp|tripadvisor\.[a-z.]+|facebook\.com|instagram\.com|tiktok\.com|booking\.com|yelp\.com|goo\.gl|google\.[a-z.]+|googleapis\.com|bit\.ly|wikipedia\.org|youtu\.be|youtube\.com|line\.me|twitter\.com|x\.com|linktr\.ee|beacons\.ai|lit\.link|fb\.com|openrice\.com|eventsearch\.jp|tablecheck\.com|t\.co|trip\.com|traveloka\.com|inline\.app|klook\.com|qq\.com|thebeijinger\.com|vimeo\.com|kkday\.com|kkday\.jp|dinii\.jp|instagram\.cn|hotels\.com|airbnb\..+|maps\.app\.goo\.gl|shenzhenshopper\.com|yahoo\.[a-z.]+|threads\..+|tinyurl\.com)$'
def valid(u):
 if not u or len(u)>360 or any(j in u for j in ('\n','\r','\t','\\','<','>','"',' ')):return
 try:x=urlsplit(u)
 except:return
 if x.scheme not in ('http','https') or not x.netloc or x.netloc!=x.hostname and x.netloc.lower()!=x.hostname:return
 if not re.fullmatch(r'[a-z0-9][a-z0-9.-]{1,117}\.[a-z]{2,16}',x.hostname) or '..' in x.hostname:return
 if re.fullmatch(r'https://tabelog\.com/(osaka|tokyo|kyoto)/A[0-9]{4}/A[0-9]{6}/[0-9]{8}/',u):return u  # specific visitor directory entries
 if u == 'https://www.klook.com/zh-HK/blog/shenzhen-food/':return u  # editorial guide identifying the Intown restaurant
 if re.search(exclude_hosts,x.hostname,re.I) or re.search(r'\.(?:zip|webp|jpeg|jpg|png|doc|txt|pdf|php\?|docx|ashx|exe|js|m4a|mp[34])$',x.path,re.I):return
 if re.search(r'[\?&](?:login|user|account|checkout|password|token|email|sessionid|redirect|unsubscribe|tel|telephone|callback|sig|apikey|key|redirect_uri)=|\/(?:logout|reset|login|password|sign-in|authorize)\b',u,re.I):return
 q=urlencode([(k,v) for k,v in parse_qsl(x.query) if not re.search(r'^(?:utm|gclid|fbclid|ref_|campaign|src|_ga|track|adid)',k,re.I)])
 return urlunsplit(('https',x.hostname,x.path or '/',q,''))
def meta(u):
 return FO/(hashlib.sha256(u.encode()).hexdigest()[:20]+'.json')
def visit(u):
 record=dict(url=u)
 def go(v,hops=0):
  if not v or hops>4:record.update(status='redirect');return
  host=urlsplit(v).hostname
  if not all(ipaddress.ip_address(q[4][0]).is_global for q in socket.getaddrinfo(host,443,proto=socket.IPPROTO_TCP)):record.update(status='invalid');return
  with httpx.stream("GET",v,follow_redirects=False,timeout=8,headers={'Accept':'text/html,application/xhtml+xml','Accept-Language':'en,ja;q=0.8,zh;q=0.6'}) as r:
   record.update(status=str(r.status_code),final=v)
   if r.status_code in (301,302,303,307,308) and 'location' in r.headers:return go(valid(urljoin(v,r.headers['location'])),hops+1)
   if r.status_code!=200 or not re.search(r'(?:html|text/plain)',r.headers.get('Content-Type',''),re.I):return
   a=bytearray()
   for ch in r.iter_bytes(chunk_size=49152):
    a.extend(ch)
    if len(a)>1300000:break
   try:text=bytes(a).decode(r.encoding or 'utf-8')
   except:
    text=bytes(a).decode('shift_jis' if b'shift_jis' in bytes(a[:2500]).lower() else 'utf-8','replace')
   tree=lxml.html.fromstring(text)
   for n in tree.xpath('//script|//style|//svg|//noscript|//template|//iframe'):n.drop_tree()
   title=clean(' '.join(tree.xpath('//title/text()')))[:130]
   descr=clean(' '.join(tree.xpath("//meta[@name='description']/@content")))[:150]
   glance=clean(' '.join(tree.itertext()))[:18000]
   val=r'(?:permanent(?:ly)?\s+(?:closure|closed)|cease[ds]?\s+operations|closed (?:until|for good|for refurbi|for renov)|end of operations|閉館のお知らせ|営業終了のお知らせ|閉店のお知らせ|閉園のお知らせ|無期限休業|閉業のお知らせ|臨時休館|長期休業|休業のお知らせ|移転のお知らせ|永久閉|永久关|暂时关闭|暂停营业|停止營業|結束營業|暫停開放|停止営業|休館のお知らせ|已歇業|本站已关闭|完結營業|關閉至)'
   alerts=[glance[max(m.start()-28,0):m.end()+56] for m in re.finditer(val,glance,re.I)][:3]
   record.update(title=title,desc=descr,head=glance[:200],alerts=alerts)
 try:go(u)
 except Exception as e:record['status']=type(e).__name__
 meta(u).write_text(json.dumps(record,ensure_ascii=False))
 return record
def make(c,maxn=355):
 rr=candidates(c,all_rows(c))
 keys=manual(c,'extra')
 for a in rr[:maxn]+[b for b in rr[maxn:] if b['key'] in keys]:
  u=valid(a.get('website'))
  if u:yield a['key'],u,a
def verify(city):
 q=list(make(city))
 print(city,len(q),flush=True)
 times={}
 for i,(key,u,row) in enumerate(q):
  if meta(u).exists():continue
  origin=urlsplit(u).hostname
  time.sleep(max(1.7,times.get(origin,0)+12-time.time()))
  a=visit(u)
  times[origin]=time.time()
  if i%12==0 or a.get('alerts'):print(time.ctime(),city,i,key,a.get('status'),a.get('title','')[:32],a.get('alerts',''),flush=True)
def info(c,maxn=300,mode='check'):
 for key,u,a in make(c,maxn):
  if not meta(u).exists():continue
  r=json.loads(meta(u).read_text())
  if not r.get('title') or not r['status']=='200' or re.search(r'(security check|blocked|verif(?:ication|y)|checking|forbidden|robot|captcha|not found|404|50\d |fatal|suspend|denied|domain for sale|parking|interruption|access restriction|no website|system error|coming soon|just a moment|request rejected|site unavailable|attention required|cloudflare)',r.get('title') or '',re.I):continue
  if mode=='alerts' and not r.get('alerts'):continue
  yield key,u,a,r
if __name__=='__main__':
 for c in sys.argv[1:]:
  if c.startswith('-'):
   for k,u,a,r in info(c.strip('-'),350,'alerts' if c.startswith('--') else 'check'):
    print(k,a['name'][:22],r['title'][:42],(r.get('alerts') or [''])[0])
  else:verify(c)
