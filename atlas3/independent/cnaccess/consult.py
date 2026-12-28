from pathlib import Path
import csv,json,re,unicodedata as ud,gzip
from collections import Counter,defaultdict
from functools import lru_cache
from lxml import html
base=Path(__file__).resolve().parents[2]
cities=('bj','sh','sz')
def loaded(p):return json.loads((base/p).read_text())
def tsv(p):
 p=base/p
 return [x.split('\t') for x in p.read_text().splitlines() if x.strip()] if p.is_file() else []
def tab(p):return list(csv.DictReader((base/p).read_text(encoding='utf-8-sig').splitlines()))
def book(c):return base/('guides'if c=='sh'else f'books/{c}')
def frozen(c,n):return tab(book(c)/'ledger/frozen'/f'{n}.csv')
@lru_cache(None)
def final(c):return loaded(f'final/{c}.json')['rows']
@lru_cache(None)
def pool(c):return {x['key']:x for x in loaded(f'candidate/{c}.json')}
@lru_cache(None)
def archive(c):return loaded(f'archive/{c}.json')['records']
@lru_cache(None)
def ac(c):return {k[0]:k[1:]for k in tsv(f'staging/{c}.access.tsv')}
@lru_cache(None)
def guide(c):return {int(x['guide'][1:]):x for x in frozen(c,'articles')}
@lru_cache(None)
def doc(c,n):
 k=guide(c)[n]['localPageKey']
 p=book(c)/'downloads'/(k+'.html.gz')
 return html.fromstring(gzip.open(p,'rt',encoding='utf-8').read())
def st(e):return ' '.join(' '.join(e.itertext()).split())
def text(c,n):return st(doc(c,n))
def frag(t,p,b=16,a=47,l=489):return ' | '.join(t[max(x.start()-b,0):x.end()+a] for x in re.finditer(p,t,re.I))[:l]
def brief(c,pat='',rows=None,fields='key name native',maxl=97,cl=''):
 for x in (rows or final(c)):
  if cl and x['group']not in cl:continue
  if pat and not re.search(pat,' '.join(str(x.get(k,''))for k in 'key name native addr note tag'.split()),re.I):continue
  print(x.get('rank',''),x.get('group',''),('+'if x['key']in ac(c)else ' '),' '.join(str(x.get(k,''))for k in fields.split())[:maxl])
def details(c,ids,fields='note addr',obs=True):
 if isinstance(ids,str):ids=[int(z)if z.isdigit()else z for z in ids.split()]
 for x in final(c):
  if x['rank']not in ids and x['key']not in ids:continue
  a=pool(c)[x['key']];print(x['rank'],x['key'],x['name'],x['native']); print(' '.join(str(x.get(f,''))for f in fields.split()))
  if x['key']in ac(c): print('existing:',ac(c)[x['key']][0],ac(c)[x['key']][-1])
  if obs:
   print(' / '.join((z.get('native')or z.get('name',''))+' '+(z.get('status')or '')+' '+(z.get('addr')or '')for z in a['obs'])[:375])
def issues(c,pat=''):
 for x in frozen(c,'cautions'):
  if pat and not re.search(pat,x['name']+' '+x['reason'],re.I):continue
  print(x['guide'],x['name'][:34],x['reason'][:80])
@lru_cache(None)
def public(c):return loaded(f'china/desk/detail-{c}.json')
def notices(c,all=False):
 for x in final(c):
  if not all and x['key']in ac(c):continue
  for h in pool(c)[x['key']]['obs']:
   z=public(c).get(h['key'])
   if z:yield x,z
def show_n(c,p='',size=150,all=False):
 for x,z in notices(c,all):
  q=z.get('notice')or''
  if not q or p and not re.search(p,q):continue
  print(x['rank'],x['key'],x['native'][:13],q[:size])
def linked(c,a,b,size=117,span=150,lim=21,src='',idx_start=0,lang=''):
 n=0;seen=set()
 for i,g in sorted(guide(c).items(),key=lambda pair:pair[1].get('modified')or pair[1].get('published')or'',reverse=True):
  if i<idx_start or src and not re.search(src,g['url'],re.I) or lang and not g.get('language','').startswith(lang): continue
  t=text(c,i)
  for m in re.finditer(a,t,re.I):
   q=t[max(0,m.start()-span):m.end()+span]
   h=re.search(b,q,re.I)
   if not h:continue
   ss=q[max(h.start()-27,0):h.end()+size-28]
   if ss in seen:continue
   print(i,g.get('publisher','')[:12],g.get('published','')or g.get('modified',''),m[0],ss);seen.add(ss);n+=1
   break
  if n>=lim:break
@lru_cache(None)
def archival(c,n):
 q=tsv(book(c)/'log/requests.tsv')[n-1]; assert q[4]=='ok'
 k=q[1];p=book(c)/'downloads'/(k+'.html.gz')
 return html.fromstring(gzip.open(p,'rt',encoding='utf-8').read())
@lru_cache(None)
def reasons(c):
 res=defaultdict(list)
 for d in ['staging','china']:
  for f in ['reject','drop','why']:
   for row in tsv(f'{d}/{c}.{f}.tsv'):
    for key in row[0].split():res[key].append(row[-1])
 return res
def outsiders(c,patt,only=True,info=161):
 selected={x['key']for x in final(c)}
 for k,x in pool(c).items():
  if k in selected or only and not x['band']or not re.search(patt,' '.join(x['alt']+[x['name'],x['native']]),re.I):continue
  print(k,x['g'],(x['native']or x['name'])[:24],x['r'],x['v'],x['state'],x['band'],x['allowed'],' | '.join(reasons(c)[k])[:info])
