"""Match venue observations by source ID across the Chinese-language archive and inspect high-regret gaps."""
from pathlib import Path
import json,sys,math,re,itertools,csv
from collections import defaultdict,Counter
here=Path(__file__).resolve().parent
base=here.parents[1]
sys.path.insert(0,str(base))
from common.rule import *
def cached(c):
 old=base.parent/'atlas2/raw'
 for plat,folder in [('c','ct'),('w','wl'),('d','top'),('t','ta')]:
  for f in sorted((old/folder/c).rglob('*.json')):
   z=read(f)
   if not isinstance(z,dict):continue
   vals=list(z.get('rows',[]))+list(z.get('more',[]))+sum((r for r in z.get('related',{}).values()),[])+[z.get('record')]
   for o in vals:
    if not o or not isinstance(o,dict):continue
    url=o.get('detailUrl') or o.get('url')or z.get('source')
    if not url: continue
    src=z.get('source')
    label=o.get('name') or o.get('poiName') or ''
    if not label:continue
    key=plat+str(o.get('id') or o.get('poiId')or'')
    result={'key':key,'name':label,'url':url,'listpage':src,'date':z.get('accessed','')[:10],'pid':o.get('placeId')or'','kind':o.get('kind')or'', 'address':o.get('address') or '', 'category':o.get('category')or'','source':str(f.relative_to(base.parent))}
    for k,r,n in [(key,o.get('commentScore')or o.get('r')or o.get('rating'),o.get('commentCount')or o.get('v')or o.get('numRatings')),('t'+str(o.get('tripadvisorLocationId') or''),o.get('tripadvisorRating'),o.get('tripadvisorNumRatings'))]:
     if r and n and len(k)>1 and float(r)>=1 and float(r)<=5 and int(n)>0:yield {**result,'r':float(r),'v':int(n),'key':k,'pid': result['pid']if k[0]in'wd'else''}
class Gap:
 def __init__(self,c):
  self.c=c
  self.pool={o['key']:o for o in read(base/f'candidate/{c}.json')}
  self.obs={o['key']:k for k,x in self.pool.items() for o in x['obs']}
  self.replace={o['placeid']:o['key'] for k,x in self.pool.items() for o in x['obs'] if o.get('placeid')}
  self.dropped={o['key']:(o,why)for k,o,why in read(base/f'candidate/{c}.out.json')}
  self.final={o['key']:o for o in read(base/f'final/{c}.json')['rows']}
  self.rejected={k:zz[-1]for p in [base/'china',base/'staging']for suffix in ['reject','drop']for kk,*zz in tsv(p/f'{c}.{suffix}.tsv')for k in kk.split() if zz}
 def gaps(self):
  best={};self.buckets=defaultdict(list)
  for o in cached(self.c):
   k=o['key']
   if o['pid'] in self.replace:k=self.replace[o['pid']]
   if k in self.dropped:continue
   self.buckets[k].append(o)
   if k not in best or best[k]['v']<o['v']:best[k]=o
  new=[o for k,o in best.items()if k not in self.obs]
  return sorted(new,key=lambda o:-o['v'])
 def inspect(self,k):
  x=self.pool[k]
  return ' '.join([x['g'],k,x['native']or x['name'],x['area']or'?',str(round(x['q'],3)),','.join(f"{o['key']}({o['r']}/{o['v']})"for o in x['obs']),self.rejected.get(k,'')[:142]])
if __name__=='__main__':
 for c in sys.argv[1:] or ['sz','bj','sh']:
  a=Gap(c)
  q=a.gaps()
  print(c,len(q),Counter(o['key'][0]for o in q if o['v']>=100))
  for o in q:
   if o['v']<100 or o['r']<4.1:continue
   if re.search(r'/(38|hongkong38|macao39)/|hotel|酒店|香港|澳[門门]|廣州|广州|杭州|天津|廊坊|苏州|萬豪|Holiday Inn|宾馆|convention centre|宾館',o['name']+' '+o['category']+' '+o['url'],re.I):continue
   print(o['key'],o['name'],o['r'],o['v'],o['category'],o['source'])
