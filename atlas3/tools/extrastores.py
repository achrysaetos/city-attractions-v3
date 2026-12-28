"""Reconcile store IDs against every matched platform rather than only looking for favorable scores."""
from specialists import codes
from public import *
def matchlist():
 fixed=set('d3648168 d10189617 d21447806 d8633315 d2639946 d3455462 d9301792 d9301793 d9732978 d13605786 d10325650 d18176770'.split())
 out=[]
 for c in codes:
  arr=read('checks/'+c+'.specialists.json')
  known=read(('candidate'if Path('candidate/'+c+'.json').exists()else 'pool')+'/'+c+'.json')
  other={norm(r) for x in known if not any(o['platform']=='g'for o in x['obs']) for r in x['alt'] if len(norm(r))>=4}
  for a in arr:
   k='d'+str(a['id'])
   if a['passes']or k in fixed or norm(a['name']) in other:out.append(a)
 return out
def fetch():
 data=matchlist();write('checks/stores-again.json',data)
 client=Client(6.8)
 print('Total',len(data),flush=True)
 for t in data:
  k=str(t['id']);path=Path('raw/place')/(t['city']+'_'+k+'.json')
  if not path.exists():
   before=Path('../atlas2/raw/top')/t['city']/'poi'/(k+'.json')
   if before.exists():
    old=read(before)
    if old.get('record',{}).get('latitude'):write(path,old)
  o=client.get(t['url'],path,detail)
  print(t['city'],k,o.get('record',{}).get('r'),o.get('record',{}).get('v'),t['name'][:31],flush=True)
  if client.blocks:return
def verify():
 from newtop import record
 from qc import Q,rx,loc
 for t in rx('checks/stores-again.json'):
  c=t['city'];k=str(t['id']);p=root/'raw/place'/(c+'_'+k+'.json')
  if not p.exists():continue
  z=record(t,read(p))
  if type(z)==str:print(c,k,z);continue
  print(c,z['key'],z['r'],z['v'],z['name'][:39],z['addr'][:40])
if __name__=='__main__':
 if '--fetch'in sys.argv:fetch()
 if '--verify'in sys.argv:verify()
