"""One read of a named public venue notice or its site rules. No redirects, cookies, account actions, selectors or private URLs."""
import csv,re,json,sys,hashlib,gzip,datetime,fcntl,time
from pathlib import Path
from urllib.parse import urlsplit,urljoin,unquote,urldefrag
from urllib.robotparser import RobotFileParser
import httpx
from lxml import html
from inspect_access import BASE,tree,path,meta,trim,local
def exact(c,u,rx):
 z=tree(c,u);assert z is not None
 l={urljoin(u,t.get('href'))for t in z.xpath('//a[@href]')if re.search(rx,trim(' '.join(t.itertext()))+' '+unquote(t.get('href')))}
 assert len(l)==1,l
 return next(iter(l))
def pages():
 return dict(kifunecanonical="https://kifunejinja.jp/news/1791/",kifune=exact('ky','https://kifunejinja.jp/','参拝時間変更のご案内'),kifuneholiday=exact('ky','https://kifunejinja.jp/','年末年始のお知らせ'),yasaka=exact('ky','https://www.yasaka-jinja.or.jp/','令和9年度】年末年始のご案内'),kai='https://www.kaiyukan.com/info/hours/',rok='https://www.roketsu.com/ja/holidays-j-2026/',rokupdate='https://www.roketsu.com/ja/20261104-jp/',
  dogu='https://www.doguyasuji.or.jp/5213/',sumo='https://hirakuza.net/osaka/news/202612023965/',
  knife=exact('ky','https://aritsugu.co.jp/','錦店 年末年始'),stick='https://ichiharaheibei.com/info/7045944',
  cake=exact('os','https://patisserie-gokan.co.jp/','北浜本館 クリスマス・年末年始'),
  coffee=exact('os','https://mel-coffee.jp/','年末年始の営業時間のお知らせ'),
  nanz='https://www.nanzenji.or.jp/information/20261220',temple=exact('ky','https://genkouan.or.jp/','12月3日更新'),
  moss='https://intosaihoji.com/nichinichi/',mossfaq='https://intosaihoji.com/faq/',castle='https://www.osakacastle.net/news/')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def req(label):
 items=pages(); assert label.removesuffix('_rules')in items
 name=label.removesuffix('_rules');page=items[name]
 h=urlsplit(page).hostname
 assert h in ('kifunejinja.jp','www.yasaka-jinja.or.jp','www.kaiyukan.com','www.roketsu.com','www.doguyasuji.or.jp','hirakuza.net','aritsugu.co.jp','ichiharaheibei.com','patisserie-gokan.co.jp','mel-coffee.jp','www.nanzenji.or.jp','genkouan.or.jp','intosaihoji.com','www.osakacastle.net')
 rules=label.endswith('_rules')
 u='https://'+h+'/robots.txt' if rules else page
 assert u.startswith('https://'+h+'/') and not re.search(r'[?#]|api/|login|user|[.]pdf$|download|account|profile|private',u,re.I)
 assert not path('ky',u) and not path('os',u)
 rule=Path('rules')/(h+'.txt')
 log=Path('requests.tsv')
 def record(status,n,note,digest=''):
  line=dict(utc=now(),label=label,url=u,status=status,size=n,notice=trim(note)[:155],sha256=digest)
  first=not log.exists()
  with log.open('a')as f:
   w=csv.DictWriter(f,fieldnames=list(line),delimiter='\t',lineterminator='\n')
   if first:w.writeheader()
   w.writerow(line)
  print(line['label'],status,n,line['notice'])
 group=h.removeprefix('www.')
 denied=(BASE/'books'/'denied.txt').read_text().splitlines()
 assert not any(t.removeprefix('www.')==group for t in denied)
 for s in (BASE/'log'/'unavailable.tsv').read_text().splitlines():
  if len(s.split('\t'))<3:continue
  _,status,p=s.split('\t')[:3]
  if (urlsplit(p).hostname or '').removeprefix('www.')==group:raise SystemExit('prior domain access failure')
 with (Path('rules')/(group+'.lock')).open('a+') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  delay=8.6
  if log.exists():
   for z in csv.DictReader(log.open(),delimiter='\t'):
    if urlsplit(z['url']).hostname.removeprefix('www.')!=group:continue
    if z['status']=='sandbox':continue
    if name=='kifunecanonical' and z['status']=='301' and z['label']=='kifune' and z['notice']==u and urlsplit(z['url']).hostname==h:continue
    if z['status'] not in ('200','404')or u==z['url']or z['status']=='404'and not z['url'].endswith('/robots.txt'):raise SystemExit('stop after prior issue or previous identical read')
  if not rules:
   if not rule.is_file():raise SystemExit('No valid rules check')
   rb=RobotFileParser();rb.parse(rule.read_text().splitlines())
   for ua in ['*','ChatGPT-User','OAI-SearchBot','GPTBot','python-httpx']:
    if not rb.can_fetch(ua,u):record('disallowed',0,'Rules limit this URL');return
    delay=max(delay,(rb.crawl_delay(ua)or 0)+.5)
  if time.time()-Path(lock.name).stat().st_mtime<delay and Path(lock.name).stat().st_size>0:raise SystemExit('host cooldown')
  try:r=httpx.get(u,timeout=22,follow_redirects=False)
  except httpx.HTTPError as er:
   status='sandbox'if re.search('Operation not permitted|Temporary failure in name resolution|Name or service not known',str(er))else 'transport'
   record(status,0,str(er)[:93]);return
  lock.write('X');lock.flush()
  b=len(r.content);digest=hashlib.sha256(r.content).hexdigest()
  if r.status_code==404 and rules:
   rule.write_text('# No robots file (404) '+now());record(404,b,'No site rules published at this path',digest);return
  if r.status_code!=200:record(r.status_code,b,(r.headers.get('location')or'').split('?')[0],digest);return
  if b>4200000:record('skip',b,'Oversize response');return
  if rules:
   if re.search(r'<html|<script|<!DOCTYPE|access denied|forbidden|captcha',r.text,re.I)or not re.search(r'(?im)^\s*user-agent\s*:',r.text):record('skip',b,'Unusable site rules');return
   rule.write_text(r.text);record(200,b,'Rules checked',digest);return
  if 'html' not in r.headers.get('content-type',''):record('skip',b,'Not a public HTML notice');return
  m=re.search(br'charset\s*=\s*[\x27" ]*(shift[_-]?jis|euc-jp)',r.content[:6500],re.I)
  enc=m[1].decode('ascii')if m else r.charset_encoding or 'utf8'
  e=html.fromstring(r.content.decode(enc,'replace'))
  title=trim(' '.join(e.xpath('//title/text()')))
  for n in e.xpath('//script|//style|//iframe|//textarea|//form|//input|//object|//noscript|//audio|//video|//svg|//comment()'):
   if n.getparent()is not None:n.getparent().remove(n)
  text=trim(' '.join(e.itertext()))
  if re.search('access denied|just a moment|verify you are human|security check|blocked|captcha|forbidden|login required|sign in to|unusual traffic|拒否|認証が必要|アカウントにログイン|会員ログインが必要|閲覧制限|not found|システムエラー',title+' '+text[:220],re.I):record('restricted',b,'Access restriction');return
  for n in e.iter():
   for a in list(n.attrib):
    if a not in ['href','title','alt','datetime','itemprop','lang','aria-label']:n.attrib.pop(a)
    elif a=='href'and not re.match(r'^/(?!/)|^https://'+re.escape(h)+r'/',n.attrib[a]):n.attrib.pop(a)
  with gzip.open(local(u),'wb')as out:out.write(html.tostring(e,encoding='utf-8'))
  record(200,b,title,digest)
  print(text[:460])
if __name__=='__main__':req(sys.argv[1])
