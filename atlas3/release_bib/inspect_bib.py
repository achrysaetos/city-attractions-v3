"""Read-only matching aids. A proposal never counts as a match."""
from pathlib import Path
import json,csv,math,re,gzip
import unicodedata as ud
from collections import defaultdict,Counter
from rapidfuzz import process,fuzz
from lxml import html
from opencc import OpenCC
from pypinyin import lazy_pinyin
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
HERE=ROOT/'release_bib'
oc=OpenCC('t2s')
city=('tw','hk','sg')
def js(p):return json.loads((ROOT/p).read_text())
def load(p):
 with (ROOT/p).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def norm(s):return ''.join(i for i in ud.normalize('NFKD',str(s or '').casefold()) if i.isalnum())
def simple(s):return norm(oc.convert(s))
def pin(s):return norm(''.join(lazy_pinyin(oc.convert(s))))
def english(s):
 v=norm(re.sub(r'[\u3000-\u9fff]+',' ',s))
 return v
def terms(s,c):
 n={s,*re.split(r'[.(（\[【:：|,，\/）)]',s)}
 if c=='sg':
  n.update(re.sub('friedkwayteow','charkwayteow',norm(z))for z in list(n))
 out=set()
 for z in n:
  if not z:continue
  out.add(norm(z))
  if re.search('[一-龥]',z):
   out.add(english(z));out.add(simple(z))
   if c!='sg':out.add(pin(z))
 return {w for w in out if len(w)>=3}
def dist(x,y):
 if not y[0]or not y[1]:return 1e6
 return round(111195*math.hypot(x['lat']-float(y[0]), (x['lon']-float(y[1]))*math.cos(math.radians(x['lat']))))
base={k:(v,idx,note.strip()) for k,v,idx,note in (v.split('\t') for v in (ROOT/'calibration/bib-map.tsv').read_text().splitlines() if v)}
B={r['code']:r for c in city for r in js(f'checks/{c}.M.check.json')}
orig={x['Test ID']:x for x in load('builds/proofs/Checks/Guide-comparison.csv')if x['Test ID'] in B}
assert len(B)==len(orig)==len(base)==203
byurl={r['url']:r['code']for r in B.values()}
for c in city:
 for r in js(f'islands/{c}.michelin.json'):
  k=byurl.get(r['url'])
  if k:
   assert r['name']==B[k]['name'] and r['label']=='BIB_GOURMAND'
   B[k]['style']=r['description'].split('·')[-1].strip()
for p in sorted((ROOT/'islands/cache/guide.michelin.com').glob('*.json')):
 m=js(p)
 if m['url']not in byurl or m['code']!=200:continue
 k=byurl[m['url']]
 page=html.fromstring(gzip.open(p.with_suffix('.gz')).read().decode())
 obj=json.loads(page.xpath('//script[@type="application/ld+json"]')[0].text)
 adr=obj.get('address',{});B[k]['address']=adr.get('streetAddress','')+' '+adr.get('postalCode','')
S={r['Source ID']:r for r in load('builds/proofs/Evidence/All-listings.csv')if r['Source ID'][:2]in city}
P={c+'-'+x['key']:x for c in city for x in js(f'candidate/{c}.json')}
F={c+'-'+x['key']:x for c in city for x in js(f'final/{c}.json')['rows']}
M={r['Mention ID']:r for r in load('release_guides/data/Mentions.csv') if r['Mention ID'][:2] in city}
W=load('books/sg/match/widgets.csv')
def match(c):
 listed=defaultdict(set);groups=defaultdict(set)
 for p,x in P.items():
  if not p.startswith(c):continue
  for v in set([x['name'],x['native'],*x['alt']]+[x.get(a)for a in ('name','native')]+[F.get(p,{}).get('name')]):
   if v:
    for t in terms(v,c):listed[t].add(p)
 for s,v in S.items():
  if not s.startswith(c):continue
  for name in (v['Listing name'],v['Native listing']):
   if name:
    for t in terms(name,c):listed[t].add(v['Candidate ID']or s)
 for m,x in M.items():
  if not m.startswith(c):continue
  for v in set([x['Source name'],x['Search name']]):
   for t in terms(v,c):groups[t].add(m)
 print('Indexed',c,len(listed),len(groups),flush=True)
 def best(z,b):
  top=defaultdict(float)
  for t in terms(b['name'],c):
   for term,score,_ in process.extract(t,z.keys(),scorer=fuzz.ratio,limit=20,score_cutoff=48):
    for p in z[term]:top[p]=max(top[p],round(score,1))
  return sorted(top.items(),key=lambda v:(-v[1],v[0]))
 results={}
 for k,b in B.items():
  if k[:2]!=c:continue
  near={}
  for p,x in P.items():
   if not p.startswith(c):continue
   d=dist(b,(x['lat'],x['lon']))
   if d<=150:near[p]=d
  for s,v in S.items():
   if not s.startswith(c):continue
   d=dist(b,(v['Listed latitude'],v['Listed longitude']))
   p=v['Candidate ID']or s
   if d<=150:near[p]=min(d,near.get(p,1e6))
  named=best(listed,b)
  guides=best(groups,b)
  results[k]=dict(near=sorted(near.items(),key=lambda v:v[1]),names=named,guides=guides)
 (HERE/f'{c}.signals.json').write_text(json.dumps(results,ensure_ascii=False))
def signals():
 return {k:v for c in city for k,v in js(HERE/f'{c}.signals.json').items()}
def brief(p,k,wide=False):
 x=P.get(p);b=B[k];e=S.get(p)
 if x:
  name=x['name'];g=x['g']
  mark='*'if p in F else '+'if x['band']else''
  d=dist(b,(x['lat'],x['lon']))
  text=name[:25]+mark
  if wide:text+=f" | {g} {x['r']} {x['v']} {x['native'] or ''} {x['addr']} {x['state']}"
 else:
  text=e['Listing name'][:25]+'!'
  d=dist(b,(e['Listed latitude'],e['Listed longitude']))
  if wide:text+=f" | {e['Stars']} {e['Count']} {e['Listed address']} {e['Role']}"
 return p[3:]+' '+text+' '+(str(d)if d<1e6 else '?')
def show(c='tw',mode='near',limit=3,only=None):
 for k,v in signals().items():
  if only and k not in only:continue
  if k[:2]!=c or not only and base[k][0]=='direct':continue
  b=B[k];p0=b['name'][:34]
  if mode=='near':
   nearby=[(p,d)for p,d in v['near']if d<=35 or (p in P and P[p]['band']and d<=60)]
   print(k,p0,b['style'],' | '.join(brief(p,k,False)for p,d in nearby[:limit]))
  if mode=='name':print(k,p0,' | '.join(str(round(q))+' '+brief(p,k,False)for p,q in v['names'][:limit] if q>=57))
  if mode=='guides':
   seen=set();g=[]
   for m,q in v['guides']:
    x=M[m];t=x['Name ID']
    if t in seen or q<65:continue
    seen.add(t)
    g.append(f"{m[3:]}/{round(q)} "+x['Source name'][:34]+' '+x['Branch or context'][:33]+' '+x['Candidate ID'][3:]+' '+x['Match status'][0])
   if g:print(k,p0,' | '.join(g[:limit]))
def detail(keys,lim=6):
 for k in keys.split():
  v=signals()[k];b=B[k]
  print(k,b['name'],b['style'],b.get('address'),b['lat'],b['lon'],base[k][:2])
  print('\n'.join(brief(p,k,True)for p in dict.fromkeys(z[0]for z in v['near'][:lim]+v['names'][:3])))
  for m,q in v['guides'][:lim]:
   if q<67:continue
   x=M[m];print(m,round(q),x['Source name'],x['Branch or context'],x['Candidate ID'],x['Match status'])
if __name__=='__main__':
 for c in city:match(c)
