from pathlib import Path
from urllib.parse import urljoin,urlsplit
import csv,json,hashlib,re,gzip,sys,unicodedata as U
from collections import defaultdict,Counter
from functools import lru_cache
from lxml import html
BASE=Path(__file__).resolve().parents[2]
CC=('ky','os')
def trim(v):return ' '.join(str(v or '').split())
def norm(v):return re.sub(r'[^a-z0-9一-龥ぁ-ヿ]','',U.normalize('NFKD',v).lower())
def jp(u):
 k=hashlib.sha256(u.encode()).hexdigest()[:20]
 return BASE/'japan'/'public'/(k+'.html.gz')
def meta(u):
 p=jp(u).with_suffix('').with_suffix('.meta')
 if p.exists():return json.loads(p.read_text())
 return {}
def bfile(c,u):
 k=hashlib.sha256(u.encode()).hexdigest()[:12];return BASE/'books'/c/'downloads'/(k+'.html.gz')
def data(c,name):
 return list(csv.DictReader((BASE/'books'/c/'ledger'/'frozen'/(name+'.csv')).open(encoding='utf-8-sig')))
short={};evi={};issues={};articles={};already={}
for c in CC:
 short[c]={r['key']:r for r in json.load((BASE/'final'/(c+'.json')).open())['rows']}
 issues[c]=data(c,'cautions')
 articles[c]={z['guide']:z for z in data(c,'articles')}
 already[c]={z[0]:z[1:] for z in csv.reader((BASE/'staging'/(c+'.access.tsv')).open(),delimiter='\t')}
 evi[c]=defaultdict(dict)
 for k,r in short[c].items():
  if r.get('site'): evi[c][k][r['site']]='selected site'
 for f in [BASE/'japan'/(c+'.discovery.tsv'),BASE/'staging'/(c+'.discovery.tsv')]:
  for row in csv.reader(f.open(),delimiter='\t'):
   if len(row)!=6:continue
   g,t,u,dt,p,keys=row
   for k in keys.split():
    if k in short[c]:evi[c][k][u]=p
 for k,(_,u,p)in already[c].items():
  if k in short[c]:evi[c][k][u]=p
def local(u):
 return Path('public')/(hashlib.sha256(u.encode()).hexdigest()[:20]+'.html.gz')
def path(c,u):
 for f in [jp(u),bfile(c,u),local(u)]:
  if f.is_file():return f
@lru_cache(None)
def tree(c,u):
 f=path(c,u)
 if f:
  s=gzip.open(f,'rt',encoding='utf-8').read()
  x=html.fromstring(re.sub(r'<\?xml[^>]+\?>','',s[:500])+s[500:])
  for y in x.xpath('//script|//noscript|//iframe|//style|//svg|//form|//textarea|//input|//object|//video|//audio|//*[@id="comments"]'):
   if y.getparent()is not None:y.drop_tree()
  return x
def body(c,u):
 x=tree(c,u)
 return trim(' '.join(x.itertext())) if x is not None else ''
def links(c,u,rx='.',limit=45):
 x=tree(c,u);out={}
 if x is not None:
  for n in x.xpath('//a[@href]'):
   z=urljoin(u,n.get('href')).split('#')[0]
   if not z.startswith('https://')or urlsplit(z).hostname!=urlsplit(u).hostname:continue
   t=trim(' '.join(n.itertext()))
   if re.search(rx,z+' '+t,re.I):out[z]=t or out.get(z,'')
 for z,t in list(out.items())[:limit]:print(('+' if path(c,z)else '-'),z,t[:72])
def fr(s,rx,b=14,a=48,n=3):
 out=[];end=0
 for m in re.finditer(rx,s,re.I):
  if m.start()<end:continue
  out.append(s[max(0,m.start()-b):m.end()+a]);end=m.end()+a
  if len(out)>=n:break
 return ' | '.join(out)
def status(c,groups='ARFES'):
 for k,r in short[c].items():
  if r['group']not in groups:continue
  ss=evi[c][k];q=[z for z in ss if path(c,z)]
  print(k,r['native'],len(q),len(ss),' '.join(z.split('/')[2]for z in ss if z and z.startswith('http'))[:84])
def extracts(c,rx,groups='ARFES',b=13,a=52,n=2):
 for k,r in short[c].items():
  if r['group']not in groups:continue
  for u in evi[c][k]:
   p=fr(body(c,u),rx,b,a,n)
   if p:print(k,r['native'],p)
def detail(c,kk,rx='.',b=18,a=45,n=2,showlinks=''):
 for k in kk.split():
  r=short[c][k]
  print(k,r['native'],r['note'])
  for u,v in evi[c][k].items():
   print(u,v[:190])
   if path(c,u):print(fr(body(c,u),rx,b,a,n))
   if showlinks:links(c,u,showlinks)
def warnings(c):
 found=set()
 for q in issues[c]:
  z=norm(q['name'])
  for k,r in short[c].items():
   a,b=norm(r['native']),norm(r['name'])
   if not any(len(t)>1 and (t in z or z in t)for t in [a,b]):continue
   if (k,q['reason'])in found:continue
   found.add((k,q['reason'])); print(k,q['guide'],q['name'][:20],q['reason'][:92])
def ref(u):
 f=BASE/'raw'/'references'/(hashlib.sha1(u.encode()).hexdigest()[:15]+'.json')
 if f.exists():return json.load(f.open())
 return {}
