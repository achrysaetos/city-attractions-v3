from geom import *
from selected import *
norm=rule.norm
def tokens(names):
 terms=[]
 for x in names:
  if not x:continue
  x=x.split('（')[0].split('(')[0]
  x=re.sub(r'^(?:上海市?|北京市?|深圳市?|Shanghai |Beijing |Shenzhen )','',x,flags=re.I)
  x=re.sub(r'(?<=[馆店院宫])·',' ',x)
  y=norm(x)
  if len(y)>=3 and y not in set(terms):terms.append(y)
 return terms
def test(c):
 d,k,id,dis,f,r,e,l=stage(c)
 poi=geo(c)
 forward=defaultdict(list)
 lens=defaultdict(list)
 for x in poi:
  for a in x[3:5]:
   if not a:continue
   for token in tokens([a]):
    forward[token].append(x)
    for n in range(len(token)-2):lens[token[n:n+3]].append((token,x))
 for z,p in l.items():
  if z not in k:continue
  v=k[z]; terms=tokens(v['alt']+p[3:5]);seen=set();distances=[]
  for t in terms:
   for key,x in lens.get(t[:3],[]):
    if not(t==key or(t in key and len(t)>len(key)*.72)):continue
    if x[0]in seen:continue
    seen.add(x[0]);j=dist(v,{'lat':x[1],'lon':x[2]})
    distances.append((int(j),x))
  if not distances:continue
  a,b=min(distances)
  if a>=110 and a<=8000 and (p[1]in 'FRE' or (p[1]=='S'and a>=275)or(a>=1100)):
   print(c,id[z],z,p[1],p[4],a,b[0],b[3]or b[4])
if __name__=='__main__':
 for c in 'sh sz bj'.split():test(c)
