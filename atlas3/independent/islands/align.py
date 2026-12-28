from small import *
from match import ntext
from difflib import SequenceMatcher
from collections import defaultdict
import unicodedata
class Geo:
 step=0.004
 def __init__(self,c):
  self.c=c;self.q=Q(c);self.r=fr(c)
  self.box=defaultdict(list)
  for block in (self.q.poi,self.q.entry,self.q.cross):
   for x in block:
    y,z=round(x[1]/self.step),round(x[2]/self.step)
    self.box[y,z].append(x)
 def nearby(self,k,d=500,types=()):
  lat,lon=self.q.pins[k] if type(k)==str else k
  y,z=round(lat/self.step),round(lon/self.step)
  r=int(d/300)+1
  return sorted((v,x)for a in range(y-r,y+r+1)for b in range(z-r,z+r+1)for x in self.box.get((a,b),[])if ((not types or x[5]in types)and(v:=loc([lat,lon],x[1:3]))<=d))
 def places(self,i,d=400,rx='.',types=(),n=7):
  k=self.r[i][0]if type(i)==int else i; a=self.q.d[k]
  print(i,k,self.q.pins[k],a['name'])
  nearby=[(dist,x)for dist,x in self.nearby(k,d,types)if re.search(rx,' '.join(x[3:]),re.I)]
  for dist,x in nearby[:n]:print(dist,x[0],*x[1:4],x[5],x[6])
 def compare(self,dist=420):
  c=self.c;q=self.q
  norm=lambda x:ntext(''.join(ch for ch in unicodedata.normalize('NFKD',x.lower()) if unicodedata.category(ch)!='Mn'))
  out=[]
  for i,r in enumerate(self.r[1:],1):
   k=r[0];a=q.d[k]
   s0=[a['name'],a['native'],*a['alt'],*r[3:5],*[o['name']for o in a['obs']]]
   names={norm(s)for orig in s0 if orig for s in [orig,re.split('[,，/（(]',orig)[0]]if len(norm(s))>=2}
   cand=[];corr=[];cross=[];entr=[];descr=[]
   for d,x in self.nearby(k,dist):
    if x[5]=='Junction':cross.append(f'{d} {x[0]} {x[3]}');continue
    if x[5]in ['Rail','Entry','Gate','Dock','Trail']:
     if x[3]or x[4]or d<=100:entr.append(f'{d} {x[0]} {x[5]} {x[3]} {x[6]}')
     continue
    if x[5]in ['Bus','Info']:continue
    st=x[3]or x[4]
    if not st:continue
    ms=[norm(s)for s in x[3:5]if s and len(norm(s))>=2]
    points=0
    for s in names:
     for t in ms:
      if s==t:v=1
      elif s in t or t in s:v=.74+.22*min(len(s),len(t))/max(len(s),len(t))
      elif len(s)>3 and len(t)>3 and len(set(s)&set(t))>min(len(s),len(t))*.38:v=.92*SequenceMatcher(None,s,t).ratio()
      else:continue
      points=max(points,v)
    if d<=42 and len(descr)<2:descr.append(f'{d} {x[0]} {st}')
    if points<.52:continue
    score=points-.00037*d
    val=[round(score,3),d,x[0],st,x[5]+' '+x[6]]
    cand.append(val)
   cand.sort(reverse=True)
   parts=[' '.join(map(str,y))for y in cand[:3]]
   out.append((i,k,r[1],r[3],parts[0] if parts else '-',parts[1]if len(parts)>1 else '-',' | '.join(descr),' | '.join(cross[:2]),' | '.join(entr[:3])))
  write(c+'.geo',out)
def showgeo(c,ids='',mode='all',cols=(4,),lim=58):
 rows=tsv(c+'.geo')
 for r in rows:
  n,k,g,name,a,b,d,e,f=r
  if ids and int(n) not in seq(ids):continue
  ok=a!='-'
  if mode=='remote' and(not ok or int(a.split()[1])<=48):continue
  if mode=='miss' and ok:continue
  if mode=='match' and not ok:continue
  print(n,name[:26],' | '.join(r[i][:lim]for i in cols))
if __name__=='__main__':exec(sys.argv[1])
