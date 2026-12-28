"""Scan local directory records for Bib control candidates outside the active evidence tables."""
from pathlib import Path
import csv,json,re,math
from collections import Counter,defaultdict
from rapidfuzz import process,fuzz
from pypinyin import lazy_pinyin
from opencc import OpenCC
from unicodedata import normalize
base=Path(__file__).resolve().parents[1]
old=base.parent/'atlas2'
own=base/'release_bib'
cities=('sg','hk','tw')
def read(p):return json.loads(p.read_text())
def load(p):
 with (base/p).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
B={r['code']:r for c in cities for r in read(base/f'checks/{c}.M.check.json')}
orig={r['Test ID']:r for r in load("builds/proofs/Checks/Guide-comparison.csv")if r['Test ID']in B}
S={r['Source ID']:r for r in load("builds/proofs/Evidence/All-listings.csv") if r['Source ID'][:2]in cities}
iids={r['Google place identifier']for r in S.values()if r['Google place identifier']}
oc=OpenCC('t2s')
def norm(z):return ''.join(k for k in normalize('NFKD',z.lower())if k.isalnum())
def dist(x,y):
 if not y.get('lat')or not y.get('lon'):return 1e6
 return round(111195*math.hypot(x['lat']-float(y['lat']), (x['lon']-float(y['lon']))*math.cos(math.radians(x['lat']))))
def names(z):
 z=z.lower()
 s={norm(z),norm(re.split(r'[\[\(【（|:]',z)[0]),norm(re.sub('[一-龥]+','',z)),norm(re.sub(r'\b(restaurant|food stall|shop|cafe|hawker|singapore|hong kong|taipei|bar|café|coffee|pizzeria|noodle shop)\b','',z))}
 if re.search('[一-龥]',z):
  for v in re.findall('[一-龥]{2,}',z):s.add(oc.convert(v));s.add(norm(''.join(lazy_pinyin(oc.convert(v)))))
 return s-{''}
def scan(c):
 src=defaultdict(list);count=Counter()
 def add(key,r,o,p,platform,source=''):
  name=r.get('name') or r.get('title') or r.get('poiName')or''
  rating=r.get('rating')or r.get('r')or r.get('commentScore')
  v=r.get('numRatings')or r.get('v')or r.get('commentCount')
  loc=r.get('address')or r.get('addr')or''
  pid=r.get('placeId')or r.get('placeid')or''
  url=r.get('url')or r.get('jumpUrl')or r.get('detailUrl') or ('https://wanderlog.com'+r['path']if r.get('path')else'')
  lat,lon=r.get('latitude')or r.get('lat'),r.get('longitude')or r.get('lon')or r.get('lng')
  if r.get('googleCoord'):lat,lon=r['googleCoord']['lat'],r['googleCoord']['lon']
  d=dict(key=key,name=name,alt=r.get('ename')or'',r=rating,v=v,source=platform,placeid=pid,lat=lat,lon=lon,addr=loc,url=url or o.get('url')or'',ref=o.get('source')or o.get('url')or'',date=(o.get('accessed')or o.get('date')or'')[:10],path=str(p.relative_to(base.parent)))
  if not name:return
  count[platform]+=1
  if c+'-'+key in S or (pid and pid in iids):return
  src[key].append(d)
 for kind in ('wl','ta','ct','top'):
  dirs=[c]+(['tpe','nt'] if c=='tw'else[])
  if c=='tw' and kind=='wl':dirs+=['tw-banqiao','tw-ruifang']
  for region in dirs:
   files=list((old/'raw'/kind/region).rglob('*.json'))
   if kind=='top' and region==c:files+=[*(base/'raw/directory').glob(c+'*.json'),*(base/'raw/place').glob(c+'*.json')]
   for p in sorted(files):
    o=read(p)
    if not isinstance(o,dict):continue
    for field in ('rows','record','more','related','shops','food','nearby','links'):
     vals=o.get(field)or[]
     if isinstance(vals,dict):
      vals=[vals] if field=='record'else [v for z in vals.values()if type(z)==list for v in z]
     for r in vals:
      if not isinstance(r,dict):continue
      key={'wl':'w','ta':'t','ct':'c','top':'d'}[kind]+str(r.get('id')or r.get('poiId')or p.stem.split('_')[-1])
      add(key,r,o,p,kind)
      if kind=='wl' and r.get('tripadvisorLocationId')and r.get('tripadvisorNumRatings'):
       add('t'+str(r['tripadvisorLocationId']),dict(r,rating=r.get('tripadvisorRating'),numRatings=r['tripadvisorNumRatings'],placeId=''),o,p,'ta-via-wl')
 if c=='tw':
  for p in (old/'agents/taipei/ifoodie').glob('*.json'):
   o=read(p)
   if isinstance(o,dict):
    for r in o.get('rows',[]):add('i'+str(r['id']),r,o,p,'local only')
  for x in read(base/'checks/local-all.json'):
   z=dict(name=x['primary'],address=x['address'],url=x['link'],r=x['pages'][0]['r'],v=x['high'])
   add('i'+x['key'],z,{},base/'checks/local-all.json','local only')
 if c=='sg':
  for i,r in enumerate(load('books/sg/match/widgets.csv')):add('g'+str(i),r,r,base/'books/sg/match/widgets.csv','Google via TheSmartLocal')
 print(c,'scanned',count,'unindexed',Counter(v[0]['source']for v in src.values()),flush=True)
 best={k:max(v,key=lambda r:(bool(r['r'] and r['v']),bool(r['lat']),bool(r['addr']),len(r['name'])))for k,v in src.items()}
 words=defaultdict(set)
 for k,item in best.items():
  for q in names(item['name'])|names(item['alt']):
   if len(q)>2:words[q].add(k)
 (own/f'{c}.extra.json').write_text(json.dumps(best,ensure_ascii=False))
 for k,b in B.items():
  if k[:2]!=c:continue
  hits={}
  q=norm(re.split(r'[\(（]',b['name'])[0])
  if q:
   for term,r,_ in process.extract(q,words.keys(),scorer=fuzz.ratio,score_cutoff=55,limit=5):
    for t in words[term]:hits[t]=max(hits.get(t,0),round(r))
   for term,ids in words.items():
    if len(q)>4 and q in term:
     for t in ids:hits[t]=max(hits.get(t,0),95)
  close={t:dist(b,d)for t,d in best.items()if dist(b,d)<75}
  values=[]
  for t in set(hits)|set(close):
   d=best[t]
   if t in hits and hits[t]<68 and t not in close:continue
   if orig[k]['Match']=='direct'and t not in close and hits.get(t,0)<88:continue
   values.append((hits.get(t,0),str(close.get(t,'?')),t,d['name'][:35],d['r'],d['v']))
  if values:print(k,orig[k]['Match'],b['name'][:26],sorted(values,reverse=True)[:6])
if __name__=='__main__':
 for c in cities:scan(c)
