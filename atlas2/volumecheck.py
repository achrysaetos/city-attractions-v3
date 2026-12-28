import runpy
from pathlib import Path
from collections import defaultdict,Counter
def supplement(save):
 result=test()
 save('Rounded counts.csv',['Candidate ID','Destination','Name','Decision','Published rank','Source ID','Displayed count','Expanded count','Source page','Score below by 50','Score as used','Score above by 50','Pass below by 50','Pass as used','Pass above by 50','Changes at 50','Whole thousands only at 500 fewer','Whole thousands only at 500 more','Changes at 500'],result)
def test():
 v=runpy.run_path('kit2/Verify.py')
 rows,benefits=v['rows'],v['benefits']
 d=Counter();out=[]
 for heading in rows('Evidence/Summary.csv'):
  city=heading['Destination'];b=float(heading['Reference'])
  prefix='Audit/'+city.replace(' ','-')+'/'
  notes={r['Candidate ID']:r for r in rows(prefix+'Screening.csv')}
  obs=defaultdict(list)
  for line in rows(prefix+'Observations.csv'):obs[line['Candidate ID']].append(line)
  for key,item in obs.items():
   condensed=[x for x in item if x['Rounded']=='Yes']
   if not condensed:continue
   assert len(condensed)==1,condensed
   r=condensed[0];src=r['Source ID']
   assert r['As displayed'].endswith('K')
   n=int(r['Reviews']);x=notes[key]
   final=x['Outcome']=='Included';a=benefits(item,b)
   assert a['passed']==(final or x['Outcome']=='Failed visitor test')
   d['rounded']+=1;d['pub']+=int(final)
   step=50
   cases=[benefits([{**p,'Reviews':n+j}if p['Source ID']==src else p for p in item],b)for j in (-step,step)]
   wide=[]
   if '.'not in r['As displayed']:
    wide=[benefits([{**p,'Reviews':n+j}if p['Source ID']==src else p for p in item],b)for j in (-500,500)]
   yn=lambda c:'Yes'if c else 'No'
   differs=lambda cases: any(o['passed']!=a['passed']for o in cases)
   for label,cases_ in [('narrow',cases),('wide',wide)]:
    if not cases_:continue
    d[label]+=1;d[label+' pub']+=int(final)
    if differs(cases_):d[label+' affected']+=1;d[label+' pub affected']+=int(final)
   points=[cases[0],a,cases[1]]
   out.append([key,city,x['Name'],x['Outcome'],x['Published rank'],src,r['As displayed'],n,r['Source page'],*[f"{o['s']:.6f}"for o in points],*[yn(o['passed'])for o in points],yn(differs(cases)),*([yn(o['passed'])for o in wide]+[yn(differs(wide))]if wide else ['','',''])])
 print(d)
 return out
if __name__=='__main__':test()
