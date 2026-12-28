"""Generate inspection pairs for name and distance. Similarity never grants a rank or record link."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from tools.screen import *
from geography import gcjwgs
from rapidfuzz import fuzz,process
from collections import defaultdict,Counter
def namebase(s):
 return norm(re.sub(r'\s*[(（][^()（）]*[)）]','',s))
def table(p,rows):
 Path(p).write_text(''.join('\t'.join(clean(x if x!=0 else '0')or'-'for x in r)+'\n'for r in rows))
def loadp(c,folder):
 return read(root/folder/f'{c}.json')
class Finder:
 def __init__(self,c,arr):
  self.ids={k:x for x in arr for k in [x['key']]+[y['key']for y in x['obs']]}
  self.coords=defaultdict(list);self.index=defaultdict(list)
  for x in arr:
   if x.get('lat'):self.coords[(int(x['lat']*100),int(x['lon']*100))].append(x)
   for s in x.get('alt',[])+[x.get('title'),x.get('name'),x.get('native')]:
    if not s:continue
    for v in set([norm(s),namebase(s)]):
     if len(v)>1:self.index[v].append(x)
 def related(self,item,limit=4):
  lat,lon=item.get('lat'),item.get('lon')
  matches=defaultdict(dict);poss={}
  terms=set(norm(w)for w in [item['name'],namebase(item['name']),item.get('native')]+item.get('alt',[])if w)
  if lat:
   a,b=int(lat*100),int(lon*100)
   for i in range(a-1,a+2):
    for j in range(b-1,b+2):
     for q in self.coords[i,j]:
      d=distance((lat,lon),(q['lat'],q['lon']))
      if d<650:
       poss[q['key']]=q
  for t in terms:
   for term,rat,idx in process.extract(t,self.index.keys(),scorer=fuzz.ratio,limit=15,score_cutoff=56):
    for q in self.index[term]:poss[q['key']]=q
  for k in ['w'+str(item.get('id')),'t'+str(item.get('tripadvisorLocationId')),item.get('proposed_key')]:
   if k in self.ids:
    t=self.ids[k];poss[t['key']]=t
  candidates=[]
  for q in poss.values():
   refs=[norm(w)for v in q.get('alt',[])+[q.get('name'),q.get('native'),q.get('title')] if v for w in [v,namebase(v)]if len(norm(w))>1]
   a=max([fuzz.ratio(t,v)for t in terms for v in refs]+[0])
   if q.get('lat')and lat:d=round(distance((lat,lon),(q['lat'],q['lon'])))
   else:d=None
   score=a
   if d!=None:
    if d<800:score+=((36 if d<80 else 20 if d<220 else 6)+max(0,10-(d/9)))
    else:score-=min(23,(d-800)/150)
    if item.get('food')and q['g']!='F':score-=15
   if item.get('id')and 'w'+str(item['id'])in [r['key'] for r in q['obs']]:score+=60
   candidates.append((round(score),round(a),d,q))
  return sorted(candidates,key=lambda v:-v[0])[:limit]
def guide(c,key):
 if key=='M':
  for x in read(root/f'islands/{c}.michelin.json'):
   if not x['local_page']or x['label']!='BIB_GOURMAND':continue
   area,off=which_area(c,x['lat'],x['lon'])
   yield dict(x,area=area,off=off,food=True,source='Michelin • Bib Gourmand')
 elif key=='W':
  f=read(root/'raw/neighborhood'/f'{c}.json')
  for x in f['rows']:
   if x.get('rating')and x.get('numRatings'):continue
   lat,lon=x.get('latitude'),x.get('longitude')
   if lat and c in cn:lat,lon=gcjwgs(lat,lon)
   yield dict(x,source='Wanderlog • Neighborhoods',listpage=f['source'],url=('https://wanderlog.com'+x['path']if x.get('path')else f['source']),date=f['accessed'][:10],lat=lat,lon=lon)
 elif key=='G':
  for x in read(root/'calibration/editorial-control.json'):
   if x['code'][:2]!=c:continue
   yield dict(x,date=x['accessed'],listpage=x['publication'],source='City guide')
def choices(c,sub='GWM',path='pool'):
 finder=Finder(c,loadp(c,path))
 for key in sub:
  if key=='M'and c not in ['hk','tw','sg']:continue
  out=[];index=[];allcode=[]
  for i,x in enumerate(guide(c,key),1):
   code=c+key+str(i).zfill(2)
   allcode.append(dict(code=code,**{k:x[k]for k in ['source','name','url','listpage','date','lat','lon','off','label','native','id']if k in x}))
   test=finder.related(x,8)
   y=[code,x['name'],x.get('area',''),x.get('off','')]
   j=[]
   for score,a,d,q in test:
    z=[q['key'],a,d if d!=None else'-',q['g'],q['name'][:72],q['native'][:32],q['r'],q['v'],q['state']]
    out.append(y+z)
    if len(j)<3:j.append(f"{q['key']} {q['name'][:36]} {a}/{d if d!=None else'-'} {q['g']}{'+' if q['band']else''}")
   index.append([code,x['name'],*j])
  table(root/'checks'/f'{c}.{key}.pairs.tsv',out)
  table(root/'checks'/f'{c}.{key}.short.tsv',index)
  write(root/'checks'/f'{c}.{key}.check.json',allcode)
  print(c,key,len(index),flush=True)
if __name__=='__main__':
 for c in sys.argv[1:]or names:choices(c)
