"""One approved HTTPS directory or venue page at a time. No account, scripts, search, private APIs, cookies or redirects."""
from pathlib import Path
from urllib.parse import urlsplit,urljoin,unquote
from urllib.robotparser import RobotFileParser
from lxml import html
import argparse,collections,csv,hashlib,httpx,json,re,sys,time,fcntl
from datetime import datetime,timezone
HERE=Path(__file__).resolve().parent
OUTPUT=HERE/'public'
OUTPUT.mkdir(exist_ok=True)
LOG=HERE/'attempts.tsv'
UNAV=HERE.parent/'log'/'unavailable.tsv'
POLICY=HERE/'rules'
POLICY.mkdir(exist_ok=True)
def now():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def norm(t):return ' '.join(str(t).split())
def log(u,msg,size=0,note=''):
 v=[now(),str(msg),str(size),u,norm(note)[:190]]
 if not LOG.exists():LOG.write_text('UTC\tstatus\tbytes\turl\tnote\n')
 with LOG.open('a') as f:f.write('\t'.join(v)+'\n')
 print(' '.join(v),flush=True)
def stop(u,msg):
 log(u,'skip',0,msg)
 raise SystemExit
def one(url,parse):
 p=urlsplit(url);host=p.hostname
 if p.scheme!='https' or p.port or p.query or p.fragment or p.username or p.password or host not in ['www.klook.com','www.kkday.com','www.getyourguide.com','www.cookinshanghai.com','www.hutongcalligraphy.com','taipeieats.com','www.hkdolphinwatch.com','sokichi.co.jp']:raise ValueError('Restricted URL')
 public_course=(host=='www.cookinshanghai.com' and p.path=='/cooking-classes/private-cooking-classes/')
 if any(x in unquote(p.path).lower() for x in ('search','/api/','/v1/','/member','account','auth/','ajax','verify','/private','login','signup','redirect','token','/order','/history','comment/','captcha','?','/../','%') if x!='/private' or not public_course):raise ValueError('Invalid URL')
 if host=='www.cookinshanghai.com' and p.path not in ['/robots.txt','/contact/','/venue-hire/','/welcome-new-venue/','/cooking-classes/private-cooking-classes/','/chinese-culture-course-schedule-wai-ma-road/']:raise ValueError('Public pages only')
 if host=='www.hutongcalligraphy.com' and p.path not in ['/robots.txt','/class-1.html']:raise ValueError('Public pages only')
 if host=='taipeieats.com' and p.path not in ['/robots.txt','/']:raise ValueError('Public pages only')
 if host in ('www.hkdolphinwatch.com','sokichi.co.jp') and p.path not in (['/robots.txt','/','/faq.php','/aboutus.php','/booking.php','/booking_a.php'] if host=='www.hkdolphinwatch.com' else ['/robots.txt','/']):raise ValueError('Public pages only')
 base='.'.join(host.split('.')[-3:] if host.endswith(('.com.hk','.com.tw','.com.cn','.co.jp')) else host.split('.')[-2:]);path=POLICY/(host+'.txt'); stamp=POLICY/(base+'.stamp')
 with (POLICY/(base+'.lock')).open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  attempts=list(csv.DictReader(LOG.open(),delimiter='\t')) if LOG.exists() else []
  for l in UNAV.read_text().splitlines():
   if len(l.split('\t'))<3:continue
   d,s,u=l.split('\t')[:3]
   if (s!='404' and (urlsplit(u).hostname or '').endswith('.'+base)) or url==u:stop(url,'Previously unavailable host')
  for line in attempts:
   h=urlsplit(line['url']).hostname or ''
   if h!=base and not h.endswith('.'+base):continue
   status=line['status']
   if line['url']==url and status!='transport':stop(url,'Already checked')
   if status in ['refusal','unexpected'] or (status.isdigit() and int(status)>=400 and status!='404'):stop(url,'Host refusal')
  rules=p.path=='/robots.txt'
  delay=8.4
  if not rules:
   if not path.is_file():stop(url,'Missing checked rules')
   robot=RobotFileParser();robot.parse(path.read_text().splitlines())
   for app in ['*','GPTBot','ChatGPT-User','OAI-SearchBot','python-httpx']:
    if not robot.can_fetch(app,url):stop(url,'Restricted by robots')
    delay=max(delay,(robot.crawl_delay(app) or 0)+.5)
  if stamp.exists():
   rem=delay-(time.time()-stamp.stat().st_mtime)
   if rem>0:stop(url,'Host cooldown, '+str(round(rem,1))+' s remain')
  try:
   r=httpx.get(url,timeout=25,follow_redirects=False)
  except httpx.HTTPError as e:log(url,'transport',note=e);return
  stamp.touch()
  if r.status_code==404 and rules:
   path.write_text('# No robots file (404) '+now());log(url,404,len(r.content));return
  if r.status_code!=200:
   loc=urlsplit(r.headers.get('location',''));target=(loc.hostname or '')+loc.path
   if re.search(r'login|denied|verify|captcha|forbid|access|challenge',target,re.I):
    log(url,'refusal',len(r.content),str(r.status_code)+' restricted redirect')
   else:log(url,r.status_code,len(r.content),target[:120])
   return
  if rules:
   if re.search('<html|<script|<!DOCTYPE|access denied|forbidden|captcha',r.text,re.I) or not re.search(r'(?i)^\s*user-agent\s*:',r.text,re.M):log(url,'unexpected',len(r.content),'Unusable policy response');return
   path.write_text(r.text);log(url,200,len(r.content),'policy');return
  if not ('html' in r.headers.get('content-type','') or r.text.lstrip().lower().startswith(('<html','<!doctype'))):log(url,'unexpected',len(r.content),'Not HTML');return
  t=html.fromstring(r.text)
  title=norm(' '.join(t.xpath('//title/text()')))
  public=norm(' '.join(t.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::noscript)]')))
  if re.search(r'(?:checking your browser|security check|access denied|query denied|just a moment|attention required|inspecting your|captcha|blocked|unusual traffic|安全验证|访问受限|异常请求|安全认证|登录中心|安全校验|访问异常|请登录后(查看|浏览|继续)|人机验证|验证中心|please log in to continue|verify you are human|enable javascript and cookies|are you a robot)',title+' '+public[:260],re.I) or re.search(r'log in to|请登录|登[入录]|sign in to',title,re.I):
   log(url,'refusal',len(r.content),'challenge, login or access restriction');return
  if re.search(r'非常抱歉|页面不存在|Page not found|404',title,re.I):log(url,'404',len(r.content),'No longer available');return
  log(url,200,len(r.content),title)
  snap={'date':now()[:10],'url':url,'title':title,'sha256':hashlib.sha256(r.content).hexdigest()}
  parse(t,snap,public)
def absolute_labeled_links(t,url,rx):
 found={}
 for a in t.xpath('//a[@href]'):
  u=urlsplit(urljoin(url,a.get('href')))
  if u.scheme!='https' or u.hostname!=urlsplit(url).hostname or u.username or u.password:continue
  clean='https://'+u.hostname+u.path
  label=norm(a.text_content())[:120]
  if re.search(rx,clean+' '+label,re.I) and not re.search(r'member|login|signup|account|token|auth|redirect|verify|ajax|captcha|social|/api/|www2',clean,re.I):
   found[clean]=max([label,found.get(clean,'')],key=len)
 return found
def show(t,d,public):
 print('visitor title',d['title'][:150],'public body length',len(public))
 print('script formats',[(x.get('type'),x.get('id'),len(x.text))for x in t.xpath('//script[not(@src)]')if x.text and len(x.text)>800][:22])
 print('visible page summary',public[:190])
 links=absolute_labeled_links(t,d['url'],r'(?:shenzhen|guangdong|guangzhou|hong-kong-l|china-l|futian|湯崎|汤崎|深圳|/restaurant/|/activity/|/product/|destination/(?:china|cn))')
 print('related links',len(links),str(list(links.items())[:3])[:420])
 d['links']=links
 d['visible_characters']=len(public)
if __name__=='__main__':
 url=sys.argv[1]
 def parse(t,d,pub):
  if len(sys.argv)>2 and sys.argv[2]=='operator':
   from operatorpage import collect
   collect(t,d);return
  if len(sys.argv)>2 and sys.argv[2] in ('shdir','bjdir','twdir','shdoc','bjdoc','twdoc','kydir','osdir','tydir','hkdir','sgdir','kydoc','osdoc','tydoc','hkdoc','sgdoc'):
   from citypage import process
   process(t,d,pub,sys.argv[2])
   target=HERE/'evidence'/sys.argv[2][:2]
   target.mkdir(exist_ok=True,parents=True)
   (target/(hashlib.sha256(url.encode()).hexdigest()[:16]+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2));return
  show(t,d,pub)
  if len(sys.argv)>2:
   from extract import process
   process(t,d,pub,sys.argv[2])
  (OUTPUT/(hashlib.sha256(url.encode()).hexdigest()[:16]+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2))
 one(url,parse)
