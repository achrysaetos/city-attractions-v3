"""Release checks on the actual exported bytes and their consistency across formats."""
from pathlib import Path
import csv,json,io,sys,math,re,base64
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit,unquote
from zipfile import ZipFile,ZIP_DEFLATED
from collections import defaultdict,Counter
import fitz
codes='sh ty ky os sz bj tw hk sg'.split()
trial='--trial' in sys.argv
out=Path('checks' if trial else '../outputs/city-atlas-261226')
kit=Path('checks/kit' if trial else 'kit')
paths={'City-Atlas.html':Path('checks/roads.html'),'City-Atlas.xlsx':Path('/tmp/travel-261226/test.xlsx'),'First-Visits.pdf':Path('tmp/pdfs/proof.pdf')}
if not trial:paths={k:out/k for k in paths}
places={};primary=[];more=[];first=[];titles={};routes=[];sheets={};meta={}
for c in codes:
 m=meta[c]=json.load(open(f'data/{c}_meta.json'));titles[c]=m['city']
 rows=json.load(open(f'data/{c}_final.json'))
 assert [x['rank'] for x in rows]==list(range(1,301))+[0]*m['extra']
 assert sum(p['pick']for p in rows)==24
 assert len(m['routes'])==5
 top=sheets[c]=[]
 for a in rows:
  uid=c+'-'+a['key'];assert uid not in places
  places[uid]=a
  (primary if a['rank']else more).append(uid)
  if a['rank']:top.append(uid)
  if a['pick']:first.append(uid);assert a['rank']
 for j,r in enumerate(m['routes'],1):
  assert 3<=len(r['ids'])<=6
  routes.extend([(c+'-'+k,j,n,r)for n,k in enumerate(r['ids'],1)])
assert len(set(x['url']for x in places.values()))==len(places)
assert len(set(x['note']for x in places.values()))==len(places)
assert all(uid in places for uid,*_ in routes)
assert len(primary)==2700 and len(first)==216
print('Draft' if trial else 'Release',len(primary),len(more),len(first),len(routes),flush=True)
def safe(u):
 v=urlsplit(u)
 assert v.scheme=='https' and v.hostname and '.'in v.hostname and not v.username and not v.password and not any(s in u for s in '\r\n\t<>'),u
 return True
names=sorted(i for i in kit.rglob('*') if i.is_file())
assert len(names)==43,len(names)
allfiles={'Read me.txt':kit/'Read me.txt',**paths}
allfiles.update({f.relative_to(kit).as_posix():f for f in names})
archive=out/'City-Atlas.zip'
target=archive.with_suffix('.zip.part')
with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=8)as z:
 for name,f in allfiles.items():
  assert '..'not in name and not name.startswith('/') and f.stat().st_size
  z.write(f,name)
with ZipFile(target)as z:
 assert z.testzip()is None and sorted(z.namelist())==sorted(allfiles)
 files={n:z.read(n)for n in z.namelist()}
 assert all(files[n]==p.read_bytes()for n,p in allfiles.items())
def get(n):return files[n].decode('utf-8-sig')
def csvtext(v):return "'"+v if re.match(r'^\s*[+=@-]',v)else v
def rows(n):
 x=list(csv.DictReader(io.StringIO(get(n))))
 for a in x:
  assert None not in a and None not in a.values(),n
  for k,v in a.items():
   assert not re.match(r'\s*[=+@]',v),(n,k,v)
   assert not re.match(r'^\s*-\D',v),(n,k,v)
   if v.startswith('https://'):safe(v)
 return x
tables={n:rows(n)for n in files if n.endswith('.csv')}
data=json.loads(get('City-Atlas.html').split('<script id="data" type="application/json">')[1].split('</script>')[0])
assert list(data['cities'])==codes
q=json.loads(get('Maps/Places.geojson'))
geom={p['id']:p for p in q['features']}
assert q['type']=='FeatureCollection' and set(geom)==places.keys() and len(q['features'])==len(places)
for name,expected in [('All ranked places.csv',primary),('First visit.csv',first),('Additional places.csv',more)]:
 rr=tables[name]
 assert [a['Atlas ID']for a in rr]==expected
 for row in rr:
  uid=row['Atlas ID'];p=places[uid];gg=geom[uid]
  assert row['Destination']==titles[p['city']]and row['Name']==csvtext(p['name'])and row['Visit note']==csvtext(p['note']),uid
  assert (int(row['Rank']or'0'),row['Source link'],float(row['Stars']),int(row['Reviews']))==(p['rank'],p['url'],p['rating'],p['reviews'])
  assert row['First visit']==('Yes'if p['pick']else'No') and row['Rounded count']==('Yes'if p['rounded']else'No')
  assert row['Map']==(p['amap']or p['maps'])and row['Map']==gg['properties']['map']
  assert row['Pin source']==p['anchor'] and row['Date collected']=='2026-12-26'
  assert row['Visitor information']==(p.get('site')or'') and row['Area']==p['area'] and row['Category']==p['category']
  assert row['Larger listing below 4.3']==('Yes'if p['different']else'No')
  assert p['support']==int(row['Qualifying sources'])>=1
  assert [p['lon'],p['lat']]==gg['geometry']['coordinates']==[float(row['Longitude']),float(row['Latitude'])]
  assert gg['properties']['rating']==p['rating'] and gg['properties']['source_url']==p['url']
  assert safe(p['url']) and safe(p['maps'])and safe(p['anchor'])
  if p.get('site'):assert safe(p['site'])
  if p['amap']:assert safe(p['amap'])and 'coordinate=gaode'in p['amap']
  if p['station']:assert 0<int(row['Straight line to rail (m)'])<=1600 and row['Nearby rail station']==p['station'][0]
  assert abs(float(row['Score'])-p['score'])<1e-6
pairs=tables['Evidence/Source pairs.csv'];results=defaultdict(list)
for a in pairs:
 k=a['Atlas ID'];assert k in places
 v=int(a['Reviews']);r=float(a['Stars'])
 assert a['Date checked']=='2026-12-26' and 0<r<=5 and v>=1
 assert (a['Meets threshold']=='Yes')==((r>=4.4 and v>=50)or(r>=4.3 and v>=300))
 assert safe(a['Place or reference page'])and safe(a['Discovery page'])
 results[k].append(a)
assert results.keys()==places.keys()
scores=tables['Evidence/Scores.csv'];assert [x['Atlas ID']for x in scores]==list(places)
for a in scores:
 uid=a['Atlas ID'];p=places[uid];b=results[uid];r=p['rating'];n=p['reviews']
 assert len(b)==len(p['sources'])and b[0]['Role']=='Primary' and b[0]['Meets threshold']=='Yes'
 assert all(z['Directory page modified']==s.get('modified','') for z,s in zip(b,p['sources']))
 assert all((u['Place or reference page'],u['Platform and provider'],int(u['Reviews']),float(u['Stars']),u['Discovery page'])==(v['url'],v['source'],v['reviews'],v['rating'],v['list']) for u,v in zip(b,p['sources']))
 assert max(int(x['Reviews'])for x in b if x['Meets threshold']=='Yes')==n
 assert len(set('G' if x['Platform and provider'].startswith('Google')else x['Platform and provider']for x in b))==len(b)
 for j,f in [('Score',.2),('Score at 0.15',.15),('Score at 0.25',.25)]:
  s=(r*n+400)/(n+100)+math.log2(n)*f
  assert abs(float(a[j])-s)<1e-7,(uid,j)
summary=tables['Evidence/Summary.csv']; assert len(summary)==9
raw=tables['Evidence/Candidate scores.csv']
assert len(raw)==len({v['Candidate ID'] for v in raw})==len({v['Source link']for v in raw})==sum(int(t['Candidates after filters'])for t in summary)
assert {v['Candidate ID']for v in raw if v['Selection']!='Research only'}==set(places)
for code,stats in zip(codes,summary):
 title=titles[code]
 pool=[v for v in raw if v['Destination']==title]
 m=data['cities'][code]
 lookup={code+'-'+p['key']:p for p in m['rows']}
 assert len(pool)==int(stats['Candidates after filters'])==m['meta']['pool']
 calc=[]
 for i,cand in enumerate(pool):
  k=cand['Candidate ID'];assert k.startswith(code+'-')
  stars,vol=float(cand['Stars']),int(cand['Reviews'])
  assert cand['Selection']==('Ranked' if i<300 else 'Additional'if k in lookup else 'Research only')
  assert cand['Date checked']=='2026-12-26' and safe(cand['Source link'])
  assert (stars>=4.4 and vol>=50)or(stars>=4.3 and vol>=300)
  if k in lookup:
   a=lookup[k]
   assert len(a['positions'])==41
   assert (a['rating'],a['reviews'],a['proof'][0]['url'])==(stars,vol,cand['Source link'])
   assert (a.get('rank')or 0)==(i+1 if i<300 else 0)
  avg=(vol*stars+400)/(vol+100)
  log=math.log2(vol)
  assert abs(avg+.20*log-float(cand['Score at 0.20']))<1e-9
  name=cand['Source title']
  if name[:2]in("'+","'-","'@","'="):name=name[1:]
  calc.append((k,avg,log,-vol,-stars,name.casefold()))
 for j in range(41):
  w=j/100
  order=sorted(calc,key=lambda z:(-(z[1]+w*z[2]),z[3],z[4],z[5],z[0]))
  fresh={line[0]:i+1 for i,line in enumerate(order)}
  if j==20:assert list(fresh)==[z[0]for z in calc]
  kept=sum(fresh[z[0]]<=300 for z in calc[:300])
  assert kept==m['meta']['keep'][j]
  if j in (10,15,20,25,30):
   col='Position at %.2f'%w
   for row in pool:assert fresh[row['Candidate ID']]==int(row[col]),(row['Candidate ID'],col)
   if j!=20:assert kept==int(stats['Retained at %.2f'%w])
  assert all(a['positions'][j]==fresh[key]for key,a in lookup.items()),(j,title)
print('Reconstructed all',len(raw),'candidate positions at all 41 settings and verified every displayed comparison.',flush=True)
assert len(tables['Outings.csv'])==len(routes)
for row,(uid,j,n,r) in zip(tables['Outings.csv'],routes):
 assert row['Atlas ID']==uid and int(row['Outing number'])==j and int(row['Stop'])==n and row['Outing']==r['title']
 assert row['Outing notes']==r['info'] and row['Name']==places[uid]['name']
for c,b in zip(codes,summary):
 title=titles[c];slug=title.replace(' ','-')
 rec=tables['Rankings/'+slug+'.csv']
 assert rec==[x for x in tables['All ranked places.csv'] if x['Destination']==title]
 assert len(rec)==300 and int(b['Ranked'])==300 and b['Destination']==title
 assert [int(p['Rank'])for p in rec]==list(range(1,301))
 assert all(float(a['Score'])>=float(v['Score'])for a,v in zip(rec,rec[1:]))
 m=data['cities'][c];assert m['meta']['routes']==meta[c]['routes']
 assert base64.b64decode(m['geo'])==files['Map reference/Layers/'+slug+'.bin']
 assert len(m['stations'])==len([a for a in tables['Map reference/Stations.csv'] if a['Destination']==title])
 assert len(m['roads'])==len([a for a in tables['Map reference/Street labels.csv']if a['Destination']==title])
 uids=[k for k,p in places.items()if p['city']==c]
 assert [c+'-'+a['key']for a in m['rows']]==uids
 for a,uid in zip(m['rows'],uids):
  p=places[uid]
  assert all(a.get(k)==p[k] for k in 'name rating reviews score lat lon note'.split())
  assert a.get('site')==p.get('site') and a.get('rank',0)==p['rank'] and a['proof'][0]['url']==p['url']
 tree=ET.fromstring(files[f'Maps/{slug}.kml']);pm=tree.findall('.//{*}Placemark')
 assert len(pm)==len(uids) and set(a.attrib['id']for a in pm)==set(uids)
 for el in pm:
  p=places[el.attrib['id']];a=el.findtext('{*}Point/{*}coordinates')
  assert a and list(map(float,a.split(',')))==[p['lon'],p['lat'],0.]
  assert el.findtext('{*}name').endswith(p['name'])and el.findtext('{*}styleUrl')=='#cat'+p['group']
 print(title,meta[c]['pool'],'candidates',len(pm),'map pins',len(m['roads']),'road labels',flush=True)
doc=fitz.open(stream=files['First-Visits.pdf'],filetype='pdf')
assert len(doc)==92 and len(doc.get_toc())==92
for j,c in enumerate(codes):
 assert titles[c] in doc[1+j*10].get_text()
 listed=' '.join(doc[i].get_text()for i in range(2+j*10,6+j*10))
 links=[l.get('uri')for i in range(2+j*10,6+j*10) for l in doc[i].get_links()]
 for uid in first:
  if places[uid]['city']==c:
   p=places[uid];assert ('#'+str(p['rank']))in listed and p['url']in links,(uid,p['url'])
print('PDF',len(doc),sum(len(p.get_links())for p in doc),'links',len(pairs),'paired observations',flush=True)
with ZipFile(io.BytesIO(files['City-Atlas.xlsx']))as book:
 assert book.testzip()==None
 names=[q.attrib['name']for q in ET.fromstring(book.read('xl/workbook.xml')).findall('.//{*}sheet')]
 assert names==['Guide',*titles.values(),'More places','Outings']
 lookup=[''.join(x.itertext()) for x in ET.fromstring(book.read('xl/sharedStrings.xml'))]
 for i,ids in enumerate(list(sheets.values())+[more],2):
  sh=ET.fromstring(book.read(f'xl/worksheets/sheet{i}.xml'))
  def val(x):
   v=x.findtext('{*}v')
   return lookup[int(v)]if v and x.get('t')=='s'else v
  cells={x.get('r'):val(x)for x in sh.findall('.//{*}c')}
  for j,u in enumerate(ids,6):
   p=places[u];r=lambda col:cells.get(col+str(j))
   assert r('C')==p['name'].replace(' · ',', '),(u,r('C'),p['name'])
   assert int(r('E'))==p['reviews'] and float(r('D'))==p['rating'] and abs(float(r('F'))-p['score'])<.00001
   assert r('G')==p['area'] and r('H')==p['category']and r('J')==p['note']and r('N')==p['source']
   assert int(r('S'))==p['support']and (r('T')=='Yes')==p['different']
print('All checks passed.',len(files),'files,',len(tables),'CSV tables,',target.stat().st_size,'bytes',flush=True)
target.replace(archive)
