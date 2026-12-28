"""Public tourism and municipal guide pages, for optional planning links."""
import re,httpx,lxml.html,sys,time,hashlib,json
from datetime import datetime, timezone
from urllib.parse import urljoin,urlsplit
from pathlib import Path
root=Path('raw/tourism')
root.mkdir(exist_ok=True)
homes={'sz':'https://www.sz.gov.cn/en_szgov/','sh':'https://english.shanghai.gov.cn/','bj':'https://english.beijing.gov.cn/','tw':'https://eng.taiwan.net.tw/','tp':'https://www.travel.taipei/en','sze':'https://www.eyeshenzhen.com/','visitbj':'https://english.visitbeijing.com.cn/'}
homes.update({'meetsh':'https://www.meet-in-shanghai.net/en/','tcgsh':'https://www.travelchinaguide.com/attraction/shanghai/','tcgbj':'https://www.travelchinaguide.com/attraction/beijing/','tcgsz':'https://www.travelchinaguide.com/cityguides/guangdong/shenzhen/sight.htm','tcgcn':'https://www.travelchinaguide.com/robots.txt','bhbj':'https://www.beijingtourism.com/','enbj':'https://english.beijing.gov.cn/travellinginbeijing/','chinaorg':'https://www.visitchina.cn/'})
homes['tcgsz2']='https://www.travelchinaguide.com/attraction/guangdong/shenzhen/'
def match(t,rgx):
 return re.search(rgx,t,re.I)
def row(h):
 return root/(hashlib.sha256(h.encode()).hexdigest()[:22]+'.json')
def loadurl(h,get=False):
 p=row(h)
 if p.exists():return json.loads(p.read_text())
 if not get:return None
 out={'url':h,'links':[]}
 try:
  if not re.fullmatch('[a-z0-9.\\-]+',urlsplit(h).netloc):raise ValueError()
  res=httpx.get(h,follow_redirects=True,timeout=14)
  out['status']=res.status_code
  if res.status_code==200 and len(res.content)<3000000:
   out['dest']=str(res.url)
   t=lxml.html.fromstring(res.text)
   for k in t.xpath('//style|//script|//noscript|//iframe|//svg'):k.drop_tree()
   out['title']=' '.join(' '.join(t.xpath('//title/text()')).split())[:122]
   out['intro']=' '.join(' '.join(t.itertext()).split())[:195]
   seen=set()
   for a in t.xpath('//a[@href]'):
    u=urljoin(str(res.url),a.get('href')).replace('http://','https://').split('#')[0]
    if not u.startswith('https://')or u in seen or u==h or len(u)>242:continue
    lab=' '.join((' '.join(a.itertext()) or a.get('title')or'').split())[:75]
    if len(lab)<3:lab=(a.get('title')or'')[:69]
    if not lab:lab=' '.join(a.xpath('.//img/@alt'))[:65]
    out['links'].append([lab,u])
    seen.add(u)
 except Exception as e:out['status']=type(e).__name__
 out['asof']=str(datetime.now(timezone.utc))[:10]
 p.write_text(json.dumps(out,ensure_ascii=False))
 print(out.get('status'),h,len(out['links']),out.get('title','')[:62],flush=True)
 return out
def argurl(s):
 if s in homes:return homes[s]
 if ':'in s and 'https://'not in s:
  a,i=s.rsplit(':',1);return loadurl(argurl(a))['links'][int(i)][1]
 return s
def ls(places,pat='.*',n=64):
 for s in places:
  a=loadurl(argurl(s))
  if not a:continue
  print(s,a.get('title',''),a.get('dest',a.get('status')))
  done=0
  for i,(lab,u)in enumerate(a['links']):
   if not match(lab+' '+u,pat):continue
   print(s+':'+str(i),lab[:39],u.split('/',3)[-1][-48:]);done+=1
   if done>=n:break
def grab(ll):
 old={}
 for s in ll:
  url=argurl(s);host=urlsplit(url).hostname
  if row(url).exists():continue
  wait=max(1.8,old.get(host,0)+5.2-time.time())
  if old:time.sleep(wait)
  loadurl(url,True)
  old[host]=time.time()
if __name__=='__main__':
 if sys.argv[1]=='+':grab(sys.argv[2:] or homes.keys())
 else:ls(sys.argv[1].split(','),sys.argv[2]if len(sys.argv)>2 else '.*',int(sys.argv[3])if len(sys.argv)>3 else 64)
