"""Working comparison data. Discovery files and the draft are read-only."""
from pathlib import Path
from functools import lru_cache
from collections import Counter,defaultdict
import csv,hashlib,json,re,sys,unicodedata as ud
from datetime import datetime,timezone
home=Path(__file__).resolve().parent
root=home.parent
def stamp():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def filehash(p):return hashlib.sha256((home/p).read_bytes()).hexdigest()
def check():
 for f in ['ledger/frozen/bundle.sha256','ledger/paired.sha256']:
  for row in (home/f).read_text().splitlines():
   h,p=row.split()
   if 'frozen' in f:p='ledger/frozen/'+p
   assert filehash(p)==h
 assert filehash('ledger/frozen/bundle.sha256')=='97c1f7d30d611836e2e107b4590dc3b372689866e816a00894aafa72cf3ec9d4'
check()
def read(p):return json.loads((home/p).read_text())
def loadcsv(p):
 with (home/p).open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def rows(p):return [l.split('\t')for l in (home/p).read_text(encoding='utf-8-sig').splitlines()if l.strip()and not l.startswith('#')]if (home/p).exists()else []
def save(p,v): (home/p).write_text(json.dumps(v,separators=(',',':'),ensure_ascii=False))
def norm(v):return ''.join(c for c in ud.normalize('NFKD',str(v or '').casefold())if c.isalnum())
def load(p):return loadcsv('ledger/frozen/'+p+'.csv')
guides={g['guide']:g for g in load('articles')}
direct={k for k,g in guides.items()if g['layer']=='Guide'}
ms=load('mentions');byid={m['mention']:m for m in ms};flags=load('cautions')
draft=read('ledger/baseline-v3.json')
picked={x['key']:x for x in draft['rows']}
pool={x['key']:x for x in read('ledger/pool-v3.json')}
out=read('ledger/out-v3.json')
obs={v['key']:x['key']for x in pool.values()for v in x['obs']}
oalias={v['key']:k for k,v,*_ in out}
names={k:x['name']for k,x in {**pool,**picked}.items()}
seeds=rows('../china/sh.seeds.tsv')
challenges={int(i):(j,n)for i,j,n in rows('../china/sh.challenge.tsv')}
dc=rows('../china/sh.discovery.tsv')+rows('../staging/sh.discovery.tsv')
rejections={k:r for path in ('../china/sh.reject.tsv','../staging/sh.reject.tsv','../staging/sh.drop.tsv')for ks,r in rows(path)for k in ks.split()}
def short(s):return str(int(s[1:4]))+'.'+str(int(s[5:]))if '.' in s else str(int(s[1:]))
def long(s):
 a,_,b=str(s).lstrip('G').partition('.')
 return 'G'+a.zfill(3)+('.'+b.zfill(2)if b else'')
def summary(k,detail=False):
 x=pool[k];s=('*'if k in picked else '+'if x['band']else '-')+k+' '+names[k]+' '+str(x['r'])+'/'+str(x['v'])
 if detail:s+=' '+(x['native']or'')+' '+str(x['addr']or'')[:50]+' '+x['state']
 return s
def mentions(q):
 s=[m for m in ms if re.search(q,' '.join(m[k]for k in ['sourceName','searchName','detail']),re.I)]
 print(' | '.join(short(m['mention'])+' '+m['searchName']+' '+m['detail']for m in s))
def look(q,detail=True,n=20):
 k=[k for k,x in pool.items()if k in q.split()or re.search(q if not re.match(r'^[a-z]\d{3}',q) else r'^###',' '.join([names[k],x['native']or'',*x['alt']]),re.I)]
 for p in sorted(k,key=lambda u:-pool[u]['v'])[:n]:print(summary(p,detail))

