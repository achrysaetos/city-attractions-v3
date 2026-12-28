from finish import *
import statistics as stat
def statpts(c,d,rr):
 for a in rr:
  if c=='tw' and a['area']!='Taipei':continue
  obs=audit(c,d,a)
  good=[z for z in obs if z['reviews']>=1]
  r,n=a['r'],a['v']
  avg=sum(z['rating']*z['reviews']**.5 for z in good)/sum(z['reviews']**.5 for z in good)
  adj=(avg*n+400)/(n+100)
  worst=min([z['rating']for z in good if z['reviews']>=100] or [avg])
  yield dict(r=r,n=n,avg=avg,adj=adj,low=worst,k=a['key'],src=obs[0]['source'],area=a['area'],name=a['name'])
if __name__=='__main__':
 for c in CITIES:
  d=all_rows(c)
  rr=candidates(c,d,cut=(1.,1))
  pts=list(statpts(c,d,rr))
  dump('checks/'+c+'.base2.json',pts)
  print(c,len(d),len(pts),len([v for v in pts if v['n']>=50]),'OOO',len([v for v in pts if v['n']>=1e3 and v['r']>=4.8]))
  old={p['key']for p in load('data/'+c+'_final.json')}
  print('cut',*(len([1 for v in pts if v['n']>=100 and v['r']>=4.3 and v['avg']>=4.3 and v['adj']+.18*math.log2(v['n'])>=x]) for x in [5.7,5.8,6.,6.2,6.4,6.5,6.6,6.7,6.8,6.9]))
  print('simple',*(len([1 for v in pts if v['r']>=4.3 and v['avg']>=4.3 and v['n']>=t])for t in [100,150,200,300,500,1000,1500,2500,3500,5000]))

