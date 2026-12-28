from joined import *
def match(c,out):
 v=vis[c];ds=candidates(c);names=defaultdict(set)
 for k,r in ds.items():
  if not r['lat']or r['g']=='X':continue
  letters=r['alt']+([v[k]['native'],v[k]['name']] if k in v else [])
  for token in letters:
   for t in subnames(token):
    if len(norm(t))>=3:names[norm(t)].add(k)
 for t,x in ds.items():
  if x['lat']:continue
  for k in {k for s in x['alt']for z in subnames(s)for k in names[norm(z)]}:
   p=ds[k]
   if set(o['platform']for o in x['obs'])<=set(o['platform']for o in p['obs']):continue
   now=evaluate(c,p['g'],p['obs']+x['obs'])
   state='lose' if k in v and not now else 'gain'if not x['band'] and not p['band']and now else'held' if k in v else''
   if not state:continue
   print(c,state,k,t,p['name'],x['name'],p['addr'],x['addr'],t,p['r'],p['v'],x['r'],x['v'],sep='\t',file=out)
if __name__=='__main__':
 with open('withoutpins.tsv','w')as f:
  for c in cities:match(c,f)
