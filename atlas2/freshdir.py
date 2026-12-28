from enrich import *
from v2 import *
from rapidfuzz import process
from urllib.parse import urlparse
CULT=r'park|attraction|temple|museum|nature|vista|scenic|botanic|Buddhist|art gallery|lookout|cultur|garden|monument|market|shopping|memorial|hawker|temple|landmark|church|garden|mountain|historic|monastery|trail|beach|theat|bakery|mosque|hill|dessert|tea house'
def high(x,c):
 return features([dict(rating=x['r'],reviews=x['v'],eligible=(x['r']>=4.3 and x['v']>=50))],c)['qualified']
def pages(f):
 for c,sort,extra in [('hk','r',10),('sg','r',5),('hk','b',5),('sg','b',4)]:
  fl=sorted(Path('raw/top/'+c).glob('*_'+sort+'_*.json'))
  last=fl[-1];page=load(last)
  for i in range(extra):
   link=page.get('next')
   if not link or not link.startswith('https://www.top-rated.online/countries/'):break
   attempt=int(last.stem[-3:])+1;dest=last.with_name(last.stem[:-3]+str(attempt).zfill(3)+'.json')
   seen={q['id']for q in dir_rows(c)}
   page=f.page(dest,link,parse_directory)
   rows=page.get('rows')or[]
   new=[q for q in rows if q['id']not in seen]
   print('extend',utc(),c,sort,attempt,len(rows),'fresh',len(new),'potential',sum(high(x,c)for x in new),flush=True)
   if f.fail:return
   if not new or len(rows)<50:break
   last=dest
def gaps(c):
 d=get_sources(c);have={x.get('placeid')for x in d.values()if x.get('placeid')}
 alt={k:norm(label(a['name']))for k,a in d.items()if k[0]in'ctj'and a.get('lat')and a['v']>=60 and not a.get('closed')}
 needs=[]
 for x in dir_rows(c):
  if dirfile(c,x).exists()or (x['v']<50 or skipcat(x['category'])) or x.get('placeId')in have:continue
  if 'd'+str(x['id']) in d:continue
  if not x['url'].startswith('https://www.top-rated.online/'):continue
  name=norm(label(x['name']));m=process.extractOne(name,alt,scorer=fuzz.ratio)if name else None
  official=bool(re.search(CULT,x['category'],re.I))
  pair=m and m[1]>=88
  good=high(x,c)
  if c in CN and not (official or pair or x['v']>=120):continue
  if c not in CN and not (good or pair or official and x['r']>=4.0 or (x['r']>=4.4 and x['v']>=800 and c=='hk')):continue
  needs.append((0 if good else 1 if pair else 2 if official else 3, -x['v'],c,str(x['id']),x))
 return sorted(needs)
def detail(f,codes):
 tasks=sorted([v for c in codes for v in gaps(c)])
 print('pending',Counter(x[2]for x in tasks),'by priority',Counter(x[0]for x in tasks),flush=True)
 if not f:return
 for i,(tier,neg,c,p,x)in enumerate(tasks):
  path=dirfile(c,x)if c not in CN else Path('agents/hksg/cn')/c/(p+'.json')
  if path.exists():continue
  a=f.page(path,x['url'],dir_detail)
  q=a.get('record',{})
  print('detail',utc(),i,c,p,(q.get('name')or x['name'])[:30],q.get('r'),q.get('v'),q.get('closed'),flush=True)
  if f.fail:return
if __name__=='__main__':
 f=Fetch(10.25)if 'go'in sys.argv else None
 if f and 'more'in sys.argv:pages(f)
 if not f or not f.fail:detail(f,sys.argv[3:] or ('sg','hk','sh','sz','bj'))
