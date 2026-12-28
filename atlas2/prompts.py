"""Attach retrospective discovery checks to the immutable release ledger."""
from v2 import *
import csv,re
from collections import Counter
import json
from pathlib import Path
from urllib.parse import urlparse
defines={
'Direct':['Direct match','A selected place covers the question directly.'],
'Part':['Partial match','The experience is part of another visit, or only some of the question is covered.'],
'Related':['Related only','A selected place is relevant but does not fully answer the question.'],
'Screen':['Evidence shortfall','A matched listing fell short of the numerical rule.'],
'Withheld':['Visitor test','The evidence passed but the case for a trip fell short.'],
'Closed':['Closure flag','A closure or access flag prevents a dependable visit in this edition.'],
'Outside':['Outside scope','Outside the city boundary or the scope of a physical visit.'],
'Gap':['Unresolved','The available listings do not establish this particular experience.']
}
amends={}
f=Path('audit/amends.txt')
if f.exists():
 for t in f.read_text().splitlines():
  if t and not t.startswith('#'):
   ref,new,reason=t.split('|');code,number=ref.split();amends[code,int(number)]=(new,reason)
def checks():
 allc={};n=Counter()
 for c,name in CITIES.items():
  source=Path('agents/'+FOLDERS[c]+'/challenge-results.csv')
  lines=[q for q in list(csv.reader(source.open(encoding='utf-8-sig')))[1:] if q[0]==name]
  released=load('release/'+c+'.dossier.json')
  by={q['k']:q for q in released['places']}
  om={q['k']:q for q in released['excluded']+released['old']}
  assert lines
  cs=Counter()
  items=[]
  for city,i,prompt,flag,desc,matched,nums,decisions,ids,links in lines:
   i=int(i)
   flag,desc=amends.get((c,i),(flag,desc))
   if (c,i)==('sg',66):ids+=' w535269'
   if (c,i)==('os',46):ids+=' w6976676'
   assert i==len(items)+1 and prompt.strip() and flag in defines
   assert len(ids.split())==len(set(ids.split()))
   a=[];result=set()
   target=ids.split()
   # Some checks include several platform listings that were all excluded before scoring.
   for z in om.values():
    if z['cluster']in ids.split() and z['cluster']not in by and z['k']not in target and z['url']in links.split():target.append(z['k'])
   for k in target:
    assert re.fullmatch('[dwjtc][0-9]+',k)
    if k in by:
     row=by[k]
     result.add(row['s'][0])
     src=[[o['src'],o['r'],o['n'],o['url'],o['round']]for o in row['obs']]
     rid=c+'-'+k
     rank=row['rank']
    else:
     row=om[k];result.add('X')
     src=[[SOURCES[k[0]],row['r'],row['v'],row['url'],row['rounded']]]
     rid=k;rank=0
    for x in src:assert urlparse(x[3]).scheme=='https'
    a.append(dict(id=k,ref=rid,name=row['n'],rank=rank or 0,state=row['s'],rating=src))
   want=dict(Direct='I',Part='I',Related='I',Screen='B',Withheld='F',Closed='X').get(flag)
   assert not want or want in result,(c,i,ids,prompt,flag,want,result)
   if flag in ['Direct','Screen','Closed']: assert result=={want},(c,i,prompt,result)
   if flag=='Withheld' and not desc:desc=by[ids.split()[0]]['reason']
   if flag in ['Gap','Part','Related','Outside','Withheld']:assert desc,(c,i,prompt,flag)
   cs[flag]+=1
   items.append(dict(num=i,prompt=prompt,status=flag,note=desc,matches=a))
  allc[c]=dict(city=name,count=cs,items=items)
  print(c,len(items),'matches',sum(len(v['matches'])for v in items),dict(cs))
  n.update(cs)
 print(sum(n.values()),n)
 Path('release/challenge.json').write_text(json.dumps(dict(legend=defines,cities=allc,counts=n),ensure_ascii=False))
if __name__=='__main__':checks()
