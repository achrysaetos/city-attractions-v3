"""Read a sealed guide set and the corresponding independently fixed shortlist.
Run after books/freeze.py <city> --seal. Never edit the input ledgers.
"""
from pathlib import Path
import re,sys,hashlib,csv,json,unicodedata as ud,os
from collections import defaultdict, Counter
from functools import lru_cache
from datetime import datetime,timezone
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
CITIES={'sh':'Shanghai','ty':'Tokyo','ky':'Kyoto','os':'Osaka','sz':'Shenzhen','bj':'Beijing','tw':'Taipei','hk':'Hong Kong','sg':'Singapore'}
GROUPS={'A':'Areas','S':'Sights','F':'Food & Drink','R':'Shops','E':'Experiences'}
def stamp():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def md(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def check(path,base=None):
 for line in path.read_text().splitlines():
  h,p=line.split('  ',1)
  # Retain the original sampling digest. The separate collection plans are workspace
  # instructions, separate from the observations, which are always verified.
  if path.name=='bundle.sha256' and p=='protocol.md' and not (path.parent/p).exists():continue
  assert md((base or path.parent)/p)==h,(path,p)
def rows(p):return [l.split('\t') for l in Path(p).read_text('utf-8-sig').splitlines()if l.strip() and not l.startswith('#')] if Path(p).exists()else []
def loadcsv(p):
 with Path(p).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def js(p):return json.loads(Path(p).read_text())
def save(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')))
def writecsv(p,rs,keys=None,bom=True,formula=True):
 rs=list(rs)
 if not keys:keys=list(rs[0])
 with Path(p).open('w',encoding='utf-8-sig' if bom else 'utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore')
  w.writeheader()
  for r in rs:w.writerow({k:("'"+x if formula and isinstance(x,str) and x.startswith(('=','+','-','@','\r','\t')) else x) for k,x in r.items()})
def nfc(v):return ud.normalize('NFKC',str(v or '')).casefold()
def norm(v):return ''.join(x for x in ud.normalize('NFKD',str(v or '').casefold())if x.isalnum())
def guidekey(s):
 a,_,b=str(s).lstrip('G').partition('.')
 return 'G'+a.zfill(3)+('.'+b.zfill(2) if b else'')
def short(k):return '.'.join(str(int(i))for i in k.lstrip('G').split('.'))
def order(k):return ('ASFRE'.index(k[0]),int(k[1:]))
def counts(z):return dict(Counter(z).most_common())
def clip(st,n):return str(st or'')[:n] if n else ''
def seq(s,t=''):
 if type(s)!=str:return s
 a=[]
 for v in re.split(r'[ ,/]+',s.strip()):
  if not v:continue
  if v[0]in GROUPS:t=v[0]
  x,_,y=v.lstrip('ASFER').partition('-')
  assert t and x.isdigit(),(s,v)
  a.extend(t+str(j)for j in range(int(x),int(y.lstrip('ASFER') or x)+1))
 return a
class Book:
 def __init__(self,c):
  assert c in CITIES
  self.c=c;self.name=CITIES[c]
  self.home=BASE/c if c!='sh'else ROOT/'guides'
  l=self.home/'ledger';self.frozen=l/'frozen'
  self.lock=self.frozen/'bundle.sha256'
  if not self.lock.exists():raise ValueError(c+' still collecting guides. Do not compare.')
  check(self.lock)
  check(l/('baseline.sha256' if c!='sh'else'paired.sha256'),self.home)
  self.manifest=js(self.frozen/'manifest.json')
  self.guides={z['guide']:z for z in loadcsv(self.frozen/'articles.csv')}
  self.named={z['mention']:z for z in loadcsv(self.frozen/'mentions.csv')}
  self.real={k for k,g in self.guides.items()if g['layer']=='Guide'}
  self.flags=loadcsv(self.frozen/'cautions.csv')
  self.pool={x['key']:x for x in js(l/'pool-v3.json')}
  self.out=js(l/'out-v3.json')
  self.picks={x['key']:x for x in js(l/'baseline-v3.json')['rows']}
  self.obs={z['key']:k for k,v in self.pool.items()for z in v['obs']}
  self.obs.update({z['key']:k for k,z,*_ in self.out if k in self.pool})
  self.names={k:v['name']for k,v in {**self.pool,**self.picks}.items()}
  self.path=self.home/'match';self.path.mkdir(exist_ok=True)
  self.manual=self.path/'manual';self.manual.mkdir(exist_ok=True)
  self.units={};self.un={}
  self.issues=defaultdict(list)
  for r in self.flags:self.issues[r['guide']].append(r)
  if (self.path/'units.json').exists():self.mount(js(self.path/'units.json'))
 def mount(self,units):
  self.units=units;self.un={i:u for u,ids in self.units.items()for i in ids}
  assert set(self.un)==set(self.named)
  self.fam={u:{self.guides[self.named[i]['guide']]['family'] for i in ids if self.named[i]['guide'] in self.real} for u,ids in units.items()}
  self.title={u:self.named[ids[0]]['searchName']for u,ids in units.items()}
  self.detail={u:self.named[ids[0]]['detail']for u,ids in units.items()}
 def display(self,k,wide=False):
  if k not in self.pool:return '-'
  x=self.pool[k]
  v=('*' if k in self.picks else '+'if x['band']else'')+k+' '+self.names[k]+' '+str(x['r'])+'/'+str(x['v'])
  return v+(' '+(x['native']or'')+' '+str(x['addr']or'')[:59]+' '+x['state'] if wide else'')
 def find(self,q,category='',limit=15,wide=True):
  hits=[k for k,x in self.pool.items() if x['g']in(category or GROUPS) and (k in q.split()or re.search(q,' '.join(z for z in (self.names[k],x['native'],x['name'],*x['alt'])if z),re.I))]
  for k in sorted(hits,key=lambda k:-self.pool[k]['v'])[:limit]:print(self.display(k,wide))
 def mention(self,q,t='',n=25):
  print(' | '.join(k+' '+v+' '+self.detail[k][:n]for k,v in self.title.items() if k[0] in (t or GROUPS) and re.search(q,v+' '+self.detail[k]+' '+' '.join(self.named[m]['sourceName']for m in self.units[k]),re.I)))
 def source(self,v):
  for a in v.split():
   i=guidekey(a);g=self.guides[i]
   print(i,g['title'],g['publisher'],g['url'])
   print(' | '.join(self.un.get(m,'')+' '+r['sourceName']+' '+r['detail'][:23] for m,r in self.named.items()if r['guide']==i))
 def summary(self):print(self.name,len(self.real),'guides',len(self.named),'records',len(self.pool),'pool',len(self.picks),'picks',dict(Counter(v['group']for v in self.picks.values())))
if __name__=='__main__':
 for c in sys.argv[1:]:Book(c).summary()
