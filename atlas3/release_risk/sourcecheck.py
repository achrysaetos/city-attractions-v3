from shadow import *
from collections import defaultdict
from itertools import chain
import gzip, csv
def wlinks(c):
 zrefs=defaultdict(dict)
 for p in sorted(chain((root.parent/f'atlas2/raw/wl/{c}').glob('*.json'),(root/'raw/ward').glob(f'{c}*.json'))):
  for row in load(p).get('rows',[]):
   if row.get('tripadvisorLocationId'):
    zrefs['t'+str(row['tripadvisorLocationId'])]['w'+str(row['id'])]=str(p.relative_to(root.parent))
 return zrefs
def data(c):
 if c in ('sh','bj','sz'):
  for x in load(f'china/desk/ta-{c}.json').values():
   for y in x.get('items',{}).values():yield y
 elif c in ('tw','hk','sg'):
  yield from load(f'islands/{c}.ta.json')
 else:
  yield from load(f'japan/{c}.indexes.json')
 for f in sorted((root.parent/f'atlas2/raw/ta/{c}').glob('*.json')):
  d=load(f)
  for row in d.get('rows',[]):
   if not row.get('id') or not row.get('rating'):continue
   yield dict(key='t'+str(row['id']),name=row['name'],r=row['rating'],v=row['numRatings'],listpage=d['url'],url=row['url'],date=d['accessed'][:10],kind='s',source='Tripadvisor',platform='t',lat=row.get('latitude'),lon=row.get('longitude'),addr=row.get('address') or '',cat=row.get('categories') or [])
def clean(s):
 return slug(re.sub(r'(?:\s+(?:Tokyo|Kyoto|Osaka|Taipei|Shanghai|Hong Kong|Singapore|Beijing|Shenzhen|Center|Centre|Walk|District|Heritage|Workshop|Gallery|Gardens|Garden|Temple|Museum|Mosque|Shrine|Shop|Flagship|Experience|Park|Tour))*(?:\s*[(（].{0,36}[）)])?$','',s,flags=re.I))
def latent(c):
 cand=candidates(c)
 listed={o['key'] for p in cand.values() for o in p['obs']}
 prior={o['key'] for o in load(f'archive/{c}.json')['records']}
 if (root/f'pool/{c}.out.json').exists():listed.update(z['key']for k,z,t in load(f'pool/{c}.out.json'))
 un={}
 for o in data(c):
  if o["key"][0] not in "jt" or not o.get("v") or not o.get("r") or o["key"] in prior or o["key"] in listed:continue
  if o['key'] in un and un[o['key']]['v']>o['v']:continue
  un[o['key']]={**o,'platform':o['key'][0]}
 return un
def matches(c,out):
 w=wlinks(c);v=vis[c];cand=candidates(c)
 aliases={o['key']:k for k,p in cand.items() for o in p['obs']}
 latent_rows=latent(c)
 exact=defaultdict(set); stem=defaultdict(set)
 namesets={}
 for k,p in cand.items():
  if p['g']=='X' or not p['lat']:continue
  terms=set(p['alt']+[v[k]['name'],v[k]['native']] if k in v else p['alt'])
  namesets[k]=terms
  for t in terms:
   if len(slug(t))>=2:exact[slug(t)].add(k)
   if len(clean(t))>=4:stem[clean(t)].add(k)
 for tk,t in latent_rows.items():
  if tk[0]=='t':
   kset={aliases[k] for k in w[tk] if k in aliases}
  else:kset=set()
  xs=exact.get(slug(t['name']),set());ss=stem.get(clean(t['name']),set())
  for pkey in sorted(kset|xs|ss):
   p=cand[pkey];g=p['g']
   if g=='X' or not p['lat'] or any(o['platform']==t['platform']for o in p['obs']):continue
   band=evaluate(c,g,p['obs']+[t]);status='lower' if pkey in v and not band else 'extra' if pkey in v else 'higher' if band and not p['band'] else 'other'
   basis='+'.join([name for name,arr in [('link',kset),('name',xs),('stem',ss)]if pkey in arr])
   if status=='other' and 'name'not in basis:continue
   print(c,status,basis,pkey,tk,v[pkey]['name']if pkey in v else p['name'],t['name'],p['r'],p['v'],t['r'],t['v'],p['band'],band,p['addr'],t.get('addr',''),next(iter(w[tk].values()),''),sep='\t',file=out)
if __name__=='__main__':
 with open('direct.tsv','w') as out:
  for c in cities:
   matches(c,out)
