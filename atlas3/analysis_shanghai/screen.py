import csv,json,math
from collections import Counter,defaultdict
from pathlib import Path
base=Path(__file__).resolve().parent
release=base.parent/'delivery/City-Atlas'
def load_table(name):
 with (release/(name+'.csv')).open(encoding='utf-8-sig',newline='')as stream:
  return [v for v in csv.DictReader(stream)if v['City']=='Shanghai']
g=load_table('Guides/Choices')
d={q['Candidate ID']:q for q in load_table('Evidence/Decisions')}
p={q['Atlas ID']:q for q in load_table('Places')}
m=load_table('Guides/Mentions')
r={v['Guide ID']:v for v in load_table('Guides/Register')}
srcs=load_table('Evidence/All-listings')
pol=json.load(open(release/'Method/policy.json'))
rules=list(csv.DictReader((release/'Checks/Admission-thresholds.csv').open(encoding='utf-8-sig')))
R=defaultdict(list)
for x in rules:
 if x['City']=='Shanghai':R[x['Category']].append(x)
T=defaultdict(list)
for q in srcs:
 if q['Role']=='Used': T[q['Candidate ID']].append(q)
for z in T.values():z.sort(key=lambda q:(-int(q['Count']),q['Source ID']))
G={z["Comparison ID"]:z for z in g}
guidelist=defaultdict(list)
for x in m:
 if x['Layer']=='Guide' and x['Direct guide link']=='Yes':guidelist[x['Candidate ID']].append(x)
def calc(k,percent=100):
 x=d[k];obs=T[k]
 assert x['Category']!='Other'
 def minv(s):return (int(s)*percent+99)//100
 n=int(obs[0]['Count'])
 score=float(obs[0]['Stars'])
 q=sum(math.sqrt(int(v['Count']))*float(v['Stars'])for v in obs)/sum(math.sqrt(int(v['Count']))for v in obs)
 assert abs(q-float(x['Combined stars']))<0.0000006
 if x['Veto source IDs']:return []
 passed=[]
 for cond in R[x['Category']]:
  if n<minv(cond['Count minimum']) or score<float(cond['Lead star minimum']) or q+1e-9<float(cond['Combined minimum']):continue
  if cond['Route']=='Agreement':
   if sum(1 for o in obs if int(o['Count'])>=minv(cond['Count required on each']) and float(o['Stars'])>=float(cond['Two-platform rating minimum']))<2:continue
  passed.append(cond['Route'])
 return passed
in_scope=[k for k,x in d.items()if x['Outcome']in ['Visitor test','Selected','Below threshold']]
ranking=[k for k in in_scope if d[k]['Outcome']=='Below threshold']
family=[k for k in ranking if int(G.get(k,{}).get('Publisher groups',0))>=3]
assert len(family)==41
ten=[k for k in ranking if calc(k,90)]
if __name__=='__main__':
 for k in in_scope:
  assert calc(k)==([] if d[k]['Veto source IDs'] else [v for v in d[k]['All qualifying paths'].split(' | ')if v]),(k,d[k])
 print(len(in_scope),len(ranking),len(ten),len(family))
 fam3=[k for k in ranking if len(set(v['Publisher family'] for v in guidelist[k]))>=3]
 print('direct families',len(fam3),set(fam3)^set(family))
 for k in ten:
  print(k,d[k]['Place'], d[k]['Lead stars'],d[k]['Lead count'],calc(k,90),G.get(k,{}).get('Publisher groups','-'),'*'if k in family else'')
 print('Test 2 of all threshold fails',sum(1 for k in ranking if not d[k]['Veto source IDs'] and calc(k,0)), 'of recurring', sum(1 for k in family if calc(k,0)))
 print('Star-only clear',[(d[k]['Place'],calc(k,0)) for k in family if calc(k,0)])
