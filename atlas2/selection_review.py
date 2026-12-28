"""Standalone seven-page selection and sensitivity report generated from the published ledger."""
from pathlib import Path
from collections import Counter
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import json,csv,sys,os,math,re
from faceprep import prepare
from urllib.parse import urlsplit
W,H=595.28,841.89
L=41;R=W-L;span=R-L
ink='112F30';teal='175951';mid='38796E';sub='475F5F';coral='B34127';hot='C9502F';sea='B4D9CE';pale='EFF5F2';cream='F8F5EA';white='FFFFFF';rule='D3DEDA';light='F1F4F1'
reg='InkRegular';semi='InkSemibold';bold='InkBold';head='Title';ser='Book'
for alias,file in prepare([]).items():fm.registerFont(TTFont(alias,file))
def data(k):return json.loads(Path('release/'+k+'.json').read_text())
def n(a):return f'{a:,}'
cids='sh ty ky os sz bj tw hk sg'.split()
db={c:data(c+'.dossier')for c in cids}
m={c:d['meta']for c,d in db.items()}
places={c:data(c+'_final')for c in cids}
idx={c:{q['k']:q for q in d['places']}for c,d in db.items()}
def get(k):return sum(q[k] for q in m.values())
def ns(k):return n(get(k))
allchecks=data('challenge')
checks=allchecks['cities']
for c in cids:
 assert all(m[c]['size']==len(places[c]) for c in cids)
 assert m[c]['size']<=500 and m[c]['firstDate']==m[c]['lastDate']=='2026-12-26'
out=Path(sys.argv[1])if len(sys.argv)>1 else Path('../outputs/city-atlas-revised/Selection-review.pdf')
q=canvas.Canvas(str(out),pagesize=(W,H),pageCompression=1,invariant=1)
q.setTitle('How the places were chosen | City Atlas');q.setAuthor('City Atlas');q.setSubject('Selection evidence, limits and a guide to the nine rankings')
def col(c):return HexColor('#'+c)
def rect(x,y,w,h,c):q.setFillColor(col(c));q.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,xe,ye=None,c=rule,z=.6):
 q.setLineWidth(z);q.setStrokeColor(col(c));q.line(x,H-y,xe,H-(ye or y))
def dot(x,y,r,c):q.setFillColor(col(c));q.circle(x,H-y,r,fill=1,stroke=0)
def width(t,f,z):return fm.stringWidth(t,f,z)
def text(x,y,t,z=11,f=reg,c=ink,align='l',lim=None):
 t=str(t);ww=width(t,f,z)
 if lim and ww>lim:z=z*lim/ww;ww=width(t,f,z)
 assert z>=8.24,(t,z,lim)
 if align=='r':x-=ww
 elif align=='c':x-=.5*ww
 assert x>5 and x+ww<W-4 and y>5 and y<H-5,(page,t,x+ww)
 assert all(fm.getFont(f).face.charToGlyph.get(ord(a),0) for a in t),(t,f,[a for a in t if not fm.getFont(f).face.charToGlyph.get(ord(a),0)])
 q.setFillColor(col(c));q.setFont(f,z);q.drawString(x,H-y,t)
 return ww
def para(x,y,t,w=span,z=11,step=15,f=reg,c=sub,maxLines=10):
 lines=[];cur=''
 for a in t.split():
  if width((cur+' '+a).strip(),f,z)>w:
   lines.append(cur);cur=''
  cur=(cur+' '+a).strip()
 if cur:lines.append(cur)
 assert len(lines)<=maxLines,(page,y,len(lines),t)
 for j,row in enumerate(lines):text(x,y+step*j,row,z,f,c)
 return y+step*(len(lines)-1)
def url(x,y,t,where,z=9.6,c=teal,lim=None):
 assert urlsplit(where).scheme=='https' and urlsplit(where).hostname
 w=text(x,y,t,z,semi,c,lim=lim)
 line(x,y+2,x+w,c=c,z=.42)
 q.linkURL(where,(x-1,H-y-4,x+w+1,H-y+z),relative=0,thickness=0)
 return x+w
def nav(x,y,t,j):
 w=text(x,y,t,9,semi,ink if j==page else teal)
 if j==page:line(x,y+4,x+w,c=hot,z=1.6)
 q.linkRect(t,'p'+str(j),(x-2,H-y-6,x+w+2,H-y+11),relative=0,thickness=0)
 return x+w
def begin(i,title,chapter,deck):
 global page
 page=i
 q.bookmarkPage('p'+str(i));q.addOutlineEntry(title,'p'+str(i),level=0)
 # Compass, set in the same colours as the interactive atlas.
 a=L+10;b=H-35;q.setLineWidth(1.1);q.setStrokeColor(col(ink));q.circle(a,b,10,stroke=1,fill=0)
 p=q.beginPath();p.moveTo(a+5,b+7);p.lineTo(a-6,b+1);p.lineTo(a,b-1);p.lineTo(a+3,b-7);p.close()
 q.setFillColor(col(hot));q.drawPath(p,fill=1,stroke=0)
 text(L+28,40,'City Atlas',17,ser)
 text(R,37,'SELECTION REVIEW     /     26 DEC 2026',9,bold,sub,'r')
 line(L,56,R)
 text(L,85,'0'+str(i)+'    /    '+chapter.upper(),10,bold,coral)
 text(L,130,title,34,head,ink,lim=span)
 para(L,154,deck,z=12,step=16,c=sub,maxLines=3)
 line(L,782,R)
 x=L
 for j,t in enumerate(['Results','Rules','Examples','Platforms','Sensitivity','Japan','Coverage'],1):x=nav(x,805,t,j)+20
 text(R,805,f'{i}   /   7',9,semi,sub,'r')
def finish():q.showPage()
def h2(x,y,t):text(x,y,t,18.6,ser)
def small(x,y,t):text(x,y,t.upper(),9.2,bold,coral)
def lead(x,y,ix,t):
 dot(x+9.5,y-5,9.5,teal);text(x+9.5,y-1.6,ix,9.6,bold,white,'c')
 text(x+28,y,t,13.2,semi)
def shade(y,hh,j,highlight=False):
 if j%2==0 or highlight:rect(L,y,span,hh,pale if highlight else light)
def headings(y,names,locs):
 rect(L,y,span,25,ink)
 for j,(label,x)in enumerate(zip(names,locs)):text(x,y+16,label,9.35,bold,white,'r' if j else'l')
def endrule(y):
 line(L,y,R,c=teal,z=1)
def overview():
 begin(1,'Which places earn the trip?','Results',f'Of {ns("pool")} locations screened across nine cities, {ns("size")} earned a place. Each passed a review test and offered a specific experience a visitor could reasonably regret missing.')
 tot=get('size')
 blocks=[(ns('total'),'rating and count pairs'),(ns('eligible'),'passed the review test'),(ns('visitorLoss'),'set aside after review'),(str(tot),'places in the guide')]
 xx=[L,177,305,441]
 for i,((a,b),x) in enumerate(zip(blocks,xx)):
  text(x,229,a,26,ser,teal if i<3 else coral)
  text(x,246,b,9.7,semi,sub)
 names=['City','Screened','Passed','Selected','Top by score']
 xx=[L+9,190,251,315,332]
 rect(L,270,span,26,ink)
 for i,(a,x)in enumerate(zip(names,xx)):text(x,287,a,9.8,semi,white,'l'if i in [0,4]else 'r')
 for i,c in enumerate(cids):
  row=m[c];y=296+i*29
  shade(y,29,i)
  for j,(x,t)in enumerate(zip(xx,[row['city'],n(row['pool']),n(row['eligible']),n(row['size']),places[c][0]['name']])):
   text(x,y+19,t,10.8 if j!=4 else 10.35,semi if j in [0,3]else reg,teal if j==3 else ink,'l'if j in [0,4]else'r',lim=R-x-4 if j==4 else None)
 endrule(558)
 para(L,577,'The Passed column counts places that met the numerical test. The last column shows the leader by score in each city. You might choose a different place to begin a first visit.',z=10.3,step=13.4,maxLines=2)
 h2(L,627,'Why the lists have different lengths')
 para(L,649,'The earlier edition filled 300 slots per destination. That forced weaker places into some lists. This edition has a ceiling of 500 per city and no minimum. Every place that passed both tests fit under the ceiling. Taipei covers the twelve districts of Taipei City.',z=11.2,step=15,maxLines=4)
 rect(L,704,span,58,pale)
 text(L+13,725,'Where to begin',11.5,bold,teal)
 count=sum(len(q['picks'])for q in m.values());routes=sum(len(q['routes'])for q in m.values())
 para(L+13,743,f'Try the {count} first-visit picks and {routes} outings in the pocket guide. For a more cautious shortlist, choose Strongest support in the atlas. It keeps {ns("certain")} stops across the nine cities.',span-27,10.4,13.6,c=ink,maxLines=2)
 finish()
def rules():
 begin(2,'How a place qualifies','Rules','The published ratings and counts are observations. The cutoffs and the value of a detour are judgements. Only the numerical score sets the final order within a city.')
 lead(L,212,'1','Match an experience to an address')
 para(L,232,'Check the branch, local spelling, map pin and access. Keep one rating and its own review count per platform. Google ratings from Wanderlog and Top-Rated.Online count as one platform. Ctrip, Tripadvisor and, in Japan, Jalan are the other sources. Use the largest count N as the popularity measure. Adding counts could double-count visitors.',maxLines=5)
 lead(L,316,'2','Require broad approval and check for serious disagreement')
 para(L,336,'The largest listing must reach 4.2 stars. At least one listing must reach 4.3 from 100 reviews. Any rating below 3.5 from 100 reviews blocks entry. A rating below 4.0 also blocks entry if its count reaches both 100 and a quarter of N.',maxLines=4)
 rect(L,396,span,174,pale)
 a=L+14
 a+=text(a,419,'Score  =  (C × N + 400) / (N + 100)  +  0.15 × log',13.9,semi,teal)
 a+=text(a,422,'2',9.35,semi,teal)
 text(a,419,'(N / B)  +  G',13.9,semi,teal)
 qterms=[
 ('C','Blend the ratings, weighting each by the square root of its count. The first term pulls smaller samples toward a four-star baseline.'),
 ('B','Use twice the median leading count from an earlier, fixed city sample. Round to the nearest 100, bounded by 100 and 1,000. Doubling N adds 0.15.'),
 ('G','Add 0.15 if at least two ratings are 4.3 or higher and none is lower, considering only listings with at least 50 reviews. Smaller samples still affect C.')]
 for i,(k,txt) in enumerate(qterms):
  y=447+i*38
  text(L+15,y,k,11.6,bold,teal)
  para(L+41,y,txt,span-57,10.6,13.7,c=ink,maxLines=2)
 para(L,594,'Require C of 4.25 and a score of 4.70. With two or more platforms each at 4.2 or higher from at least 100 reviews, the floors become 4.20 and 4.60. All other rules still apply. Scores can exceed five. Use unrounded figures for decisions.',maxLines=3)
 lead(L,661,'3','Give the visitor a specific reason to go')
 para(L,680,'Keep a distinctive site or collection, a local tradition or a rare experience. Check alternatives and overlap. Two stops in the same complex need separate evidence and genuinely different visits. A favourite that missed the numbers gets no exception.',maxLines=4)
 line(L,735,R)
 q0=places['sh'][0]
 assert q0['key']=='c75611'
 text(L,754,'The Bund',10.7,bold,teal)
 text(L+73,754,f'C = {q0["avg"]:.4f}      N = {n(q0["reviews"])}      B = {q0["b"]}      G = {q0["confirmation"]:.2f}      Score = {q0["score"]:.4f}',10.4,semi,ink)
 x=L
 for o in q0['sources']:
  x=url(x,770,f'{o["source"]}   {o["rating"]:.1f} from {n(o["reviews"])}',o['url'],9.2)+22
 finish()
def cases():
 begin(3,'What changed a decision?','Examples','High review volume can conceal disagreement. A broad label can also hide a place worth the trip. These are six decisions you can inspect in the ranking audit.')
 ex=[
  ('sh','c81728','Shanghai Zoo','Evidence veto','Ctrip gives it 4.8 from 27,967 reviews. A 3.4 from 659 Tripadvisor reviews triggers the disagreement rule. The two audiences can value the experience differently.',None),
  ('ty','w6773559','Sushi Making Tokyo','Visitor test','Two perfect 5.0 averages cover 8,377 and 4,116 reviews. The same operator offers a similar nigiri and maki lesson in Osaka. We found too little specific to this studio.',('Compare the Osaka class','https://sushimakingjapan.com/osaka')),
  ('tw','w79397','Ningxia Night Market','Possible miss','Google shows 4.2 from 61,704 reviews. Tripadvisor shows 4.1 from 1,430. The volume is clear. Neither audience reaches the required 4.3, even though a street-food specialist could love this market.',None),
  ('os','w860','Kema Sakuranomiya Park','Second look','Google alone shows 4.2 from 2,638 reviews. Matching a second listing at 4.3 from 265 brings the riverside park over the lower floor. The score is 4.624.',None),
  ('sz','c10558972','Yangtai Mountain','Recovered','The first review treated it as ordinary green space. Shenzhen’s guide describes a 587-metre mountain, waterfall and reservoir landscape. That establishes a reason to make the climb.',None),
  ('bj','c99184','Dingling Tomb','Recovered','An initial decision favoured Changling. The team restored Dingling because you can descend into excavated burial chambers. The smaller ratings of 4.1 and 3.7 still warrant caution.',None)
 ]
 for j,(c,k,name,badge,txt,extra)in enumerate(ex):
  a=idx[c][k];y=196+96*j
  assert bool(a['rank'])==(j>=3)
  line(L,y,R)
  x=L+157
  label=m[c]['city'].upper()+'   /   '+(('#'+str(a['rank']))if a['rank']else'SET ASIDE')
  text(L,y+21,label,8.85,bold,teal if a['rank']else coral)
  para(L,y+44,name,146,15.3,17,ser,ink,maxLines=2)
  text(L,y+80,badge,9.5,semi,sub)
  para(x,y+20,txt,R-x,10.9,14.25,c=ink,maxLines=4)
  pos=x
  for o in a['obs'][:2]:
   src=o['src'].replace(' via Wanderlog','').replace(' via Top-Rated.Online','')
   pos=url(pos,y+80,src,o['url'],9.35)+13
  if extra:pos=url(pos,y+80,*extra,z=9.35)+13
  if c=='sz':pos=url(pos,y+80,'Municipal guide',next(z for z in places[c]if z['key']==k)['site'],9.35)+13
  text(R,y+80,c+'-'+k,8.85,reg,sub,'r')
  assert pos<R-50
 finish()
def counts_table(y,labels,xs,by):
 headings(y,labels,xs)
 for j,c in enumerate(cids+['sum']):
  y+=25 if j==0 else 24
  shade(y,24,j,j==9)
  if j==9:endrule(y)
  text(xs[0],y+16,m[c]['city']if j<9 else'All cities',10.45,semi,ink)
  for k,(x,dim)in enumerate(zip(xs[1:],by)):
   v=sum(dim(a)for a in cids)if c=='sum'else dim(c)
   text(x,y+16,n(v),10.6,semi if j==9 or k==len(by)-1 else reg,teal if k==len(by)-1 else ink,'r')
 endrule(y+24)
def comparison():
 from matched import process
 part,diff=process()
 overall=sum(part.values(),Counter())
 total=overall['lose']+overall['gain']
 begin(4,'What do extra ratings change?','Platforms',f'For {n(overall["paired"])} places we could compare two or more platforms. Using every matched rating changed {n(total)} numerical decisions relative to the largest listing alone. The review count for popularity stayed fixed.')
 keys=['paired','lead','lose','gain','full','gainRanked']
 cols=['City','Matched','Lead only','Lost','Gained','All sources','Added to guide']
 xs=[L+8,183,253,303,359,436,R-10]
 def value(k):return lambda c:part[c][k]
 counts_table(201,cols,xs,[value(k)for k in keys])
 for c,a in part.items():assert a['lead']-a['lose']+a['gain']==a['full']
 para(L,487,f'Lead only and All sources count numerical passes. Of the {overall["gain"]} places that gained a pass, {overall["gainRanked"]} also passed the visitor test. A reversal shows how evidence affected the decision. It cannot prove that either decision reflects every visitor’s experience.',z=10.6,step=14,maxLines=3)
 h2(L,553,'Why the Shenzhen shortlist changed')
 para(L,575,'Among 138 places with multiple platforms, the number of numerical passes stayed at 40. Nine places fell out and nine gained a pass. Seven of the latter earned a place in the guide.',z=10.9,step=14.5,maxLines=2)
 notes=[
  ('c10558976','Dongmen Old Street','Lost a pass','Ctrip’s 4.6 from 1,096 reviews passed alone. Tripadvisor’s 3.9 from 470 triggered the disagreement rule, even with Google at 4.5.'),
  ('c83239','Dafen Oil Painting Village','Gained a pass','Tripadvisor’s 4.2 from 573 reviews fell short alone. Ctrip gave it 4.5 from 341 and Google 4.4 from 214. The resulting 4.674 clears the two-platform threshold.')
 ]
 for i,(key,title,flag,detail)in enumerate(notes):
  p=idx['sz'][key]
  assert any(v['k']==key for _,_,_,v in diff['sz'])
  assert bool(p['rank'])==bool(i)
  off=607+i*86
  line(L,off,R)
  text(L,off+19,flag.upper(),9.15,bold,teal if i else coral)
  para(L,off+40,title,151,15.3,17,ser,ink,maxLines=2)
  pos=L+160
  para(pos,off+18,detail,R-pos,10.85,14.1,c=ink,maxLines=4)
  for o in p['obs']:
   title=o['src'].split(' via ')[0]
   pos=url(pos,off+71,title,o['url'],9.5)+14
  text(R,off+71,'sz-'+key,8.85,reg,sub,'r')
 finish()
def risks():
 begin(5,'How stable is the list?','Sensitivity','Small differences matter most near a cutoff. Each check changes one assumption and keeps the matched places fixed. The columns overlap, so their totals cannot be added.')
 labels=['City','Selected','Single','Second','Drop','Gain','Stable','Strongest']
 xs=[L+8,174,228,285,335,390,453,R-10]
 counts_table(202,labels,xs,[lambda c:m[c]['size'],lambda c:m[c]['single'],lambda c:m[c]['second'],lambda c:m[c]['tickDown'],lambda c:m[c]['tickUp'],lambda c:m[c]['stable'],lambda c:m[c]['certain']])
 sections=[
 ('Single and second',f'{ns("single")} selections rely on one review platform. The {ns("second")} in the Second column qualified only because two substantial ratings let them use the lower thresholds.'),
 ('Drop and gain','Drop counts selections that could fail if one rating fell 0.1. Gain counts places that could clear the numbers if one rating rose 0.1. They would still need a visitor review.'),
 ('Stable',f'{ns("stable")} selections keep a numerical pass after any one platform is removed. The others depend on at least one specific source.'),
 ('Strongest support',f'{ns("certain")} are stable, clear both standard tests and have no rating below 4.3. They clear the applicable cutoffs by at least 0.05 and survive a 0.1-star drop or either weight change.')]
 for j,(t,s) in enumerate(sections):
  x=L+(j%2)*267;y=501+103*(j//2)
  text(x,y,t,13.25,semi,teal)
  para(x,y+18,s,241,10.6,13.6,c=ink,maxLines=6)
 rect(L,695,span,68,cream)
 text(L+14,715,'What if popularity matters less?',12,semi,ink)
 a,b=(sum(z['sens'][i]['keep']for z in m.values())for i in ['10','20'])
 para(L+14,734,f'At 0.10 points per doubling, {n(a)} of {ns("size")} selections still pass. At 0.20, {n(b)} pass. Use the audit to test different weights and see the effect on ranks and numerical eligibility.',span-28,10.5,13.2,c=ink,maxLines=2)
 finish()
def japan():
 from local_context import out as dining,method
 begin(6,'When rating systems differ','Japan','We matched the five highest-ranked restaurants or cafés in each Japanese city to the same branch on Tabelog. The first column gives the city rank across all categories. Select a venue or a score to see its source.')
 y=204
 for c in ('ty','ky','os'):
  rect(L,y,span,24,ink)
  text(L+9,y+16,m[c]['city'],10.5,semi,white)
  for x,key in [(359,'Lead rating'),(416,'Reviews'),(481,'Tabelog'),(R-9,'Reviewers')]:
   text(x,y+16,key,9.3,bold,white,'r')
  y+=24
  top=[r for r in places[c]if r['group']in ('F','C')][:5]
  for j,p in enumerate(top):
   d=dining[c][p['key']]
   assert p['name']==d['guide_name'] and d['batch']=='Main sample'
   shade(y,22,j+1)
   text(L+9,y+14.6,'#'+str(p['rank']),9.6,semi,sub)
   x=L+40
   url(x,y+14.6,p['name'],p['url'],10.15,lim=212)
   text(359,y+14.6,f'{p["rating"]:.1f}',10.25,semi,ink,'r')
   text(416,y+14.6,('≈ 'if p['rounded']else'')+n(p['reviews']),10.2,reg,ink,'r')
   s=f'{d["tabelog_rating"]:.2f}'
   url(481-width(s,semi,10.2),y+14.6,s,d['tabelog_url'],10.2)
   text(R-9,y+14.6,n(d['tabelog_reviewers']),10.2,reg,ink,'r')
   y+=22
  endrule(y)
  y+=9
 h2(L,661,'Read the figures on their own terms')
 para(L,682,'Ise Sueyoshi’s largest listing is on Tripadvisor. The other fourteen lead ratings come from Google via directories. Tabelog weights reviewers by category expertise. Its reviewer count is shown for context and its score stays separate from the ranking. The ≈ symbol marks a rounded count.',z=10.8,step=14.1,maxLines=4)
 url(L,744,'How Tabelog calculates its score',method,10.2)
 text(R,744,'See Japan dining.csv for addresses and branch checks.',9.6,reg,sub,'r')
 finish()
def discovery():
 total=sum(allchecks['counts'].values())
 begin(7,'What could still be missing?','Coverage',f'We revisited {total} questions about sights, neighbourhoods, dishes and activities. These deliberately chosen checks show where a search can fail. They cannot measure overall recall.')
 def dim(k):return lambda c:checks[c]['count'].get(k,0)
 labels=['City','Checks','Direct','Partial','Related','Below','Held','Closed','Out','Gap']
 xs=[L+8,172,222,272,322,369,410,460,502,R-10]
 counts_table(201,labels,xs,[lambda c:len(checks[c]['items'])]+[dim(v) for v in ('Direct','Part','Related','Screen','Withheld','Closed','Outside','Gap')])
 para(L,487,'Direct means the question has a matching selection. Partial covers part of it. Related means a nearby or similar experience qualified. Below missed the numbers. Held fell short on visitor value. Closed covers access flags. Out is outside scope. Gap is unresolved.',z=10.6,step=14,maxLines=4)
 h2(L,559,'Where to be especially careful')
 a=m['sz'];b=m['tw']
 para(L,581,f'Shenzhen has thinner public coverage. Dropping Ctrip would remove {a["loss"]["c"][1]} of its {a["size"]} places. Dropping Google would remove {b["loss"]["g"][1]} of Taipei’s {b["size"]}. Restaurants, street stalls and new openings that rely on local apps can be missed. A missing place may simply lack usable data.',z=11.1,step=14.5,maxLines=4)
 para(L,650,'Twelve questions remain unresolved, including Shajing oyster cooking, Osaka pressed sushi and venues for Shanghai pingtan storytelling. A neighbourhood, ticket or tour rating cannot fill in for a particular kitchen or performance.',z=11.1,step=14.5,maxLines=4)
 line(L,702,R)
 text(L,722,'Check the evidence yourself',12.2,semi,teal)
 para(L,740,'The ranking audit links the questions to individual decisions. Method.txt documents every rule, including tie breaks. Reviewers were AI agents. Ratings and access information can change, so check the venue before a special journey.',z=10.2,step=12.8,maxLines=3)
 finish()
def render():
 overview();rules();cases();comparison();risks();japan();discovery()
 q.save()
 import fitz
 f=fitz.open(out)
 assert len(f)==7
 for j,p in enumerate(f):
  tt=p.get_text()
  assert len(tt)>680 and '�'not in tt and '____'not in tt
  links=p.get_links()
  assert len([v for v in links if 'page'in v])==7
  for v in links:
   if 'uri'in v:assert v['uri'].startswith('https://')
  print(j+1,len(tt),len(links))
  p.get_pixmap(matrix=fitz.Matrix(1.23,1.23)).save(f'checks/note-{j+1}.png')
 print(out,out.stat().st_size)
if __name__=='__main__':render()
