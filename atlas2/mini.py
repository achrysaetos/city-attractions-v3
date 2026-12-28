"""Small offline maps. All cartography from OpenStreetMap, ODbL."""
import sys
sys.path.insert(0,'packages')
import shapely
from shapely import box,LineString,Polygon,STRtree
from pathlib import Path
from math import hypot,cos,sin,radians,pi
import json,functools,re
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.pdfmetrics import stringWidth
from unidecode import unidecode
LAY=['land','park','water','river','rail','major','main','mid','small','district','street']
@functools.lru_cache(1)
def decode(c):
 stream=iter(Path('tiles/'+c+'.bin').read_bytes())
 def u():
  out=0;sh=0
  while True:
   z=next(stream);out|=(z&127)<<sh;sh+=7
   if z<128:return out
 def signed():
  a=u();return -(a//2)-1 if a&1 else a//2
 polys={}
 for layer in LAY:
  features=[]
  for j in range(u()):
   rings=[]
   for b in range(u()):
    x=y=0;p=[]
    for k in range(u()):
     x+=signed();y+=signed()
     p.append((x/50000,y/50000))
    rings.append(p)
   if layer in ('land','park','water'):
    if len(rings[0])>=3:features.append(Polygon(rings[0],rings[1:]))
   else:
    for l in rings:
     if len(l)>1:features.append(LineString(l))
  if features:polys[layer]=(features,STRtree(features))
 assert next(stream,None)==None
 return polys,json.load(open('geo/'+c+'-stations.json')),json.load(open('tiles/'+c+'.labels'))
def coords(c,items,w,h,ch):
 xs=[q['lon'] for q in items];ys=[q['lat'] for q in items]
 lo=(max(xs)+min(xs))/2;la=(max(ys)+min(ys))/2
 mx=111195*cos(radians(la));my=111195
 extent=max((max(xs)-min(xs))*mx,(max(ys)-min(ys))*my*(w-64)/(h-66))
 width=max((4900 if ch else 480),extent*w/(w-64))
 if ch:width*=1.04
 return lo,la,mx,my,width
def shown(ca,c,items,x0,y0,w,h,ch=False):
 atlas,stations,names=decode(c)
 lo,la,mx,my,width=coords(c,items,w,h,ch)
 s=w/width;fx=s*mx;fy=s*my
 rect=(lo-(w/2+4)/fx,la-(h/2+4)/fy,lo+(w/2+4)/fx,la+(h/2+4)/fy)
 query=box(*rect)
 def proj(lon,lat):return w/2+(lon-lo)*fx,h/2+(lat-la)*fy
 ca.saveState();ca.translate(x0,y0)
 def fill(t):ca.setFillColor(HexColor('#'+t))
 def ink(t):ca.setStrokeColor(HexColor('#'+t))
 def stroke(t,wd):ink(t);ca.setLineWidth(wd)
 def dot(x,y,r,col,outline=None,d=1.5):
  fill(col)
  if outline:stroke(outline,d)
  ca.circle(x,y,r,fill=1,stroke=int(bool(outline)))
 def line(x1,y1,x2,y2,t,wd):
  stroke(t,wd);ca.line(x1,y1,x2,y2)
 def boxfill(x,y,b,z,t):
  fill(t);ca.rect(x,y,b,z,stroke=0,fill=1)
 def txt(x,y,text,sz,cl,f='InkBold'):
  fill(cl);ca.setFont(f,sz);ca.drawCentredString(x,y,text)
 clip=ca.beginPath();clip.rect(0,0,w,h)
 ca.clipPath(clip,stroke=0,fill=0)
 ca.setLineJoin(1);ca.setLineCap(1)
 water='A5CED1';park='C6DABB';land='EDEBE1'
 boxfill(0,0,w,h,water if 'land' in atlas else land)
 def paths(layer,close):
  if layer not in atlas:return []
  features,tree=atlas[layer]
  out=[]
  for n in sorted(tree.query(query)):
   p=features[n]
   if close and p.area*fx*fy<1.5: continue
   try:g=shapely.clip_by_rect(p,*rect)
   except Exception:continue
   if g.is_empty:continue
   if not close and g.length*fx<1.8:continue
   if width>4300:g=g.simplify(.55/fx,preserve_topology=False)
   for o in shapely.get_parts(g):
    if o.is_empty:continue
    if close:
     if o.geom_type!='Polygon':continue
     ls=[o.exterior]+list(o.interiors)
    else:
     if o.geom_type!='LineString':continue
     ls=[o]
    cmds=[]
    for r in ls:
     vals=[proj(v[0],v[1]) for v in r.coords]
     for j,(x,y) in enumerate(vals):
      cmds.append('%.1f %.1f %s'%(x,y,'l' if j else 'm'))
     if close:cmds.append('h')
    out.append(' '.join(cmds))
  return out
 for layer,color in [('land',land),('park',park),('water',water)]:
  shapes=paths(layer,True)
  if not shapes:continue
  fill(color)
  # OSM polygons may overlap. Fill each separately, applying even/odd to its holes.
  ca.addLiteral('\n'.join(i+' f*' for i in shapes))
 for layer,color,wd,lim in (('river',water,1.1,87000),('street','FFFEFA',.75,5200),('small','FEFDF8',1.05,6600),('mid','FEFDF8',1.15,10300),('main','FFFFFF',1.75,40500),('major','FFFFFF',2.25,280000),('rail','B2AAA0',.55,65000)):
  if width>lim:continue
  shapes=paths(layer,False)
  if not shapes:continue
  z='\n'.join(shapes)+' S'
  wt=wd*max(.36,min(1.35,(3600/width)**.44))
  if layer in ('main','major') or layer=='mid' and width<5200:
   stroke('D3CFC2',wt+.67);ca.addLiteral(z)
  if layer=='rail':ca.setDash(2,1)
  stroke(color,wt);ca.addLiteral(z)
  ca.setDash()
 pins=[proj(p['lon'],p['lat']) for p in items]
 br='134643';ac='B84120';paper='FFFEFB'
 avoid=[(0,0,91,24),(w-31,h-41,w,h)]
 def good(a,b,l,r,add=False,d=1):
  if a<4 or b<4 or l>w-4 or r>h-4:return False
  ok=not any(a<i[2]+d and b<i[3]+d and l>i[0]-d and r>i[1]-d for i in avoid)
  if add and ok:avoid.append((a,b,l,r))
  return ok
 centers=[]
 R=11.2
 crowd=False
 for i,(x,y) in sorted(enumerate(pins),key=lambda t:sum(hypot(t[1][0]-xx,t[1][1]-yy)<2*R+2 for xx,yy in pins),reverse=True):
  def cost(xy):
   a,b=xy;d=hypot(a-x,b-y);f=d
   if a<15 or b<15 or a>w-15 or b>h-15:return 1000+d
   if not good(a-12,b-12,a+12,b+12):f+=340
   for j,u,v in centers:
    gap=hypot(u-a,v-b)
    if gap<2*R+3:f+=520+(2*R+3-gap)*3
   for j,(u,v) in enumerate(pins):
    if i==j:continue
    gap=hypot(u-a,v-b)
    if gap<2*R+3:f+=(2*R+3-gap)*1.32
   return f
  options=[(x,y)]+[(x+rad*cos(j*pi/12),y+rad*sin(j*pi/12)) for rad in (5,9,13,17,21,25,29,34,39,45) for j in range(24)]
  pos=min(options,key=cost)
  a,b=pos;centers.append((i,a,b))
  avoid.append((a-R-1,b-R-1,a+R+1,b+R+1))
  if hypot(x-a,y-b)>5:avoid.append((x-2.5,y-2.5,x+2.5,y+2.5))
  if cost(pos)>950 and (a<=0 or b<=0):raise ValueError(('pin',i,x,y,a,b))
 centers.sort()
 for n,(i,a,b) in enumerate(centers):
  for j,u,v in centers[n+1:]:assert hypot(u-a,v-b)>=2*R+1,(c,i,j,items[i]['name'])
 if not ch:
  for ((x,y),(xx,yy)) in zip(pins,pins[1:]):
   count=1+int(hypot(xx-x,yy-y)/14)
   for q in range(1,count):
    a=x+(xx-x)*q/count;b=y+(yy-y)*q/count
    avoid.append((a-3,b-3,a+3,b+3))
  for color,wd in [(paper,4),(ac,2.2)]:
   if color==ac:ca.setDash(.8,4.5)
   stroke(color,wd)
   ca.lines([(a,b,x,y) for (a,b),(x,y) in zip(pins,pins[1:])]);ca.setDash()
 # Accurate OSM rail anchors, plus selectively spaced administrative names.
 hits=[]
 for lat,lon,label,*_ in stations:
  x,y=proj(lon,lat)
  if not (6<x<w-6 and 6<y<h-6):continue
  dist=min(hypot(x-a,y-b) for a,b in pins)
  hits.append((dist,x,y,label))
 if ch:
  for label,lat,lon,size in sorted(names,key=lambda v:-v[-1]):
   x,y=proj(lon,lat)
   label=re.sub(' County$| City$','',label).upper()
   if any(ord(i)>253 for i in label):label=unidecode(label)
   size=8.1
   ln=stringWidth(label,'InkBold',size)/2
   if good(x-ln-6,y-7,x+ln+6,y+7,True,1):txt(x,y-2.8,label,size,'688075')
 used=set()
 if width<23000:
  for _,x,y,label in sorted(hits):
   if any(ord(k)>0x263 for k in label):label=unidecode(label)
   if not label or len(label)>29 or label in used or not good(x-3,y-3,x+3,y+3,False,2):continue
   fs=8.1 if ch else 9.0
   length=stringWidth(label,'InkSemibold',fs)
   for offX,offY in [(6,0),(-length-6,0),(-length/2,12),(-length/2,-12)]:
    a=x+offX;b=y+offY
    if not good(a-1.6,b-6,a+length+1.6,b+6,False,1.4):continue
    avoid.append((a-5,b-10,a+length+5,b+10));used.add(label)
    boxfill(a-1.7,b-5.3,length+3.4,10.5,'FBFAF5')
    dot(x,y,2.45,paper,'496575',1.05)
    txt(a+length/2,b-3.05,label,fs,'435F6E','InkSemibold')
    avoid.append((x-6,y-6,x+6,y+6))
    break
   if len(used)>=(6 if ch else 8):break
 if not ch and width<=5800:
  hits=[];boundaries=set()
  for lat,lon,angle,length,kind,title in json.load(open('tiles/'+c+'.roads')):
   x,y=proj(lon,lat)
   if not(6<x<w-6 and 6<y<h-6):continue
   if len(title)>28 or any(ord(a)>255 for a in title):continue
   fs=7.65;twid=stringWidth(title,'InkSemibold',fs)
   if length*s<twid*.79 or twid<9:continue
   ang=radians(angle);k=abs(cos(ang));v=abs(sin(ang))
   half=twid/2+2;dx=half*k+5*v;dy=half*v+5*k
   hits.append((kind,-length,x,y,angle,dx,dy,title,half))
  for _,__,x,y,angle,dx,dy,title,half in sorted(hits):
   if len(boundaries)>=(5 if width<3000 else 4):break
   if title in boundaries or not good(x-dx-3,y-dy-3,x+dx+3,y+dy+3,False,3):continue
   boundaries.add(title);avoid.append((x-dx-14,y-dy-15,x+dx+14,y+dy+15))
   ca.saveState();ca.translate(x,y);ca.rotate(-angle)
   boxfill(-half,-4.9,2*half,9.8,'FEFDF7')
   txt(0,-2.55,title,7.65,'73756D','InkSemibold')
   ca.restoreState()
 for i,a,b in centers:
  x,y=pins[i]
  if hypot(a-x,b-y)>=9:
   line(a,b,x,y,paper,2.5);line(a,b,x,y,br,.85);dot(x,y,2.5,br,paper,.9)
 for i,a,b in centers:
  dot(a,b,R,br if ch else ac,paper,1.8)
  txt(a,b-4,chr(65+i) if ch else str(i+1),11.4,paper)
  if ch:ca.linkRect('Outing '+str(i+1),c+'r'+str(i),Rect=(a-13,b-13,a+13,b+13),relative=1,thickness=0)
  else:ca.linkURL(items[i]['amap'] or items[i]['maps'],(a-13,b-13,a+13,b+13),relative=1,thickness=0)
 # The scale is calculated at the middle latitude of the view.
 bar=max(k for k in [5,10,20,25,50,100,150,200,250,500,1000,2000,3000,5000,10000,15000,20000,30000,50000,100000,200000] if k*s<57)
 n=bar*s;t=str(bar)+' m' if bar<1000 else str(bar//1000)+' km'
 tw=max(n,stringWidth(t,'InkBold',8.5)+5)
 x=8+(tw-n)/2
 boxfill(4,3,tw+8,20,paper)
 txt(8+tw/2,12.5,t,8.5,br)
 for j in [0,n]:line(x+j,7,x+j,10,br,.9)
 line(x,7,x+n,7,br,.9)
 a,b=w-16,h-21
 dot(a,b+2,12,paper)
 txt(a,b+5,'N',7.8,br)
 pl=ca.beginPath();pl.moveTo(a,b+3);pl.lineTo(a+4.5,b-7);pl.lineTo(a,b-5);pl.lineTo(a-4.5,b-7);pl.close()
 fill(br);ca.drawPath(pl,stroke=0,fill=1)
 ca.restoreState()
 return [len(used),round(width),[(i,round(hypot(a-pins[i][0],b-pins[i][1]))) for i,a,b in centers if hypot(a-pins[i][0],b-pins[i][1])>11]]

