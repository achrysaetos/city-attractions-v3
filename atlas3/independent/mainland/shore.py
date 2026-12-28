from selected import *
from sweep import dist
def inside(pt,coords):
 x,y=pt
 return sum(1 for (a,b),(c,d) in zip(coords,coords[1:]+coords[:1]) if (b>y)!=(d>y) and x<a+(c-a)*(y-b)/(d-b))%2==1
def nearest(pt,coords):
 x,y=pt;R=math.cos(y*math.pi/180); best=(1e15,None)
 for (a,b),(c,d)in zip(coords,coords[1:]+coords[:1]):
  du=(c-a)*R;dv=d-b;ds=du**2+dv**2
  t=max(0,min(1,((x-a)*R*du+(y-b)*dv)/(ds or 1)))
  q=a+t*(c-a);w=b+t*(d-b)
  best=min(best,(int(111195*math.hypot((q-x)*R,w-y)),(q,w)))
 return best
def markers(c):
 d,k,id,dis,f,r,e,l=stage(c)
 data=json.loads((root/'common'/'geo'/f'{c}-mul.json').read_text())
 stations=json.loads((root/'common'/'geo'/f'{c}-stations.json').read_text())
 markers={z:[v['lon'],v['lat']]for z,v in k.items()if z in l}
 for line in e.get('pins',[]):
  if line[0]in l:markers[line[0]]=[float(line[2]),float(line[1])]
 for t,out,holes,cn,en,num in data:
  if t!='water':continue
  xmin,ymin=map(min,zip(*out));xmax,ymax=map(max,zip(*out))
  for z,pt in markers.items():
   x,y=pt
   if x>xmax or y>ymax or x<xmin or y<ymin or not inside(pt,out) or any(inside(pt,h)for h in holes):continue
   near=min(nearest(pt,h)for h in [out]+holes)
   print(c,id.get(z),z,l[z][4],'water',cn,num,near)
 for z,(x,y)in markers.items():
  p=l[z]
  for a,b,name,st,local in stations:
   if not name or not re.search('(?<![a-z])'+re.escape(name.lower())+'(?: .{1,12})? station',p[7].lower()):continue
   metres=int(dist({'lat':a,'lon':b},{'lat':y,'lon':x}))
   if metres>700:print(c,z,p[4],name,metres,st)
if __name__=='__main__':
 for c in 'sh sz bj'.split():markers(c)
