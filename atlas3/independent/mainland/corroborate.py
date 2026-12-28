from selected import *
from sweep import dist
def naddr(a):
 a=rule.fold(a)
 nums=re.findall(r'(?<![0-9])(\d{2,4})(?:号|弄|hao|\s*[-/]?\s*[a-zA-Z])',a)
 return set(nums)-{'1000','2000','2025','2026'}
def show(c):
 d,k,id,dis,f,r,e,l=stage(c)
 for i,v in enumerate(d):
  z=v['key'];cat=l[z][1] if z in l else v['g'];obs=v['obs']
  if cat not in 'SFREA'or len(obs)<2:continue
  q=rule.evaluate(c,cat,obs)
  keynums=naddr(obs[0].get('addr',''))
  for j,a in enumerate(obs):
   if j==0:continue
   new=rule.evaluate(c,cat,obs[:j]+obs[j+1:])
   nums=naddr(a.get('addr',''))
   if not ((not q['band']and new['band'])or(q['band'] and z in l and keynums and nums and not keynums&nums)):continue
   print(c,i,z,cat+('+'if z in l else''),v['native']or v['name'],f"{q['q']:.2f}",obs[0].get('addr','')[:20],a['key'],a['name'][:15],a.get('addr','')[:32],int(dist(a,v))if a.get('lat')and v.get('lat')else'-')
if __name__=='__main__':
 for c in 'sh sz bj'.split():show(c)
