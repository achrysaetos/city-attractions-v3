"""Deterministic secondary review of less prominent, unresolved guide leads.
Freeze eligible name groups, then review 10 per topic (or all if fewer).
A group is a text and topic unit, not a real-world destination. This small,
stratified diagnostic is never used to infer a percentage missed in a city.
"""
from reconcile import *
def assess(b,seal=False,n=10):
 path=b.path/'leftovers.json'
 digest=md(b.lock)
 def rnd(u):return hashlib.sha256((digest+'::'+u).encode()).hexdigest()
 if path.exists():
  old=js(path)
  assert old['digest']==digest
  opts=old['eligible']
 elif seal:
  opts={u:b.rel[u] for u,v in b.units.items()if b.rel[u] in '-?' and sum(b.named[i]['guide'] in b.real for i in v)==1}
  save(path,dict(when=stamp(),digest=digest,eligible=opts))
 else:raise ValueError(b.c+' sample not sealed')
 out=rows(b.path/'sample.tsv')
 checks={r[0]:r[1:]for r in out}
 assert len(checks)==len(out)
 draws={}
 for g in GROUPS:
  a=sorted((u for u in opts if u[0]==g),key=rnd)
  for v in a[:n]:
   i=next(i for i in b.units[v]if b.named[i]['guide']in b.real)
   k,why=checks.get(v,['',''])
   assert not why or (k=='-' or k in b.pool or k.startswith('+')),(b.c,v,k,why)
   draws[v]=dict(v=v,mention=i,source=b.named[i]['guide'],family=b.guides[b.named[i]['guide']]['family'],n=len(a),state=opts[v],k=k,why=why)
 assert set(checks)<=set(draws)
 return draws
def look(b,topics='',verbose=False):
 qs=assess(b)
 for v,obj in qs.items():
  if topics and v[0]not in topics:continue
  m=b.named[obj['mention']]
  z=b.key[v]
  lead=m['searchName']
  if m['sourceName'].casefold()!=lead.casefold():lead+=' / '+m['sourceName']
  print(v,lead[:64]+(' @'+m['detail'][:29] if m['detail'] else''),('→'+b.display(z)[:40] if z in b.pool else ''),obj['why']if verbose else'')
if __name__=='__main__':
 for c in sys.argv[1:]:
  if c not in CITIES:continue
  b=Review(c);qs=assess(b,'--seal'in sys.argv);print(c,'reviewed',sum(bool(x['why'])for x in qs.values()),'of',len(qs),'eligible',dict((v[0],x['n'])for v,x in qs.items()))
  if '--show'in sys.argv:look(b,verbose='--full'in sys.argv)

