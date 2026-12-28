import json, collections, sys, math, re
from pathlib import Path
from functools import lru_cache
root=Path(__file__).resolve().parent.parent
def load(p):return json.loads((root / p).read_text())
policy=load('common/policy.json')
cities='sh bj sz ty ky os sg tw hk'.split()
final={c:load(f'final/{c}.json') for c in cities}
vis={c:{r['key']:r for r in d['rows']} for c,d in final.items()}
@lru_cache
def candidates(c):
 return {p['key']:p for p in load(f'candidate/{c}.json')}
@lru_cache
def before():
 a=(root/'builds/Preview8c.html').read_text().split('<script id="data" type="application/json">')[1].split('</script>')[0]
 return json.loads(a)['cities']
def delta(c):
 old={r['key']:r for r in before()[c]['rows']};now=vis[c]
 new=[r for k,r in now.items() if k not in old]
 removed=[r for k,r in old.items() if k not in now]
 edits=[r for k,r in now.items() if k in old and (r['proof']!=old[k]['proof'] or r['grade']!=old[k]['grade'])]
 return new,removed,edits
def condensed(r):return '%s %s%s #%s %s %s %s %s (%.4f)'%(r['city'],r['group'],r['grade'],r['rank'],r['key'],r['name'],r['band'],','.join('%s %s/%s'%(p['type'],p['rating'],p['shown']) for p in r['proof']),r['avg'])
def report(r,verbose=False):
 print(condensed(r))
 if verbose:
  print(r['why'],r['note'],r.get('access') or '')
  print('Address',r['addr'],'at',r['lat'],r['lon'])
  k=r['key'];c=r['city']
  for p in candidates(c)[k]['obs']:
   print('	',*(p.get(x,'') for x in ['key','name','r','v','addr','lat','lon','status']))
def distance(r,t):
 return 111200*math.hypot(r['lat']-t['lat'],math.cos(math.radians(r['lat']))*(r['lon']-t['lon']))
def angle(r,t):
 return ('N','NE','E','SE','S','SW','W','NW','N')[round((math.degrees(math.atan2(math.cos(math.radians(r['lat']))*(t['lon']-r['lon']),t['lat']-r['lat']))%360)/45.)]
if __name__=='__main__':
 for c in cities:
  new,removed,edits=delta(c)
  print(c,'new',len(new),'removed',len(removed), 'edits',len(edits))
  for r in new:report(r,True)
  for r in removed:print('removed',condensed(r))
  for r in edits:print('edit',condensed(r))
  routes=final[c]['meta']['routes']
  for r in routes:
   if any(x['ids']==r['ids'] for x in before()[c]['meta']['routes']):continue
   print('route',r['title'],r['info'])
   v=[vis[c][k] for k in r['ids']]
   for i,p in enumerate(v):
    print('   ',p['name'],p['addr'],angle(p,v[i+1])+' '+str(round(distance(p,v[i+1])))+'m' if i+1<len(v) else'')
