from decide import *
from math import cos,pi,sqrt
def dist(x,y):
 return round(sqrt(((x['lat']-y['lat'])*111100)**2+((x['lon']-y['lon'])*111100*cos(pi*x['lat']/180))**2))
def pairs(c,cats,minv=10,radius=60,others=False):
 d=pool(c)
 p=[x for x in names(c,cats,partial=False) if (others or not x['key'] in keys(c,'reject'))]
 f=[x for x in d if x.get('lat') and x['v']>=minv and x['g'] in cats]
 seen=set()
 for x in p:
  col=[]
  for y in f:
   if x['key']==y['key'] or abs(y['lat']-x['lat'])>.003 or abs(y['lon']-x['lon'])>.004:continue
   delta=dist(x,y)
   if delta>radius:continue
   if (y['key'],x['key']) in seen:continue
   if all(o['platform']=='c' for o in x['obs']+y['obs']):continue
   seen.add((x['key'],y['key']))
   col.append((delta,y['key']+' '+(y['native'] or y['name'])[:26]+' '+str(y['r'])+'·'+str(y['v'])))
  if col: print(x['key'],(x['native'] or x['name'])[:24],' / ',' '.join(str(delta)+'m '+k for delta,k in sorted(col)))
if __name__=='__main__':
 a=sys.argv
 pairs(a[1],a[2],*[int(i) for i in a[3:]])
