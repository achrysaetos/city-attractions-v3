"""A separate, high-visibility name audit. Repeated names are not independent ratings."""
import csv,collections,json
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
REL={'A':'Alternative visit','V':'More specific visit','W':'Related stop or walk'}
def safe(s):
 return "'"+s if type(s)==str and s.lstrip().startswith(('=','+','-','@'))else s
def save(name,header,data):
 with open(ROOT/'builds/proofs/Checks'/name,'w',newline='',encoding='utf-8-sig')as h:
  w=csv.writer(h,quoting=csv.QUOTE_ALL)
  w.writerow(header.split('|'))
  for row in data:w.writerow([safe(s)for s in row])
def assess(data,table,csvfile,REGR,tab,linked):
 names=data['cities']
 rev={v:k for k,v in data['cats'].items()}
 picks={x['Atlas ID']:x for x in table('Places')}
 index={r[0]:r for r in data['rows']}
 attached={};result=[]
 extra=[]
 groups=[x for x in csvfile(REGR/'Name-groups.csv') if int(x['Guide families'])>=3]
 for r in groups:
  ident=r['Name ID'];c=ident[:2];k=r['Candidate ID']
  if r['Match status']=='Direct':
   assert k in index and index[k][3] in (0,1,2),r
   continue
  if ident in index:continue
  row=[ident,r['Search name'],rev[r['Topic']],5,0,'',[],r['Match note']or r['Match status'],[],'',0,int(r['Guide families']),'','','Other guide lead',None]
  extra.append(row);index[ident]=row
 data['rows']+=extra
 for row in (ROOT/'common/alternatives.tsv').read_text().splitlines():
  if not row:continue
  k,kind,v=row.split('\t');dest=k[:3]+v
  assert k in index and k not in attached and dest in picks and index[k][3]!=0,(k,dest)
  x=index[k];p=picks[dest]
  attached[k]=[dest,REL[kind]]
  result.append([k,names[k[:2]],x[1],REL[kind],dest,p['Place'],p['Map'],p['City rank'],p['Why go']])
 data['alternatives']=attached
 save('Alternatives.csv','Search ID|City|Omitted name|Relationship|Atlas ID|Alternative visit|Map|City rank|Why go',result)
 groupdetails=[];per=[];coverage={};cases=[]
 for c,city in names.items():
  rs=[x for x in groups if x['City']==city]
  direct=[x for x in rs if x['Match status']=='Direct']
  others=[x for x in rs if x['Match status']!='Direct']
  matched=sorted(set(r['Candidate ID']for r in direct))
  for x in rs:
   k=x['Candidate ID'] if x['Match status']=='Direct' else ''
   a=index[k] if k else None
   suggested=attached.get(k or x['Name ID'],['',''])
   companion=suggested[0]
   groupdetails.append([city,x['Name ID'],x['Topic'],x['Search name'],x['Guide families'],x['Guide mentions'],x['Match status'],x['Match basis'],x['Match note'],k,a[1]if a else '',['Selected','Visitor test','Below threshold'][a[3]]if a else '',a[4] or ''if a else '',a[7]if a else '',suggested[1],companion,picks[companion]['Place']if companion else ''])
  selection=Counter(index[k][3]for k in matched)
  for k in matched:
   a=index[k]
   coverage[k]=True
   if a[3]==1:cases.append(k);assert k in attached,k
  per.append([linked(c),len(rs),len(direct),len(others),len(matched),selection[0],selection[2],selection[1]])
 assert len(cases)==len(set(cases))
 save('Recurring-guide-names.csv','City|Name ID|Topic|Guide name|Families naming group|Mentions|Name status|Basis|Identity note|Direct candidate|Candidate name|Current decision|Current rank|Decision note|Relationship|Other atlas ID|Other place',groupdetails)
 data['repeats']=coverage
 reasons=Counter(x['Match status']for x in groups)
 vv=Counter(attached[k][1]for k in cases)
 bucket=Counter(index[k][3]for k in coverage)
 return dict(repeats=tab(['City','Groups','Direct','Other','Distinct IDs','Ranked','Below','Declined'],per,label='Names occurring across at least three guide families',
    tip='The first three columns count name groups. Some point to the same place. The last four count distinct directly matched candidates in each city. Some names occur in different languages, topics or location contexts.'),
    repeated=len(groups),extra=len(extra),repeatexact=reasons['Direct'],repeatarea=reasons['Wider area']+reasons['Related'],repeatgap=reasons['No link confirmed']+reasons['Unclear identity'],repeatchange=reasons['Former or changed'],repeatids=len(coverage),repeatyes=bucket[0],repeatno=bucket[2],repeathold=bucket[1],repeatroute=vv['Related stop or walk'],repeatbetter=vv['More specific visit'],repeatalt=vv['Alternative visit'])

