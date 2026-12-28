from joined import *
from itertools import chain
def check(c,out):
 active=vis[c];ds=candidates(c)
 a={o['key']:k for k,r in ds.items()for o in r['obs']}
 name=defaultdict(set);place=defaultdict(set)
 for k,r in active.items():
  for s in [r['native'],r['name']]+ds[k]['alt']:
   for x in subnames(s):
    if len(norm(x))>1:name[norm(x)].add(k)
  if ds[k].get('placeid'):place[ds[k]['placeid']].add(k)
 for target,o,reason in load(f'candidate/{c}.out.json'):
  if reason=='Duplicate':continue
  found={k for x in subnames(o['name']) for k in name[norm(x)]}
  if target in active:found.add(target)
  if o.get('placeid'):found.update(place[o['placeid']])
  for k in found:
   p=ds[k];z=active[k]
   d=int(distance(z,o)) if o.get('lat') and o.get('lon') else -1
   if d>300 and not o.get('placeid')==p.get('placeid') and target!=k:continue
   if d>300 and not p.get('placeid'):continue
   print(c,reason,d,k,o['key'],z['name'],o['name'],o.get('status'),z['addr'],o.get('addr',''),(p.get('placeid')or'')==o.get('placeid'),sep='\t',file=out)
if __name__=='__main__':
 with open('outgoing.tsv','w')as f:
  for c in cities:check(c,f)
