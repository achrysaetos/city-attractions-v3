from inspect_web import *
from pathlib import Path
from urllib.parse import urljoin, urldefrag
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
import itertools
def today():
 return str(datetime.now(timezone.utc).date())
def norm(t):return ' '.join(str(t).split())
def links(u):
 try:
  r,x,d=get(u)
  if x is None:return {'url':u,'failed':r.status_code}
  hrefs=[]
  for a in x.xpath('//a[@href]'):
   if not a.get('href') or a.get('href').startswith(('javascript:', 'mailto:', 'tel:', '#')): continue
   b=norm(' '.join(a.itertext()))
   if len(b)>150: b=b[:146]+'...'
   if len(b)<2:b=(a.get('title') or ' '.join(a.xpath('.//img/@alt'))).strip()
   pair=(urljoin(str(r.url),a.get('href')),b)
   if pair not in hrefs:hrefs.append(pair)
  return {'url':str(r.url),'title':' '.join(x.xpath('//title/text()')),'links':hrefs,'date':today()}
 except Exception as e:return {'url':u,'failed':repr(e)}
def read(u,pat=None,lim=2000):
 try:
  r,x,d=get(u)
  if x is None:return f'{u} {r.status_code}'
  ts=[norm(' '.join(t.itertext())) for t in x.xpath('//p|//h1|//h2|//h3|//h4|//h5|//td|//dt|//dd')]
  if pat: ts=[t for t in ts if re.search(pat,t,flags=re.I)]
  return f'{r.url} {today()} '+(' '.join(x.xpath('//title/text()')))+'\n'+('\n'.join(t for t in ts if t))[:lim]+'\n'
 except Exception as e:return f'{u} {repr(e)}'
def groupurls(us,delay):
 for u in us:
  yield u
  if delay:time.sleep(delay)
def index_urls(label,us,delay=0.65):
 p=Path('desk/'+label+'.json')
 ms=json.loads(p.read_text()) if p.exists() else {}
 n503=0
 for i,u in enumerate(groupurls([u for u in us if u not in ms or 'failed' in ms[u]],delay)):
  m=links(u); ms[u]=m
  print(i,u,m.get('title',m.get('failed')),len(m.get('links',[])),flush=True)
  p.write_text(json.dumps(ms,ensure_ascii=False))
  n503=(n503+1) if m.get('failed')==503 else 0
  if n503>=4:break
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('mode',choices=['index','read','links'])
 p.add_argument('label')
 p.add_argument('urls',nargs='*')
 p.add_argument('--delay',type=float,default=.65)
 p.add_argument('--pattern','-p',default='')
 p.add_argument('--limit','-l',type=int,default=2000)
 args=p.parse_args()
 if args.mode=='index':index_urls(args.label,args.urls,args.delay)
 if args.mode=='links':
  seen=set()
  for u,meta in json.loads(Path('desk/'+args.label+'.json').read_text()).items():
   for v,n in meta.get('links',[]):
    if v in seen or (args.pattern and not re.search(args.pattern,v+' '+n,flags=re.I)): continue
    seen.add(v);print(v,n)
 if args.mode=='read':
  for u in groupurls([args.label]+args.urls,args.delay):print(read(u,args.pattern,args.limit),flush=True)
