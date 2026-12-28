from pathlib import Path
from urllib.parse import urlsplit, urljoin
import sys,datetime,re,time,json,gzip
import httpx
from lxml import html
root=Path(__file__).parent.resolve()
guide=root/'../../guides'
desk=root/'../../china/desk'
cache=root/'shretail.pages'
cache.mkdir(exist_ok=True)
def rows(p):
 if not p.exists():return []
 return [s.split('\t')for s in p.read_text().splitlines()if s and not s.startswith('#')]
def host(u):return urlsplit(u).hostname
def ref():
 return {k:u for k,u in rows(root/'shretail.refs')}
def exclusions():
 seen=set()
 denied={'www.timeout.com','www.tripadvisor.com','english.shanghai.gov.cn','guide.michelin.com','you.ctrip.com','www.dianping.com','www.qunar.com','www.mafengwo.cn','en.wikivoyage.org','www.trip.com','www.openrice.com','www.viator.com','wanderlog.com','www.top-rated.online','www.smartshanghai.com'}
 for row in rows(guide/'log/requests.tsv'):
  u,r=row[3:5]
  seen.add(u)
  if r in ('blocked','403','401','429','451'): denied.add(host(u))
 for row in rows(guide/'future/received.tsv'):
  u,r=row[2:4]
  seen.add(u)
  if r in ('blocked','403','401','429','451'): denied.add(host(u))
 for p in desk.glob('sh*.status'):
  for line in p.read_text(errors='replace').splitlines():
   m=re.search('https?://[^ ]+',line)
   if not m:continue
   u=m[0]
   try:h=host(u)
   except: continue
   seen.add(u)
   if re.search(r'\b(401|403|429|451)\b|access denied|blocked|captcha',line[m.end():],re.I):denied.add(h)
 for p in cache.glob('*.json'):
  d=json.loads(p.read_text());u=d['url'];seen.add(u)
  if str(d['code'])in('blocked','401','403','418','429','451'):denied.add(host(u))
 return seen,denied
def clean(s):return ' '.join(s.split())
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def visit(ids):
 R=ref();seen,denied=exclusions()
 with httpx.Client(timeout=20,follow_redirects=False,headers={'User-Agent':'IndependentVisitorGuide/1.0 (public visitor information check)'})as cl:
  for k in ids:
   p=cache/(k+'.json');u=R[k];h=host(u);s=urlsplit(u)
   assert s.scheme=='https' and not s.username and not s.port and k.isalnum()
   if h in denied or re.search(r'(tripadvisor|top-rated|smartshanghai|wanderlog|ctrip|trip\.com|bing\.|baidu\.|google\.|michelin|dianping|agoda|facebook|instagram|qunar|klook|kkday|booking\.com|weixin|twitter|search\.)',h,re.I):
    print(k,h,'unavailable',flush=True);continue
   if u in seen or p.exists():print(k,'seen',flush=True);continue
   time.sleep(10)
   d={'url':u,'date':now(),'code':-1,'links':[],'title':'','body':''}
   try:
    res=cl.get(u)
    d['code']=res.status_code
    if res.status_code in (301,302,307,308):
     d['title']=res.headers.get('location','')[:160]
    if d['code']in(401,403,418,451,429):denied.add(h)
    if res.status_code==200:
     if len(res.content)>6_000_000 or not('html'in res.headers.get('content-type','')or b'<html'in res.content[:1200]):
      d['title']='Excluded type or size';d['code']='skip'
     else:
      m=re.search(br'charset\s*=\s*["\x27 ]*(gb2312|gbk|gb18030|shift[_-]?jis|big5|euc-jp)',res.content[:6500],re.I)
      enc=m[1].decode('ascii')if m else res.charset_encoding or'utf8'
      if enc.lower()in('gb2312','gbk'):enc='gb18030'
      tree=html.fromstring(res.content.decode(enc,'replace'))
      title=clean(' '.join(tree.xpath('//title//text()')or tree.xpath('//h1//text()')))[:190];d['title']=title
      if re.search('just a moment|are you human|access denied|please verify|captcha|403 forbidden|security check|人机验证|请验证|请完成验证|访问验证|登录后查看',title,re.I):d['code']='blocked';denied.add(h)
      else:
       for el in tree.xpath('//script|//noscript|//iframe|//style|//svg|//form|//textarea|//input|//object|//video|//audio'):el.drop_tree()
       d['body']='\n'.join(s for s in (clean(x)for x in tree.itertext())if s)
       d['links']=[(urljoin(u,t.get('href')),clean(' '.join(t.itertext())or t.get('title','')or next(iter(t.xpath('.//img/@alt')),''))[:185])for t in tree.xpath('//a[@href]')if t.get('href')and not t.get('href').startswith(('#','javascript','mailto','tel'))]
   except Exception as ex:d['title']=str(ex)[:120]; d['code']='blocked'if '403'in str(ex)else -1
   if d['code']=='blocked':denied.add(h)
   p.write_text(json.dumps(d,ensure_ascii=False));seen.add(u);print(k,d['code'],len(d['body']),d['title'],flush=True)
def get(k):return json.loads((cache/(k+'.json')).read_text())
def lines(s,pat='.',z=620,links=False,context=0):
 for k in s.split():
  if not(cache/(k+'.json')).exists():print(k,'-');continue
  d=get(k)
  if d['code']!=200:print(k,d['code'],d['title']);continue
  arr=[' '.join(l)for l in d['links']]if links else d['body'].splitlines()
  hits=[i for i,x in enumerate(arr) if re.search(pat,x,re.I)]
  keys=sorted({j for i in hits for j in range(max(0,i-context),min(i+context+1,len(arr)))})
  print(k,d['title'][:54]);print('\n'.join(dict.fromkeys(arr[j]for j in keys))[:z])
def refsfrom(src):
 R=ref();seen,denied=exclusions()
 links={r[0]:r[-1]for r in rows(guide/'work/links.tsv')}
 for k,v in src.items():
  u=links[str(v)]if str(v).isdigit()else v
  if u in seen:print(k,'previous',u);continue
  if host(u)in denied:print('blocked',k);continue
  if k in R:
   if R[k]!=u:print(k,'name conflict')
   continue
  with (root/'shretail.refs').open('a')as f:print(k,u,sep='\t',file=f)
  print(k,u)

if __name__=='__main__':
 if sys.argv[1]=='read':visit(sys.argv[2:])
 else:exec(sys.argv[1])
