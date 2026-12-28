"""Read-only consistency check of City Atlas candidate and travel exports.
Run with python3 Verify.py in the extracted folder. Uses only local CSV files
and standard Python 3 modules. Does not assess labels, site access or currency.
"""
import csv, json, math, statistics
from collections import defaultdict, Counter
from pathlib import Path
from xml.etree import ElementTree
import sys
if not __debug__:raise RuntimeError("Please run without optimization so checks are active.")
BASE=Path(__file__).resolve().parent
def rows(path):
 with (BASE/path).open(encoding="utf-8-sig",newline="") as f:
  for row in csv.DictReader(f):
   assert None not in row and None not in row.values(),(path,'incomplete fields')
   yield row
def near(a,b,tol=1.e-9):
 assert abs(float(a)-b)<tol,(a,b)
def yn(q):return 'Yes'if q else'No'
def market(p):return 'Google' if p['Platform and provider'].startswith('Google') else p['Platform and provider'].split(' via ')[0]
def benefits(data,b,w=.15):
 data=sorted(data,key=lambda p:(-int(p['Reviews']),int(p['Source ID'][0]!='c'),p['Source ID']))
 assert len(data)==len({market(a)for a in data})and len(data)>=1
 for p in data:
  assert p['Source page'].startswith('https://')and int(p['Reviews'])>0 and 0<float(p['Stars'])<=5
 p=data[0];lead=p['Source ID'];n=int(p['Reviews']);r=float(p['Stars'])
 m=[(float(a['Stars']),int(a['Reviews'])) for a in data]
 c=sum(t*math.sqrt(v)for t,v in m)/sum(math.sqrt(v)for _,v in m)
 a=(c*n+400.)/(n+100.)
 v=w*math.log2(n/b)
 strong=[t for t,j in m if j>=50]
 g=.15 if len(strong)>1 and min(strong)>=4.3 else 0.
 s=a+v+g
 broad=sum(1 for t,j in m if j>=100 and t>=4.2)>1
 cf,sf=(4.2,4.6) if broad else (4.25,4.7)
 veto=any(j>=100 and (t<3.5 or (4*j>=n and t<4.))for t,j in m)
 grade=n>=100 and r>=4.2 and any(t>=4.3 and j>=100 for t,j in m) and c+1e-12>=cf and not veto
 passed=grade and s+1e-12>=sf
 second=passed and (s+1e-12<4.7 or c+1e-12<4.25)
 return {'r':r,'n':n,'c':c,'a':a,'v':v,'g':g,'s':s,'cf':cf,'sf':sf,'broad':broad,'grade':grade,'passed':passed,'second':second,'veto':veto,'lead':lead,'title':p['Source title'].casefold()}
def weighted_reference(hist):
 counts=[k for k,num in hist for _ in range(num)]
 mid=statistics.median(counts)
 return max(100,min(1000,round(mid*2/100)*100)),mid,len(counts)
def metres(p,q):
 la,lb=(math.radians(float(x['Latitude']))for x in (p,q))
 diff=math.radians(float(p['Longitude'])-float(q['Longitude']))
 return 12742000*math.asin(math.sqrt(math.sin((la-lb)/2)**2+math.cos(la)*math.cos(lb)*math.sin(diff/2)**2))
def run():
 places=list(rows('All ranked places.csv'))
 ids={p['Atlas ID']:p for p in places}
 assert len(ids)==len(places)
 gps={p['id']:p for p in json.loads((BASE/'Maps/Places.geojson').read_text(encoding='utf8'))['features']}
 assert gps.keys()==ids.keys()
 first=list(rows('First visit.csv'))
 assert first==[p for p in places if p['First visit']=='Yes']
 calibration=defaultdict(list)
 for t in rows('Evidence/Calibration.csv'):calibration[t['Destination']].append((int(t['Largest count']),int(t['Number of places'])))
 methods={x['Atlas ID']:x for x in rows('Evidence/Scores.csv')}
 assert methods.keys()==ids.keys()
 checked,public,total,po,samples=0,0,0,0,0
 paired={r['Candidate ID']:r for r in rows('Evidence/Matched platforms.csv')}
 comparison={r['Destination']:r for r in rows('Evidence/Comparison totals.csv')}
 consumed=set()
 amounts={v['Candidate ID']:v for v in rows('Evidence/Rounded counts.csv')} if (BASE/'Evidence/Rounded counts.csv').is_file() else None
 evidence=defaultdict(list)
 for x in rows('Evidence/Source pairs.csv'):evidence[x['Atlas ID']].append(x)
 assert evidence.keys()==ids.keys()
 options=defaultdict(list)
 for x in rows('Evidence/Sensitivity.csv'):options[x['Destination']].append(x)
 loss=defaultdict(dict)
 for x in rows('Evidence/Dependence.csv'):loss[x['Destination']][x['Platform removed']]=int(x['No longer eligible'])
 stations={(row['Destination'],row['Source']):row for row in rows('Map reference/Stations.csv')}
 outings=defaultdict(list)
 for x in rows('Outings.csv'):
  k=x['Atlas ID']
  assert ids[k]['Name']==x['Name']and ids[k]['Destination']==x['Destination'] and ids[k]['Rank']==x['Rank']
  trail=outings[(x['Destination'],x['Outing number'])]
  assert all(ids[k][col]==x[col]for col in ('Local name','Area','Category','Map','Why it stands out','Visit tip'))
  d=x['Direct distance from prior pin m']
  if trail:
   length=metres(ids[k],ids[trail[-1][1]])
   near(d,length,max(2.,length*.003))
  else:assert not d
  trail.append((int(x['Stop']),k))
 assert all(len(a) in range(2,6)and len(set(v for _,v in a))==len(a) and [i for i,_ in a]==list(range(1,len(a)+1)) for a in outings.values())
 tests={r['Check']:r for r in rows('Evidence/Discovery checks.csv')}
 bycity={r['Destination']:r for r in rows('Evidence/Discovery totals.csv')}
 checks=defaultdict(list)
 for r in rows('Evidence/Discovery sources.csv'):
  q=tests[r['Check']]
  assert r['Record ID'] in q['Record IDs'].split(' | ')
  assert all(q[h]==r[h] for h in ('Question','Result','Destination'))
  checks[q['Destination']].append(r)
 for totals in rows('Evidence/Summary.csv'):
  city=totals['Destination'];f=city.replace(' ','-');path='Audit/'+f+'/'
  data=list(rows('Rankings/'+f+'.csv'))
  assert data==[p for p in places if p['Destination']==city]
  b,mid,num=weighted_reference(calibration[city])
  assert b==int(totals['Reference'])and mid==float(totals['Calibration median'])and num==int(totals['Calibration size'])
  assert sum(tag[0]==city for tag in outings)==5
  obs=defaultdict(list);sourceids=set()
  for t in rows(path+'Observations.csv'):
   k=t['Candidate ID']
   assert t['Source ID']not in sourceids
   sourceids.add(t['Source ID']);obs[k].append(t)
  assert len(sourceids)==int(totals['Matched observations'])
  audit={v['Candidate ID']:v for v in rows(path+'Screening.csv')}
  assert len(audit)==int(totals['Places screened'])and obs.keys()==audit.keys()
  cases=[r for r in tests.values() if r['Destination']==city]
  assert len(cases)==int(bycity[city]['Checks'])
  ct=Counter(r['Result'] for r in cases)
  assert all(int(v)==ct[k] for k,v in bycity[city].items() if k not in ('Checks','Destination'))
  pre={r['Source ID']:r for r in rows(path+'Outside screen.csv')}
  taken=defaultdict(set)
  for x in checks[city]:
   key=x['Record ID']
   match=audit.get(key,pre.get(key))
   assert match is not None and match['Outcome']==x['Decision']
   assert x['Selected rank']==match.get('Published rank','')
   taken[x['Check']].add(key)
   assert any(o['Source page']==x['Source link'] and o['Reviews']==x['Review count'] and float(o['Stars'])==float(x['Stars']) for o in obs.get(key,[match]))
  for case in cases:assert taken[case['Check']]==set(filter(None,case['Record IDs'].split(' | ')))
  cmp=Counter()
  full={};accepted={};classify=Counter();dep=Counter();close=strong=0
  for k,z in audit.items():
   e=benefits(obs[k],b)
   full[k]=e
   if amounts is not None and any(p['Rounded']=='Yes' for p in obs[k]):
    rec=amounts.pop(k)
    p,=[p for p in obs[k] if p['Rounded']=='Yes']
    assert rec['Source ID']==p['Source ID'] and rec['Displayed count']==p['As displayed'] and rec['Source page']==p['Source page']
    assert rec['Decision']==z['Outcome'] and rec['Published rank']==z['Published rank'] and rec['Name']==z['Name']
    assert rec['Expanded count']==p['Reviews']
    def change(offset):
     m=[dict(o,Reviews=str(int(o['Reviews'])+offset))if o==p else o for o in obs[k]]
     return benefits(m,b)
    for diff,field in [(-50,'below by 50'),(0,'as used'),(50,'above by 50')]:
     review=change(diff)
     near(rec['Score '+field],review['s'],5.1e-7)
     assert rec['Pass '+field]==yn(review['passed'])
    assert rec['Changes at 50']==yn(any(change(i)['passed']!=e['passed'] for i in [-50,50]))
    big='.' not in p['As displayed']
    for value,word in [(-500,'fewer'),(500,'more')]:
     assert rec['Whole thousands only at 500 '+word]==(yn(change(value)['passed']) if big else '')
    assert rec['Changes at 500']==(yn(any(change(i)['passed']!=e['passed'] for i in [-500,500])) if big else '')
   if len(obs[k])>1:
    record=paired[k]
    consumed.add(k)
    sole=benefits([next(p for p in obs[k] if p['Source ID']==e['lead'])],b)
    assert record['Name']==z['Name']and record['Decision']==z['Outcome']and record['Published rank']==z['Published rank']
    assert record['Source ID']==e['lead']and int(record['Platforms'])==len(obs[k])
    assert record['Pass alone']==yn(sole['passed']) and record['Pass together']==yn(e['passed'])
    near(record['Score alone'],sole['s']);near(record['Score together'],e['s'])
    cmp['Matched candidates']+=1;cmp['Pass alone']+=sole['passed'];cmp['Pass together']+=e['passed']
    if e['passed']!=sole['passed']:
     change='Gained a pass'if e['passed']else 'Lost a pass'
     assert record['Change']==change
     cmp[change]+=1;cmp['Gained and selected']+=bool(z['Published rank'])and e['passed']
    else:assert record['Change']=='Unchanged'
   else:assert k not in paired
   for field,name in [('Leading stars','r'),('Largest count','n'),('Combined','c'),('Adjusted','a'),('Volume term','v'),('Agreement','g'),('Score','s'),('Minimum combined','cf'),('Minimum score','sf')]:
    near(z[field],e[name])
   for field,name in [('Two substantial ratings','broad'),('Used second look','second'),('All rating conditions passed','grade'),('Cleared evidence test','passed'),('Lower rating veto','veto')]:
    assert z[field]==yn(e[name]),(k,field)
   effect=[]
   for j,cur in enumerate(obs[k]):
    test=obs[k].copy()
    value=max(.1,min(5,round(float(cur['Stars'])+(-.1 if e['passed']else .1),6)))
    test[j]=dict(cur,Stars=str(value))
    if benefits(test,b)['passed']!=e['passed']:effect.append(cur['Source ID'])
   assert z['Listing IDs that flip the decision']==' '.join(effect),(city,k)
   assert z['Leading source ID']==e['lead']and int(z['Reference'])==b
   assert z['Reason'] and z['Outcome']in ('Included','Below evidence test','Failed visitor test','Capacity limit')
   assert (z['Outcome']!='Below evidence test')==e['passed']
   classify[z['Outcome']]+=1
   if z['Outcome']!='Included':
    assert k not in ids and not z['Published rank']
    continue
   accepted[k]=e
   p=ids[k];ar=methods[k]
   assert ar['Source IDs that lose a pass after a 0.1 drop']==' '.join(effect)
   assert p['Destination']==city and p['Name']==z['Name'] and p['Rank']==z['Published rank']
   assert p['Why it stands out']==z['Reason'] and p['Visit tip']and p['Visit tip']!=p['Why it stands out']
   assert p['Reason to go'] in ('Sense of place','Local tradition','Rare experience')
   assert p['Map'].startswith('https://')and p['Source link']==obs[k][0]['Source page']
   near(p['Largest listing stars'],e['r']);near(p['Reviews'],e['n'])
   near(p['Combined rating'],e['c'],.000001);near(p['Score'],e['s'],.00000001)
   assert len(evidence[k])==len(obs[k])
   for q,u in zip(evidence[k],obs[k]):
    assert q['Source ID']==u['Source ID'] and q['Place or reference page']==u['Source page'] and q['Reviews']==u['Reviews'] and float(q['Stars'])==float(u['Stars'])
   assert gps[k]['geometry']['coordinates']==[float(p['Longitude']),float(p['Latitude'])]
   pin=gps[k]['properties']
   assert pin['address']==p['Address'] and pin['address'] and pin['map']==p['Map']
   assert pin['name']==p['Name'] and pin['rank']==int(p['Rank'])
   assert pin['geo_source']==p['Pin reference'] and pin['pin_note']==p['Pin note']
   if p['Station reference']:
    station=stations[city,p['Station reference']]
    assert station['Label']==p['Nearby station']==pin['nearby_station']
    assert pin['station_straight_m']==int(p['Straight line m'])
    near(pin['station_straight_m'],max(10,metres(p,station)),5.1)
   else:assert not p['Nearby station'] and not p['Straight line m']
   fail=0
   for q in obs[k]:
    other=[a for a in obs[k] if a['Source ID']!=q['Source ID']]
    if not other or not benefits(other,b)['passed']:
     dep[market(q)]+=1;fail+=1
   if len(obs[k])>1:assert ar['Pass without any one platform']==yn(not fail)
   low=e['c']-e['cf']<.05-1e-10 or e['s']-e['sf']<.05-1e-10
   robust=not fail and not effect and not low and not e['second'] and min(float(a['Stars'])for a in obs[k])>=4.3 and all(benefits(obs[k],b,w)['passed']for w in (.10,.20))
   assert p['Vulnerable to one 0.1 drop']==yn(effect) and p['Strongest support']==yn(robust)
   close+=int(low);strong+=int(robust)
  assert all(cmp[field]==int(v)for field,v in comparison[city].items()if field!='Destination')
  assert strong==int(totals['Strongest support'])
  assert sum(dep.values())==sum(loss[city].values()) and all(dep[key]==v for key,v in loss[city].items())
  assert int(totals['Published vulnerable to one 0.1 drop'])==sum(bool(audit[k]['Listing IDs that flip the decision'])for k in accepted)
  assert int(totals['Below cut within one 0.1 increase'])==sum(bool(audit[k]['Listing IDs that flip the decision']) and not full[k]['passed']for k in audit)
  assert int(totals['Near a threshold'])==close
  assert sum(e['passed'] for e in full.values())==int(totals['Evidence pass'])
  assert classify['Failed visitor test']==int(totals['Visitor test declines'])
  assert len(data)==len(accepted)==int(totals['Published'])<=500
  ns='{http://www.opengis.net/kml/2.2}'
  marks=list(ElementTree.parse(BASE/('Maps/'+f+'.kml')).iter(ns+'Placemark'))
  assert len(marks)==len(accepted) and {t.attrib['id'] for t in marks}==set(accepted)
  for mark in marks:
   coord=mark.find(ns+'Point').findtext(ns+'coordinates')
   assert [float(x)for x in coord.split(',')[:2]]==gps[mark.attrib['id']]['geometry']['coordinates']
  for w in (.1,.15,.2):
   tag=f'{w:.2f}'
   def value(k):
    e=accepted[k]
    return e['a']+w*math.log2(e['n']/b)+e['g']
   order=sorted(accepted,key=lambda k:(-value(k),-accepted[k]['n'],-accepted[k]['r'],accepted[k]['title'],k))
   for idx,key in enumerate(order,1):
    if w==.15:
     assert data[idx-1]['Atlas ID']==key and int(ids[key]['Rank'])==idx,(idx,key,ids[key]['Rank'])
    assert int(methods[key]['Rank at '+tag])==idx
    near(methods[key]['Score at '+tag],value(key))
    assert methods[key]['Pass at '+tag]==yn(value(key)+1e-12>=accepted[key]['sf'])
  for option in options[city]:
   kind=option['Parameter'];z=float(option['Setting'])
   def passing(e):
    if not e['grade']:return False
    if kind=='Volume weight':return e['a']+z*math.log2(e['n']/b)+e['g']+1e-12>=e['sf']
    if kind=='Shift both score thresholds':return e['s']+1e-12>=e['sf']+z
    if kind=='Common reference count':return e['a']+.15*math.log2(e['n']/z)+e['g']+1e-12>=e['sf']
    assert kind=='Standard cut for every place'
    return e['c']+1e-12>=4.25 and e['s']+1e-12>=4.70
   assert sum(passing(e)for e in full.values())==int(option['Eligible across screen']),(city,kind,z)
   assert sum(passing(e)for e in accepted.values())==int(option['Retained among published'])
  samples+=len(sourceids);checked+=len(audit);public+=len(accepted);total+=1;po+=sum(len(obs[k])for k in accepted)
  print(f'{city:14} {len(audit):5,} screened, {len(accepted):3} selected')
 assert not amounts
 assert consumed==set(paired)
 assert public==len(places)
 print(f'Passed for {total} cities and {len(outings)} outings. Verified {samples:,} observations, {checked:,} decisions and {po:,} observations for {public:,} selections. Matched {len(tests):,} discovery checks.')
if __name__=='__main__':run()
