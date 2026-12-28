"""Cross-format checks, deterministic packaging, and a clean extraction test."""
from collections import Counter, defaultdict
import sys, csv, os, re, json, io, zipfile, hashlib, tempfile, subprocess, base64, math
from pathlib import Path
from xml.etree import ElementTree as ET
from urllib.parse import urlsplit,unquote
import fitz
from audit_supplement import run as append_evidence
from local_context import extra as tabelog_record
work=Path(__file__).resolve().parent
os.chdir(work)
dest=work.parent/'outputs'/'city-atlas-revised'
kit=work/'kit2'
keyfiles=['City-Atlas.html','Ranking-audit.html','City-Atlas.xlsx','First-Visits.pdf','Selection-review.pdf']
codes='sh ty ky os sz bj tw hk sg'.split()
def readfile(f):return Path(f).read_text(encoding='utf-8-sig')
def csvrows(f):
 with (kit/f).open(encoding='utf-8-sig',newline='')as h:return list(csv.DictReader(h))
def asjson(s):return json.loads(readfile(s))
def sf(v):return v.replace(' · ',', ')if v else ''
def yn(v):return 'Yes' if v else 'No'
def external(u):
 z=urlsplit(u)
 return bool(z.scheme=='https' and z.hostname and not z.password and not z.username)
def script(body,name):
 return json.loads(body.split('<script id="'+name+'" type="application/json">')[1].split('</script>')[0])
def workbook(f):
 with zipfile.ZipFile(f)as z:
  assert z.testzip()is None
  get=lambda a:ET.fromstring(z.read(a))
  main='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
  rel='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
  sheets=[e.attrib['name']for e in get('xl/workbook.xml').iter(main+'sheet')]
  assert sheets==['Guide',*[meta[i]['city']for i in codes],'Outings','Coverage'],sheets
  ss=[''.join(v.itertext())for v in get('xl/sharedStrings.xml').iter(main+'si')]
  cells={};links={};counter=Counter()
  for j,title in enumerate(sheets,1):
   part='xl/worksheets/sheet%d.xml'%j
   sh=get(part)
   urls='xl/worksheets/_rels/sheet%d.xml.rels'%j
   tr={a.get('Id'):a.get('Target')for a in get(urls)}if urls in z.namelist()else {}
   links[title]={h.get('ref'):tr.get(h.get(rel+'id'),'#'+(h.get('location')or''))for h in sh.iter(main+'hyperlink')}
   assert all(external(v)or v.startswith('#')for v in links[title].values()),title
   items=cells[title]={}
   for v in sh.iter(main+'c'):
    a=v.get('r');t=v.get('t');x=v.findtext(main+'v')
    assert t!='e',(title,a,x)
    if x is not None:items[a]=ss[int(x)]if t=='s'else x
    if v.find(main+'f') is not None:counter['formulas']+=1
   counter['links']+=len(links[title])
   if title in sheets[1:-1]:
    assert sh.find('.//'+main+'pane').get('topLeftCell')=='D6'
  print('Workbook',len(cells),'sheets',dict(counter))
  return cells,links
def before_scoring():
 book={}
 for v in csvrows("Evidence/Summary.csv"):
  city=v["Destination"]
  book[city]=float(v["Reference"])
 agg=Counter()
 flags={}
 for city,b in book.items():
  folder='Audit/'+city.replace(' ','-')+'/'
  for x in csvrows(folder+'Outside screen.csv'):
   k=x['Source ID']
   reason=x['Outcome'];n=int(x['Reviews']); r=float(x['Stars'])
   agg[city,reason,0]+=1
   if n>=100 and r>=4.3 and ((r-4)*n/(n+100)+.15*math.log2(n/b)>=.70-1.e-12):
    agg[city,reason,1]+=1
    if reason=='Closure flag':flags[city,k]=x
 assert sum(q for (city,t,j),q in agg.items()if j==0)==12172
 assert sum(q for (city,t,j),q in agg.items()if j==1 and t=='No pin')==0
 assert len(flags)==61
 checks=csvrows("Evidence/Before scoring.csv")
 for row in checks:
  key=(row['Destination'],row['Excluded for'])
  assert agg.pop(key+(0,))==int(row['Unscored records'])
  assert agg.pop(key+(1,),0)==int(row['Would pass with this listing alone'])
 assert not agg
 reopened={v['Candidate ID']:v for v in csvrows("Evidence/Reopenings.csv")}
 for row in csvrows("Evidence/Closure review.csv"):
  city=row['Destination'];k=row['Record ID'].split('-')[1];n=int(row['Reviews']);r=float(row['Stars'])
  if row['Decision']=='Restored':
   assert reopened.pop(row['Record ID'])['Rank']==row['Published rank']
   x=next(y for y in csvrows('Audit/'+city+'/Observations.csv')if y['Source ID']==k)
  else:
   assert row['Decision']=='Withheld'
   x=flags.pop((city,k))
  assert x['Source page']==row['Listing']and float(x['Stars'])==r and int(x['Reviews'])==n
  score=4+(r-4)*n/(n+100)+.15*math.log2(n/book[city])
  assert n>=100 and r>=4.3 and score>=4.7-1e-12 and abs(score-float(row['Single listing score']))<5.1e-7
  for j in (1,2,3):
   a=row['Reference '+str(j)]
   if a:assert external(a)
 assert not flags and not reopened
 print('Verified pre-screening outcomes and 63 closure checks.')
def validate():
 before_scoring()
 pub=readfile(dest/keyfiles[0])
 data=script(pub,'data')['cities']
 assert list(data)==codes
 audit=readfile(dest/keyfiles[1])
 context=script(audit,'model')['m']
 profiles={x['Atlas ID']:x for x in csvrows('Evidence/Japan dining.csv')}
 for body in (pub,audit):
  assert not re.search(r'<(?:script[^>]+src|link[^>]+href|img[^>]+src)="(?:https?://|//)',body,re.I)
  assert '/workspace/' not in body
  assert not re.search('__[A-Z]{4,16}__',body)
 rows=csvrows('All ranked places.csv')
 idx={x['Atlas ID']:x for x in rows}
 assert len(idx)==len(rows)
 book,links=workbook(dest/keyfiles[2])
 counter=Counter()
 ids=[]
 for j,c in enumerate(codes,6):
  d=data[c]; title=meta[c]['city'];ledger=script(audit,'raw-'+c)
  scores={x[0]:x for x in ledger if x[4]=='Y'}
  xx=book[title];link=links[title]; m=meta[c]
  candidates=[x for x in ledger if x[4]!='X']
  bycode={x['key']:x for x in raw[c]}
  cnt=len(bycode)
  assert len(candidates)==m['pool']
  assert sum(len(x[9])for x in candidates)==m['total']
  assert len(d['rows'])==cnt==len(scores)==m['size'] and 0<cnt<=500
  assert set(scores)==set(bycode)
  assert {x['key']for x in d['rows']}==set(bycode)
  assert sum(1 for k in xx if re.fullmatch('AL[0-9]+',k)and int(k[2:])>=6)==cnt
  assert base64.b64decode(d['geo'])==Path('tiles/'+c+'.bin').read_bytes()
  assert int(float(book['Guide']['C'+str(j)]))==cnt
  assert int(float(book['Coverage']['F'+str(j)]))==cnt
  assert int(float(book['Coverage']['G'+str(j)]))==cnt
  assert int(float(book['Coverage']['Q'+str(j)]))==m['tickDown']
  assert int(float(book['Coverage']['R'+str(j)]))==m['certain']
  counter['screened']+=len(candidates)
  counter['outside']+=len(ledger)-len(candidates)
  counter['observations']+=m['total']
  counter['cities']+=1
  counter['outings']+=len(d['meta']['routes'])
  for rk,p in enumerate(d['rows'],1):
   key=p['key'];id=c+'-'+key;ids.append(id);v=idx[id];r=str(rk+5)
   g=bycode[key];a=scores[key]
   assert p.get('tabelog')==context[c]['tabelog'].get(key)==tabelog_record(c,key)
   if p.get('tabelog'):
    hit=profiles.pop(id)
    assert [hit['Tabelog listing'],float(hit['Tabelog score']),int(hit['Reviewers shown'])]==p['tabelog']
    counter['Tabelog context']+=1
   assert id==xx['AL'+r]
   assert v['Destination']==title and v['Name']==p['name']==g['name']==a[1]
   assert sf(v['Name'])==xx['C'+r],(id,v['Name'],xx['C'+r])
   assert int(v['Rank'])==rk==int(float(xx['B'+r]))==a[6]==g['rank']==p['rank']
   assert int(v['Reviews'])==int(float(xx['E'+r]))==p['reviews']==g['reviews']==a[9][0][3]
   assert float(v['Largest listing stars'])==float(xx['D'+r])==p['rating']==g['rating']==a[9][0][2]
   assert abs(float(v['Score'])-p['score'])<1.e-7 and abs(float(xx['F'+r])-p['score'])<1.e-7
   assert abs(float(xx['G'+r])-p['avg'])<1.e-7
   assert v['Visit tip']==p['note']==g['note']==xx['L'+r],id
   assert v['Why it stands out']==p['why']==g['why']==xx['K'+r]
   assert v['Address'] and v['Address']==p['addr']==g['addr']==xx['AO'+r],id
   assert v['Pin note']==p.get('pinnote','')==g.get('pinnote','')==xx.get('AP'+r,''),id
   assert v['Nearby station']==xx.get('N'+r,''),id
   if v['Straight line m']:assert int(v['Straight line m'])==int(float(xx['O'+r])),id
   counter['directions']+=1
   assert v['First visit']==yn(p['pick'])==yn(xx.get('I'+r)=='Pick')
   assert v['Local name']==(p.get('native')or '')==(g.get('native')or '')==xx.get('M'+r,''),id
   assert v['Visitor information']==(p.get('site')or '')==(g.get('site')or '')==(a[17]or '')
   assert unquote(v['Visitor information'])==unquote(link.get('U'+r,'')),id
   assert abs(float(v['Latitude'])-p['lat'])<1e-6 and abs(float(v['Longitude'])-p['lon'])<1e-6
   assert v['Vulnerable to one 0.1 drop']==xx['AM'+r]==yn(bool(p['tick']))==yn(bool(a[10]))
   assert v['Strongest support']==xx['AN'+r]
   assert unquote(v['Map'])==unquote(link['C'+r]),id
   assert xx['Z'+r]=='Yes'
   assert len(a[9])==len(p['proof'])==len(g['sources'])==int(v['Comparison count'])+1
   for h,(o,q) in enumerate(zip(p['proof'],a[9])):
    assert o['key']==q[0] and o['rating']==q[2] and o['reviews']==q[3] and o['url']==q[7]
    assert unquote(o['url'])==unquote(link[['T','AA','AD','AG'][h]+r])
    counter['selected pairs']+=1
   counter['first picks']+=int(p['pick'])
   counter['selected']+=1
   counter['strongest']+=int(xx['AN'+r]=='Yes')
   counter['visitor links']+=int(bool(p.get('site')))
   counter['picks with links']+=int(bool(p.get('site')and p['pick']))
  print(title,cnt,len(candidates),flush=True)
 assert ids==list(idx) and not profiles
 for field in ['Map','Source link','Why it stands out','Visit tip']:
  assert len(set(x[field]for x in rows))==len(rows)
 for field in ['Map','Source link','Google Maps','Pin reference']:
  assert all(external(x[field]) for x in rows),field
 print('Cross-format',dict(counter),flush=True)

 for p,n in ((dest/keyfiles[3],2+54+sum(math.ceil(len(meta[c]['picks'])/4)for c in codes)),(dest/keyfiles[4],7)):
  doc=fitz.open(p)
  assert len(doc)==n,(p,len(doc),n)
  assert len(doc.get_toc())==n
  links=Counter()
  for j,page in enumerate(doc):
   s=page.get_text()
   assert '�'not in s and len(s)>100
   for v in page.get_links():
    if v.get('uri'):
     assert external(v['uri'])
     links['external']+=1
    else:
     target=v['page']
     if isinstance(target,str):assert target.isdigit()and 1<=int(target)<=len(doc)
     else:assert 0<=target<len(doc)
     links['internal']+=1
  print(p.name,n,'pages',dict(links))
  doc.close()
 for ext in kit.rglob('*.csv'):
  with ext.open(encoding='utf-8-sig',newline='')as f:
   rdr=csv.reader(f)
   h=next(rdr)
   assert len(h)==len(set(h))
   for count,row in enumerate(rdr,2):
    assert len(row)==len(h),(ext,count)
    for val in row:
     if val.lstrip().startswith(('=','@','+','-')):
      assert re.fullmatch(r'[+-]?(?:[0-9]+)(?:[.][0-9]+)?(?:[Ee][+-]?[0-9]+)?',val),(ext,count,val[:55])
 print('Included CSV structure and external references OK')
def zippack(output):
 files={p.relative_to(kit).as_posix():p for p in kit.rglob('*')if p.is_file()}
 files.update({name:dest/name for name in keyfiles})
 assert len(files)==len({i.lower()for i in files})
 for name,p in files.items():
  assert not p.is_symlink() and not any(part.startswith('.')or '..'in part or part!=part.strip()or re.search(r'[\u0000-\u001f<>:"|?*]',part)for part in Path(name).parts)
  assert p.stat().st_size>0 and p.is_file() and not name.startswith('/')and not '\\'in name
  assert p.suffix.lower()in {'.html','.txt','.py','.pdf','.csv','.kml','.geojson','.xlsx','.bin'}
 digest=lambda data:hashlib.sha256(data).hexdigest()
 names=keyfiles+['Read me.txt']+sorted(set(files)-set(keyfiles)-{'Read me.txt'})
 allhash={}
 tmp=output.with_suffix('.pending')
 with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=8)as z:
  for name in names:
   b=files[name].read_bytes()
   allhash[name]=digest(b)
   z.writestr(name,b)
  z.writestr('SHA256SUMS.txt',''.join(allhash[name]+'  '+name+'\n'for name in sorted(allhash)))
 with tempfile.TemporaryDirectory(prefix='atlaspack-')as td:
  with zipfile.ZipFile(tmp)as z:
   assert z.testzip() is None
   assert len(set(z.namelist()))==len(files)+1==len(z.namelist())
   z.extractall(td)
  folder=Path(td)
  lines=readfile(folder/'SHA256SUMS.txt').splitlines()
  assert len(lines)==len(files)
  for line in lines:
   expected,name=line.split('  ',1)
   assert expected==digest((folder/name).read_bytes())==digest(files[name].read_bytes())
  print('Archive validated',len(files)+1,'files',flush=True)
  result=subprocess.run([sys.executable,'-I','Verify.py'],cwd=td,text=True,check=True,capture_output=True)
  print(result.stdout.splitlines()[-1],flush=True)
 os.replace(tmp,output)
 print(output.name,output.stat().st_size,digest(output.read_bytes()))
if __name__=='__main__':
 if not __debug__:raise AssertionError('Enable assertions.')
 raw={c:asjson('release/'+c+'_final.json')for c in codes}
 meta={c:{**asjson('release/'+c+'_meta.json'),**asjson('release/'+c+'.dossier.json')['meta']}for c in codes}
 append_evidence()
 validate()
 if 'zip' in sys.argv:zippack(dest/'City-Atlas.zip')
 if 'trial'in sys.argv:zippack(work/'preview'/'City-Atlas.zip')
