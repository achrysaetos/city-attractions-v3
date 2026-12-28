"""Individually check the numeric threshold even among pre-eligibility exclusions."""
from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit
from audit_supplement import save
from v2 import CITIES,get_sources,manual,features,get_pairs
import math,json,csv
def check():
 scan=[]
 for c in CITIES:
  d=get_sources(c)
  pack=json.load(open('release/'+c+'.dossier.json'))
  m=pack['meta'];city=m['city']
  by=Counter();flag=Counter()
  for x in pack['excluded']+pack['old']:
   k=x['k']
   why=x['s']
   by[why]+=1
   if x['v']<100 or x['r']<4.3:continue
   score=(x['r']*x['v']+400)/(x['v']+100)+.15*math.log2(x['v']/m['b'])
   if score+1e-12<4.7:continue
   flag[why]+=1
   assert features(get_pairs([d[k]]),c)['qualified']
   if why=='Closure flag':
    details.append([c,k,city,x['n'],x['r'],x['v'],d[k].get('status'),score,x['url'],False])
  for st,q in sorted(by.items()):scan.append([city,st,q,flag[st]])
  for tt in manual(c,'reopened'):
   k=tt.split('|')[0]
   v=d[k];s=features(get_pairs([v]),c)
   if s['qualified']:details.append([c,k,city,v['name'],v['r'],v['v'],v['status'],s['score'],v['url'],True])
 assert len({(p[0],p[1])for p in details})==len(details)
 Path('checks/flagfull.json').write_text(json.dumps(details,ensure_ascii=False))
 Path('checks/flagsummary.json').write_text(json.dumps(scan,ensure_ascii=False))
 print('Closure flag checks',len(details),Counter(p[6] for p in details))
 print('Other issues',sum(a[2] for a in scan),sum(a[3]for a in scan))
if __name__=='__main__':
 details=[]
 check()
