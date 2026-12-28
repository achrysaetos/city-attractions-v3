"""Small OSM locator maps in vector form. No itinerary traces cross unverified ground."""
from layout import *
import math
from collections import defaultdict

LAYERS=('land','park','water','river','rail','major','main','mid','small','district','street')
LAND='ECEADF'
PARK='C6DAC2'
WATER='A8CFD6'
ROAD='FFFEF8'
CURB='CBCBBF'
LABEL='405852'

@lru_cache(maxsize=2)
def decode(c):
    """Read the atlas's delta-coded WGS84 geometry. District polygons are unused."""
    source=ROOT/'tiles'/(c+'.bin')
    buf=source.read_bytes()
    i=0
    def uint():
        nonlocal i
        ans=0;shift=0
        while True:
            b=buf[i]; i+=1
            ans|=(b&127)<<shift
            if b<=127:return ans
            shift+=7
    def signed():
        q=uint()
        return (q>>1)^-(q&1)
    result={}
    for layer in LAYERS:
        items=[]
        for j in range(uint()):
            rings=[]
            for _ in range(uint()):
                x=y=0; pts=[]
                for z in range(uint()):
                    x+=signed(); y+=signed()
                    pts.append((x/50000,y/50000))
                rings.append(pts)
            if layer!='district':
                xs,ys=zip(*(p for ring in rings for p in ring))
                items.append((min(xs),min(ys),max(xs),max(ys),rings))
        result[layer]=items
    assert i==len(buf)
    return result

@lru_cache(maxsize=12)
def roads(c):
    return json.loads((ROOT/'tiles'/f'{c}.roads').read_text())
@lru_cache(maxsize=12)
def stations(c):
    return {r[3]:r for r in json.loads((LEGACY/'geo'/f'{c}-stations.json').read_text())}
@lru_cache(maxsize=1)
def towers():
    # Public landmark names in the same December OSM extract used by City Atlas.
    found={q[4]:q[:5]for q in json.loads((LEGACY/'geo/bj-poi.json').read_text()) if
        q[4] in ('Tower 6','Zhengguantai Pass') and 40.43<q[1]<40.433 and 116.56<q[2]<116.567}
    return found

ST={
 3:['n9381941590'],4:['n5306477814'],5:['n241896099'],6:['n7791591076','n7791605886'],
 7:[],8:['n6565091981'],9:['n7811929025','n346685291'],10:['n7893338377'],
 11:['n9310728711','n9061469964'],12:['n9062180233'],
 13:['n3369459837','w988860257'],14:[],
 15:['n1940469232'],16:['n3812564394'],
 17:['w248794172'],18:['w248789530'],19:['w743599219','w298087579'],20:['w743622459']
}
# Spatial guide labels use atlas station points or explicitly credited landmark nodes.
def extras(p):
    out=[]
    for key in ST[p.page]:
        lat,lon,label,*_=stations(p.city)[key]
        out.append((lat,lon,label.replace("'",'’'),True))
    if p.page==14:
        for label in ['Tower 6','Zhengguantai Pass']:
            _,lat,lon,*_=towers()[label]
            out.append((lat,lon,label.removesuffix(' Pass'),False))
    if p.page==5:
        # n8401582600 and w87250190 in the same OSM point extract.
        out.extend([(35.659205,139.701125,'Hachiko Exit',False),
                    (35.658649,139.699633,'Mark City East',False)])
    if p.page==9:out.append((34.703801,135.492598,'Umekita Park',False)) # w1147393995
    if p.page==12:out.append((22.547624,113.877834,'Bay Opera',False)) # w777460301
    if p.page==15:out.append((25.031828,121.529786,'Yongkang Park',False)) # w55259184
    return out

def clip_polygon(poly,rect):
    # Keep path coordinates reasonable even for a tiny city-centre viewport.
    for axis,level,sign in ((0,rect[0],1),(1,rect[1],1),(0,rect[2],-1),(1,rect[3],-1)):
        if not poly:break
        out=[]
        a=poly[-1]
        prev=(a[axis]-level)*sign>=0
        for b in poly:
            cur=(b[axis]-level)*sign>=0
            if cur!=prev:
                k=(level-a[axis])/(b[axis]-a[axis])
                pt=(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k)
                out.append(pt)
            if cur:out.append(b)
            a=b;prev=cur
        poly=out
    return poly

def overlap(a,b,spacing=0):
    return (a[0]<b[2]+spacing and a[2]>b[0]-spacing and a[1]<b[3]+spacing and a[3]>b[1]-spacing)
def box(x,y,r):
    return (x-r,y-r,x+r,y+r)

class View:
    def __init__(self,city,x,t,w,h,points,margin=18,focus=None):
        self.city=city;self.x=x;self.t=t;self.w=w;self.h=h
        self.frame=(x,t,x+w,t+h)
        if focus:
            self.lat,self.lon,radius=focus
            self.z=min(w,h)/(2*radius)
        else:
            lat,lon=zip(*points)
            self.lat=.5*(max(lat)+min(lat))
            self.lon=.5*(max(lon)+min(lon))
            self.z=min((w-margin*2)/max(1,(max(lon)-min(lon))*111195*cos(radians(self.lat))),
                (h-margin*2)/max(1,(max(lat)-min(lat))*111195),.49)
        self.sx=self.z*111195*cos(radians(self.lat));self.sy=self.z*111195
        self.cx=x+w/2;self.cy=t+h/2
        bx=(w/2+6)/self.sx;by=(h/2+6)/self.sy
        self.box=(self.lon-bx,self.lat-by,self.lon+bx,self.lat+by)
        self.taken=[];self.labels=[];self.features=[]
    def xy(self,lat,lon):
        return self.cx+(lon-self.lon)*self.sx,self.cy+(self.lat-lat)*self.sy
    def clear(self,b,spacing=2,inset=3):
        if b[0]<self.x+inset or b[1]<self.t+inset or b[2]>self.x+self.w-inset or b[3]>self.t+self.h-inset:return False
        return not any(overlap(b,z,spacing)for z in self.taken)
    def map(self,b,circle=False):
        q=b.pdf
        q.saveState();q.setLineJoin(1);q.setLineCap(1)
        border=q.beginPath()
        if circle:border.circle(self.cx,H-self.cy,self.w/2)
        else:border.rect(self.x,H-self.t-self.h,self.w,self.h)
        q.clipPath(border,stroke=0)
        data=decode(self.city)
        b.rect(self.x,self.t,self.w,self.h,WATER if data['land']else LAND)
        paths={}
        for layer,records in data.items():
            if layer=='district':continue
            inside=[];poly=layer in ('land','park','water')
            for x0,y0,x1,y1,rings in records:
                if not overlap(self.box,(x0,y0,x1,y1)):continue
                p=q.beginPath();visible=False
                for ring in rings:
                    pts=clip_polygon(ring,self.box) if poly else ring
                    if len(pts)<(3 if poly else 2):continue
                    if poly:
                        for i,(lon,lat) in enumerate(pts):
                            x,y=self.xy(lat,lon)
                            if i==0:p.moveTo(x,H-y)
                            else:p.lineTo(x,H-y)
                        p.close();visible=True
                    else:
                        on=False
                        for (lon0,lat0),(lon,lat) in zip(pts,pts[1:]):
                            if not overlap((min(lon0,lon),min(lat0,lat),max(lon0,lon),max(lat0,lat)),self.box):
                                on=False;continue
                            if not on:
                                x,y=self.xy(lat0,lon0);p.moveTo(x,H-y)
                            x,y=self.xy(lat,lon);p.lineTo(x,H-y);on=True;visible=True
                if visible:inside.append(p)
            paths[layer]=inside
        factor=max(.53,min(1.5,(self.z/.185)**.5))
        def paint(k,c,line=0):
            if line:
                b.stroke(c);q.setLineWidth(line*factor)
            else:b.fill(c)
            for p in paths[k]:q.drawPath(p,stroke=int(bool(line)),fill=int(not line),fillMode=0)
        paint('land',LAND);paint('park',PARK);paint('water',WATER);paint('river',WATER,2)
        for k,lw in [('major',4.6),('main',3.7),('mid',3),('small',2.4)]:
            paint(k,CURB,lw)
        if not circle or self.z>.016:paint('street',ROAD,1.28)
        for k,lw in [('small',1.8),('mid',2.38),('main',2.93),('major',3.77)]:
            paint(k,ROAD,lw)
        paint('rail','A7AB9F',1.05);q.setDash([1.5,2.8]);paint('rail',WHITE,.69)
        q.restoreState()
    def orientation(self,b):
        # North is up, scale is local to the central latitude.
        x=self.x+self.w-13;t=self.t+15
        b.circle(x,t,10.2,WHITE)
        b.text(x,t-.3,'N',BOLD,7.1,PINE,'center')
        b.shape([(x-3.5,t+6.5),(x,t+1),(x+3.5,t+6.5),(x,t+5.4)],PINE)
        self.taken.append(box(x,t,10.7))
        meters=max(m for m in (10,20,25,50,100,200,250,500,1000,2000)if m*self.z<39)
        L=meters*self.z
        x=self.x+6;y=self.t+self.h-7
        b.rect(x-3,y-12,max(25,L+7),16,WHITE,rad=1.6)
        b.text(x,y-3.4,str(meters)+' m',MED,7.0,INK)
        b.line(x,y,x+L,y,INK,.9);b.line(x,y-1.5,x,y,INK,.9);b.line(x+L,y-1.5,x+L,y,INK,.9)
        self.taken.append((x-3,y-12,x+max(22,L+4),y+4))
    def pins(self,b,rows):
        locs=[self.xy(r['lat'],r['lon']) for r in rows]
        placed=[]
        # Offset labels for nearby addresses. Each leader still terminates on its own pin.
        for i,pt in enumerate(locs):
            x,y=pt
            neighbours=[(u,v)for j,(u,v) in enumerate(locs) if i!=j and hypot(u-x,v-y)<18]
            options=[(x,y)] if not neighbours else []
            theta=math.atan2(sum(y-v for u,v in neighbours),sum(x-u for u,v in neighbours)) if neighbours else 0
            for r in (13,17,21,25,29):
                for degrees in (0,30,-30,60,-60,90,-90,120,-120,150,-150,180):
                    a=theta+math.radians(degrees)
                    options.append((x+r*cos(a),y+r*sin(a)))
            for u,v in options:
                if not self.clear(box(u,v,8.4),.7,2):continue
                if any(hypot(xx-u,yy-v)<10 for j,(xx,yy)in enumerate(locs) if j!=i):continue
                break
            else:
                b.flag('pin has no clear position',i+1)
            placed.append((u,v))
            self.taken.append(box(u,v,8.5))
            if hypot(u-x,v-y)>1:
                for color,lw in [(WHITE,2.4),(PINE,.85)]:b.line(x,y,u,v,color,lw)
                b.circle(x,y,1.75,PINE,WHITE,.65)
                self.taken.append(box(x,y,2.1))
        for i,((x,y),(xx,yy),r)in enumerate(zip(placed,locs,rows),1):
            self.features.append([r['uid'],xx,yy,x,y])
            b.circle(x,y,7.85,RUST,WHITE,1.3)
            b.text(x,y+3.05,str(i),BOLD,9.1,WHITE,'center')
            b.link(x-7.6,y-7.6,15.2,15.2,nav(r),r['uid']+' pin')
    def feature(self,b,lat,lon,label,is_station,pin_only=False,anchor=None):
        x,t=anchor or self.xy(lat,lon)
        z=7.55
        w=measure(label,MED,z)
        dot=(not pin_only and self.clear(box(x,t,2.5),.1))
        if dot:
            if is_station:b.rect(x-2.7,t-2.7,5.4,5.4,PINE,WHITE,.65,rad=.8)
            else:b.circle(x,t,2.35,LEAF,WHITE,.8)
            self.taken.append(box(x,t,3.1))
        pad=5.7 if dot else 10.7
        for distance in (pad,pad+6,pad+10):
            positions=[(x+distance,t),(x-distance-w,t),(x-w*.5,t-distance-4),(x-w*.5,t+distance+4)]
            positions.extend([(x-w+6,t-distance-4),(x-6,t-distance-4),(x-w+6,t+distance+4),(x-6,t+distance+4)])
            for a,v in positions:
                rect=(a-.7,v-z*.57,a+w+.7,v+z*.57)
                if self.clear(rect,.55):
                    b.text(a,v+z*.34,label,MED,z,PINE,halo=WHITE)
                    self.taken.append(rect);self.labels.append([label,rect])
                    return
        self.labels.append(['(unlabelled) '+label,box(x,t,2.9)])
    def road_names(self,b,p):
        size=7.04;f=MED
        used=[];maxlabels=4
        prefer={3:['East Zhongshan No. 2 Rd','Fuyou Rd'],4:['Moganshan Rd','Anyuan Rd'],
             8:['Nijo St','Oike St'],11:['华强北路','Hongli Rd'],13:['Guananmen Inner Ave','Guang’anmen Inner Ave'],
             15:['Yongkang St','Sec 2, Xinyi Rd'],16:['Sec 5, Civic Blvd'],17:['Garden Rd'],
             18:['Hollywood Rd','Aberdeen St'],19:['South Bridge Rd']}
        priority=prefer.get(p.page,[])
        for lat,lon,rotation,length,kind,name in sorted(roads(self.city),key=lambda v:0 if v[5] in priority else 1):
            # Atlas JS uses screen angles, while PDF rotations use positive counterclockwise degrees.
            rotation=-rotation
            name={'华强北路':'Huaqiangbei Rd','Guananmen Inner Ave':'Guang’anmen Inner St'}.get(name,name)
            if name in ('Zhengua Rd','Bund Tunnel','Renmin Rd Tunnel'):continue
            x,t=self.xy(lat,lon)
            if not self.clear(box(x,t,1)):continue
            if name in used or len(name)>24 or len(name)<3 or any(ord(ch)>384 and ch!='’' for ch in name):continue
            if any(ord(ch)not in fm.getFont(f).face.charToGlyph for ch in name):continue
            w=measure(name,f,size)
            if length*self.z<w*.8:continue
            angle=radians(rotation)
            for dx in (0,-8,8,-16,16,-24,24):
                if length*self.z < w+abs(dx)*1.4:continue
                ax=x+dx*cos(angle);at=t-dx*sin(angle)
                pieces=[box(ax+(i/12-.5)*w*cos(angle),at-(i/12-.5)*w*sin(angle),4.1)for i in range(13)]
                if all(self.clear(v,.8) for v in pieces):
                    self.taken.extend(pieces)
                    b.text(ax+2.2*sin(angle),at+2.2*cos(angle),name,f,size,LABEL,'center',halo=ROAD,rot=rotation)
                    used.append(name);self.labels.append([name,[ax,at,rotation]])
                    break
            if len(used)>=maxlabels:break

def panel(b,p,x,t,w,h):
    b.region('map',x,t,x+w,t+h)
    ext=extras(p)
    pts=[(r['lat'],r['lon'])for r in p.rows]+[(a,f)for a,f,_,_ in ext]
    v=View(p.city,x,t,w,h,pts,margin=20)
    v.map(b)
    b.rect(x,t,w,h,None,'BBCBC1',.6)
    v.orientation(b)
    v.pins(b,p.rows)
    for item in ext:v.feature(b,*item)
    captions={
        3:[(2,'Shiliupu')],4:[(2,'M50')],5:[(4,'Scramble Square')],6:[(1,'Kakimori')],
        7:[(1,'Nio Gate'),(4,'Pagoda')],8:[(4,'Ippodo')],9:[(3,'Grand Front')],
        10:[(2,'Bigstep')],11:[(4,'SEG Plaza')],12:[(1,'Wheel')],
        13:[(1,'Caibai')],14:[(1,'Wall approach'),(2,'Lower station')],
        15:[(1,'Xinsheng')],16:[(1,'Railway Museum')],17:[(4,'Peak Tram')],
        18:[(3,'PMQ')],19:[(1,'Hong Lim')],20:[(4,'Supertree Grove'),(2,'Cloud Forest')]
    }
    for ix,label in captions.get(p.page,[]):
        pin=p.rows[ix-1]
        v.feature(b,pin['lat'],pin['lon'],label,False,True,v.features[ix-1][-2:])
    v.road_names(b,p)
    b.mapinfo.append(dict(page=p.page,frame=v.frame,center=[v.lat,v.lon],scale=v.z,
                          features=v.features,labels=v.labels))
    b.context=''

