from dossiers import *
from public import paths
from collections import Counter
from matchbook import querydata
def verify(c):
 K=codes(c);Q=candidates(c);D={r['key']for r in Q.values() if r['state']=='Review'}
 P=rows(c+'.picks.tsv');R=rows(c+'.reject.tsv')
 sel={k for k,*rest in P}; dec={k for ks,reason in R for k in ks.split()}
 L,S,M,C,B=querydata(c)
 allkeys=set(L) | {o['key']for k,r in Q.items()for o in r['obs']} |{r['key'] for _,r,s in candidates(c,'outpool')}
 print(c,'admitted',len(P),Counter(p[1] for p in P),'grades',Counter(p[2] for p in P),'excluded',len(dec),'coverage',len(D))
 assert len(sel)<=500 and len(P)==len(sel);assert not sel&dec
 assert D==sel|dec, (D-sel-dec,sel-D,dec-D)
 for k,g,r,n,a,b,w,t,u in P:
  assert g==Q[k]['g']and g in 'ASFRE'and r in ['22','21','12']and all(x.strip()for x in [n,a,b,w,t])
  assert not re.search('[:;]',''.join([n,a,b,w,t]))
  assert w.endswith('.')and t.endswith('.'),(n,w,t)
  if u!='-':
   assert u.startswith('https://')
   mm,body=paths(u)
   if not body.exists() or json.loads(mm.read_text()).get('status')!=200:
    if u not in [x[2]for x in rows(c+'.shared',True)]:print('unverified',k,u)
 for f,m in [('discovery',6),('add',None),('pins',5),('challenge',3),('seeds',3),('types',2),('reject',2),('picks',9),('status',4),('rename',2)]:
  if m is None:continue
  data=rows(c+'.'+f+'.tsv',True)
  for i,l in enumerate(data):
   assert len(l)==m and all(x.strip()for x in l),(f,i,l)
   if f=='challenge':
    assert int(l[0])==i+1 and l[0] in S
    for k in l[1].split():assert k=='-'or k in L,(f,i,k)
   if f=='discovery':
    x=l[-1]
    for k in x.split():
     if k!='-' and k not in allkeys:print('discover missing key',k)
    assert re.fullmatch(r'\d{4}-\d{2}-\d{2}',l[3])
    if re.search('[:;]',l[4]):print('note',i,l[4][:80])
  if f=='challenge':assert len(data)==len(S)
 for g in 'ASFER':
  counts=Counter(p[2] for p in P if p[1]==g);print(g,dict(counts))
 if len(P)>100:
  for n in sorted([x for x,y in Counter(p[3] for p in P).items() if y>1]):print('dupe label',n)
if __name__=='__main__':verify(sys.argv[1])
