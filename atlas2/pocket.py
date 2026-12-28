"""First Visit. All the public place observations come from the ranked City Atlas data."""
import re,sys,os,json,math,unicodedata
from pathlib import Path
from faceprep import work,language,prepare
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from mini import shown
CODES=['sh','ty','ky','os','sz','bj','tw','hk','sg']
COL=['152F2F','174543','37635D','60817B','CA4924','B43A1C','EFEDE5','F9F8F2','FEFDF9','D9DED5','536968','31534F','FAE2C9']
DARK,INK,GREEN,SOFT,HOT,RUST,ALMOND,IVORY,WHITE,EDGE,GRAY,COPY,WARM=COL
R='InkRegular';S='InkSemibold';B='InkBold';T='Title';H='Book'
WIDTH,HEIGHT=408,792
L=21;END=WIDTH-L;FULL=END-L
TIPS={
 'sh':'Follow Suzhou Creek to the Bund, then look back from Pudong. Reserve popular museums before choosing the day for each side of the river.',
 'ty':'Give each neighbourhood time. Start with a station exit and one main sight, then leave room for side streets, basement food halls and small bars.',
 'ky':'Choose one side of the city for the day. Start early at a temple, then slow down for the lanes, rivers and smaller gardens along the way.',
 'os':'The canal and kitchen streets come alive late. Leave the first half of the day for the castle grounds, bay or Nakanoshima’s riverfront.',
 'sz':'The metro is a good way to cross the city. Plan the eastern coast as a separate excursion, with time for the last stretch by road.',
 'bj':'Book the palace and major public sites before building the day around them. Bring the identification used to reserve and allow time at security.',
 'tw':'Use the MRT between neighbourhoods. Pair the old merchant streets with the riverside at dusk. Allow half a day for the hills or hot springs in the north.',
 'hk':'Cross the harbour at least once by ferry. On the steep streets of Hong Kong Island, start high and leave the waterfront for the end of the day.',
 'sg':'Walk outside early, pause for a hawker lunch and plan an indoor stop for the afternoon heat. Return to the water as the skyline lights up.'
}
SHORT={'sh':'Shanghai','ty':'Tokyo','ky':'Kyoto','os':'Osaka','sz':'Shenzhen','bj':'Beijing','tw':'Taipei','hk':'Hong Kong','sg':'Singapore'}
def clean(t):
 return unicodedata.normalize('NFC',str(t)).translate({0x2010:'-',0x2011:'-',0x2012:'-',0x2013:'-',0x2014:'-',0x2212:'-',0xad:'',0x200b:'',0x202f:' ',0x00a0:' ',0x200d:'',0xfeff:''})
def obj(c):return json.load(open('release/'+c+'_final.json'))
def meta(c):return json.load(open('release/'+c+'_meta.json'))
PER=4
def npicks(c):return len(meta(c)['picks'])
def nsection(c):return math.ceil(npicks(c)/PER)
def languagefont(c):return 'Local'+language(c).upper()
def span(t,f,z):return fm.stringWidth(clean(t),f,z)
def fit(t,f,pref,avail):return min(pref,avail/(span(t,f,1) or .01))
def wrap(text,f,size,w):
 words=clean(text).split()
 lines=[];s=''
 for wd in words:
  if s and span(s+' '+wd,f,size)>w:lines.append(s);s=''
  s=(s+' '+wd).strip()
 if s:lines.append(s)
 return lines
def delim(p):
 return min((a for a in p['sources'][1:]if a['rating']<4.3),key=lambda a:a['rating'],default=None)
def mapurl(p):return p['amap'] or p['maps']
def local(c):return '新加坡' if c=='sg' else meta(c)['local']
def sizecount(p):return ('≈' if p['rounded'] else '')+str(p['shown'])
def source(s):return 'Google' if s['source'].startswith('Google') else s['source']
class Write:
 def __init__(self,codes,filename):
  self.file=filename;self.codes=codes
  self.canvas=canvas.Canvas(str(filename),pagesize=(WIDTH,HEIGHT),pageCompression=1,initialFontName=R,initialFontSize=10)
  q=self.canvas
  q.setTitle('First visits | City Atlas');q.setAuthor('City Atlas');q.setSubject(f'{len(codes)} destinations • {sum(npicks(c)for c in codes)} first-visit choices • {len(codes)*5} mapped outings • December 2026')
  q.setCreator('City Atlas • 2026 edition')
  self.numbers={};self.ls=[];self.audits=[];self.headers={};self.textobs=[]
  ids=['index']
  for c in codes:ids+=[c]+[c+'p'+str(i)for i in range(nsection(c))]+[c+'r'+str(i) for i in range(5)]
  ids+=['notes']
  self.numbers={k:i+1 for i,k in enumerate(ids)};self.ids=ids
 def finish(self):
  self.index()
  for c in self.codes:
   arr=obj(c);self.reg(c,arr)
   picks=[p for p in arr if p['pick']]
   assert len(picks)==npicks(c)
   for i in range(nsection(c)):self.selection(c,picks[i*PER:(i+1)*PER],i)
   for i,r in enumerate(meta(c)['routes']):self.outing(c,{p['key']:p for p in arr},r,i)
  self.end()
  self.canvas.save()
  ok=[x for x in self.audits if x[0]=='fit']
  print('pages',len(self.ids),'links',len(self.ls),'small',sorted(ok,key=lambda t:t[-1])[:4])
  (work/(self.file.stem+'.links.json')).write_text(json.dumps(self.ls,ensure_ascii=False))
  (work/(self.file.stem+'.log')).write_text('\n'.join(str(r)for r in self.audits))
  (work/(self.file.stem+'.txt.json')).write_text(json.dumps(self.textobs,ensure_ascii=False))
 def new(self,key,title,depth=0):
  self.key=key;self.num=self.numbers[key];ca=self.canvas
  assert ca.getPageNumber()==self.num,(key,ca.getPageNumber(),self.num)
  ca.bookmarkPage(key);ca.addOutlineEntry(clean(title),key,level=depth,closed=depth==0)
  self.box(0,0,WIDTH,HEIGHT,WHITE);self.headers[self.num]=title
  ca.setLineCap(1);ca.setLineJoin(1)
 def done(self):self.canvas.showPage()
 def fill(self,a):self.canvas.setFillColor(HexColor('#'+a))
 def stroke(self,a,z):self.canvas.setStrokeColor(HexColor('#'+a));self.canvas.setLineWidth(z)
 def box(self,x,y,w,h,a):
  self.fill(a);self.canvas.rect(x,HEIGHT-y-h,w,h,fill=1,stroke=0)
 def circle(self,x,y,r,c,stroke=None,d=1):
  self.fill(c)
  if stroke:self.stroke(stroke,d)
  self.canvas.circle(x,HEIGHT-y,r,fill=1,stroke=int(bool(stroke)))
 def line(self,x,y,u,v,c=EDGE,z=.65):
  self.stroke(c,z)
  self.canvas.line(x,HEIGHT-y,u,HEIGHT-v)
 def label(self,x,y,t,f=R,z=12,color=INK,align='l',limit=None,mi=8.4):
  t=clean(t)
  if not t:return 0
  if limit and span(t,f,z)>limit:
   z=fit(t,f,z,limit)
   self.audits.append(('fit',self.num,t,z))
  assert z>=mi,(self.key,t,z,mi)
  invalid=[e for e in t if not fm.getFont(f).face.charToGlyph.get(ord(e),0)]
  if invalid:raise ValueError((f,self.key,t,''.join(invalid)))
  self.fill(color);ca=self.canvas;ca.setFont(f,z)
  w=span(t,f,z)
  if align=='c':x-=w/2
  elif align=='r':x-=w
  assert x>0 and x+w<WIDTH+1 and y>0 and y<HEIGHT-1,(self.num,x,y,w)
  ca.drawString(x,HEIGHT-y,t)
  self.textobs.append([self.num,round(x,2),round(y,2),t,f,round(z,3)])
  return w
 def paragraph(self,x,y,t,w,maxlines,sz=12.2,lead=15.8,f=R,color=COPY,mi=11.1):
  while True:
   lines=wrap(t,f,sz,w)
   if len(lines)<=maxlines:break
   sz-=.12
   assert sz>=mi,(self.key,t,sz,len(lines))
  for j,s in enumerate(lines):self.label(x,y+lead*j,s,f,sz,color,limit=w)
  return len(lines)
 def link(self,x,top,w,h,k,alt=''):
  assert x>=0 and top>=0 and x+w<=WIDTH+1 and top+h<=HEIGHT+1,(x,top,w,h)
  rect=(x,HEIGHT-top-h,x+w,HEIGHT-top)
  if k.startswith('https://'):self.canvas.linkURL(k,rect,relative=0,thickness=0)
  else:
   assert k in self.ids,k
   self.canvas.linkRect(alt or k,k,Rect=rect,relative=0,thickness=0)
  self.ls.append([self.num,k,*[round(v,2)for v in rect]])
 def arrow(self,x,y,color=HOT,s=4,diag=False,flip=False):
  v=-1 if flip else 1
  self.line(x-v*s,y+(s if diag else 0),x+v*s,y-(s if diag else 0),color,1.3)
  if diag:
   self.line(x-v*s*.48,y-s,x+v*s,y-s,color,1.3);self.line(x+v*s,y-s,x+v*s,y+s*.48,color,1.3)
  else:
   self.line(x+v*s*.1,y-s,x+v*s,y,color,1.3);self.line(x+v*s*.1,y+s,x+v*s,y,color,1.3)
 def rose(self,x,y,r,foreground,accent,ground):
  self.circle(x,y,r*.83,ground,foreground,1.1)
  for j in (-1,1):self.line(x,y+j*.75*r,x,y+j*r,foreground,1);self.line(x+j*.75*r,y,x+j*r,y,foreground,1)
  for j,k in ((-1,foreground),(1,accent)):
   p=self.canvas.beginPath();p.moveTo(x+.64*j*r,HEIGHT-y+.69*j*r);p.lineTo(x-.14*r,HEIGHT-y+.16*r);p.lineTo(x+.14*r,HEIGHT-y-.16*r);p.close()
   self.fill(k);self.canvas.drawPath(p,fill=1,stroke=0)
 def top(self,c,tag):
  self.rose(L+10,23,11,INK,HOT,WHITE);x=L+28
  d=self.label(x,28,'City Atlas',H,16.9,INK)
  self.link(8,3,x+d-1,38,'index','Destinations')
  x+=d+12
  if c:
   self.line(x,16,x,29,EDGE,1);x+=12
   d=self.label(x,27,SHORT[c],S,12,INK)
   self.link(x-8,3,d+16,38,c,SHORT[c])
  self.label(END,26.5,tag,B,10.7,RUST,'r')
  self.line(L,42,END,42)
 def foot(self,c='',nxt='Next',where=None,back='',before=None):
  self.line(L,747,END,747)
  a=self.num
  if a>1:
   before=before or self.ids[a-2]
   self.arrow(L+4,768,GREEN,4,False,True)
   self.label(L+16,772,back or 'Previous',S,11.8,GREEN,limit=122)
   self.link(7,749,144,40,before)
  if a<len(self.ids):
   self.label(END-16,772,nxt,S,11.8,INK,'r',limit=125)
   self.arrow(END-4,768,HOT,4)
   self.link(WIDTH-153,749,146,40,where or self.ids[a])
  self.label(WIDTH/2,772,f'{a:02d}   /   {len(self.ids)}',S,10.6,GRAY,'c')
  self.link(160,750,88,40,'index')
 def badge(self,x,y,label,r=10,color=INK):
  self.circle(x,y,r,color)
  self.label(x,y+3.65,label,B,10.6,WHITE,'c')
 def chart(self,c,stops,t,h,ch=False):
  r=shown(self.canvas,c,stops,L,HEIGHT-t-h,FULL,h,ch)
  self.audits.append(('map',self.num,r))
  y=t+h
  self.label(L,y+12,'Letters mark outing starts' if ch else 'Stop order only  ·  north up',S,9.1,GRAY)
  attribution='© OpenStreetMap contributors'
  d=self.label(END,y+12,attribution,S,9.1,GRAY,'r')
  self.link(END-d-4,y+1,d+8,16,'https://www.openstreetmap.org/copyright')
 def index(self):
  self.new('index','Destinations')
  self.box(0,0,WIDTH,187,INK)
  self.rose(L+15,35,15,WHITE,'EF8856',INK)
  self.label(L+39,41,'City Atlas',H,21,WHITE)
  self.label(END,38,'DEC 2026',B,10.8,'D4E6DE','r')
  self.label(L,112,'First visits',T,54,WHITE)
  text=f'{sum(npicks(c)for c in self.codes)} selected places   /   {5*len(self.codes)} mapped outings'
  self.label(L,141,text,S,14.1,'FAE0C9')
  self.label(L,165,'Tap a destination. On each page, City Atlas brings you back.',R,11.7,'D4E6DE',limit=FULL)
  for i,c in enumerate(self.codes):
   x=L;y=198+i*52.4
   self.label(x,y+32,str(i+1).zfill(2),B,11.8,RUST)
   tw=self.label(x+34,y+34,SHORT[c],H,23.4,INK)
   self.label(x+tw+46,y+32,local(c),languagefont(c),12.9,GRAY)
   self.label(END-24,y+32,str(self.numbers[c]).zfill(2),S,12,GREEN,'r')
   self.arrow(END-6,y+28,GREEN,5);self.line(L,y+52,END,y+52)
   self.link(12,y+1,WIDTH-24,51,c,SHORT[c])
  self.label(L,700,'How to use the guide',S,14.4,INK)
  self.arrow(END-6,695,HOT,5)
  self.label(L,721,'Rankings, links, map notes and source credits',R,11.8,GRAY)
  self.link(10,675,WIDTH-20,62,'notes')
  self.foot(nxt=SHORT[self.codes[0]]);self.done()
 def reg(self,c,data):
  m=meta(c);q={p['key']:p for p in data};rr=m['routes']
  self.new(c,SHORT[c])
  self.top('',str(self.codes.index(c)+1).zfill(2)+'   /   DESTINATIONS')
  d=self.label(L,92,SHORT[c],T,43,INK)
  self.label(L+d+14,87,local(c),languagefont(c),17,GRAY)
  self.paragraph(L,115,TIPS[c],FULL,3,12.65,16.2)
  self.chart(c,[q[r['ids'][0]] for r in rr],166,215,True)
  self.box(L,408,FULL,52,INK)
  self.label(L+12,441,f'{npicks(c)} first-visit picks',H,21,WHITE)
  self.label(END-40,438,f'{nsection(c)} pages',S,11,'D8E8DF','r')
  self.arrow(END-21,434,'F7B791',5.5)
  self.link(L,408,FULL,52,c+'p0','First-visit picks')
  for i,r in enumerate(rr):
   y=469+i*52.6
   self.badge(L+11,y+26,chr(65+i),10.6)
   self.label(L+32,y+31,r['title'],S,14.3,INK,limit=FULL-112,mi=11.7)
   self.label(END-21,y+30,str(len(r['ids']))+' stops',R,10.9,GRAY,'r')
   self.arrow(END-5,y+26,RUST,4)
   self.line(L,y+52,END,y+52)
   self.link(10,y+1,WIDTH-20,51,c+'r'+str(i))
  self.foot(back='Destinations',before='index',nxt='First visits');self.done()
 def scores(self,p,x,y,w,sec=True):
  s=source(p);t=f"{p['rating']:.1f}   ·   {sizecount(p)} reviews   ·   "+s
  alt=delim(p);field=w-125 if alt and sec else w-81 if p.get('site') else w
  self.label(x,y,t,S,11.4,INK,limit=field,mi=9.8)
  self.link(x-4,y-12,field+1,17,p['url'])
  if alt and sec:
   a=f"Also {alt['rating']:.1f}  ·  "+source(alt)
   self.label(x+w,y,a,S,10.65,RUST,'r',limit=120)
   self.link(x+w-121,y-12,125,17,alt['url'])
  elif p.get('site'):
   self.label(x+w-11,y,'Visit info',S,10.7,GREEN,'r')
   self.arrow(x+w-3,y-4,GREEN,2.8,True)
   self.link(x+w-78,y-12,82,17,p['site'])
 def selection(self,c,ps,i):
  first=i*PER+1;last=i*PER+len(ps)
  self.new(c+'p'+str(i),f'First visits {first} to {last}',1)
  self.top(c,f'PICKS   /   {i+1} OF {nsection(c)}')
  self.label(L,76,'First visits',T,30,INK)
  self.label(END,73,f'{first:02d} to {last:02d} of {npicks(c)}',S,12,RUST,'r')
  self.label(L,95,'Tap a name for its map or a rating for the source. # is the city rank.',R,11.1,GRAY,limit=FULL)
  self.line(L,107,END,107)
  for j,p in enumerate(ps):
   y=107+j*159.0;x=L+36;w=END-x;f=languagefont(c)
   self.label(L,y+22,'#'+str(p['rank']),B,11.8,RUST,limit=32)
   self.label(x,y+23,p['name'],H,18.1,INK,limit=w-17,mi=12.6)
   self.arrow(END-5,y+16,HOT,4,True)
   area=p['area'];loc=p['native'] or p['category']
   if loc==p['category'] or all(ord(a)<256 for a in loc):f=S
   aw=self.label(END,y+39,area,R,11.6,GRAY,'r',limit=146)
   self.label(x,y+39,loc,f,11.5 if f!=S else 11.2,GRAY,limit=w-aw-12,mi=9.2)
   self.link(L-5,y+1,FULL+10,40,mapurl(p))
   self.scores(p,x,y+55,w)
   flags='Second look' if p['second'] else 'One platform' if len(p['sources'])==1 else ('Combined %.2f'%p['avg'])
   mark=p['reason'].upper()
   self.label(x,y+74,mark,B,10.0,RUST)
   self.label(END,y+74,flags,S,10.2,RUST if p['second'] else GRAY,'r')
   why,tip=p['why'],p['note']
   sz=11.8;lead=13.9
   while True:
    a,b=wrap(why,S,sz,w),wrap(tip,R,sz,w)
    if len(a)+len(b)<=5:break
    sz-=.09
    if sz<10.9:break
   if len(a)+len(b)>5:
    sz=11.12;lead=11.85
    a,b=wrap(why,S,sz,w),wrap(tip,R,sz,w)
    assert len(a)+len(b)<=6,(c,p['name'],a,b)
   ky=y+89
   for ln in a:self.label(x,ky,ln,S,sz,INK,limit=w);ky+=lead
   ky+=3.0
   for ln in b:self.label(x,ky,ln,R,sz,COPY,limit=w);ky+=lead
   assert ky-lead<=y+152,(c,p['name'],ky-lead-y)
   if j<3:self.line(L,y+159,END,y+159)
  self.foot(c,nxt='Outing A' if i==nsection(c)-1 else 'More picks',back='Overview' if not i else 'Previous')
  self.done()
 def outing(self,c,d,r,i):
  m=meta(c);stops=[d[k] for k in r['ids']];num=len(stops)
  assert 2<=num<=5
  self.new(c+'r'+str(i),chr(65+i)+'  '+r['title'],1)
  self.top(c,'OUTING   /   '+chr(65+i))
  self.label(L,81,r['title'],T,28.5,INK,limit=FULL,mi=20.5)
  lines=self.paragraph(L,105,r['info'],FULL,4,12.65,16,mi=11.7)
  t=120+(lines-1)*16
  h=195+((5-num)*39)+(4-lines)*16
  self.chart(c,stops,t,h)
  y=t+h+37
  self.label(L,y,'Tap stops for maps and ratings for sources. Rail distances are direct.',S,10.6,COPY,limit=FULL)
  self.line(L,y+10,END,y+10)
  y+=10;row=(742-y)/num
  for j,p in enumerate(stops):
   cy=y+j*row;cx=L+33;w=END-cx
   up=(row-61)/2
   self.badge(L+11,cy+up+12,str(j+1),10.8,RUST)
   self.label(cx,cy+up+18,p['name'],S,14.6,INK,limit=w-19,mi=11.2)
   self.arrow(END-6,cy+up+12,HOT,4,True)
   sta=p['station']
   if sta:loc='Rail   '+sta[0]+'  ·  '+format(sta[1],',')+' m'
   else:loc=p['area']+'  ·  '+p['category']
   self.label(cx,cy+up+35,loc,R,11.55,GRAY,limit=w)
   self.link(L-4,cy+1,FULL+8,up+37,mapurl(p))
   self.scores(p,cx,cy+up+51,w)
   if j<num-1:self.line(L,cy+row,END,cy+row)
  self.foot(c,back=SHORT[c]+' overview',before=c,nxt='Outing '+chr(66+i) if i<4 else (SHORT[self.codes[self.codes.index(c)+1]] if c!=self.codes[-1] else 'Guide notes'))
  self.done()
 def end(self):
  self.new('notes','How to use the guide')
  self.top('','GUIDE NOTES')
  self.label(L,85,'How to use the guide',T,31,INK)
  blocks=[
   ('Move around the guide','Tap City Atlas for the destination index. A city name in the header opens its overview. Tap a letter on the map for an outing. Place names open Amap in mainland China and Google Maps elsewhere. External links need a connection.'),
   ('Follow the numbers','Each # is a rank within one city. The first visits are an editorial selection in rank order. All outing stops come from the same city list. Numbers on an outing map show visit order.'),
   ('Read the evidence','Tap a rating for the largest listing. Google figures come via Wanderlog or Top-Rated.Online. Ctrip, Jalan and Tripadvisor supply other listings. A second rating in orange falls below 4.3. The ≈ symbol marks a rounded count.'),
   ('Understand the order','All stops have a rating of at least 4.3 from 100 or more reviews on one platform. The score blends ratings, review volume and agreement. A second look allows a smaller margin with two substantial sources. The atlas explains every cutoff.'),
   ('Check before leaving','Online attention can miss local favourites or overstate older attractions. Visit info links to the venue or a visitor guide. Check access and hours. Rail distances measure a straight line to one nearby station.')]
  y=114
  for head,t in blocks:
   self.label(L,y,head,S,14,INK);lines=self.paragraph(L,y+18,t,FULL,5,12,15.55,mi=11.6)
   y+=40+lines*15.55
  self.audits.append(('end',y));assert y<663,y
  self.line(L,659,END,659)
  self.label(L,679,'DEC 2026    /    CITY ATLAS',B,10.2,RUST)
  self.label(L,698,'Maps and rail reference © OpenStreetMap contributors, ODbL 1.0.',R,11,GRAY,limit=FULL)
  self.link(L-4,684,FULL+8,20,'https://www.openstreetmap.org/copyright')
  self.label(L,715,'Names and notes are in the main atlas. See the data pack for sources.',R,10.9,GRAY,limit=FULL)
  self.label(L,732,'Type set in Newsreader, DM Sans and Noto Sans.',R,10.9,GRAY)
  self.foot(back='Destinations',before='index');self.done()
def main():
 codes=sys.argv[1:] or CODES
 fonts=prepare(codes)
 for alias,path in fonts.items():fm.registerFont(TTFont(alias,path))
 dest=work/'proof.pdf' if sys.argv[1:] else Path('../outputs/city-atlas-revised/First-Visits.pdf')
 w=Write(codes,dest);w.finish()
if __name__=='__main__':main()
