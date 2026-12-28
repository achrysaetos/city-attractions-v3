"""Independent numerical replay and integrity checks for this City Atlas release.
Run python3 verify.py from the extracted folder. Python 3.9+ standard library only.
Checks reproduce calculations on the recorded evidence. No live data are fetched.
"""
from pathlib import Path
from collections import Counter,defaultdict
import csv,sys,hashlib,re,math,json,subprocess,zipfile
from xml.etree import ElementTree as ET
if not __debug__:raise RuntimeError('Run without optimization so the checks remain enabled.')
base=Path(__file__).resolve().parent
def table(name):
 with (base/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
  for row in csv.DictReader(f):
   assert None not in row and None not in row.values(),name
   yield row
def txt(v):
 return v[1:] if re.match(r"^'\s*[-+=@]",v)else v
def embedded(f,tag='data'):
 s=(base/f).read_text(encoding='utf-8')
 return json.loads(s.split('<script id="'+tag+'" type="application/json">',1)[1].split('</script>',1)[0])
def dup(t,k):
 q={}
 for v in t:
  i=v[k];assert i and i not in q,i
  q[i]=v
 return q
def equal(a,b):
 return abs(float(a)-float(b))<=0.00000055
def ok(cond):return 'Yes'if cond else 'No'
def fraction(x):return max(0,min(1,x))
def test(part,category,obs,policy):
 """Independent implementation of the four admission paths and the index."""
 obs=sorted(obs,key=lambda x:(-x[2],x[0]))
 _,lead,n,_=obs[0]; ref=policy['scales'][part]
 q=sum(r*math.sqrt(v)for k,r,v,s in obs)/sum(math.sqrt(v)for k,r,v,s in obs)
 veto=[k for k,r,v,s in obs if v>=100 and (r<3.5 or r<3.9 and 4*v>=n)]
 count=sum(r>=policy['agreement'][category]and v>=100 for k,r,v,s in obs)
 paths=[]
 for band,(absolute,factor,rmin,qmin)in policy['bands'][category].items():
  if n<max(absolute,math.ceil(factor*ref-1e-9))or lead<rmin or q+1e-9<qmin:continue
  if band=='Agreement'and count<2:continue
  paths.append(band)
 mean=(q*n+320)/(n+80);floor=policy['floor'][category]
 star=fraction((mean-floor)/(4.9-floor))
 volume=fraction(math.log2(1+n/ref)/6)
 agreement=5*min(2,count)
 scores={w:round((90-w)*star+w*volume+agreement,8)for w in (20,45,70)}
 return dict(leading=lead,n=n,q=q,veto=veto,paths=paths,passage=paths[0]if paths and not veto else '',m=count,adjusted=mean,scores=scores,components=(star,volume,agreement))
def main():
 hashes=base/'SHA256SUMS.txt'
 if hashes.exists():
  lines=hashes.read_text(encoding='utf-8').splitlines()
  for row in lines:
   value,file=row.split('  ',1);p=(base/file).resolve()
   assert base in p.parents and p.is_file(),file
   assert hashlib.sha256(p.read_bytes()).hexdigest()==value,file
  print(f'File integrity passed for {len(lines)} files.')
 app=embedded('City-Atlas.html')
 cities=app['cities']
 policy=json.loads((base/'Method'/'policy.json').read_text(encoding='utf-8'))
 assert policy==app['policy']
 names={c:z['meta']['city'] for c,z in cities.items()}
 assert list(names.values())==['Shanghai','Tokyo','Kyoto','Osaka','Shenzhen','Beijing','Taipei','Hong Kong','Singapore']
 codes={label:c for c,label in policy['category'].items()}
 places=dup(table('Places'),'Atlas ID')
 selected=dup(table('Selected-listings'),'Source ID')
 pool=defaultdict(list);seen=set();used=set()
 for x in table('Evidence/All-listings'):
  ident=x['Source ID'];k=x['Candidate ID']
  assert ident not in seen,ident
  seen.add(ident)
  if x['Role']!='Used':continue
  assert k[:2]==ident[:2],k
  obs=(ident,float(x['Stars']),int(x['Count']),x['Platform code'])
  assert 0<obs[1]<=5 and obs[2]>0 and obs[3],obs
  pool[k].append(obs)
  if k in places:
   assert x==selected[ident] and x['Supports selected visit']=='Yes',ident
   used.add(ident)
 assert used==selected.keys()
 gains=defaultdict(dict);ids=set();results=Counter()
 for x in table('Evidence/Decisions'):
  k=x['Candidate ID'];status=x['Outcome'];c=k[:2]
  assert k not in ids and k in pool,k
  ids.add(k);results[status]+=1
  assert (status=='Selected')==(k in places),k
  assert x['City']==names[c]
  ob=pool[k]
  assert int(x['Platform count'])==len(ob)==len(set(o[3]for o in ob)),k
  assert set(x['Source IDs'].split(' | '))==set(o[0]for o in ob),k
  if x['Category']=='Other':
   assert status in ('Out of scope','Unverified pin'),k
   continue
  group=codes[x['Category']];b=test(c,group,ob,policy)
  assert b['leading']==float(x['Lead stars']) and b['n']==int(x['Lead count']),k
  assert equal(b['q'],x['Combined stars']) and equal(b['adjusted'],x['Adjusted stars']),k
  assert equal(b['scores'][45],x['Evidence index']),k
  assert b['m']==int(x['Supporting platforms']),k
  assert b['passage']==x['First qualifying path'],k
  assert ' | '.join(b['paths'])==x['All qualifying paths'],k
  assert sorted(b['veto'])==sorted(a for a in x['Veto source IDs'].split(' | ') if a),k
  if status in ('Selected','Visitor test'):assert b['passage'],k
  if status=='Below threshold':assert not b['passage'],k
  if status=='Unverified pin':assert x['Would meet numerical thresholds if located']==ok(b['passage']),k
  if status!='Selected':continue
  p=places[k];grade=p['Distinctiveness']+p['Payoff']
  assert p['Category']==x['Category'] and p['City rank']==x['Published rank'] and grade in ('22','21','12')
  assert p['Priority']=={'22':'Signature visit','21':'For enthusiasts','12':'Strong all-round visit'}[grade]
  for attr in ['Lead stars','Lead count','Combined stars','Adjusted stars','Evidence index','Supporting platforms','City reference']:
   assert x[attr]==p[attr],(k,attr)
  assert p['Qualifying paths']==x['All qualifying paths'] and len(ob)==int(p['Platforms'])
  for j,key in enumerate(['Rating points','Volume points','Agreement points']):assert equal(p[key],b['components'][j]*(45 if j!=2 else 1)),(k,key)
  for weight,score in b['scores'].items():gains[c].setdefault(weight,{})[k]=(grade!='22',-score,-b['n'],-b['q'],k)
  loss=any(not test(c,group,ob[:i]+ob[i+1:],policy)['passage']for i in range(len(ob)))if len(ob)>1 else False
  small=not test(c,group,[(i,r,max(1,math.floor(0.8*v)),s)for i,r,v,s in ob],policy)['passage']
  tick=any(not test(c,group,[(i,r-0.1 if i==target[0] else r,v,s) for i,r,v,s in ob],policy)['passage'] for target in ob)
  gap=max(o[1] for o in ob)-min(o[1] for o in ob)>=0.39999999
  assert p['At risk from 0.1 star']==ok(tick),k
  assert p['At risk with 20 percent less volume']==ok(small),k
  assert p['Spread at least 0.4']==ok(gap),k
  assert p['Holds without any one platform']==(ok(not loss)if len(ob)>1 else 'Untested'),k
  assert p['Strongest support']==ok(not loss and not tick and not gap and b['m']>=2),k
 assert ids==pool.keys()
 print(f'Replayed {len(ids):,} decision records and {len(selected):,} selected source pairs.')
 tot=Counter();seq=defaultdict(lambda:defaultdict(list));hits=0;picks=set();ranked={}
 for x in table('Outings'):
  i=x['City'];j=int(x['Outing'])
  assert int(x['Stop'])==len(seq[i][j])+1
  seq[i][j].append(x['Atlas ID'])
 for c,info in cities.items():
  nm=names[c];view=info['rows']
  rows={p['uid']:p for p in view}
  rated={k for k in places if k.startswith(c+'-')}
  assert 0<len(view)==len(rows)==len(rated)<=policy['cap'] and set(rows)==rated,c
  for weight,sorts in gains[c].items():
   ordered=sorted(sorts,key=sorts.get)
   cat=Counter()
   for rank,k in enumerate(ordered,1):
    p=places[k];x=rows[k]
    col='City rank' if weight==45 else f'Rank at {weight} for volume'
    assert rank==int(p[col])==x['positions'][str(weight)],(k,weight)
    ranked[k,weight]=(rank,-sorts[k][1])
    if weight!=45:continue
    cat[p['Category']]+=1
    assert int(p['Category rank'])==x['cr']==cat[p['Category']] and x['rank']==rank==view[rank-1]['rank']
    assert x['uid']==view[rank-1]['uid'] and x['name']==txt(p['Place']) and x['category']==p['Category'],k
    assert p['Why go']==x['why']or txt(p['Why go'])==x['why'],k
    assert (p['Visit tip']==x['note']or txt(p['Visit tip'])==x['note'])and p['Map']==x['map'],k
    assert equal(x['lat'],p['Latitude']) and equal(x['lon'],p['Longitude']),k
    assert int(p['Publisher groups'])==x['guides']['families'] and int(p['Guide matches'])==len(x['guides']['links']),k
    assert set(q[3:]for q in p['Guide IDs'].split(' | ')if q)==set(x['guides']['links'])
    assert {c+'-'+o['key']for o in x['proof']}=={o[0]for o in pool[k]},k
    assert all((o['rating'],o['reviews'])==(float(selected[c+'-'+o['key']]['Stars']),int(selected[c+'-'+o['key']]['Count']))for o in x['proof']),k
    picks.add(k);hits+=bool(x['guides']['links'])
    tot['signature']+=x['grade']=='22'
    tot['sensitive']+=int(bool(x['tick']))
    tot['lone']+=len(x['proof'])==1
    tot['strong']+=p['Strongest support']=='Yes'
   if weight==45:
    assert set(cat)==set(codes),nm
    for i,k in enumerate(sorted(sorts,key=lambda t:sorts[t][1:]),1):assert i==int(places[k]['Evidence rank']),k
  routes=info['meta']['routes']
  assert len(routes)==len(seq[nm])
  for i,r in enumerate(routes,1):
   assert seq[nm][i]==[c+'-'+k for k in r['ids']],(nm,i)
   assert len(set(r['ids']))==len(r['ids'])>=2
   assert set(seq[nm][i])<=rated
  tot['routes']+=len(routes);tot['areas']+=len(info['meta']['contexts'])
  print(f'{nm:12s}  {len(rows):>3} ranked visits   {len(routes):>2} outings')
 assert picks==places.keys()
 assert tot['areas']==sum(1 for x in table('Area-notes'))
 weights=set()
 for x in table('Checks/Ranking-weights'):
  k=x['Atlas ID'],int(x['Volume weight']);val=ranked[k]
  assert k not in weights and val[0]==int(x['City rank at these weights'])and equal(val[1],x['Index at these weights']),k
  weights.add(k)
 assert ranked.keys()==weights
 for x in table('Checks/Remove-one-platform'):
  k=x['Atlas ID'];o=[a for a in pool[k]if a[0]!=x['Listing removed']]
  assert len(o)==len(pool[k])-1
  z=test(k[:2],codes[places[k]['Category']],o,policy)
  assert ok(z['passage'])==x['Still passes'] and z['passage']==x['New path'],k
 for x in table('Checks/Alternatives'):assert x['Atlas ID'] in picks and x['Search ID']not in picks
 for c,nm in list(names.items())+[('*','All cities')]:
  stem='Maps/'+nm.replace(' ','-')
  selected_k={k for k,x in places.items()if c=='*'or x['City']==nm}
  q=dup(table(stem),'Atlas ID')
  g=json.loads((base/(stem+'.geojson')).read_text(encoding='utf-8'))
  geo=dup(g['features'],'id')
  xml=ET.parse(base/(stem+'.kml'))
  links={e.attrib['id']:e for e in xml.findall('.//{*}Placemark')}
  assert q.keys()==geo.keys()==links.keys()==selected_k,nm
  for k in selected_k:
   p=places[k];xy=list(map(float,[p['Longitude'],p['Latitude']]))
   assert geo[k]['geometry']['coordinates']==xy and geo[k]['properties']['name']==txt(p['Place']),k
   assert list(map(float,links[k].find('.//{*}coordinates').text.split(',')[:2]))==xy,k
   assert q[k]['Map']==p['Map'],k
 guide=embedded('Guide-Comparison.html')
 gp={x['c']+'-'+x['k']:x for x in guide['places']if x['z']}
 assert set(gp)==picks and sum(bool(x['h'])for x in gp.values())==hits
 assert all(gp[k]['i']==int(x['City rank'])and len(gp[k]['f'])==int(x['Publisher groups']) for k,x in places.items())
 coverage=embedded('Coverage.html','DATA')
 a=coverage['rows']
 assert len(set(x[0]for x in a))==len(a)and {x[0]for x in a if x[3]!=5}==ids
 assert {x[0] for x in a if x[3]==0}==picks
 assert all(places[x[0]]['City rank']==str(x[4])for x in a if x[3]==0)
 assert all(v[0]in picks for v in coverage['alternatives'].values())
 if (base/'START.html').exists():
  start=embedded('START.html','searchdata')
  assert len(start)==len(places)and set(p[0]for p in start)==picks
  for k,title,native,city,kind,area,rank,extra in start:
   v=places[k]
   assert (city,kind,rank,title)==(v['City'],v['Category'],int(v['City rank']),txt(v['Place'])),k
   assert v['Atlas ID'].replace('-','/',1)==k[:2]+'/'+k[3:]
  header=(base/'START.html').read_text(encoding='utf-8').split('<script id="searchdata"')[0]
  for link in re.findall(r'href="([^"]+)"',header):
   file,sep,tag=link.partition('#')
   assert (base/file).is_file(),file
   if sep and file=='City-Atlas.html':
    assert tag in names or tag.replace('/','-',1)in picks,tag
   elif sep:assert 'id="'+tag+'"'in (base/file).read_text(encoding='utf-8'),link
  print(f'Checked all launch files and {len(start):,} offline search destinations.')
 first=dup(table('Checks/First-pass'),'Current ID')
 comp=dup((q for q in table('Guides/Choices')if q['Original rank']),'Comparison ID')
 stages=dup(table('Checks/Review-stages'),'Candidate ID')
 assert stages.keys()==first.keys()|comp.keys()|picks
 assert (len(first),len(comp),len(first.keys()-comp.keys()),len(comp.keys()-first.keys()))==(1615,1615,29,29)
 assert (len(comp.keys()&picks),len(picks-comp.keys()),len(comp.keys()-picks))==(1598,81,17)
 for k,p in stages.items():
  assert all(p[h]==ok(k in z)for z,h in [(first,'First review'),(comp,'Pre-comparison list'),(picks,'Final list')]),k
  assert (p['Final outcome']=='Selected')==(k in picks)
  assert p['Final rank']==places.get(k,{}).get('City rank','')
  assert p['Pre-comparison rank']==comp.get(k,{}).get('Original rank','')
  if (k in first)!=(k in picks):assert p['Reason for membership change'],k
 for p in table('City-and-category-totals'):
  city=p['City'];cat=p['Category']
  selected_here=[q for q in places.values() if q['City']==city and (cat=='All five'or cat==q['Category'])]
  assert len(selected_here)==int(p['Selected']),city
  assert int(p['Located'])==int(p['Passed numbers'])+int(p['Below thresholds'])
  assert len(selected_here)+int(p['Failed visitor test'])==int(p['Passed numbers'])
  for h,criterion in [('Signature',lambda q:q['Priority']=='Signature visit'),('Strongest support',lambda q:q['Strongest support']=='Yes'),('One platform',lambda q:q['Platforms']=='1'),('Sensitive to one lower tenth',lambda q:q['At risk from 0.1 star']=='Yes')]:
   assert sum(criterion(q)for q in selected_here)==int(p[h]),(city,cat,h)
 for q in table('Area-notes'):
  assert all(int(i)in seq[q['City']] for i in q['Outing numbers'].split(' | '))
 for q in table('Features-on-a-visit'):
  assert q['Atlas ID']in picks and places[q['Atlas ID']]['City rank']==q['City rank']
 print(f'Checked the membership history of {len(stages):,} visits, category totals and linked area notes.')
 with zipfile.ZipFile(base/'City-Atlas.xlsx')as wb:
  assert wb.testzip()is None
  z=ET.fromstring(wb.read('xl/workbook.xml'))
  sheets=[t.get('name')for t in z.findall('.//{*}sheet')]
  assert len(sheets)==15
  for c,n in names.items():
   page=ET.fromstring(wb.read('xl/worksheets/sheet%d.xml'%(sheets.index(n)+1)))
   assert not any(o.get('t')=='e' for o in page.iterfind('.//{*}c'))
   vals={o.get('r'):o.findtext('{*}v') for o in page.iterfind('.//{*}c')}
   for p in cities[c]['rows']:
    i=str(p['rank']+5)
    assert int(vals['B'+i])==p['rank']and vals['C'+i]==p['name']and equal(vals['Q'+i],p['score']),(c,i)
 assert (base/'Field-Guide.pdf').read_bytes()[:5]==b'%PDF-'
 print(f"Verified {len(places):,} visits, {tot['signature']} signature picks, {tot['routes']} outings, {tot['areas']} extra area notes.")
 print(f"Matches to guides {hits:,}. Single platform {tot['lone']}. Sensitive to 0.1 star {tot['sensitive']}. Strongest support {tot['strong']}.")
 print('All maps, published order, alternate weights, workbook scores and HTML membership agree.',flush=True)
 for script,args in [('Guides/verify.py',['--places',str(base/'Places.csv')]),('Bib/verify.py',[])]:
  subprocess.run([sys.executable,'-B',str(base/script),*args],cwd=base,check=True)
 print('All checks passed. These tests do not judge taste or completeness.')
if __name__=='__main__':main()
