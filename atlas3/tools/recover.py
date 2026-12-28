"""Revisit overlooked venue cards in independent city and ward directory pages."""
from public import *
from remainder import older,fresh
from opportunities import data
import os
path=root/'independent/recover'
path.mkdir(parents=True,exist_ok=True)
def harvest():
 f=Client(6.0)
 todo=path/'queue.tsv'; index={}
 for c in ['ty','ky','os','sg','hk','tw','bj','sz','sh']:
  seen={}
  for x in [*older(c),*fresh(c)]:seen.setdefault(x['key'],dict(x,id=int(x['key'][1:]),city=c,catpage=x['listpage'],category=x['cat'],placeId=x.get('placeid','')))
  for i,x in data(c).items():seen['d'+str(i)]=x
  index[c]=seen
 done=set()
 while True:
  keys=[(c,k)for a in todo.read_text().splitlines()if a.strip() for c,*ks in [a.split()]for k in ks if (c,k) not in done]
  if not keys:break
  c,k=keys[0];done.add((c,k));x=index[c].get(k)
  if not x:print('Not available',c,k,flush=True);continue
  assert x['city']==c and k=='d'+str(x['id'])
  target=path/(c+'-'+k+'.json')
  locs=[root/('raw/place/'+c+'_'+k[1:]+'.json'),root.parent/'atlas2'/'raw/top'/c/'poi'/(k[1:]+'.json')]
  for p in locs:
   if p.exists()and read(p).get('record',{}).get('latitude'):
    write(target,read(p));break
  write(path/(c+'-'+k+'.original.json'),x)
  out=f.get(x['url'],target,detail)
  z=out.get('record')or{}
  print(c,k,x['name'][:33],x['r'],x['v'],'->',z.get('r'),z.get('printed'),z.get('closed'),z.get('website','')or'',flush=True)
  if f.blocks:break
if __name__=='__main__':harvest()
