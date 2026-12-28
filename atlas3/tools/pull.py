"""Read earlier evidence files only. No guide, score, drop, category, short-list or rank fields."""
import sys,os
from pathlib import Path
root=Path('/workspace/atlas3')
os.chdir('/workspace/atlas2')
sys.path.insert(0,'.')
from unify import *
import statistics
FOLDERS={'sh':'china','bj':'china','sz':'china','ty':'japan','os':'japan','ky':'japan','tw':'taipei','hk':'hksg','sg':'hksg'}
SOURCE={'c':'Ctrip','w':'Google via Wanderlog','d':'Google via Top-Rated.Online','t':'Tripadvisor','j':'Jalan'}
def edits(c,x):
 p=Path('edits')/(c+'.'+x)
 return [l.strip() for l in p.read_text().splitlines() if l.strip()and not l.startswith('#')] if p.exists()else[]
def extract(c):
 d=all_rows(c)
 for path in [f'agents/{FOLDERS[c]}/{c}.new.json',f'release/{c}.added.json']:
  if not Path(path).exists():continue
  ch=load(path)
  for q in (ch.values()if type(ch)==dict else ch):
   k=q['key'];d[k]=q
   if q.get('lat')and q.get('lon'):q['area'],q['off']=which_area(c,q['lat'],q['lon'])
   else:q.update(lat=None,lon=None,area='',off=None)
   q.setdefault('listpage',q['url'])
   q.setdefault('kind',k[0]);q.setdefault('cat',[])
 for note in edits(c,'reopened'):
  k,u1,u2,detail=note.split('|')
  d[k].update(closed=False,reopen=[u1,u2,detail])
 groups={}
 def combine(ids):
  keys=set(ids)
  groups0={groups.get(k,k)for k in keys}
  for i in set(groups): 
   if groups[i] in groups0:keys.add(i)
  for k in keys:groups[k]=ids[0]
 # Co-reference facts only. The first ID has no special weight in the scoring.
 for line in edits(c,'merge'):combine(line.split('|')[0].split())
 pp=defaultdict(list)
 for k,q in d.items():
  if k[0] in 'wd' and q.get('placeid'):pp[q['placeid']].append(k)
 for keys in pp.values():
  if len(keys)>1:
   last=sorted(keys,key=lambda k:(int(k not in groups),int(not d[k].get('lat')),k))
   combine([groups.get(last[0],last[0]),*keys])
 pins={line.split('|')[0]:line.split('|')[1:]for line in edits(c,'pin')}
 addresses={line.split('|')[0]:line.split('|')[1]for line in edits(c,'address')}
 wards={line.split()[0]:line.split(' ',1)[1] for line in edits(c,'ward')}
 anchors={k:line.split()[0] for line in edits(c,'anchor')for k in line.split()[1:]}
 out=[]
 for k,q in d.items():
  x={i:q[i]for i in ['name','key','native','addr','url','listpage','date','cat','r','v','lat','lon','area','off','closed','status','reopen','kind','price','printed','foods','desc','placeid','website','updated','ownerProof']if q.get(i)!=None}
  x.update(joint=groups.get(k,k),source='Tripadvisor via Wanderlog'if k[0]=='t'and q.get('ownerProof')else SOURCE[k[0]],platform='g'if k[0]in'wd'else k[0])
  if x.get('cat')and type(x['cat'])==str:x['cat']=[x['cat']]
  out.append(x)
 dump(root/'archive'/f'{c}.json',dict(records=sorted(out,key=lambda x:x['key']),pin=pins,addr=addresses,ward=wards,anchor=anchors))
 print(c,'obs',len(out),'joint',len({x['joint']for x in out}),Counter(x['source']for x in out),flush=True)
if __name__=='__main__':
 for c in sys.argv[1:]or CITIES:extract(c)
