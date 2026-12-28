"""Offline acceptance tests for files a reader actually gets from the archive."""
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree
from urllib.parse import urlsplit
from decimal import Decimal
import csv,json,zipfile,hashlib,sys,re
root=Path('log/archive-scratch.txt').read_text().strip()
base=Path(root)/'City-Atlas'
out=Path('../outputs/five-category-atlas')
def table(n):
 with (base/(n+'.csv')).open('r',encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
places=table('Places')
picks={x['Atlas ID']:x for x in places}
for f in ['City-Atlas.html','Coverage.html','Guide-Comparison.html','Places.csv','City-Atlas.xlsx','Field-Guide.pdf','Maps/All-cities.geojson','Maps/All-cities.kml']:
 assert (base/f).read_bytes()==(out/Path(f).name).read_bytes(),f
total=0
for f in base.rglob('*.md'):
 for href in re.findall(r'\]\(([^)]+)\)',f.read_text()):
  if href.startswith('http'):continue
  parts=urlsplit(href)
  if not parts.path:continue
  target=(f.parent/parts.path).resolve()
  assert target.exists()and base in target.parents,href
  if parts.fragment:
   if parts.path.endswith('City-Atlas.html'):assert parts.fragment.replace('/','-',1) in picks
   else:assert 'id="'+parts.fragment+'"'in target.read_text(),href
  total+=1
print('All direct files match and',total,'relative links in markdown verified.')
def tables(name):
 lines=(base/name).read_text().splitlines()
 return [[v.strip().replace('**','').replace(',','')for v in line.strip('|').split('|')]for line in lines if line.startswith('| ')]
cities=[k for k in dict.fromkeys([v['City']for v in places])]
totals=table('City-and-category-totals')
rows=tables('README.md')
notes=tables('Method/Notes.md')
cat=['Areas','Sights','Food & Drink','Shops','Experiences']
first=table('Checks/Review-stages')
guides=table('Guides/Register')
for c in cities:
 main=[x for x in totals if x['City']==c and x['Category']=='All five'][0]
 t=[x for x in places if x['City']==c]
 d=next(x for x in rows if x[0]==c)
 assert [int(x)for x in d[1:]]==[sum(q['Category']==j for q in t)for j in cat]+[len(t),sum(q['Priority']=='Signature visit'for q in t),int(main['Outings'])],c
 s=[x for x in notes if x[0]==c]
 r=s[0]
 assert r[1:]==[main[k]for k in ['City reference','Located','Passed numbers','Selected','One platform','Sensitive to one lower tenth']],c
 a=[q for q in first if q['City']==c and q['Pre-comparison list']=='Yes']
 b={q['Candidate ID']for q in a}
 y={q['Atlas ID']for q in t}
 matched=sum(int(q['Guide matches'])>0 for q in t)
 assert [int(x) for x in s[1][1:]]==[sum(q['City']==c and q['Layer']=='Guide'for q in guides),len(a),len(y-b),len(b-y),len(y),matched,len(y)-matched],c
print('Verified all three city tables in README and method against the release.')
for p in base.rglob('*.csv'):
 with p.open(encoding='utf-8-sig',newline='')as f:
  reader=csv.reader(f)
  h=next(reader)
  assert len(h)==len(set(h)),(p,h)
  for i,row in enumerate(reader,2):
   assert len(row)==len(h),(p,i)
   for j,v in enumerate(row):
    assert '\x00' not in v, (p,i,j)
    if '\ufffd' in v:print('Source character',p.name,i,h[j],row[0],repr(v[:76]))
    if v.lstrip().startswith(('=','@','+','-')) and not re.fullmatch(r'[-+][\d.,]+',v):print('Formula-type prefix',p.name,i,h[j],repr(v[:22]))
print('All data tables parse as UTF-8 and have consistent columns.')
print('Finished',len(picks),'records')

