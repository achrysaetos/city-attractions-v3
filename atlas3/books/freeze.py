"""Seal a city register, separately from its existing candidate pool. No venue lookups.
Run 'python books/freeze.py <city>' then add --seal after reviewing diagnostics.
"""
from pathlib import Path
import sys,shutil,tempfile,os
BASE=Path(__file__).resolve().parent
cities={'tw':'Taipei','hk':'Hong Kong','sg':'Singapore','ty':'Tokyo','os':'Osaka','ky':'Kyoto','sz':'Shenzhen','bj':'Beijing'}
city=sys.argv[1]
assert city in cities
sys.path.insert(0,str(BASE/city))
from inspect_sources import *
assert home==BASE/city
def sha(p):return hashlib.sha256((home/p).read_bytes()).hexdigest()
def counts(seq):return dict(Counter(seq).most_common())
def roles(label):
 l=label.lower()
 if re.search(r'marketplace|ticket|booking|ota\b',l):return 'Marketplace'
 if re.search('operator|airline|tour company|rail|transport|hotel|operator|agency|retailer|promotional|commercial|brand|platform|shopping centre|shopping mall',l):return 'Operator'
 if re.search('office|government|authority|official|tourism board|district|municipal|bureau|national museum|institution|association|public body',l):return 'Government or institution'
 if re.search('special|food|culture|dining|restaurant|nature|heritage|family',l):return 'Specialist'
 if re.search('local|news|press|lifestyle|magazine',l):return 'Local reporting'
 return 'Travel editorial'
def shas(fn,location):
 return ''.join(sha(t)+'  '+str(t.relative_to(location))+'\n' for t in fn)
def checked(path):
 for line in (home/path).read_text().splitlines():
  h,p=line.split('  ',1)
  assert sha((home/path).parent/p)==h,(path,p)
def seal():
 lock=home/'ledger/frozen'
 if lock.exists():
  checked(lock/'bundle.sha256')
  print(city,'already saved',sha(lock/'bundle.sha256'));return
 run()
 for line in (home/'ledger/baseline.sha256').read_text().splitlines():
  h,p=line.split('  ',1);assert sha(p)==h,p
 gs=sorted(GUIDES.values(),key=lambda g:int(g['guide'][1:]))
 gm={g['guide']:g for g in gs}
 assert len(gs)==len(gm)and gs
 pubnames=dict(rows('work/family.tsv'))
 override=dict(rows('work/byfamily.tsv'))
 for g in gs:
  g['family']=override.get(g['guide'][1:].lstrip('0'),pubnames.get(g['publisher'],g['publisher']))
  g['role']=roles(g['kind'])
  g['ageBasis']='First publication' if g['published']else 'Update only'if g['modified']else'Undated'
  yr=re.search(r'\b(19|20)\d{2}',(g['published']or g['modified']))
  g['ageClass']='Undated' if not yr else 'Before 2020'if yr[0]<'2020'else '2020–23'if yr[0]<'2024'else '2024–26'
  assert g['layer']in ('Guide','Reference'),(g['guide'],g['layer'])
  assert g['family'] and g['title']and g['kind']and g['language'],g
  assert g['localPageKey']==key(g['url']),g
  for v in ('published','modified'):
   if g[v] and g[v][:4].isdigit()and g[v][:4]>'2026':print('future?',g['guide'],v,g[v])
 ms=sorted(LEADS,key=lambda m:(int(m['guide'][1:]),int(m['mention'].split('.')[1])))
 assert len({m['mention']for m in ms})==len(ms) and all(m['topic']in 'ASFRE'and m['guide']in gm for m in ms)
 grouped=defaultdict(list)
 for m in ms:
  grouped[m['guide']].append(m)
  assert m['layer']==gm[m['guide']]['layer']and m['publisher']==gm[m['guide']]['publisher']
 for k,b in grouped.items():
  assert len(b)==gm[k]['stops']
  if gm[k]['layer']=='Guide':
   assert len(set((norm(m['sourceName']),norm(m['detail']))for m in b))>=3,(k,b)
   if len({norm(m['sourceName'])for m in b})<3:print('Fewer than three different names',k)
 cs=[]
 for z in rows('work/cautions.tsv'):
  assert len(z)in(4,5),z
  n,s,k,y=z[:4]
  gid='G'+n.lstrip('G').zfill(3)
  assert s in 'ASFRE' and s and k and y,z
  cs.append(dict(guide=gid,topic=s,name=k,flag='Check'if len(z)==4 else y,reason=z[-1],url=idx()[str(int(gid[1:]))][3]))
  if gid not in gm:print('Caution outside guide set',gid,k)
 urls=[u for g in gs for u in [g['url']]+g['otherPages'].split()]
 assert len(set(urls))==len(urls),[t for t in Counter(urls).items()if t[1]>1][:9]
 assert not set(urls)-{z[3]for z in idx().values()}
 d=[g for g in gs if g['layer']=='Guide'];dm=[m for m in ms if m['layer']=='Guide']
 stat=dict(city=cities[city],firstRequest=history()[0][0],started=(home/'ledger/started.txt').read_text().strip(),sealed=now(),baseline=sha('ledger/baseline-v3.json'),policy=sha(BASE/'PLAN.md'),attempts=len(history()),reused=len(rows('log/reused.tsv')),usablePublicPages=len(idx()),articles=len(d),mentions=len(dm),publisherLabels=len({g['publisher']for g in d}),families=len({g['family']for g in d}),roles=counts(g['role']for g in d),language=counts(g['language']for g in d),topic=counts(m['topic']for m in dm),vintage=counts(g['ageClass']for g in d),ageEvidence=counts(g['ageBasis']for g in d),otherSources=len(gs)-len(d),otherMentions=len(ms)-len(dm),flags=len(cs),pagesUsed=len(urls))
 print(json.dumps(stat,ensure_ascii=False))
 print('Family spread',counts(g['family']for g in d))
 for t in 'ASFRE':
  unique={gm[m['guide']]['family']for m in dm if m['topic']==t}
  print(t,len(unique),'families',len({m['guide']for m in dm if m['topic']==t}),'guides')
 if '--seal'not in sys.argv:return
 assert len(stat['topic'])==5
 with tempfile.TemporaryDirectory(dir=lock.parent)as tmp:
  f=Path(tmp)/'frozen';f.mkdir()
  shutil.copyfile(BASE/'PLAN.md',f/'protocol.md')
  shutil.copyfile(BASE.parent/'guides/PLAN.md',f/'base-protocol.md')
  for name,items in [('articles',gs),('mentions',ms),('cautions',cs)]:
   if items:tocsv(f/(name+'.csv'),items)
   else:(f/(name+'.csv')).write_text('guide,topic,name,flag,reason,url\n')
  (f/'manifest.json').write_text(json.dumps(stat,ensure_ascii=False,indent=2)+'\n')
  inputs=[home/n for n in ['register.py','catalog.py','get.py','outline.py','extract.py','inspect_sources.py','log/requests.tsv','work/family.tsv','work/byfamily.tsv','work/cautions.tsv']if (home/n).is_file()]+sorted((home/'curate').glob('*.py'))+sorted(home.glob('*.tsv'))
  (f/'preparation.sha256').write_text(shas(inputs,home))
  (f/'pages.sha256').write_text(shas(sorted(stored(u)for u in urls),home))
  (f/'bundle.sha256').write_text(shas(sorted(f.glob('*')),f))
  f.rename(lock)
 checked(lock/'bundle.sha256')
 print('Register checksum',sha(lock/'bundle.sha256'))
if __name__=='__main__':seal()
