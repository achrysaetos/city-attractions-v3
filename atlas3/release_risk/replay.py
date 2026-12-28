"""Recompute ratings on the frozen builds, then test the proposed joins separately."""
from sample import *
import csv
from verify import verify
from shadow import evaluate
def build(version):
 s=(root/'builds'/('Preview'+version+'.html')).read_text()
 return json.loads(s.split('<script id="data" type="application/json">')[1].split('</script>')[0])['cities']
def ids(d):return {(c,r['key']):r for c in cities for r in d[c]['rows']}
def test(d):
 n=0;w=0
 observed=set()
 for c in cities:
  order=[]
  for r in d[c]['rows']:
   xs=r['proof'];assert len(set(x['type']for x in xs))==len(xs)
   vs=[dict(key=x['key'],platform=x['type'],v=x['reviews'],r=x['rating'])for x in xs]
   g=r['group'];k=r['key']
   assert evaluate(c,g,vs)==r['band'],(c,k)
   primary=sorted(vs,key=lambda o:(-o['v'],o['key']))[0]
   assert (r['reviews'],r['rating'])==(primary['v'],primary['r'])
   q=sum(x['r']*math.sqrt(x['v'])for x in vs)/sum(math.sqrt(x['v'])for x in vs)
   assert abs(q-r['avg'])<1e-11
   for p in xs:
    assert (p['type'],p['key'])not in observed
    observed.add((p['type'],p['key']))
   f=policy['floor'][g];b=policy['scales'][c];N=r['reviews']
   m=sum(x['v']>=100 and x['r']>=policy['agreement'][g]for x in vs)
   adj=(q*N+320)/(N+80)
   val=45*max(0,min(1,(adj-f)/(4.9-f)))+45*min(1,math.log2(1+N/b)/6)+10*min(1,m/2)
   assert round(val,8)==r['score']
   order.append((r['grade']!='22',-r['score'],-N,-q,k))
   assert len(order)==r['rank']
   n+=1
  assert order==sorted(order) and len(order)<=500
  refs={r['key']:r for r in d[c]['rows']}
  for i,t in enumerate(d[c]['meta']['routes']):
   assert len(t['ids'])==len(set(t['ids']))>=2 and all(i in refs[k]['walks']for k in t['ids'])
   w+=1
 return n,w,len(observed)
def trial(name):
 d=ids(build(name))
 for x in csv.DictReader(open('final-ledger.tsv'),delimiter='\t'):
  c=x['city'];k=x['target'];t=x['secondary'];r=d.get((c,k))
  src=x['source_file']
  if src=='join':
   ob={p['key']:p for p in load(f'archive/{c}.json')['records']}
   z=ob[t]
  else:
   z=next(v for v in json.loads(Path(f'{c}.{src}.json').read_text())if v['key']==t and v['joint']==k)
  assert (z['r'],z['v'])==(float(x['stars']),int(x['reviews']))
  if r:
   vs=[dict(key=y['key'],platform=y['type'],r=y['rating'],v=y['reviews'])for y in r['proof']];g=r['group'];was=r['band']
  else:
   assert c=='sg' and k=='w441548'
   g='F';vs=[ob[k]];was='Below'
  assert z['platform']not in {v['platform']for v in vs}
  vs.append(z);now=evaluate(c,g,vs)or'Below'
  q=sum(p['r']*math.sqrt(p['v'])for p in vs)/sum(math.sqrt(p['v'])for p in vs)
  assert abs(q-float(x['combined']))<1e-9 and now==x['new_band']
  if now!=was:print('proposed',c,k,t,was,'to',now,round(q,8))
if __name__=='__main__':
 a=build('8c');b=build('9a');d=build('9c')
 print('Version, visits, outings, distinct observations')
 for name,source in [('8c',a),('9a',b),('9c',d)]:print(name,*test(source))
 av,bv,dv=map(ids,[a,b,d])
 print('8c to 9a new',len(bv.keys()-av.keys()),'removed',len(av.keys()-bv.keys()))
 print('9a to 9c removed',sorted(bv.keys()-dv.keys()))
 trial('9c')
