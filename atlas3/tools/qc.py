"""Inspect the evidence for specific identity, destination, entrance and routing questions."""
import json,re,csv,math,sys
from pathlib import Path
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
def rx(path):return json.loads((ROOT/path).read_text())
def rows(path):return [s.split('\t')for s in (ROOT/path).read_text().splitlines()if s.strip()]if (ROOT/path).is_file()else []
def save(path,entries):
 l=['\t'.join(str(s).strip()for s in r)for r in entries]
 (ROOT/path).write_text(''.join(r+'\n'for r in l))
def amend(c,kind,data,sub='staging'):
 f=f'{sub}/{c}.{kind}.tsv'
 d={r[0]:r for r in rows(f)}
 for r in data:
  if len(r)==1:d.pop(r[0],None)
  else:d[r[0]]=r
 save(f,d.values())
def loc(a,b):
 r=math.pi/180
 a0,a1=a;b0,b1=b
 return round(math.hypot((a0-b0),(a1-b1)*math.cos((a0+b0)*r/2))*111195)
class Q:
 def __init__(self,c,base='candidate'):
  self.c=c
  arr=rx(f'{base}/{c}.json')
  self.arr=arr
  self.d={k:x for x in arr for k in [x['key']]+[y['key']for y in x['obs']]}
  self.pins={x['key']:(x['lat'],x['lon'])for x in arr}
  self.notes={x[0]:x for f in ['blind/'+c+'/team','staging']for x in rows(f'{f}/{c}.picks.tsv')}
  for keys,t in rows(f'staging/{c}.drop.tsv'):
   for k in keys.split():self.notes.pop(k,None)
  self.rail=[[ref,y,x,e,n,'station']for y,x,e,ref,n in rx('common/geo/'+c+'-stations.json')]
 def search(self,s,attr=('name','native','alt')):
  return [a['key']for a in self.arr if re.search(s,' '.join(str(a.get(k))for k in attr),re.I)]
 def pr(self,keys,evidence=True,why=False):
  for k in keys.split()if isinstance(keys,str)else keys:
   if k not in self.d:print('Unmatched',k);continue
   a=self.d[k];n=a['key']
   print(n,a['g'],a['state'],a['band'],round(a['q'],3),' '.join(self.notes.get(n,[])[2:4]),a['name'],a['area'],a['lat'],a['lon'],a['addr'][:75],a['pinnote'])
   if evidence:
    for z in a['obs']:print('  ',z['key'],z['r'],z['v'],z.get('status') or '-',z.get('lat'),z.get('lon'),z['name'][:54],str(z.get('addr') or '')[:62],str(z.get('website')or '')[:43])
   if why:print(' ',a['reason'],a['url'])
 @property
 @lru_cache(None)
 def poi(self):return rx('common/geo/'+self.c+'-poi.json')
 @property
 @lru_cache(None)
 def entry(self):return rx('checks/'+self.c+'.entry.json')
 @property
 @lru_cache(None)
 def cross(self):return rx('checks/'+self.c+'.cross.json')
 def junction(self,k,pat,le=650,n=6):
  p=self.pins[k]
  l=[(loc(p,r[1:3]),r)for r in self.cross if abs(p[0]-r[1])<le/110000 and abs(p[1]-r[2])<le/79000 and re.search(pat,' '.join(r[3:]),re.I)]
  print(k,' | '.join(f'{d} {r[0]} {r[3]}'for d,r in sorted(l)[:n] if d<=le))
 def doors(self,keys,pat='Rail|Entry|Gate|Trail',le=350,n=10):
  for k in keys.split():
   p=self.pins[k];print(k,self.notes.get(k,['','','',self.d[k]['name']])[3],*p)
   opts=sorted((loc(p,r[1:3]),r) for r in self.entry if abs(p[0]-r[1])<le/110000 and abs(p[1]-r[2])<le/79000 and re.search(pat,' '.join(r[3:]),re.I))
   print('  ',' | '.join(f"{d} {t[0]} {' '.join(str(x)for x in t[3:] if x)}"for d,t in opts[:n]if d<=le))
 def find(self,s,near='',rail=False,le=1200,limit=15):
  a=self.pins.get(near,near) if near else None
  data=self.rail if rail else self.poi
  found=sorted((loc(a,p[1:3])if a else 0,p)for p in data if (not a or abs(a[0]-p[1])<le/110000 and abs(a[2-1]-p[2])<le/82000)and re.search(s,' '.join(str(v)for v in [p[0]]+p[3:]),re.I))
  for d,p in [i for i in found if i[0]<=le][:limit]:print(d,*p)
 def around(self,keys,le=800,groups='ASFER'):
  for k in keys.split():
   near=self.pins[k];print(k,self.notes[k][3] if k in self.notes else self.d[k]['name'],*near)
   match=sorted((loc(near,self.pins[j]),r[1],j,r[3])for j,r in self.notes.items() if r[1]in groups and j!=k)
   print('   ',' | '.join(f'{d} {g} {key} {title}'for d,g,key,title in match if d<=le))
 def legs(self,keys):
  parts=keys.split()
  print([(loc(self.pins[j],self.pins[k]),self.notes[j][3],self.notes[k][3])for j,k in zip(parts,parts[1:])])
 def edit(self,k,reason,**kwargs):
  rec=self.notes[k].copy()
  for key,val in kwargs.items():rec['key cat grade name native tag why tip web'.split().index(key)]=val
  self.notes[k]=rec
  amend(self.c,'picks',[rec]);amend(self.c,'why',[(k,reason)])
 def drop(self,k,reason):
  amend(self.c,'drop',[(k,reason)])
  amend(self.c,'picks',[(k,)])
  self.notes.pop(k,None)
 def pin(self,k,ident,reason):
  p=next(row for rows in (self.rail,self.entry,self.poi,self.cross) for row in rows if row[0]==ident)
  typ={'n':'node','w':'way','r':'relation'}[ident[0]]
  url='https://www.openstreetmap.org/'+typ+'/'+ident[1:]
  print(k,ident,p[3:5],str(loc(self.pins[k],p[1:3]))+' m' if all(self.pins[k]) else 'new coordinate')
  amend(self.c,'pins',[(k,p[1],p[2],url,reason)])
  self.pins[k]=p[1:3]
 def train(self,k,ident):
  p=next(row for row in self.rail if row[0]==ident)
  print(k,ident,p[3:5],str(loc(self.pins[k],p[1:3]))+' m' if all(self.pins[k]) else 'new coordinate')
  amend(self.c,'rail',[(k,ident)])
 def start(self,k,ident,label,category='Trailhead'):
  p=next(r for data in [self.rail,self.entry,self.poi,self.cross]for r in data if r[0]==ident)
  print(k,ident,label,p[3:5],loc(self.pins[k],p[1:3]))
  amend(self.c,'start',[(k,category,label,p[1],p[2],ident)])
