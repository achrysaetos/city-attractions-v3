"""Unresolved cross-platform contradictions. Recalculate gates without joining or changing any source."""
from shadow import *
from collections import defaultdict
from itertools import combinations,product
def norm(n):return slug(re.sub(r'(?i:\b(?:singapore|tokyo|kyoto|taipei|hong kong|osaka|the|at|in|station|beijing|shenzhen|shanghai|restaurant|bar|museum|palace|temple|mosque|garden|island|park|heritage|museum|market|centre|center|shop|store|experience|district|village|gallery|mall|road|street|building|flower|shrine|avenue|plaza|beach|hall|house|square|mall|hotel|castle|craft|arts?|national|memorial|view|tour|bridge|house|food|observation|main|river|cafe|coffee|tours|garden|chinese|club|city|seafood|tower|noodles?|history|no|iii|east|west|north|south|chinatown|little india|asakusa|shinjuku|harajuku|shibuya|ginza|tokyo|akihabara|nihonbashi|ueno|deluxe|food|centre|main|hongkong|japanese|ramen|sushi)\b|日本|東京|京都|大阪|上海|臺北|台北|北京|深圳|香港|博物館|美術館|神社|公園|ミュージアム|神社|本店|神宫|公园|博物馆|美术馆|国立|夜市)','',n))
def subnames(t):
 yield t
 yield re.split(r'[,，(（·|:]',t)[0]
 yield re.sub(r'\s+(?:in|at|on|by)\s+.+$','',t,flags=re.I)
def pairs(c,out):
 v=vis[c];cand=candidates(c);seen=set();vals=defaultdict(set);grid=defaultdict(set);post=defaultdict(set)
 keys=[k for k,r in cand.items()if r['g']!='X'and r['lat']]
 names={k:{norm(y)for n in cand[k]['alt']+([v[k]['name'],v[k]['native']] if k in v else [])for y in subnames(n)}-{''}for k in keys}
 for k in keys:
  p=cand[k];u,t=int(p['lat']*800),int(p['lon']*800)
  near={k2 for x,y in product(range(u-1,u+2),range(t-1,t+2))for k2 in grid[(x,y)]}
  grid[(u,t)].add(k)
  if c=='sg':
   for pc in re.findall(r'(?<!\d)(\d{6})(?!\d)',p['addr']):near.update(post[pc]);post[pc].add(k)
  for n in names[k]:
   if len(n)>2 and len(vals[n])<12:near.update(vals[n]);vals[n].add(k)
  for k2 in near:
   x=k;y=k2
   if (y in v,bool(cand[y]['band']),cand[y]['v'])>(x in v,bool(cand[x]['band']),cand[x]['v']):x,y=y,x
   a,b=cand[x],cand[y]
   if a['band'] and x not in v:continue
   if {o['platform']for o in a['obs']}=={o['platform']for o in b['obs']}:continue
   prox=int(distance(a,b));match=names[x]&names[y]
   if prox>155 and not match:continue
   if a['g']!=b['g']and ('F' in [a['g'],b['g']])and not match:continue
   now=evaluate(c,a['g'],a['obs']+b['obs'])
   if x in v and not now:state='lose'
   elif x not in v and now:state='gain'
   elif x in v and match:state='held'
   else:continue
   print(c,state,prox,a['g']+b['g'],x,y,a['name'],b['name'],str(match)if match else'-',a['r'],a['v'],b['r'],b['v'],a['addr'],b['addr'],sep='\t',file=out)
if __name__=='__main__':
 with open('joined.tsv','w')as f:
  for c in ('sg','ty','hk','tw','os','ky','sh','bj','sz'):pairs(c,f);f.flush()
