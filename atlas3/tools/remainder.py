"""Cross-check archived directory pages including rows not geocoded during the first harvest."""
from qc import *
from collections import Counter
from common.rule import evaluate
from pathlib import Path
def older(c):
 files=sorted((ROOT.parent/'atlas2'/'raw'/'top'/c).glob('*.json'))
 for f in files:
  z=rx(f)
  for x in z.get('rows',[]):
   if x.get('id')and x.get('r')and x.get('v')and x.get('name')and 'top-rated.online/'in x.get('url',''):
    yield dict(key='d'+str(x['id']),name=x['name'],cat=x.get('category',''),placeid=x.get('placeId',''),url=x['url'],listpage=z['url'],r=x['r'],v=x['v'],printed=x['printed'],date=z['accessed'][:10])
def fresh(c):
 for f in sorted(path for sub in ('links','directory','stores') for path in (ROOT/'raw'/sub).glob(c+'*.json')):
  z=rx(f)
  for x in z.get('rows',[]):
   if x.get('id')and x.get('r')and x.get('v')and x.get('name')and 'top-rated.online/'in x.get('url',''):
    yield dict(key='d'+str(x['id']),name=x['name'],cat=x.get('category',''),placeid=x.get('placeId',''),url=x['url'],listpage=z['url'],r=x['r'],v=x['v'],printed=x['printed'],date=z['accessed'][:10])
def more(c):
 a=Q(c);k0=rx('archive/'+c+'.json')['records']
 seen={z['key']for z in k0}|set(a.d)
 allids=set(v.get('placeid')for v in k0)|{v.get('placeid')for x in a.arr for v in x['obs']}
 r={}
 for x in [*older(c),*fresh(c)]:
  if x['key']in seen or x.get('placeid')and x['placeid']in allids:continue
  if not any(evaluate(c,g,[x])['band']for g in 'AFSRE'):continue
  r.setdefault(x['key'],x)
 return r
if __name__=='__main__':
 for c in sys.argv[1:]:
  r=more(c);print(c,len(r),Counter(x['cat']for x in r.values()).most_common(6))
  if r: print(' | '.join(x['name'][:25]for x in sorted(r.values(),key=lambda z:-z['v'])[:11]))

