"""Build a clean archive and the all-city point exports from the checked current files."""
from pathlib import Path
import shutil,hashlib,csv,io,os,json,zipfile,sys,subprocess,re
from xml.etree import ElementTree as ET
root=Path(__file__).resolve().parents[1]
folder=root/'delivery/City-Atlas'
out=root.parent/'outputs/five-category-atlas'
base=root/'builds/proofs'
cities=['Shanghai','Tokyo','Kyoto','Osaka','Shenzhen','Beijing','Taipei','Hong Kong','Singapore']
def put(src,name):
 b=folder/name
 b.parent.mkdir(exist_ok=True,parents=True)
 if not b.is_file() or b.read_bytes()!=Path(src).read_bytes():shutil.copyfile(src,b)
def flatten():
 dest=folder/'Maps'
 features=[];rows=[]
 K='http://www.opengis.net/kml/2.2'
 ET.register_namespace('',K)
 def elem(s):return '{'+K+'}'+s
 kml=ET.Element(elem('kml'));doc=ET.SubElement(kml,elem('Document'))
 ET.SubElement(doc,elem('name')).text='City Atlas · Nine cities'
 ET.SubElement(doc,elem('description')).text='Selected map data © OpenStreetMap contributors, ODbL 1.0. See Credits.txt. City ranks reset in each city.'
 for i,city in enumerate(cities):
  file=dest/city.replace(' ','-')
  f=json.loads(file.with_suffix('.geojson').read_text())['features'];features.extend(f)
  with open(file.with_suffix('.csv'),encoding='utf-8-sig',newline='')as h:
   rd=csv.reader(h);cols=next(rd)
   if not rows:rows.append(['City',*cols])
   rows.extend([city,*v] for v in rd)
  bunch=ET.parse(file.with_suffix('.kml')).find(elem('Document'))
  if not i:
   for node in bunch.findall(elem('Style')):doc.append(node)
  dst=ET.SubElement(doc,elem('Folder'))
  ET.SubElement(dst,elem('name')).text=city
  for child in bunch.findall(elem('Folder')):dst.append(child)
 (dest/'All-cities.geojson').write_text(json.dumps(dict(type='FeatureCollection',name='City Atlas · Nine cities',attribution='Selected map data © OpenStreetMap contributors, ODbL 1.0',features=features),ensure_ascii=False,separators=(',',':')))
 ET.ElementTree(kml).write(dest/'All-cities.kml',xml_declaration=True,encoding='UTF-8')
 with open(dest/'All-cities.csv','w',newline='',encoding='utf-8-sig')as h:
  csv.writer(h,quoting=csv.QUOTE_ALL).writerows(rows)
 print('Joined maps',len(features),len(rows)-1,flush=True)
def history():
 def read(file):
  with (folder/(file+'.csv')).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
 first={p['Current ID']:p for p in read('Checks/First-pass')}
 matches={p['Comparison ID']:p for p in read('Guides/Choices')if p['Original rank'] or p['Revised rank']}
 pre={k:v for k,v in matches.items()if v['Original rank']}
 final={p['Atlas ID']:p for p in read('Places')}
 change={p['Candidate']:p for p in read('Checks/Selection-changes')if p['Revision']in ('Added','Removed')}
 pool=first.keys()|pre.keys()|final.keys()
 assert set(change)==(first.keys()^final.keys())
 def order(k):
  p=matches.get(k) or first[k]
  return (cities.index(p['City']),int(p.get('Revised rank')or 1000),int(p.get('Original rank')or 1000),k)
 with (folder/'Checks/Review-stages.csv').open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f,quoting=csv.QUOTE_ALL)
  wr.writerow(['City','Candidate ID','Place','Local name','Category','First review','Pre-comparison list','Final list','Pre-comparison rank','Final rank','Change before comparison','Decision after comparison','Reason for membership change','Guide match on pre-comparison list','Guide articles for final pick','Final outcome'])
  for k in sorted(pool,key=order):
   e=first.get(k,{});m=matches.get(k,{});p=m or e
   step=('Added' if k in pre else 'Removed')if (k in first)!=(k in pre)else ''
   late=m['Decision']if m else ''
   note=change.get(k,{}).get('Rationale','')
   assert not (step or late and late!='Kept')or note,k
   wr.writerow([p['City'],k,p.get('Place')or p['Name'],p['Local name'],p['Category'],*('Yes'if k in z else 'No'for z in (first,pre,final)),m.get('Original rank',''),m.get('Revised rank',''),step,late,note,m.get('Original match','')if k in pre else '',m.get('Revised articles','')if k in final else '',e.get('Outcome','Selected')])
 print('Linked review stages',len(pool),flush=True)
def copy():
 for doc in ('City-Atlas.html','Coverage.html','Guide-Comparison.html','City-Atlas.xlsx','Field-Guide.pdf'):
  if doc.endswith('.html'):assert (out/doc).read_bytes()==(root/'builds'/doc).read_bytes(),doc
  put(out/doc,doc)
 for t in ('*.csv','*.geojson','*.kml'):
  for f in sorted(base.rglob(t)):
   put(f,f.relative_to(base))
 for subset,key in [('release_guides','Guides'),('release_bib','Bib')]:
  for f in (root/subset/'data').iterdir():
   if f.is_file()and (f.suffix in ['.csv','.md','.py','.sha256']):put(f,key+'/'+f.name)
 put(root/'tools/package_verify.py','verify.py')
 put(root/'common/policy.json','Method/policy.json')
 for t in ('dmsans','newsreader','notosansjp','notosanssc','notosanstc'):
  put(root.parent/'atlas2/fonts'/(t+'.txt'),'Method/Fonts/'+t+'-OFL.txt')
 for t in ['README.md','Credits.txt','Method/Map-layers.py','START.html','Method/Notes.md']:
  p=root/'documentation'/t
  if p.is_file():put(p,t)
 flatten()
 history()
def files():
 return [f for f in sorted(folder.rglob('*'))if f.is_file()and '__pycache__'not in f.parts and '.DS_Store'not in str(f) and f.suffix!='.pyc']
def digest():
 h=folder/'SHA256SUMS.txt'
 def result(p):
  return hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(folder).as_posix()+'\n'
 h.write_text(''.join(result(f)for f in files() if f!=h))
def verify():
 subprocess.run([sys.executable,'-B',str(folder/'verify.py')],cwd=folder,check=True)
def packed():
 dest=out/'City-Atlas-complete.zip'
 tmp=dest.with_suffix('.part')
 pool=files()
 with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7)as z:
  for p in pool:
   z.write(p,p.relative_to(folder.parent).as_posix())
 with zipfile.ZipFile(tmp)as z:
  assert z.testzip()is None and len(z.namelist())==len(pool)
  for p in pool:
   assert z.read(p.relative_to(folder.parent).as_posix())==p.read_bytes()
 os.replace(tmp,dest)
 for name in ('Places.csv','Maps/All-cities.kml','Maps/All-cities.geojson'):
  shutil.copyfile(folder/name,out/Path(name).name)
 print('Verified',len(pool),'files.',dest,dest.stat().st_size)
if __name__=='__main__':
 copy();digest()
 if '--bundle' in sys.argv or '--check'in sys.argv:verify()
 if '--bundle'in sys.argv:
  assert all((folder/x).is_file()for x in ['README.md','Credits.txt','Method/Map-layers.py','START.html','Method/Notes.md'])
  packed()
