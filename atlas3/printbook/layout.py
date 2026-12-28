"""A5 field guide primitives. Coordinates are points from the upper left."""
from functools import lru_cache
import calendar, os
from math import hypot, radians, pi, cos, sin
from itertools import groupby
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A5
from reportlab.graphics.barcode import qrencoder as qr
from faces import *

W,H=A5
M=23.5
R=W-M
FULL=W-2*M
INK='123531'
PINE='103B39'
SOFT='49625D'
LEAF='2D6157'
RUST='AC3F23'
HOT='BE4A2A'
CREAM='F5F3EC'
PAPER='FFFDF8'
WHITE='FFFFFF'
LINE='CDD6CA'
MIST='E6EFE9'
PALE='F7E7DD'
DARK='142E2A'
COLORS={'A':'26675F', 'S':'365779', 'F':'A53A1C', 'R':'72542F', 'E':'6E4771'}
@lru_cache(maxsize=None)
def color(c):
    return HexColor('#'+c)

@lru_cache(maxsize=60000)
def measure(t,f,z):
    return fm.stringWidth(clean(t),f,z)
def fit(s,f,z,w):
    return min(z,w/max(.0001,measure(s,f,1)))

def split_runs(t,f,city):
    # Use the local TrueType face for script runs inside English notes.
    if not city or f==lang(city):return [(f,t)]
    return [(lang(city) if c else f,''.join(letters)) for c,letters in groupby(t,key=lambda v:ord(v)>=0x2E80)]

def width(t,f,z,city=None):
    return sum(measure(s,face,z)for face,s in split_runs(t,f,city))

def wrap(t,f,z,w,city=None):
    line=''
    out=[]
    for word in clean(t).split():
        added=(line+' '+word).strip()
        if line and width(added,f,z,city)>w+.01:
            out.append(line)
            line=word
        else:
            line=added
    if line:out.append(line)
    if len(out)>1:
        # Move a short phrase down when the last line would have a single tiny word.
        before,last=out[-2:]
        if (len(last)<9 or len(last.split())==1) and len(before.split())>2:
            a,b=before.rsplit(' ',1)
            if width(b+' '+last,f,z,city)<=w: out[-2:]=[a,b+' '+last]
    return out

def qr_matrix(url):
    # Unmodified, percent-encoded Atlas URL, with four quiet modules on all sides.
    q=qr.QRCode(None,qr.QRErrorCorrectLevel.M)
    q.addData(qr.QR8bitByte(url))
    q.make()
    return q.modules

class Book:
    def __init__(self,path):
        self.fonts=ready()
        # Stable edition date, also used by ReportLab for document metadata.
        os.environ.setdefault('SOURCE_DATE_EPOCH',str(calendar.timegm((2026,12,28,0,0,0))))
        self.pdf=canvas.Canvas(str(path),pagesize=A5,pageCompression=1,initialFontName=SANS,
                initialFontSize=10, invariant=1, lang='en')
        self.pdf.setTitle('Nine cities, eighteen outings | City Atlas field guide sampler')
        self.pdf.setCreator('City Atlas')
        self.pdf.setAuthor('City Atlas')
        self.pdf.setSubject('A printable sampler with 18 mapped outings and nine independent stops. December 2026.')
        self.pdf.setKeywords('City Atlas, travel, outings, maps, '+', '.join(CITY.values()))
        self.i=0;self.marks=[];self.links=[];self.qrs=[];self.outline=[]
        self.bad=[];self.pages=[];self.context='';self.mapinfo=[];self.regions=[]
    def page(self,title,level=0):
        self.i+=1
        self.pages.append(title)
        self.pdf.bookmarkPage('p'+str(self.i))
        self.bookmark(title,level)
        self.pdf.setLineJoin(1);self.pdf.setLineCap(1)
    def bookmark(self,title,level):
        key='section'+str(len(self.outline)+1)
        self.pdf.bookmarkPage(key)
        self.pdf.addOutlineEntry(title,key,level=level,closed=False)
        self.outline.append([self.i,title,level])
    def region(self,name,x0,t0,x1,t1):
        self.context=name
        self.regions.append([self.i,name,x0,t0,x1,t1])
    def end(self):
        self.pdf.showPage()
        self.context=''
    def save(self):
        self.pdf.save()
        manifest=dict(pages=self.pages,outline=self.outline,marks=self.marks,links=self.links,
            regions=self.regions,qrs=self.qrs,errors=self.bad,maps=self.mapinfo,
            page=[W,H],fontFiles=self.fonts,digest=digest(),count=COUNT)
        (TEMP/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=1),encoding='utf8')
        print('Pages',self.i,'stops',COUNT,'links',len(self.links),'QR',len(self.qrs),'layout flags',len(self.bad))
        if self.bad:
            print('\n'.join(str(x)for x in self.bad[:24]))
    def flag(self,kind,*args):
        self.bad.append((self.i,self.context,kind,*args))
    def fill(self,c):
        self.pdf.setFillColor(color(c))
    def stroke(self,c):
        self.pdf.setStrokeColor(color(c))
    def rect(self,x,t,w,h,c,edge=None,lw=.4,rad=0):
        q=self.pdf
        if c:self.fill(c)
        if edge:self.stroke(edge);q.setLineWidth(lw)
        if rad:q.roundRect(x,H-t-h,w,h,rad,fill=int(bool(c)),stroke=int(bool(edge)))
        else:q.rect(x,H-t-h,w,h,fill=int(bool(c)),stroke=int(bool(edge)))
    def circle(self,x,t,r,c,edge=None,lw=.5):
        if c:self.fill(c)
        if edge:self.stroke(edge);self.pdf.setLineWidth(lw)
        self.pdf.circle(x,H-t,r,fill=int(bool(c)),stroke=int(bool(edge)))
    def line(self,x1,t1,x2,t2,c=LINE,lw=.55):
        self.stroke(c);self.pdf.setLineWidth(lw)
        self.pdf.line(x1,H-t1,x2,H-t2)
    def shape(self,pts,c=None,edge=None,lw=.7,close=True):
        if not pts:return
        q=self.pdf
        p=q.beginPath();p.moveTo(pts[0][0],H-pts[0][1])
        for x,t in pts[1:]:p.lineTo(x,H-t)
        if close:p.close()
        if c:self.fill(c)
        if edge:self.stroke(edge);q.setLineWidth(lw)
        q.drawPath(p,stroke=int(bool(edge)),fill=int(bool(c)))
    def mark(self,x,t,r):
        q=self.pdf
        self.circle(x,t,r*.88,None,PINE,r*.08)
        for a,b in [(1,0),(-1,0),(0,1),(0,-1)]:
            self.line(x+a*r*.73,t+b*r*.73,x+a*r,t+b*r,PINE,r*.08)
        q.saveState()
        q.translate(x,H-t);q.rotate(-32)
        for sign,c in [(1,HOT),(-1,PINE)]:
            coords=[(0,.72),(.31,.01),(0,.13),(-.31,.01)]
            pts=[(xx*r,H-yy*r*sign) for xx,yy in coords]
            self.shape(pts,c)
        q.restoreState()
    def link(self,x,t,w,h,url,label):
        if not url: return
        box=(x,H-t-h,x+w,H-t)
        if isinstance(url,int):
            assert 1<=url<=24
            self.pdf.linkAbsolute('', 'p'+str(url),box,thickness=0)
        else:
            url=href(url)
            self.pdf.linkURL(url,box,relative=0,thickness=0)
        self.links.append([self.i,label,url,x,t,w,h])
        if min(x,t,W-x-w,H-t-h)<-.1:self.flag('link beyond crop',label,x,t,w,h)
    def text(self,x,t,s,f=SANS,z=10,c=INK,a='left',space=0,city=None,halo=None,rot=0,link=None,alt=None,mw=None):
        s=clean(s)
        w=width(s,f,z,city)+max(0,len(s)-1)*space
        x0=x-(w if a=='right' else w/2 if a=='center' else 0)
        if mw is not None and w>mw+.1:self.flag('line too wide',s,round(w,2),round(mw,2))
        if not rot and (x0<-.1 or x0+w>W+.1 or t-z<-.1 or t+z*.2>H+.1):self.flag('off page',s,x0,t,w)
        if not rot and self.context:
            _,_,xl,yt,xr,yb=self.regions[-1]
            if x0<xl-.15 or x0+w>xr+.15 or t-z*.79<yt-.3 or t+z*.23>yb+.3:
                self.flag('outside assigned area',s,tuple(round(k,1)for k in (x0,t-z*.79,x0+w,t+z*.23)),(xl,yt,xr,yb))
        q=self.pdf
        if rot:
            q.saveState();q.translate(x,H-t);q.rotate(rot)
        at=x0-x if rot else x0
        for face,run in split_runs(s,f,city):
            glyphs=fm.getFont(face).face.charToGlyph
            missing=[ch for ch in run if ord(ch)not in glyphs]
            if missing:self.flag('missing glyph',face,missing)
            q.saveState()
            self.fill(c)
            if halo:
                self.stroke(halo);q.setLineWidth(1.65)
                # Paint halo and fill separately for clean edges.
                tx=q.beginText(at,0 if rot else H-t)
                tx.setFont(face,z);tx.setCharSpace(space);tx.setTextRenderMode(1)
                tx.textOut(run);tx.setTextRenderMode(0)
                q.drawText(tx)
            tx=q.beginText(at,0 if rot else H-t)
            tx.setFont(face,z);tx.setCharSpace(space);tx.textOut(run);tx.setCharSpace(0)
            q.drawText(tx);q.restoreState()
            wseg=measure(run,face,z)+len(run)*space
            self.marks.append([self.i,self.context,run,face,z,x0 if rot else at,t,wseg-space,rot])
            at+=wseg
        if rot:q.restoreState()
        if link:self.link(x0-1,t-z*.94,w+2,z*1.35,link,alt or s)
        return w
    def tag(self,x,t,s,z=8,c=SOFT,a='left',tracking=.86,link=None):
        return self.text(x,t,s.upper(),BOLD,z,c,a,space=tracking,link=link)
    def paragraph(self,x,t,w,s,f=SANS,z=10,leading=None,c=INK,city=None,limit=None):
        leading=leading or z*1.26
        lines=wrap(s,f,z,w,city)
        for i,line in enumerate(lines):
            self.text(x,t+i*leading,line,f,z,c,city=city,mw=w)
        if limit is not None and len(lines)>limit:self.flag('line count',len(lines),limit,s)
        return t+(len(lines)-1)*leading
    def ext(self,x,t,size=5.1,c=LEAF):
        self.line(x,t,x+size,t-size,c,.8)
        self.line(x+size*.24,t-size,x+size,t-size,c,.8)
        self.line(x+size,t-size,x+size,t-size*.24,c,.8)
    def out(self,x,t,s,url,z=8.5,c=LEAF,a='left',label=None):
        w=measure(s,MED,z)+z
        if a=='right':x-=w
        self.text(x,t,s,MED,z,c)
        self.ext(x+w-z*.64,t-.6,z*.60,c)
        self.link(x-1.1,t-z-1.6,w+2.2,z+5.4,url,label or s)
        return w
    def qr(self,x,t,side,url,label):
        if not url:raise ValueError(label)
        modules=qr_matrix(url)
        mult=side/(len(modules)+8)
        self.rect(x,t,side,side,WHITE)
        q=self.pdf
        path=q.beginPath()
        for r,row in enumerate(modules):
            col=0
            for on,items in groupby(map(bool,row)):
                n=len(list(items))
                if on:
                    # Tiny bleed removes screen seams in vector previews.
                    path.rect(x+(col+4)*mult,H-t-(r+5)*mult,n*mult+.006,mult+.006)
                col+=n
        self.fill(DARK);q.drawPath(path,fill=1,stroke=0,fillMode=1)
        self.link(x,t,side,side,url,label)
        self.qrs.append([self.i,url,x,t,side,len(modules)])

