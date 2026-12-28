"""Preserve paired public ratings only when the detail listing and category page agree on identity."""
from pathlib import Path
import sys,os,difflib,urllib.parse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.screen import *
from geography import gcjwgs
from itertools import groupby
from difflib import SequenceMatcher
def score(a,b):
 if not a or not b:return 0
 if min(len(a),len(b))>=5 and (a in b or b in a):return .95
 return SequenceMatcher(None,a,b).ratio()
def record(t,p):
 c=t['city'];z=p.get('record',{});idx=str(t['id'])
 if not z.get('latitude') or not z.get('longitude'):return 'no point'
 pid=z.get('placeId') or t.get('placeId')
 if t.get('placeId')and pid!=t['placeId']:return 'different Google id'
 if '/place/p/'+idx+'/'not in p['source']+'/':return 'redirected id'
 if not pid and z.get('name')and score(norm(t['name']),norm(z['name']))<.77:return 'moved?'
 lat,lon=float(z['latitude']),float(z['longitude'])
 if c in cn:lat,lon=gcjwgs(lat,lon)
 if not lat or not lon:return 'empty point'
 src=z if z.get('r')and z.get('v')else t
 r,v=src['r'],src['v']
 if not(0<r<=5 and v>0):return 'no reviews'
 web=z.get('website')or''
 if web and urllib.parse.urlparse(web).hostname in ('top-rated.online','www.top-rated.online'):web=''
 date=p['accessed'][:10]if src is z else t['date']
 k='d'+idx
 return dict(key=k,joint=k,platform='g',source='Google via Top-Rated.Online',name=clean(z.get('name') or t['name']),r=r,v=v,url=p['source'],listpage=t['catpage'],date=date,cat=[x for x in dict.fromkeys([t['category'],z.get('kind')])if x],kind='d',lat=round(lat,7),lon=round(lon,7),addr=clean(z.get('address')),website=web,printed=src.get('printed')or'',placeid=pid or '',closed=bool(z.get('closed')),updated=z.get('updated')or'',details=p['accessed'][:10],ratingpage=p['source']if src is z else t['catpage'])
def candidates(c,added):
 index=[];names0={}
 for old in read(root/'screen'/f'{c}.json'):
  edges=[norm(q)for q in old['alt']if norm(q)]
  index.append([old,edges])
  for t in edges:names0.setdefault(t,[]).append(old)
 for a in added:
  if a['closed']:continue
  u=norm(a['name']);area,off=which_area(c,a['lat'],a['lon'])
  if off>500:continue
  x=[]
  for old,edges in index:
   if old['key']==a['key']:continue
   m=round(distance((old['lat'],old['lon']),(a['lat'],a['lon']))) if old.get('lat')else 99999
   if m>800 and u not in edges:continue
   similarity=max((score(u,t)for t in edges),default=0)
   if m<50 or (m<800 and similarity>=.54)or (u in edges and len(u)>=3):x.append((m,round(similarity,2),old))
  if x:
   for m,s,old in sorted(x,key=lambda t:(1-t[1]+min(1,t[0]/600))):
    yield [a['key'],a['name'],a['r'],a['v'],m,s,old['key'],old['name'],old.get('native'),old['r'],old['v'],area,old['g']]
  index.append([dict(a,alt=[a['name']],g='?'),[u]])
def table(path,rows):
 out=['\t'.join(str(x or '')if x!=0 else '0'for x in r)for r in rows]
 tmp=Path(str(path)+'.tmp')
 tmp.write_text('\n'.join(out)+('\n'if out else ''));tmp.replace(path)
def run(codes,publish):
 jobs=read(root/'checks/jobs.json')
 for c in codes:
  out=[];dropped=[];initial=defaultdict(int)
  for t in jobs:
   if t['city']!=c:continue
   f=root/'raw/place'/f"{c}_{t['id']}.json"
   if not f.exists():continue
   obj=read(f);q=record(t,obj)
   if isinstance(q,str):
    dropped.append([t['id'],t['name'],q]);continue
   out.append(q)
   if q['closed']:initial['closed']+=1
   else:
    a,off=which_area(c,q['lat'],q['lon'])
    if off>(0 if c=='tw'else 500):initial['outside']+=1
    else:initial[types([q])]+=1
  folder=root/('new'if publish else 'checks')
  write(folder/f'{c}.add.json',out)
  table(root/'checks'/f'{c}.newpairs.tsv',list(candidates(c,out)))
  table(root/'checks'/f'{c}.newreject.tsv',dropped)
  print(c,len(out),len(dropped),dict(initial),flush=True)
if __name__=='__main__':run([c for c in sys.argv[1:]if c in names]or names,'--publish'in sys.argv)

