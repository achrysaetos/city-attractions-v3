"""Check effects of the count leader rule and archive variants across the whole cohort.
Two stress tests. Keep ratings fixed and let a challenger overtake the largest count, or
lower only the current largest count until the nearest challenger becomes the leader.
Keep each perturbation within 20% of its own observed count. No claims about likelihood.
"""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common.rule import *
def flips(c,x):
 if x['state']not in ('Review','Below')or not x['g']in CODES or len(x['obs'])<=1:return []
 aa=x['obs'];lead=primary(aa);others=[i for i in aa if i!=lead]
 positive=bool(x['band']);minexc={g:min(v[0]for v in P['bands'][g].values())for g in CODES}[x['g']]
 if not positive and lead['v']*1.2<minexc:return []
 arr=[]
 def check(src,v,direction):
  if v<1 or 5*abs(v-src['v'])>src['v']:return
  trial=[dict(q,v=v)if src==q else q for q in aa]
  nextp=primary(trial)
  assert lead['key']!=nextp['key']
  new=evaluate(c,x['g'],trial)
  if bool(new['band'])!=positive:
   arr.append(dict(key=x['key'],former=lead['key'],now=nextp['key'],changed=src['key'],direction=direction,original=src['v'],updated=v,delta=round(100*(v/src['v']-1),3),r0=lead['r'],r1=nextp['r'],q0=x['q'],q1=new['q'],start=x['band'],finish=new['band'],tested=len(aa)))
 for i in others:check(i,lead['v']+1,'Rise')
 check(lead,primary(others)['v']-1,'Fall')
 return sorted(arr,key=lambda z:(abs(z['delta']),z['direction'],z['changed']))
def observed(c,items):
 # Fixed starting point preferred. Replace one underlying listing with one of the other public readouts.
 # These readings were seen on a related local or neighborhood guide with the same place ID.
 by={o['key']:x for x in items for o in x['obs']if x['state']in('Review','Below')}
 leading={o['key']:o for x in items for o in x['obs']}
 seen=set();records=[]
 for row in tsv(root/f'checks/{c}.wardolder.tsv'):
  key,r,n,r1,n1,title,newtitle,k,g,url=row
  if key not in by:continue
  x=by[key];o=leading[key]
  if (o['r'],o['v'])!=(float(r),int(n)):continue
  if (key,r1,n1)in seen:continue
  seen.add((key,r1,n1))
  updated=[dict(t,r=float(r1),v=int(n1))if t['key']==key else t for t in x['obs']]
  test=evaluate(c,x['g'],updated)
  records.append(dict(key=x['key'],ref=key,title=title,r=o['r'],n=o['v'],rAlt=float(r1),nAlt=int(n1),url=url,old=x['band'],new=test['band'],moved=bool(x['band'])!=bool(test['band']),altname=newtitle))
 return records
def test(c,where='checks/preview'):
 items=read(root/where/f'{c}.json')
 res=[q for x in items for q in flips(c,x)]
 write(root/f'checks/{c}.flips.json',res)
 a=observed(c,items);write(root/f'checks/{c}.variants.json',a)
 print(c,len(res),len(set(x['key']for x in res)),len(a),len([j for j in a if j['moved']]))
if __name__=='__main__':
 for c in sys.argv[1:]or names:test(c,'candidate' if (root/f'candidate/{c}.json').exists()else'checks/preview')
