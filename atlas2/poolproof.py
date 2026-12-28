"""Audit the full pool behind each published cutoff, with fixed candidate identities."""
from finish import *
from urllib.parse import urlsplit
from collections import Counter
def run(c):
 d=all_rows(c)
 raw=candidates(c,d)
 m=load(f'data/{c}_meta.json')
 pub=load(f'data/{c}_final.json')
 index={p['key']:p for p in pub}
 assert [x['key']for x in raw[:300]]==[x['key']for x in pub[:300]]
 assert len(raw)==m['pool']==len(set(x['key'] for x in raw))==len(set(x['url'] for x in raw))
 bykey={x['key']:[] for x in raw}
 keep=[]
 for w in range(41):
  order=rated(raw,w/100)
  for n,x in enumerate(order,1):
   bykey[x['key']].append(n)
  keep.append(sum((k['key']in index) and bool(index[k['key']]['rank']) for k in order[:300]))
  if w in [10,15,25,30]:assert keep[-1]==m['sens'][str(w/100)]
 backup=[]
 for x in raw:
  key=x['key']
  kind,approx,disp=extra_info(x)
  t=bykey[key]
  pubrow=index.get(key)
  if pubrow:
   assert pubrow['url']==x['url'] and pubrow['origin']==x['name']
   assert pubrow['reviews']==x['v'] and pubrow['rating']==x['r']
   assert (t[20] if t[20]<=300 else 0)==pubrow['rank']
  assert x['date']=='2026-12-26'
  assert x['name'] and isinstance(x['v'],int) and x['r']==round(x['r'],1)
  assert urlsplit(x['url']).netloc and x['url'].startswith('https://')
  assert qualifies(x,c)
  backup.append([c+'-'+key,m['city'],'Ranked' if t[20]<=300 else ('Additional' if pubrow else 'Research only'),
                 x['name'],f"{x['r']:.1f}",x['v'],disp,'Yes'if approx else 'No',f"{get_score(x):.10f}",
                 t[20],t[15],t[25],t[10],t[30],SOURCES[kind],x['url'],x['date']])
 dump(f'data/{c}_pool.json',dict(positions={k:bykey[k] for k in index},keep=keep,table=backup))
 print(m['city'], len(raw),len(index),Counter(x[2] for x in backup),keep[0::5],flush=True)
if __name__=='__main__':
 for code in 'sh ty ky os sz bj tw hk sg'.split():run(code)
