from sample import *
def verify(c,r):
 g=r['group']; b=policy['scales'][c]
 p=r['proof']; assert len(set(o['type'] for o in p))==len(p)
 top=sorted(p,key=lambda o:(-o['reviews'],o['key']))[0]
 n=top['reviews'];star=top['rating']
 valid=[o for o in p if o['reviews']>=100]
 assert (n,star)==(r['reviews'],r['rating'])
 q=sum(o['rating']*math.sqrt(o['reviews']) for o in p)/sum(math.sqrt(o['reviews']) for o in p)
 assert abs(q-r['avg'])<1e-11
 assert all(o['rating']>=3.5 and (o['rating']>=3.9 or 4*o['reviews']<n) for o in valid)
 m=sum(o['rating']>=policy['agreement'][g] for o in valid)
 bands=[]
 for tag,(floor,factor,head,limit) in policy['bands'][g].items():
  if n>=max(floor,b*factor) and star>=head and q+1e-12>=limit and (tag!='Agreement' or m>=2):bands.append(tag)
 assert r['bands']==bands and len(bands)>0
 floor=policy['floor'][g]
 adj=(n*q+320)/(n+80)
 score=45*max(0,min(1,(adj-floor)/(4.9-floor)))+45*min(1,math.log2(1+n/b)/6)+10*min(1,m/2.)
 assert round(score,8)==r['score']
 assert r['grade'] in ('22','12','21')
 k=r['key'];orig=candidates(c)[k]['obs']
 assert [(o['key'],o['r'],o['v']) for o in orig]==[(o['key'],o['rating'],o['reviews']) for o in p]
 assert len(p)==len(set(o['platform'] for o in orig))
 return (r['grade']!='22',-r['score'],-n,-q,k)
def coords(c,r,out):
 k=r['key']
 source=candidates(c)[k]
 for o in source['obs']:
  if o.get('lat') and o.get('lon') and distance(o,r)>dict(S=700,A=2000,E=300,F=65,R=65)[r['group']]:
   print(c,r['group'],int(distance(r,o)),k,r['name'],o['key'],o['name'],r['addr'],o.get('addr',''),r['pinnote'],sep='\t',file=out)
def alltests():
 printed=set();linked={}; figs=[]
 with open('distance.tsv','w') as out,open('adjacent.tsv','w') as near:
  for c in cities:
   s=[]; q=vis[c]; figs.append([c,len(q),len(final[c]['meta']['routes']),sum(len(r['proof']) for r in q.values())])
   for r in q.values():
    try:s.append(verify(c,r))
    except Exception:
     print(r['uid'],r['name'])
     raise
    for p in r['proof']:
     assert (p['type'],p['key']) not in printed
     printed.add((p['type'],p['key']))
     if p['url'] in linked:print('shared URL',r['uid'],linked[p['url']],p['url'])
     linked[p['url']]=r['uid']
    coords(c,r,out)
    for t in q.values():
     if t['rank']>r['rank'] and distance(r,t)<(175 if r['group']==t['group'] else 70):
      print(c,r['group']+t['group'],int(distance(r,t)),r['key'],r['name'],t['key'],t['name'],sep='\t',file=near)
   assert len(q)<=500 and s==sorted(s)
   assert [r['rank']for r in q.values()]==list(range(1,len(q)+1))
   assert [r['evidenceRank'] for r in sorted(q.values(),key=lambda r:(-r['score'],-r['reviews'],-r['avg'],r['key']))]==list(range(1,len(q)+1))
   for g in 'ASFRE':
    v=[r['cr'] for r in q.values() if r['group']==g]
    assert v==list(range(1,len(v)+1))
   for i,trip in enumerate(final[c]['meta']['routes'],0):
    ids=trip['ids']
    assert 1<len(ids)==len(set(ids))
    assert all(i in q[x]['walks'] for x in ids)
  print(*figs,'total', [sum(f[i]for f in figs) for i in range(1,4)])
if __name__=='__main__':alltests()
