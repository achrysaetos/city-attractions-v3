"""Finite, explicitly curated URLs. Never read atlas candidate data while building the guide register."""
from pathlib import Path
import re,sys,json,unicodedata,hashlib,gzip,time,datetime,urllib.parse as U
import httpx
from lxml import html
from collections import defaultdict,Counter
from urllib.parse import urlsplit,urljoin,urldefrag,unquote
home=Path(__file__).resolve().parent
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def clean(s):return ' '.join(str(s or '').split())
def rows(f):return [l.split('\t')for l in (home/f).read_text().splitlines()if l.strip()and not l.startswith('#')]if (home/f).exists()else []
def save(f,rs,append=False):
 with (home/f).open('a'if append else 'w',encoding='utf8')as h:
  for r in rs:h.write('\t'.join(clean(s)if s!=0 else '0'for s in r)+'\n')
def key(u):return hashlib.sha256(urldefrag(u)[0].strip().encode()).hexdigest()[:12]
def stored(u):return home/'downloads'/(key(u)+'.html.gz')
def read(u):
 p=stored(u)if str(u).startswith('https:')else home/'downloads'/(str(u)+'.html.gz')
 return html.fromstring(gzip.open(p,'rt',encoding='utf8').read())
def hostname(u):return urlsplit(u).hostname
def stamp(s):return re.sub('[^0-9:.+-]','',s)[:19]
def grab(client,u,k):
 if not u.startswith('https://')or urlsplit(u).username or urlsplit(u).port or re.search(r'\.(?:zip|jpg|png|webp|gif|pdf|exe|js)(?:\?|$)',u,re.I):return 'skip','','',0
 r=client.get(u)
 if r.status_code!=200:return str(r.status_code),str(r.url),clean(r.headers.get('location'))[:139],len(r.content)
 if len(r.content)>6700000 or 'text/html'not in r.headers.get('content-type','').lower():return 'skipped',str(r.url),'',len(r.content)
 # Read only the text of standard public HTML. No interactive or private session.
 m=re.search(br'charset\s*=\s*["\x27 ]*(gb2312|gbk|shift[_-]?jis|big5|euc-jp)',r.content[:6500],re.I)
 enc=m[1].decode('ascii')if m else r.charset_encoding or 'utf8'
 if enc.lower()in ('gbk','gb2312'):enc='gb18030'
 content=r.content.decode(enc,'replace')
 page=html.fromstring(content)
 title=clean(' '.join(page.xpath('//title//text()') or page.xpath('//h1//text()')))[:180]
 if re.search('just a moment|are you human|access denied|please verify|captcha|403 forbidden|security check|人机验证|请验证|请完成验证',title,re.I):return 'blocked',str(r.url),title,len(r.content)
 # Preserve only public page structure needed to read named stops, dates and links. Remove comments, forms, scripts and personalised components.
 for el in page.xpath('//script|//noscript|//iframe|//style|//svg|//form|//textarea|//input|//object|//video|//audio|//*[@id="comments"]|//*[contains(concat(" ",normalize-space(@class)," ")," comments-area ")]'):
  el.drop_tree()
 for el in page.iter():
  if not isinstance(el.tag,str):continue
  for a in list(el.attrib):
   if a not in ['class','id','lang','href','title','alt','name','property','content','datetime','itemprop','aria-label','rel']:el.attrib.pop(a)
 data=html.tostring(page,encoding='utf-8',method='html',with_tail=False)
 with gzip.open(stored(u),'wb')as f:f.write(data)
 return 'ok',str(r.url),title,len(data)
def history():return rows('log/requests.tsv')
import fcntl
def permit(h):
 state=home.parents[1]/'books'/'hosts'/re.sub(r'[^a-z0-9.-]','_',h.lower())
 f=state.open('a+');fcntl.flock(f,fcntl.LOCK_EX)
 f.seek(0);s=f.read().strip()
 if s=='stop':f.close();return
 delay=(float(s) if s else 0)-time.time()
 if delay>0:time.sleep(delay)
 return f
def release(f,status):
 f.seek(0);f.truncate(0)
 f.write('stop' if status in ('401','403','429','451','blocked')else str(time.time()+10));f.close()
def fetch(files,cooldown=False):
 hist=history()
 seen={r[3]for r in hist}
 if cooldown:
  for u,n in Counter(r[3]for r in hist).items():
   if n==1:
    info=next(r for r in hist if r[3]==u)
    if info[4]=='503'and time.time()-datetime.datetime.fromisoformat(info[0]).timestamp()>120:seen.remove(u)
 block={hostname(r[3])for r in hist if r[4]in ('blocked','403','401','429','451')}
 restricted={'www.timeout.com','www.tripadvisor.com','english.shanghai.gov.cn','guide.michelin.com','you.ctrip.com','www.dianping.com','www.qunar.com','www.mafengwo.cn','en.wikivoyage.org','www.trip.com','www.openrice.com','www.viator.com','wanderlog.com','www.top-rated.online'}
 block|=restricted
 block |= set((home.parents[1]/'books'/'denied.txt').read_text().split())
 last=defaultdict(float)
 for t,_,k,u,*r in hist:last[hostname(u)]=max(last[hostname(u)],datetime.datetime.fromisoformat(t).timestamp()+9)
 fail=Counter()
 with httpx.Client(timeout=20,follow_redirects=False)as client:
  todo=defaultdict(list)
  for f in files:
   for r in rows(f):
    k=r[0];u=urldefrag(r[-1])[0].strip()
    if u in seen or stored(u).exists():continue
    assert urlsplit(u).scheme=='https' and urlsplit(u).hostname and not re.search(r'/((private|api|login|signup|register|account|admin|users|search|auth|purchase|billing)(/|$))',urlsplit(u).path,re.I),u
    seen.add(u)
    assert re.fullmatch('[A-Z][A-Z0-9]+',k)and u.startswith('https://'),(k,u)
    todo[hostname(u)].append((k,u))
  startNext=0
  while todo:
   if startNext>time.time():time.sleep(startNext-time.time())
   h=min(todo,key=lambda h:last[h]);k,u=todo[h].pop(0)
   if not todo[h]:del todo[h]
   if h in block:print('unavailable',h,k,flush=True);continue
   if last[h]>time.time():time.sleep(last[h]-time.time())
   guard=permit(h)
   if not guard:block.add(h);continue
   at=now()
   try:s,via,t,n=grab(client,u,k)
   except Exception as e:
    via='';t=str(e)[:102];s='blocked'if '403'in t else 'error';n=0
   release(guard,s)
   if s in ('403','401','451','429','blocked'):block.add(h)
   if s.startswith('5')or s=='error':
    fail[h]+=1
    if fail[h]>=3:block.add(h)
   else:fail[h]=0
   row=[at,key(u),k,u,s,via,t,n]
   save('log/requests.tsv',[row],True)
   print(k,key(u),s,n,t[:56],flush=True)
   last[h]=time.time()+9
   startNext=time.time()+3.35
   if s=='503':startNext+=5
if __name__=='__main__':fetch([arg for arg in sys.argv[1:]if arg!='--delayed']or ['start.tsv'],'--delayed'in sys.argv)
