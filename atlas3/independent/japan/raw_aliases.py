from plain import *
from match import norm
import difflib
cats='ASFER'
def eligible(c,r,n,agreement=False):
 b=500 if z in ('ky','os') else 600
 return (
 {'A':(4.1,0.5*b),'S':(4.2,.75*b),'R':(4.2,.75*b),'E':(4.3,.75*b),'F':(4.3,b)}[c][0]<=r and n>= {'A':(4.1,0.5*b),'S':(4.2,.75*b),'R':(4.2,.75*b),'E':(4.3,.75*b),'F':(4.3,b)}[c][1])
def forms(x):
 raw=[''.join(k for k in t if ord(k)<256 or k.isalnum()) for t in set(x.get('alt',[])+[x['name'],x.get('native','')])]
 common=r'(?:\b(?:the|of|tokyo|osaka|kyoto|ginza|restaurant|shibuya|shinjuku|temple|shrine|[a-z]*wagy[uū]|honten|main|store|shop|sushi|omakase|street|shinsaibashi|dotonbori|gion|sake|city|dining|house|[Ii]zakaya|[Ss]oba|kobe|beef|steak|[Jj]apan|park|district|museum|gallery|ky[oō]to|osaka|[a-z]*izakaya|station|cafe|roppongi|bar|namba|chinese|unagi|japanese|ginza)\b|神社|寺$|本店|大阪|東京|京都|[ -]+(?:store|branch)\b)'
 short=[re.sub(common,'',t,flags=re.I) for t in raw]
 return {n for n in [norm(t) for t in raw+short] if len(n)>=3}
def sim(t,u):
 if t==u:return 1
 if min(len(t),len(u))<=2:return 0
 if t in u or u in t:return .62+min(len(t),len(u))/max(len(t),len(u))*.35
 return difflib.SequenceMatcher(None,t,u).ratio()
def matchscore(xx,yy):
 return max((sim(x,y) for x in xx for y in yy),default=0)
def nums(x):
 m=re.search(r'(?:^|\s|,|区)(\d{1,4})[ 　]*(?:丁目|[Cc]home[-−‐]|[-−‐])(\d{1,4})(?:[ 　]*(?:番地?|号|[-−‐])(\d{1,4}))?',x.get('addr',''))
 return m.groups() if m else None
def src(x):return set(o['platform'] for o in x['obs'])
arr=[x for x in a.arr if x['g'] in cats and x['v']>=50 and x['r']>=3.75]
data={x['key']:(forms(x),nums(x),src(x)) for x in arr}
from collections import defaultdict
grid=defaultdict(set); inverse=defaultdict(set)
def point(x):
 lat,lon=a.pins[x['key']]
 if lat and lon:return int(lat/.002),int(lon/.0025)
def near(x,i):
 xy=point(x); candidates=set()
 if xy:
  for j in range(xy[0]-1,xy[0]+2):
   for g in range(xy[1]-1,xy[1]+2):candidates.update(grid.get((j,g),[]))
 for f in data[x['key']][0]: candidates.update(inverse[f])
 return sorted(u for u in candidates if u>i)
for j,t in enumerate(arr):
 if point(t):grid[point(t)].add(j)
 for f in data[t['key']][0]:inverse[f].add(j)
pairs=[]
for i,x in enumerate(arr):
 k=x['key']; b=x['g']; xx,nn,gp=data[k]
 for j in near(x,i):
  y=arr[j]
  l=y['key']; c=y['g']; yy,mm,gq=data[l]
  if not gp^gq or gp==gq: continue
  acc=k in p or l in p
  high=(eligible(b,x['r'],x['v']) or eligible(c,y['r'],y['v']))
  lead,second=(x,y) if x['v']>=y['v'] else (y,x)
  if not (acc or high or xx&yy):continue
  d0=loc(a.pins[k],a.pins[l]) if a.pins[k][0] and a.pins[l][0] else 99999
  if d0>180 and not xx&yy:continue
  score=matchscore(xx,yy)
  if d0>180 and d0<99999 and d0>500 and not ('A' in [b,c]):continue
  probable=bool(xx&yy) or score>=.69 or nn and mm==nn and score>.38 or d0<50 and score>=.51
  extra=(d0<=30 and b==c and high and lead['g'] in 'ASR')
  gate=bool(high and min(x['r'],y['r'])>=4.2 and min(x['v'],y['v'])>=100 and not acc)
  if not (probable or extra or gate and d0<24):continue
  if not acc and not gate and not xx&yy and score<.67: continue
  pairs.append([round(score,3),d0,str('K' if acc else '+' if gate else '~'),lead['key'],second['key'],lead['name'][:60],second['name'][:60],proof(lead),proof(second)])
pairs.sort(key=lambda r:(r[2],-r[0],r[1]))
with open(z+'.raw_aliases.tsv','w') as fh:
 for i,r in enumerate(pairs):
  print(i,*r,sep='\t',file=fh)
  if r[0]>.6 or r[2]=='+' or r[0]>=.4 and r[2]=='K':
   print(i,r[2],r[1],r[5][:25],r[6][:25],r[7][:16],r[8][:16])
print(len(pairs))
